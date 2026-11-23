# Sparse segments: amendment to FILES-43 and MAP-12

Status: **review GO at revision 5 (2026-11-23), sha256 `62517df7…ca7bc3c7b`,
after `SparseSegments-ReviewConsistency-3.md` and
`SparseSegments-ReviewSafety-3.md` reported GO; this accepts the text of the
amendment only.** Decisions D1–D9 are taken. Acceptance of the change itself
still waits on validations V1–V7, and two non-blocking P3 findings are to be
folded in when the amendment is applied to the requirement files:
- Consistency P3-16: rule 3's "never race" sentence names every writer of a
  registry entry; closing from another thread and clearing the guard at
  restore are single atomic stores, read with acquire ordering.
- Safety P3-8: an abandon from another thread runs only while no `Commit`
  operation is in progress on the owning thread; it waits for it, or is
  refused by name until it ends (MAP-96, D9).

Earlier revisions each went through an adversarial review; see "Revision
notes" at the end.

Nothing here has been applied to the requirement files. The amendment changes
gyldan-files and gyldan-mapped. It names, but does not draft, the changes it
needs in gyldan-generations, gyldan-shared, gyldan-core, gyldan-engine and
gyldan-python.

## Why

Segments are to be large, about 1 GiB, and to take disk space only as they are
used. FILES-43 and MAP-12 instead require every mapped file to be made with all
its storage allocated, so that a full disk is an error when the file is created
and never a fault later. With 1 GiB segments, that costs 1 GiB of disk for each
segment as soon as it is created, used or not. NTFS always allocates a
non-sparse file in full.

The intended behaviour:
- segments grow as they are used;
- running out of space is an error to the caller and never ends the process;
- the write path adds no system call, reservation or pre-touch for each page.

## Evidence

[gyldan-space-probe](../gyldan-space-probe/README.md) measured where a full
volume shows up for stores made through a shared mapping of a sparse file. It
ran on Linux (x86-64 under WSL2, and arm64 on a Raspberry Pi 5), on macOS 26
and on Windows 11:

| Where the shortage shows up | Systems |
|---|---|
| At the store, as a fault on the writing thread | Linux ext4, xfs, btrfs, f2fs, tmpfs (SIGBUS); Windows NTFS and ReFS (`EXCEPTION_IN_PAGE_ERROR` with `STATUS_DISK_FULL`) |
| Not at the store, only when the pages are written back | macOS APFS, including overwriting a cloned file; ReFS when it overwrites a block-cloned file |
| When the full-length file is created | FAT, exFAT, HFS+ (no sparse files) |
| Also on reads | tmpfs: reading an unwritten page through the mapping needs memory, and faults when the tmpfs is full |

**On Linux, the handler recovered every time.** It:
1. replaced the page with private memory holding the same contents;
2. marked the file failed;
3. returned, after which the writer threw at its next check.

**On Windows,** `__try`/`__except` or the `/EHa` translator turned the fault
into a C++ exception.

**What survived.** The probe checks the first 8-byte word of each page. After a
remount, the durable checkpoint was intact, and so was every page stored before
the fault.

**Limits of the remount checks:**
- They ran only for `commit-fail`, with `anon-copy` on Linux and `seh` on
  Windows. They never ran with the `private-remap` variant this design chooses,
  or with the translator.
- tmpfs was not remounted.
- None of the copy-on-write overwrite cases had a remount check.

**Without a handler,** the process ended on every Linux and Windows file
system that has sparse files.

**Copy-on-write file systems need new space even to overwrite:**
- btrfs, for every overwrite;
- xfs, ReFS and APFS, for a cloned file;
- any of them, after a snapshot.

Preallocating does not help with any of these, so the hazard exists today as
well.

## What this relies on, unchanged

- **MAP-40, MAP-41, MAP-46: segment files are derived; the journals are the
  truth.** Segments are not made durable at each commit. An unsealed segment is
  trusted only within the boot that wrote it, and is rebuilt after a restart.
  MAP-40 gains a cross-reference to V1 (below); nothing else in these changes.
- **GEN-33, GEN-65: a commit writes only objects it allocated.** These lie above
  the mark of the generation it builds on. So every store that can need new
  storage belongs to the open commit, and none of them is reachable from a
  published generation.
- **GEN-64: an abandoned commit leaves the published generation as it was.**
- **MAP-21: sealing makes the body durable before the seal record is
  written.**

**Where the shortage shows up at the store** (Linux, Windows): the fault
arrives while the commit is still open, before anything is published.

**Where it doesn't** (APFS, and cloned or snapshotted blocks):
- No commit sees the shortage, because commits do not sync segments (MAP-40).
- It shows up when the seal syncs the body. For a segment that is not sealed in
  this boot, it does not show up at all.
- That is acceptable under MAP-40 and MAP-41 only if the system keeps the
  pages it could not write readable, with their contents, for the rest of the
  boot (validation V1).

## Proposed changes: gyldan-files

### FILES-43 (replaced)

Current:

> A file that will be mapped is made at its full length with its storage
> allocated, so that running out of space is an error from that call and never
> a fault on a later write through a mapping. The bytes not yet written read as
> zero. On a file system that cannot allocate storage ahead, the file is made
> at its length without it; only there can a later write fail for want of
> space. Making such a file can wait on a sync in progress on the same volume,
> so a caller makes it ahead of need.

Proposed:

- **FILES-43.** A file that will be mapped is made at its full length, in one
  of two ways, or not at all. The bytes not yet written read as zero in each.
  - **Sparse.** Used where both of these hold:
    - the file system makes sparse files, and is qualified for them. Qualified
      means FILES-74 is verified there where the store faults, or V1 is
      established there where it does not;
    - the caller has not asked for allocated storage.

    Making the file reserves no storage and writes nothing across its body, and
    storage is taken as pages are first written.
  - **Allocated.** Used everywhere else that the file system can allocate
    ahead. Making the file allocates all its storage, and a full disk is an
    error from that call.
  - **Neither.** Where the file system can do neither, making the file fails
    with a named error, and nothing is left (decision D8). No file is made at
    its length without storage.

  The report says which way was used. Nothing on the path that writes through
  a mapping asks the system for storage page by page: no call, reservation or
  pre-touch for each page written. Running out of storage for a write through
  a writable mapping is handled as FILES-74 says, on either route: on a
  copy-on-write file system even an overwrite of allocated storage can need
  new storage.
  Making a file can wait on a sync in progress on the same volume, so a caller
  makes it ahead of need.

### FILES-74 (new): a store the file system cannot back

- **FILES-74.** A thread can open a store scope over a set of its own writable
  mappings, which the caller supplies.
  - **What a scope covers.** Mappings join and leave the set only on the
    scope's own thread. They can join while the scope is open. A mapping
    leaves every scope before it is unmapped or made read-only: unmapping it,
    or making it read-only, while it is in a scope is refused by name.
  - **Opening, checking and closing.** A scope is opened and closed on its own
    thread. `check()` reports the mark of every mapping that was in the scope,
    and stays valid after the scope is closed. A scope can also be closed from
    another thread, when its owner is abandoned or destroyed there; it is then
    marked closed. Marking it closed releases its mappings at once: a scope
    marked closed holds no mapping, for the handler or for the refusal above,
    so the mappings can be made read-only or unmapped. Its own thread later
    discards it, touching only its own registry entry and signal mask, never
    the mappings, when it next opens or closes a scope or when it exits.
  - **Nesting.** Scopes on one thread nest. Closing the inner scope leaves the
    outer one in force. The handler consults every open scope on the thread.
  - **Checks when a scope opens.** Opening a scope checks that Gyldan's fault
    handling is in place on that thread, and puts it back if not (DESIGN rule
    2).
  - **A store that cannot be backed.** Suppose a store by that thread, inside
    the scope, into one of its mappings, is one the system cannot back with
    storage. That store does not end the process. The mapping is marked failed,
    and the thread is told so by name:
    - on POSIX, the store completes into memory private to this process, and
      the thread learns of the failure at its next check of the scope;
    - on Windows, the store does not complete, and the named exception is
      raised from it as a C++ exception (D7).
  - **The limit, on POSIX.** The fault is declined, and the process ends, when
    the file's bytes for the page cannot be read in full, when the system
    cannot supply the memory or mapping needed to replace the page, or when
    the page faults again after its one replacement with anonymous memory
    (DESIGN rules 4 and 5).
  - **What stays marked.** The mark stays with the mapping until it is restored
    (FILES-75). Every later check reports it, including a check of a scope the
    mapping has since left, and so does every scope opened over that mapping.
  - **What other processes see.** Until the restore, other processes see the
    file's own bytes for the replaced pages, and this process does not see
    other processes' writes to them. That is an exception to FILES-42 for those
    pages, until they are restored.
  - **Every other fault is not intercepted,** and ends the process as it would
    without this. That covers:
    - a fault on another thread;
    - a fault outside a scope;
    - a fault at an address in no mapping of the scope;
    - a read;
    - a write to a mapping that is read-only;
    - any fault that is not a store the system could not back.
  - **One exception: SIGBUS handlers installed later.** On POSIX, a SIGBUS
    handler installed after Gyldan's is replaced by Gyldan's when a scope next
    opens. A fault meant for it is then passed to the action Gyldan first
    displaced, not to it, and its recovery and diagnostics are lost (for
    example Python's `faulthandler` enabled after Gyldan). gyldan-python
    documents this.

### FILES-75 (new): restoring a mapping after a failed store

- **FILES-75.** A mapping marked failed under FILES-74 refuses to be made
  durable until it is restored.
  - **What restoring does.** Every page that FILES-74 replaced is backed by the
    file again, at the same address and with the mapping's current protection,
    and the mark is cleared.
  - **What it leaves.** The mapping is as it was before the failure, except
    that the failed stores are not in the file.
  - **What it disturbs.** Nothing else: pages that were not replaced, and the
    threads reading them, are untouched.
  - **Pages armed for a test.** Restoring also removes any page armed by
    FILES-76 that was never written.
  - **If a restore call fails,** the process ends. A failed fixed remap can
    leave the range unmapped under readers, so nothing safe is left to
    continue with. This is the same limit as FILES-74's. On Windows, where
    nothing was replaced, restoring cannot fail. Restoring never throws, so
    abandonment stays `noexcept`.
  - **A failed sync is a different state, "sync-failed".** It is the latch of
    gyldan-files' API ("Failed mapping sync latches refusal of later
    make_durable calls"), and restoring does not clear it.

### FILES-76 (new): test support

- **FILES-76.** On POSIX, a test can make a chosen page of a writable mapping
  fail as FILES-74 describes, on any file system.
  - **How it fails.** The fault arrives through the same handler path as a real
    shortage, and the error reports it as injected.
  - **What a test may arm.** Only a page that holds no published bytes and
    that no other thread reads. Unlike a real shortage, a read of an armed
    page before it is written also faults, and ends the process.
  - **Windows** is exempt: there the hook refuses by name. The Windows SEH path
    is covered by native tests on full volumes.
  - **Native tests on full volumes** remain acceptance work on every system
    (VALIDATION.md).

### Unchanged

- **FILES-40** still holds.
- **FILES-41**: a mapping never changes length.
- **FILES-44, FILES-48**: read-only mappings fault on a write. FILES-74
  preserves this explicitly.
- **FILES-46, FILES-47.** The file sync's result (`F_FULLFSYNC`, `fsync` or
  `FlushFileBuffers`) decides whether bytes are durable. A mapping flush that
  succeeds proves nothing on its own: on macOS, `msync` succeeded while
  `F_FULLFSYNC` failed with `ENOSPC`.

### Tests (gyldan-files)

**Replaced.** The current item, "A file made at a length: it reads as zero; on
a full disk the call fails and no later write does. In memory the failure is
asked for", becomes:

- A file made at a length reads as zero.
  - On the sparse route it takes no storage until written.
  - On the allocated route all its storage is allocated, and on a full disk the
    call fails.
  - In memory the failure is asked for (FILES-66).
  - The report names the route.
- Where the file system can neither make a qualified sparse file nor
  allocate, checked through the native route selection with each fallback
  code, making the file fails with the named error, and nothing is left (D8).

**Added: FILES-74 on each file system where the store faults.** That is the
sparse route on Linux, NTFS and ReFS, on a nearly full volume. A store that
cannot be backed, made inside a scope:
- the process continues;
- the mapping is marked failed and the thread is told by name;
- another process sees the file's bytes for that page;
- bytes made durable before the failure are durable after a remount.

These still end the process:
- a read fault inside a scope. Two cases: reading a hole in a sparse file on
  a full tmpfs (D6); and a read past the end of a file cut short by someone
  else;
- a fault on another thread;
- a fault outside a scope;
- a write to a mapping that is read-only and in no scope (FILES-48),
  including on macOS;
- a declined fault after Python's `faulthandler` was enabled after Gyldan;
- a declined fault when SIGBUS was ignored before Gyldan.

Further POSIX cases:
- Making a mapping read-only, or unmapping it, while it is in a scope is
  refused by name.
- Repeated faults on one page do not loop, including after the record is full
  on a full tmpfs.
- A scope closed from another thread, when its owner is destroyed there, is
  treated as absent, and its thread discards it at its next scope.
- A failure in a mapping that is in both an inner and an outer scope is
  reported by both scopes' checks.
- A scope closed from another thread releases its mappings: they can then be
  made read-only and unmapped, with the owning thread idle and with it exited.
- The refault guard is reset: page P fails, is abandoned and restored, and is
  retried on the same thread three times; each attempt is contained. Natively
  too, on a full tmpfs.
- A store into a mapping that joined the scope after it opened is contained.
- A failure in a mapping that has since left the scope is still reported by
  the scope's check.
- A thread that had SIGBUS blocked is contained.
- A SIGBUS action installed after Gyldan's is found when a scope opens, and
  Gyldan's handler is put back.

**Added: Windows, under route (a).**
- A failing store inside a function with RAII objects alive is contained, and
  their destructors run.
- A declined structured exception inside a `catch (...)` still ends the
  process.

**Added: FILES-75.**
- A mapping marked failed refuses to be made durable until restored.
- After restoring, every replaced page reads the file's bytes and is shared
  with other processes again, and a write to it reaches the file. That holds
  for a run of many replaced pages, including more than the record holds.
- A page armed by FILES-76 and never written reads the file's bytes after
  restoring.

**Added:** FILES-76 is used by the tests of gyldan-mapped and gyldan-shared on
POSIX.

### Selected API (API.md)

- **Choosing the route.** `allocate(length)` becomes `allocate(length,
  AllocationPolicy)`, with `sparse_if_qualified` and `allocated`.
  `AllocationRoute { storage_reserved, length_only_unsupported }` becomes
  `AllocationRoute { sparse, storage_allocated }`.
  - Ordinary failure on any route is an I/O error.
  - A failed sparse creation never falls back to another route.
  - Where neither route is available, `allocate` fails with a named error,
    proposed as `AllocationUnsupported`: a subclass of `IoError` with the
    existing `IoFault::allocate`, the file as its subject, the system's own
    code from the refused call, and an accessor naming the file system. The
    native fallbacks to `ftruncate` or
    end-of-file on `EOPNOTSUPP`/`ENOSYS` (Linux), `ENOTSUP`/`EOPNOTSUPP`/
    `EINVAL` (macOS) and `ERROR_NOT_SUPPORTED`/`ERROR_INVALID_FUNCTION`
    (Windows) are removed (D8).
- **Which route each caller uses** (gyldan-mapped at `ae3bbfe`):

  | Call site | File | Route |
  |---|---|---|
  | `segment_files.h:703` | root file | `allocated` (MAP-33) |
  | `segment_files.h:1101` | new segment | `sparse_if_qualified` |
  | `frozen_replay.h:204` | replay's private segment image | `allocated`, until D4 sizes it |
  | `frozen_replay.h:285` | replay's private root image | `allocated` |
  | `frozen_replay.h:563`, `:580` | segment installed by restart replay (`install_suffix`, `Purpose::restart`) | `sparse_if_qualified` |
  | `frozen_replay.h:633` | repaired sealed segment (SHR-48) | `sparse_if_qualified` |
  | `physical_recovery.h:303` | root file written by recovery | `allocated` |

  `install_suffix` copies a segment's whole capacity, so a segment installed
  by restart replay takes its full capacity on disk whatever its route. That
  is a D4 cost. Repair writes only the headers and the used body.
- **A named error,** proposed as `MappedStoreFailed`: a subclass of `IoError`
  with a new `IoFault::mapped_store`, the mapping's file as its subject, and
  accessors for:
  - the offset of the first failed page;
  - whether the failure was injected (FILES-76).

  Its `std::error_code` is the system's own code in a category Gyldan
  defines: the NTSTATUS on Windows, for example `STATUS_DISK_FULL`, and the
  `si_code` of the SIGBUS on POSIX. Neither is an `errno`, as Win32 codes in
  existing errors are not.
- **The scope.** `StoreScope`, opened on the writing thread over a set of
  mappings that the caller supplies, with `join(mapping)`, `leave(mapping)`,
  `close()` and `check()`. The destructor closes a scope not yet closed.
  `check()` stays valid after `close()` and reports the same mark.
  gyldan-files knows nothing of segments; gyldan-mapped keeps the set equal
  to a segment space's writable mappings.
- **Restoring:** a mapping's `restore()`.
- **Test support:** a native hook on a writable mapping, `fail_page(offset)`.
  It works on POSIX, and refuses by name on Windows. The existing fault plan
  serves only the memory implementations, and counts calls, not stores.

### Text that still says files are fully allocated (to update)

**In gyldan-files:**
- **API.md:**
  - 134–135: "Unsupported preallocation permits length-only allocation";
  - 192: "allocate reserves storage through the requested total length";
  - 444: "Create the file at its full length/backing before map".
- **DESIGN.md:**
  - Section 5, at 205–208: "Recovery after a mapped access failure belongs to
    shared/mapped, not a signal handler…". It becomes: for loads, and for
    faults outside a FILES-74 scope.
  - Section 8: the paragraphs on preallocation at full length, on "reserves
    backing storage" and on "Disk preallocation reserves storage".
  - The coverage row for FILES-43.
  - The AllocationReport row.
  - The summary line "Mapping uses one complete preallocated file".
  - Section 13, at 643–645: "fallback routes of … FILES-43".
  - Section 16, at 795: the `prop4/posix_linux/posix_backing.h` row, "Retain
    only unsupported fallback", which D8 removes.
  - Section 18, at 852–854: the "Implemented native routes" list, which gains
    the sparse route.

**In gyldan-generations:** DESIGN.md 621, "One capacity describes first-build
physical storage". Like GEN-35, it should speak of physical length.

### DESIGN.md (gyldan-files): the mechanism

**Choosing the route.**

The candidates for the sparse route are:
- Linux ext4, xfs, btrfs and f2fs;
- Linux tmpfs, with reads of unwritten pages on a full tmpfs left fatal
  (D6);
- Windows NTFS and ReFS. ReFS cloned overwrites are pending V1;
- macOS APFS, pending V1.

Each becomes qualified once its native tests pass, or once V1 is established
where the store does not fault. Every other file system takes the allocated
route: `F_PREALLOCATE`, `posix_fallocate`, and `FileAllocationInfo` on
non-sparse NTFS. That includes FAT, exFAT, HFS+ and any file system not
recognised. On a file system that can do neither, making the file fails
by name (D8). The file system is identified by `statfs` `f_type` (Linux),
`f_fstypename` (macOS) or `GetVolumeInformation` (Windows).

**Making a sparse file:**
- POSIX: `ftruncate` to the full length.
- Windows: `FSCTL_SET_SPARSE`, then set the end of file.

**Containment on POSIX.** Only rules 4 and 5 were found necessary by the
probe. The others are design that the native tests must cover.

1. **A handler for SIGBUS only.**
   - It is installed with `SA_SIGINFO | SA_ONSTACK` the first time a scope
     opens.
   - It records the action it displaced at that first installation. For every
     fault it declines, it chains to that original action. If that action was
     `SIG_DFL` or `SIG_IGN`, or there was none, it restores the default action
     and returns, so the fault recurs and ends the process.
   - It never chains to an action installed later. Such a handler (Python's
     `faulthandler`, a crash reporter) may have saved Gyldan's handler as its
     own previous one, so chaining to it would loop.
   - On Linux, SIGSEGV is left alone. On macOS a write to a read-only page also
     arrives as SIGBUS (`KERN_PROTECTION_FAILURE`), so the checks in rule 3 are
     what keep such writes fatal.
2. **Checks when a scope opens,** each a call per scope, not per store:
   - that Gyldan's handler is the installed SIGBUS action. If it is not, it is
     installed again, still chaining to the original action of rule 1;
   - that the thread has an alternate signal stack, since `sigaltstack` is set
     per thread;
   - that SIGBUS is unblocked on the thread. The previous mask comes back when
     the scope closes.
3. **When it acts.** It acts only when all of these hold:
   - the faulting thread is inside a scope that is not marked closed. Every
     open scope on the thread is consulted, not only the innermost;
   - the address lies in one of those scopes' mappings. Such a mapping is
     always writable, because making it read-only, or unmapping it, while it
     is in a scope is refused (FILES-74);
   - `si_code` is `BUS_ADRERR`, which is measured on Linux. On macOS it is to
     be measured (V6). If it differs there, macOS decides from the exception
     state alone;
   - the thread context shows a write: on Linux x86-64 the write bit of
     `REG_ERR`, on Linux arm64 the `WnR` bit of the ESR, and the macOS
     exception-state equivalents.

   Everything else is declined. The lookup takes no lock and allocates
   nothing: there is a registry keyed by thread identity, or a TLS slot that
   already exists. A lazily created C++ `thread_local` is not acceptable.
   Because entries join and leave only on the scope's own thread, and the
   handler acts only for that thread, the two never race.
4. **Reading the page.** It reads the page's contents with `pread` from the
   mapping's descriptor, never through the mapping: on tmpfs, a read through
   the mapping faults again inside the handler. If `pread` fails or comes up
   short, the fault is declined.
5. **Replacing the page.** It replaces that one page with `MAP_PRIVATE |
   MAP_FIXED` of the same file page, at the mapping's protection. Other threads
   see that replacement atomically, on Linux and on macOS.
   - If that page faults again (tmpfs), it is replaced once with anonymous
     memory holding the contents, using `mremap` with `MREMAP_FIXED` on Linux.
   - A further fault on the same page is declined. The refault guard of rule
     6 decides this.
   - Copying into anonymous memory with `MAP_FIXED` is never used on macOS,
     because other threads read zeros during the copy.
   - **When the call fails.** If the replacement call itself fails, for want
     of memory or of mapping slots, the fault is declined and the process ends.
     This is the limit of the guarantee. At today's 4 MiB segments, checking
     at each rollover (D2) keeps the number of replaced pages far below it. At
     1 GiB it may not on tmpfs, where each page replaced with anonymous memory
     costs about two mappings against Linux's default `vm.max_map_count` of
     65,530; D5 settles that before the size rises.
6. **Recording every replaced page.** Each one is recorded with its offset, and
   with whether it is a private file page or anonymous memory.
   - **Where the record lives.** It is held with the mapping, not with the
     scope, so that it lasts until restore. It is a table preallocated when the
     mapping joins a scope, written with atomic stores.
   - **When the table is full,** recording stops and the mapping is flagged
     "whole". Faulting pages are still replaced one at a time, and a page
     already replaced is never replaced again. Restoring then remaps the whole
     mapping.
   - **The refault guard does not use the record.** Each thread keeps the last
     page it replaced and how, in its registry entry. Rule 5's "once with
     anonymous memory, then decline" uses that, whether or not the record is
     full, as the probe did. The guard covers one failure only: it is cleared
     when a scope opens on the thread, and when the mapping holding that page
     is restored, so a retry after a restore is contained again.
7. **What it costs.** There is no cost on each store. A scope opens once for
   each commit, and the registry is consulted only inside the handler. How
   much private memory a failed commit can fill before its check is bounded by
   where the writer checks: at each segment rollover and at publish, so about
   one segment (D2).

**Containment on Windows.**
- **What the filter accepts.** Only `EXCEPTION_IN_PAGE_ERROR` for a write
  (`ExceptionInformation[0] == 1`) at an address in one of the scope's
  writable mappings, on the scope's thread. The error carries the NTSTATUS in
  `ExceptionInformation[2]`.
- **What it declines.** Everything else, including `EXCEPTION_ACCESS_VIOLATION`
  and reads.
- **Declining under route (a).** While a scope is open, a declined structured
  exception ends the process at once (fail fast). Under `/EHa` a `catch (...)`
  would otherwise catch it and carry on.
- **Python's `faulthandler`.** On Windows it is a vectored handler. It prints
  "Windows fatal exception" for each fault before the filter runs, contained
  or not. That output is noise for a contained fault. gyldan-python documents
  it, and may suppress it.

**Restoring (FILES-75).**
- POSIX: `MAP_SHARED | MAP_FIXED` of each recorded page, and of each page
  armed by FILES-76, or of the whole mapping if it is flagged whole, from the
  mapping's own descriptor and at its current protection. Then the mark and
  the record are cleared. If a call fails, the process ends (FILES-75).
- Windows: nothing was replaced, so only the mark is cleared.

**The test hook (FILES-76) on POSIX.**
- `fail_page` overlays the chosen page with `MAP_SHARED | MAP_FIXED` of a page
  past the end of an empty scratch file. The next write to that page then
  raises SIGBUS with `BUS_ADRERR`, and goes through rules 3 to 6 like a real
  shortage. On Linux that is documented behaviour; the probe saw SIGBUS for a
  read past the end on Linux and macOS. The `si_code` for a write on macOS is
  to be measured (V6).
- The registry marks the page as injected, so the error reports it as such.
- Restoring remaps the page from the mapping's real file.

## Proposed changes: gyldan-mapped

### MAP-12 (replaced)

Current (first part):

> A segment's file is made whole at its original capacity, with its storage
> allocated (FILES-43 of gyldan-files). Its capacity never changes, the file is
> not moved, and its physical length stays fixed for its whole life, including
> after sealing. No segment EOF trim is in the first build. A full disk is
> therefore an error from making the file, and never a fault when the
> segment's memory is later written. Only on a file system that cannot
> allocate storage ahead can a later write fail for want of space, as FILES-43
> says.

Proposed first part. The rest of MAP-12, from "Creation initializes required
headers" on, is kept as it is.

- **MAP-12.** A segment's file is made whole at its original capacity, by the
  sparse route where gyldan-files offers it (FILES-43 there), so it takes
  storage only as the segment is written. Its capacity never changes, the file
  is not moved, and its physical length stays fixed for its whole life,
  including after sealing. No segment EOF trim is in the first build.
  - **On the allocated route,** a full disk is an error from making the file.
  - **Where the store faults,** running out of storage while a commit writes
    into a segment is an error to that commit, and does not end the process,
    within the limit FILES-74 states (MAP-96).
  - **Where it does not** (APFS, and cloned or snapshotted blocks), the
    shortage shows up at the seal's body sync (MAP-21). For a segment that is
    not sealed in this boot, it does not show up at all. MAP-40 holds there
    only as far as V1 establishes.

### MAP-40 (cross-reference added)

"Within one boot of the system every process sees what any process wrote,
synced or not" gains: "Where a full volume shows up only at write-back (MAP-12),
this holds as far as V1 of the sparse segments amendment establishes."

### MAP-33 (one sentence changed)

"Like a segment file it is made whole, at a length that gyldan-files can map
(FILES-49 there), and never changes length" becomes:

"It is made whole, by the allocated route (FILES-43 there), at a length that
gyldan-files can map (FILES-49 there), and never changes length. Its mapping
is never in a store scope. On a copy-on-write file system with a full volume,
an overwrite of the root can need storage the system cannot give; the
publication store then faults and ends the process (D3)."

The root file is small, and its publication word is written by a store that
cannot throw (MAP-92). Decision D3 covers copy-on-write file systems.

### MAP-96 (new)

- **MAP-96.** Every store a writer makes into its segments is made inside a
  store scope (FILES-74).
  - **What the scope covers.** gyldan-mapped keeps it equal to the segment
    space's writable segment mappings. That includes segments attached or
    created during the commit, and a space that is reopened in the middle of an
    operation. It never includes the root file's mapping.
  - **Which writers.** This includes live commits, bootstrap, merge, catch-up
    (MAP-95), rebuild and restart replay, and repair, which all write through
    the same commits.
  - **One thread (D9).** While a commit's scope is open, every `Commit`
    operation that writes, and its publish, run on the thread that opened the
    scope; from another thread they are refused by name (GEN-66, D2).
    Abandoning, explicitly or by destruction, may run on any thread: it
    restores, and closes the scope, or marks it closed when it runs on another
    thread (FILES-74).
  - **Abandonment closes the scope.** Abandoning a commit, for whatever reason,
    closes its scope before it returns, and before any of its mappings is
    unmapped or made read-only.
  - **How long the scope lasts.** It runs from the commit's first store through
    the initialization of its generation descriptor in publish. It closes at a
    point that gyldan-generations provides (D2).
  - **The check.** The writer checks the scope after the descriptor store and
    before the space prepares publication (`Space::prepare_publication`, which
    makes rolled-past segments read-only), and so before GEN-63's step writes
    the commit to the journal. When a store could not be backed, the check
    reports gyldan-files' named error. The writer also checks at each segment
    rollover, before its first store into the new segment (D2). On Windows
    under D7(a), the error can also arrive straight from the store.
  - **The commit is then failed.** Publishing it is refused by name, even if
    its mappings have since been restored. The only thing left to do with it is
    abandon it.
  - **Restoring happens at abandonment.** Abandoning a commit, for whatever
    reason, restores every failed mapping of its segment space (FILES-75). That
    includes abandonment by destroying the commit, and by destroying or
    releasing the writer while its commit is open or failed (D2). This happens
    before abandonment returns, before the writer's lock is released, before
    this open takes any newer snapshot, and before any of those segments is
    sealed.
  - **If a restore call fails,** the process ends (FILES-75).
  - **What stays as it was.** The segment keeps its number, capacity and file
    (MAP-13). The space the failed commit used is reused as after any abandoned
    commit (GEN-64, GEN-95).
  - **What no one sees.** No reader, in this process or another, sees a
    published generation that refers to a failed store.

### MAP-21 (one sentence added)

"If step 1 fails, no later step is taken. No seal record is written, the
segment stays logically sealed and read-only in this open (MAP-26), and it is
found unsealed after a restart (MAP-24, MAP-41)."

### Unchanged

- **MAP-13**: the physical EOF stays at capacity.
- **MAP-20**: the next segment is still made ahead of need.
- **MAP-26**: logical sealing.
- **MAP-41.**

### Tests (gyldan-mapped)

**Replaced.** The current item, "A full disk, simulated by making the file's
creation fail: the error comes from making the segment, and nothing is left
(MAP-12, MAP-83)", becomes:

- On the sparse route, a segment of large capacity uses about as much storage
  as its headers (MAP-12).
- On the allocated route, or with the failure asked for in memory: the error
  comes from making the segment, and nothing is left (MAP-12, MAP-83).

**Added.** These run with FILES-76 on POSIX, and natively on small volumes of
the file systems where the store faults:
- **A full disk during a commit's writes:**
  - the commit fails with the named error, and nothing is published;
  - the published generation is unchanged, and so is what other processes see;
  - the segment is restored at abandonment;
  - the next commit, once space is free, succeeds and reuses the space.
- **Retrying publication is refused,** both before and after a restore.
- **A failed commit destroyed without an explicit abandon.** The exception
  destroys the commit, and the writer is released. The restore has run before
  the lock was released; another process then publishes into the page, this
  process reads its bytes, and this process's next commit succeeds.
- **A write from another thread** while a commit's scope is open: a `Commit`
  write operation, including one into an object allocated earlier in the
  commit, is refused by name (D9).
- **Abandon from another thread.** Begin on T1; T1 exits; an explicit abandon
  on T2 restores, closes the scope, releases the lock, and another process
  commits (D9).
- **Teardown after a failure.** A failed commit is destroyed on a second
  thread, and Shared drops the candidate Space: it is restored, the scope is
  marked closed, the Space is unmapped without refusal, and the owning
  thread's next scope opens cleanly. The same with a preparation retry while
  the scope is open.
- **A failure in a segment the commit rolled past** is reported at the
  rollover, before the first store into the next segment and before that
  segment is made read-only (D2).
- **Another process takes over the page.** Process A fails at page P and
  abandons. Process B commits into P and publishes, then seals the segment. A
  reads B's bytes and seals nothing wrongly.
- **The same process takes over the page.** After the failure and restore, A's
  own next commit rolls past the segment, which is then sealed, and the seal
  becomes durable.
- **Other places a store can fail:**
  - in a segment attached or created during the commit;
  - in a space reopened by the preparation retry;
  - in the descriptor store of a commit that changes nothing (GEN-48);
  - during catch-up, restart replay and repair.
- **APFS and cloned ReFS,** natively: the commit succeeds, and the seal's body
  sync fails. The segment stays logically sealed in this open, and is found
  unsealed after a restart (MAP-21, MAP-24, MAP-26).

### Text that still says segments are fully allocated (to update)

**In gyldan-mapped:**
- **API.md**, 60: "Files are fully allocated at their configured physical
  capacity".
- **DESIGN.md:**
  - 203–204: "allocates the full file size";
  - 243: "Disk capacity is reserved under FILES-43";
  - 687–688: restrict it to loads, and to faults outside a scope;
  - the coverage row for MAP-12 and MAP-13.

**In gyldan-generations:** GEN-35, "Its physical storage keeps that full size".
It should speak of physical length.

## Decisions this needs outside gyldan-files and gyldan-mapped

These are not drafted here.

### D1. The session after the error

**Today's contracts:**
- **Staged records may already be in the journal.** Records are written as the
  journal's buffer fills (JRN-30). A store failure is still known not to have
  committed, because no commit chunk was written.
- **Rolling back writes an abort chunk,** which can itself fail on a full disk.
- **Staging appends follow CORE-149.** A staging append that fails is known not
  to have committed (JRN-81). It follows CORE-149, as CORE-13 says: the
  transaction rolls back and the session stays usable.
- **Commit-time failures make the session stale.** A commit-time append or
  sync that fails has an unknown outcome (JRN-80), and the session goes stale
  under SHR-100.
- **CORE-13, CORE-143, ENG-32 and ENG-37 go further:** a commit I/O failure
  makes the session stale even when non-commit is certain. As proposed,
  `MappedStoreFailed` is an `IoError`.

**Decided (2026-11-23): the session stays usable.** A `MappedStoreFailed`,
however it reaches the commit (from MAP-96's check, or raised from a store on
Windows), follows CORE-149. The transaction is abandoned, its segments are
restored, and the session stays usable. If the abort chunk fails, the session
goes stale as it would today (SHR-100); if a restore call fails, the process
ends (FILES-75). That needs:
- CORE-149 extended to a known-not-committed failure reported during commit,
  before the journal commit is written. It currently covers only "An I/O
  failure while staging a record";
- CORE-13, CORE-143, ENG-32, ENG-34, ENG-37, ENG-38 and SHR-100 amended to
  except it;
- gyldan-python mapping the error, with tests of `faulthandler` enabled before
  the import, enabled after it, and disabled;
- gyldan-python documenting what still ends the interpreter: the FILES-74
  limit, a SIGBUS handler installed after Gyldan (FILES-74), the root store
  on a full copy-on-write volume (D3), and a read of an unwritten page on a
  full tmpfs (D6).

The alternative that was not taken: treat it as any commit I/O failure, so the
session goes stale under SHR-100 and the caller reopens.

**A separate case: replay of an already committed transaction** (SHR-23,
SHR-43, SHR-90). The failure there is not "not committed". The working copy
stays behind the journal, the open reports the named error, and it is caught
up again under SHR-23, or rebuilt under SHR-43, once space is available.

### D2. Generations: the failed commit, the scope and heap segments

- **GEN-63, GEN-64 and GEN-66 are amended.**
  - GEN-66 gains a named reason for a `Commit` write operation or publish
    called from a thread other than the one that opened the commit's scope
    (D9).
  - Abandoning closes the commit's scope before it returns (MAP-96).
  - A commit whose scope reported `MappedStoreFailed` reports a fourth state,
    `failed`. It refuses publish and any further write by name. Today GEN-63
    lets a failed publish be retried.
  - A failed commit can still be abandoned, which moves it to `abandoned`.
  - Destroying a commit that is open or failed abandons it (GEN-64), and so
    does destroying or releasing the writer while its commit is open or
    failed. Each runs `Space::abandon_publication`, which stays `noexcept`.
  - Abandoning a commit runs MAP-96's restore before the writer's lock can be
    released.
- **A provider hook point in publish.** It comes after the descriptor is
  initialized and before `Space::prepare_publication`. There the provider
  closes the scope and checks it.
- **Where else the writer checks. Decided (2026-11-23): at each segment
  rollover too.** When a commit rolls from one segment to the next, it checks
  the scope before its first store into the new segment, and a failure fails
  the commit there. On POSIX this bounds how much private memory a failed
  commit can fill, and how many pages it can replace, to about one segment,
  far below the limit of rule 5 at today's segment size (D5). The check reads
  the scope's mark; it adds no
  system call. The alternative that was not taken: check only at the publish
  hook.
- **Heap segments** stand in for mappings in tests. They need the same failure,
  injected, so that generations and shared tests can cover it without a disk,
  on Windows too.

### D3. The root file on copy-on-write file systems

This hazard exists today, and FILES-43's preallocation does not prevent it.

**The hazard:**
- On btrfs every overwrite needs new storage.
- On xfs, ReFS and APFS, overwriting a cloned file does.
- After a snapshot (btrfs, ZFS, or an APFS local snapshot), overwriting any
  block does once.
- On btrfs, with a full volume, the root's publication store, which cannot
  throw, then faults and ends the process. The root mapping is never in a
  scope (MAP-33), so this is not contained.

**Decided (2026-11-23): no change; copy-on-write stays on.** Nothing is added
for the root file, and it is made as it is today. MAP-33 and the documentation state that on a copy-on-write file system
with a full volume, the root's publication store can fault and end the
process. The window is narrow: a segment store in the same commit usually
meets the shortage first, and that is contained (MAP-96).

The alternative that was not taken: make root files with copy-on-write turned
off where the file system allows it (`FS_NOCOW_FL` on btrfs). It would not
cover snapshots or cloned files, and would turn off btrfs checksums and
compression for the root file.

On APFS and ReFS the root's shortage shows up only at write-back. That falls
under V1.

### D4. Costs that scale with capacity

These are in gyldan-generations and gyldan-shared. They must be sized to what
is in use before the segment size can rise:
- AllocationIndex holds one byte of memory per byte of capacity, on every
  Space open;
- replay clones unsealed segments at full capacity. This decides the route for
  replay's images;
- Shared reopens the Space for each write transaction;
- a database smaller than one segment never seals;
- restart replay installs a segment by copying its whole capacity
  (`frozen_replay.h` `install_suffix`), so an installed segment takes its full
  capacity on disk whatever its route. Repair copies only its headers and used
  body.

Today Shared's reopen of the Space for each write transaction also discards a
failed writer Space, which hides the restore-timing hazard that MAP-96 now
addresses.

**Decided (2026-11-23): D4 gates raising the segment size, not this
amendment.** The amendment is accepted and built at today's segment size,
where these costs are small. Sizing them to what is in use is separate work in
gyldan-generations and gyldan-shared, and must be done before the segment size
rises (D5). Until then, replay's private images keep the allocated route.

The alternative that was not taken: finish D4 before the amendment is
accepted.

### D5. The segment size itself

DEFERRED_STORAGE_FEATURES.md selects no constant.

**Decided (2026-11-23): deferred.** No size is chosen in this amendment. It is
chosen once D4 is done. Before the size rises, the pages in one segment are
checked against the map-count margin that rule 5's replacements need
(Linux's `vm.max_map_count`, in particular on tmpfs).

### D6. tmpfs

On tmpfs, a read of an unwritten page through a mapping takes memory, and
faults when the tmpfs is full. The handler declines reads (rule 3), so such a
read ends the process wherever it happens. Examples are replay, and code that
relies on unwritten storage reading as zero.

**Decided (2026-11-23): tmpfs stays sparse, with nothing added for it.**
tmpfs is a sparse-route candidate like the others. No rule is added against
reading unwritten pages through a mapping, and no tests are added to enforce
one. A read of an unwritten page on a full tmpfs ends the process; that is
accepted and documented. No file system is treated differently.

The alternative that was not taken: give tmpfs the allocated route, at the
cost of a segment's full capacity in memory.

### D7. The Windows route

On Windows the store itself raises the exception. Two routes are possible.

**(a) `/EHa` and `_set_se_translator`.**
- **What it needs:**
  - every translation unit whose code runs inside a scope is built with `/EHa`.
    generations, mapped, shared and engine are INTERFACE libraries, so this
    means every downstream C++ application that commits, as well as
    bplus-tree, object-table, radix-map and the Python extensions;
  - no `noexcept` function lies between a store into segment memory and the
    scope's boundary;
  - while a scope is open, a declined structured exception ends the process at
    once (fail fast).
- **What it costs:**
  - GEN-29 ("No pointer operation of the unchecked form throws, except …") is
    amended for stores inside a scope;
  - the coding standard's `store(...) noexcept` is removed from stores that
    write segment memory, and so is the generations interface's
    `StoredSegmentPtr::store(std::nullptr_t, …) noexcept` (REQUIREMENTS
    interface block, line 604 at `913d38b`) with the other `noexcept`
    segment-writing members of `segment_pointer.h` and `store.h`;
  - `/EHa` can cost optimisation, which must be measured.
- **What it gives:** destructors run as the exception unwinds.

**(b) A `__try` in gyldan-files' Windows platform code,** around a callable
passed to the scope.
- **What it needs:** no translation unit changes its build.
- **What it costs:** under `/EHsc`, the frames that SEH unwinds do not run
  destructors. Code inside the scope therefore holds nothing that needs
  destruction: no lock, buffer or reference owned by RAII.

**Decided (2026-11-23): route (a), `/EHa` and `_set_se_translator`.** It keeps
RAII working inside the scope. Everything (a) needs is taken on: `/EHa` on
every translation unit that runs inside a scope, including downstream
applications; no `noexcept` between a segment store and the scope's boundary;
GEN-29 amended; fail fast on a declined structured exception while a scope is
open. Its optimisation cost is measured before acceptance (V7).
- **How consumers get `/EHa`.** Every target whose code runs inside a scope
  passes `/EHa` to its consumers through `INTERFACE` compile options, as
  gyldan-engine already passes `/bigobj`.
- **Implicitly `noexcept` frames count.** Destructors, implicitly
  `noexcept`, count under "no `noexcept` between a segment store and the
  scope's boundary".

The alternatives that were not taken: route (b), whose unwinding skips
destructors that today's commit path depends on; and the allocated route on
Windows, which would leave Windows without sparse segments.

### D8. The length-only route

Today, when a file system cannot preallocate, the file falls back to being
made at its length only. That route has nothing like FILES-74 verified on it.

**Decided (2026-11-23): refuse.** Making a mapped file where neither the
sparse nor the allocated route is available fails with a named error, and
the length-only route is removed. Every file Gyldan maps is then either on a
qualified sparse file system or fully allocated, so no file system runs under
a guarantee that has not been tested. Under the alpha compatibility policy
nothing is kept for file systems that work today only by the fallback.

The alternative that was not taken: keep the route, report it as
`length_only`, and let FILES-74 apply there unverified.

### D9. Threads in a write transaction

A store scope belongs to one thread (FILES-74). gyldan-core's open decision 7
and gyldan-python's open decision 8 still allow a transaction to move between
threads, and Shared's writer checks only the process.

**Decided (2026-11-23): one thread per write transaction while its scope is
open.**
- **Where it is enforced.** gyldan-generations refuses, with a named reason
  added to GEN-66's list, every `Commit` operation that writes (allocation and
  the checked write operations) and publish, when called from a thread other
  than the one that opened the commit's scope (D2). The layers above inherit
  the refusal through those calls; Shared's writer, which today checks only
  the process, and the transaction calls of core and python report it.
- **What it cannot catch.** A store through an unchecked pointer refuses
  nothing (GEN-29, GEN-65). Such a store from another thread is outside any
  scope; a shortage there ends the process (FILES-74, "a fault on another
  thread"). gyldan-python documents this with D1's list.
- **Abandoning** may run on any thread, explicitly or by destruction (for
  example Python's garbage collector). It restores, and closes the scope, or
  marks it closed when it runs on another thread (FILES-74).
- **Dependent texts:** gyldan-core open decision 7 and gyldan-python open
  decision 8 are closed for write transactions only; Shared's writer check is
  amended to report the refusal.

The alternative that was not taken: open a scope for each write call, which
puts the scope-open checks (each a system call) on every write call.

## Validation needed before acceptance

- **V1. Unwritable pages stay readable.** Do the modified pages stay readable,
  with their contents, for the rest of the boot after write-back fails for want
  of space? They must, both to this process after it unmaps and to other
  processes. How much memory do they hold? This covers:
  - macOS APFS, including after memory pressure;
  - overwrites of cloned or snapshotted blocks on APFS and ReFS. Windows'
    "delayed write failed" behaviour may discard the data.

  The evidence so far is indirect: on macOS a second `F_FULLFSYNC` also fails,
  which suggests the pages stay modified.

  **If V1 fails:**
  - For APFS sparse files, APFS takes the allocated route.
  - For cloned and snapshotted blocks, the allocated route does not help,
    because the hazard exists on every route. The options are to accept and
    document the loss, or to take that file system off the supported list.
- **V2. Gyldan itself on full volumes on each OS,** using the probe's
  drivers:
  - commit failure, restore at abandon, and retry;
  - another process taking over the page;
  - the root file and the journal;
  - replay and catch-up;
  - remount checks with `private-remap`, the translator and per-thread scopes.
- **V3. Dropped.** It tested `FS_NOCOW_FL` on the root file, which D3 did not
  take.
- **V4. ReFS overwriting a block-cloned file:** what reaches disk after the
  failed flush.
- **V5. Quotas and real I/O errors** through the same path: `EDQUOT` on Linux
  and `STATUS_QUOTA_EXCEEDED` on Windows. Network file systems stay out of
  scope, as gyldan-files' "Out of scope" already says.
- **V6. The POSIX handler's safety rules:**
  - read faults and faults on read-only mappings are declined, on Linux x86-64,
    Linux arm64 and macOS arm64;
  - measure `si_code` and the exception-state write bit on macOS arm64, for a
    write past the end of a file and for a write to a read-only page;
  - with Python's `faulthandler` enabled before or after Gyldan, or disabled,
    containment still works and a declined fault still ends the process.
- **V7. The cost of `/EHa` (D7).** Commit time on Windows, Release and Debug,
  with the code that runs inside a scope built `/EHa` against `/EHsc`, using
  the commit-path harness of PerformanceWorkStatus-001.

## Not changed

- FILES-41 and MAP-13: a mapping and a segment never change length.
- FILES-45: anonymous reservations.
- MAP-41: trust and the journal. MAP-40 gains only the cross-reference above.
- The sealing order of MAP-21, apart from the sentence added above.

## Revision notes

**Revision 2** applied the review of revision 1. Of 30 findings, 25 were
confirmed, 2 were inconclusive and 3 were refuted. The main changes:
- restore at abandonment, before the lock is released;
- a commit with a failed store can never be published;
- the handler declines reads, other `si_code` values and read-only mappings;
- every replaced page is recorded;
- a scope covers a whole segment space, and scopes nest;
- the Windows route (D7) and tmpfs (D6) became decisions;
- the MAP-21 sentence keeps the segment logically sealed;
- D1 was corrected against CORE-149, ENG-32 and JRN-80/81;
- the evidence claims were tightened and the lists of text to update
  completed.

**Revision 3** applies a recheck of revision 2. It found 7 findings only partly
addressed and 13 new problems:
- **The check moved earlier.** It now comes before
  `Space::prepare_publication`, at a hook point D2 names. Before, a failure in a
  rolled-past segment could be made read-only unreported.
- **A failed mapping that has left the scope** is still reported by the scope's
  check.
- **No re-chaining to newer handlers.** The handler chains only to the action
  it first displaced. Chaining to a newer one could loop with `faulthandler`.
- **When the record is full,** pages are still replaced one at a time. A single
  remap would have thrown away completed private stores. The record now lives
  with the mapping until restore.
- **A failed replacement call** declines the fault, which is stated as the
  limit of the guarantee.
- **Windows fail fast.** Under `/EHa`, a declined structured exception ends the
  process at once, so a `catch (...)` cannot swallow it. D7 now counts every
  downstream application as a cost, and FILES-74 and the API follow whichever
  route D7 chooses.
- **V1's remedy** is limited to APFS sparse files. Clone and snapshot
  overwrites are not fixed by the allocated route.
- **D1 is complete.** It adds CORE-13, ENG-37 and SHR-100, extends CORE-149,
  covers the Windows path, and adds gyldan-python's tests.
- **Smaller corrections:**
  - the root mapping is excluded from scopes;
  - the scope is over a caller-supplied set, not a "segment space", in
    gyldan-files;
  - the POSIX code that `MappedStoreFailed` carries;
  - FILES-76 exempts Windows;
  - FILES-43's route criterion and a `length_only` route (D8);
  - D6's wrong padding example removed;
  - a sync-failed state distinct from FILES-74's mark;
  - MAP-12's "or not at all";
  - macOS `si_code` to be measured (V6);
  - the missing tests: the same process rolling past and sealing, and RAII and
    `catch (...)` on Windows.

**Decisions taken on revision 3** (2026-11-23):
- **D1: the session stays usable.** A `MappedStoreFailed` follows CORE-149;
  the contracts D1 lists are amended to except it.
- **D2: check at publish and at each segment rollover.** MAP-96, rule 7 and
  the rolled-past test follow.
- **D3: no change to the root file; copy-on-write stays on.** MAP-33 states
  the hazard; V3 is dropped.
- **D4: gates raising the segment size, not this amendment.** Replay's
  images keep the allocated route until D4 is done.
- **D5: deferred** until D4 is done.
- **D6: tmpfs stays sparse.** Nothing new is added for it; a read of an
  unwritten page on a full tmpfs ends the process, as documented.
- **D7: route (a), `/EHa`.** Route (b) is removed from FILES-74 and the API;
  its cost is measured as V7.
- **D8: refuse.** The length-only route is removed; FILES-43, its tests, the
  API and the mechanism follow.

**Revision 4** (2026-11-23) applies the dual review of revision 3
(`SparseSegments-ReviewConsistency.md`, `SparseSegments-ReviewSafety.md`;
triage in `SparseSegments-Triage.md`; plan in `SparseSegments-RemPlan.md`):
- **D9: one thread per write transaction** while its scope is open, taken in
  triage; destruction elsewhere still restores and closes the scope.
- **Stated limits.** FILES-74 and MAP-12 state the POSIX limit; a failed
  restore call ends the process (FILES-75), and abandonment stays `noexcept`.
- **Failed commits.** A `failed` state that can still be abandoned; destroying
  the commit, or destroying or releasing the writer, restores (GEN-64
  amended).
- **Handler.** A separate refault guard; chaining to `SIG_IGN`/`SIG_DFL`
  restores the default; every open scope consulted; scopes closed from
  another thread; SIGBUS handlers installed later are evicted, as documented.
- **Interfaces.** `StoreScope::close()`; errors fitted to `IoError`;
  `make_read_only` and unmapping refuse inside a scope; the full caller table;
  `/EHa` passed through `INTERFACE` options.
- **Text.** MAP-40 cross-referenced; FILES-43 on either route; corrected
  citations (PY-68, SHR-102) and update lists; injection limits for FILES-76;
  the tmpfs map-count check added to D5; the install copy recorded under D4.

**Revision 5** (2026-11-23) applies the re-verdicts of revision 4
(`SparseSegments-ReviewConsistency-2.md`, `SparseSegments-ReviewSafety-2.md`;
plan in `SparseSegments-RemPlan-2.md`):
- the refault guard is cleared when a scope opens and at restore;
- abandonment closes the scope; a scope marked closed releases its mappings,
  and its thread's later discard never touches them;
- D9's refusal sits in gyldan-generations (GEN-66); unchecked stores from
  another thread are stated as uncontained; explicit abandon may run on any
  thread; the dependent texts are listed;
- the caller table and D4 name restart replay's `install_suffix` as the
  full-capacity copy;
- `check()` reports the mappings that were in the scope; the nested test
  uses a mapping in both scopes.
