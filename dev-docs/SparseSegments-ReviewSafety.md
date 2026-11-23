# Sparse segments amendment: safety-axis review

**Review object:** `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, sha256 `5f529aca8f94b4e3fff4d0a35ca6d3e34587f37fff42d1628de810548af220ea`, 906 lines. It is untracked, and the content hash settles it. It is revision 3, with decisions D1–D8 recorded on 2026-11-23. I checked the hash at the start and again at the end, and it had not changed.
**Baseline:** gyldan-files `f0a2342`, gyldan-mapped `ae3bbfe`, gyldan-generations `913d38b`, gyldan-shared `6c513ed`, gyldan-core `b58360f`, gyldan-engine `a305cf3`, gyldan-python `fff5637`, gyldan-space-probe `e6489f7`. I confirmed each revision with `git rev-parse`. I read every member source only with `git -C <member> show <sha>:<path>` or `git grep <sha>`, never from the working tree.
**Date:** 2026-11-23
**Axis:** Safety: what the text allows to go wrong. That covers degraded and mixed-version paths, irreversible steps, stuck states, and claims of "never worse than the status quo". The review is independent, adversarial and read-only. The other axis runs in parallel, and nothing here relies on it. The lane owner files this report verbatim.

**Verdict: NO-GO.** Findings: 0 P0, 0 P1, 4 P2, 5 P3. Every blocking finding can be fixed by a bounded text change. I pre-commit to GO on a revision that resolves P2-1, P2-2, P2-3 and P2-4 as specified below.

---

## 0. Evidence base

| Evidence | Source |
|---|---|
| Generations publish order: descriptor allocated and initialised → `prepare_checkpoint` → `prepare_head` → `Space::prepare_publication` → caller hook (GEN-63 step) → `publication.store` → `publication_succeeded`. The descriptor block runs only once (`if (!data_->frozen)`). `abandon()` calls `Space::abandon_publication`, which is `static_assert(noexcept)`. `~Commit` calls `abandon()`. | gyldan-generations `913d38b:include/gyldan/generations/writer.h`, lines 102–106 and 204–311 |
| `prepare_checkpoint` writes the segment header with `file.write_at` (pwrite), not through the mapping. `prepare_head` only encodes bytes in memory. `prepare_publication` calls `mapping->make_read_only()`. `abandon_publication` is noexcept and sets `quarantined`. | gyldan-mapped `ae3bbfe:include/gyldan/mapped/segment_files.h`, lines 875–891 and 1212–1350 |
| Segment creation (`prepare_segment`) writes the header through `catalog.create_file` and calls `file.allocate(capacity)`. It cleans up a created file when that fails. Nothing here stores through the mapping. The public `unmap(number)` takes no thread rule ("Caller guarantees quiescence"). | same file, lines 1024–1112 |
| Shared's preparation retry: on `preparation_required`, `drop_candidate()` runs. It is noexcept, swallows exceptions from `writer_->abort()`, then resets `writer_`, `backend_` and `space_`. The Space is then reopened and the whole operation log replayed. The commit hook sets `hook_started_` and then calls the journal hook. Shared ties the writer to no thread; `check_process()` checks only the process. | gyldan-shared `6c513ed:include/gyldan/shared/native_store.h`, lines 150–330, 339–400 and 500–567 |
| A Generations reader thread reads the same store while commits publish, so readers share the writer's Space mappings. | gyldan-generations `913d38b:include/gyldan/generations/testing/provider_model.h`, lines 86–100 |
| Threading is undecided: "one thread at a time for each handle; or any read from any thread; or every call". | gyldan-core `b58360f:dev-docs/REQUIREMENTS.md`, open decision 7, lines 1204–1206 |
| Python threading is undecided between "one thread at a time … and the caller sees to it" and "a transaction belongs to the thread that opened it". PY-68 says calls "never crash the interpreter". | gyldan-python `fff5637:dev-docs/REQUIREMENTS.md`, lines 249–252 and 1043–1048 |
| GEN-63 (failed publish keeps the commit open), GEN-64, GEN-66, GEN-48. | gyldan-generations `913d38b:dev-docs/REQUIREMENTS.md`, lines 348–352 and 399–411 |
| CORE-13 and CORE-149 rollback semantics. | gyldan-core `b58360f:dev-docs/REQUIREMENTS.md`, lines 136–139 and 186–200 |
| SHR-22, SHR-23, SHR-43, SHR-90, SHR-100 (stale sessions keep read access), SHR-102. | gyldan-shared `6c513ed:dev-docs/REQUIREMENTS.md` |
| The native `allocate` fallbacks that D8 removes: Linux at lines 36–52, macOS at 47–64, Windows at 557–569. | gyldan-files `f0a2342:platform/{linux,macos,windows}/native_operations.cpp` |
| Every caller of `allocate`: `segment_files.h:703, 1101`; `frozen_replay.h:204, 285, 563, 580, 633`; `physical_recovery.h:303`. | `git grep` over gyldan-mapped `ae3bbfe` |
| All of generations, mapped, shared and engine are `INTERFACE` libraries. Engine already passes `/bigobj` to consumers through `INTERFACE` options. | each member's `CMakeLists.txt` at its baseline revision |
| Today's segment size is `SegmentSize::standard()`, 4 MiB. | gyldan-generations `913d38b:include/gyldan/generations/types.h`, lines 223–225 |
| Probe handler: `private_remap` does `MAP_FIXED\|MAP_PRIVATE` of the file page; a refault falls back to anonymous memory via `mremap`. The refault guard is a separate `g_last_swapped` slot. A decline sets `signal(sig, SIG_DFL)`. `read_page` zero-fills a short `pread`. | gyldan-space-probe `e6489f7:probe.cpp`, lines 405–470 |
| `fill-remap` and `fill-remap-continue` gave `fault_caught` on ext4, xfs, btrfs, f2fs and tmpfs (WSL2 and the Pi). Refault counts were 0, 1 and 17. | `results/linux-wsl2.jsonl`, `results/linux-rpi.jsonl` |
| `swap-race` gave 0 wrong reads for `private_remap` on Linux and macOS, including the shared remap back. `anon_copy` had wrong reads on macOS. | `results/*.jsonl` |

## Problem, requirement provenance, and scope

- **The outcome the user asked for** (amendment lines 14–24, original task authority):
  - segments of about 1 GiB that take disk space only as they are used;
  - running out of space is an error to the caller and never ends the process;
  - no system call, reservation or pre-touch for each page on the write path.
- **The problem observed:** FILES-43 and MAP-12 require full allocation (lines 98–106 and 453–462), and NTFS always allocates a non-sparse file in full.
- **Why a fault handler is necessary:** "Without a handler, the process ended on every Linux and Windows file system that has sparse files" (line 59). The probe results confirm this. FILES-74 and FILES-75 are therefore needed on Linux and Windows. FILES-76 is a reasonable way to test FILES-74 without a full volume.
- **Prerequisites traced to authority:** MAP-96 (the scope must cover every writer), D1 (session semantics), D2 (where to check) and D7 (the Windows exception route) all follow from "error to the caller, never ends the process". D8 and D3 are operator decisions; their outcomes are deferred.
- **Scope gap 1 (filed as P3-4):** on macOS, no file system in the amendment's own evidence table faults at the store. APFS fails at write-back; HFS+, FAT and exFAT take the allocated route (lines 35–37 and 333–339). The POSIX handler on macOS therefore contains only injected faults, yet it adds SIGBUS hazards on macOS. This is a mechanism beyond what the outcome needs, against the operator's stated stance (Stakes, line 48).
- **Scope gap 2 (filed as P2-1):** the amendment assumes, without saying so, that every store a write transaction makes runs on one thread. Core and Python still have this question open, so it is an unrecorded dependency. That is a gap in authority, not an expansion.
- **Unauthorised dependency or infrastructure changes:** none.
- **Outside this axis, but noted:** the caller list on line 286 omits `frozen_replay.h:563/580/633`, where rebuild and repair install real segment files, and `physical_recovery.h:303`, which creates a root file. I found no safety consequence for either route assignment. See section 2.

## 1. Findings

### [P2-1] The store scope is tied to one thread, but a write transaction may move between threads

- **Location:**
  - lines 136–140 (FILES-74: "A thread can open a store scope…"; joins and leaves only on that thread);
  - lines 362–368 (rule 2: per-thread checks, and the signal mask restored "when the scope closes");
  - lines 497–508 (MAP-96: one scope from "the commit's first store" through the descriptor, closed in publish);
  - lines 412–413 (rule 7: "A scope opens once for each commit").
- **Violated invariant:** MAP-96 line 497, "Every store a writer makes into its segments is made inside a store scope". Also PY-68, "never crash the interpreter".
- **State sequence:**
  1. Core open decision 7 and Python open decision 8 both still allow "one thread at a time for each handle", and Shared's `Writer` checks only the process (`native_store.h:154–157`). So a transaction is begun and makes its first store on thread T1, which opens the scope on T1.
  2. Python thread T2 (for example an executor worker) calls `put`. The store lands on a new page of a full sparse segment.
  3. T2 has no scope, so the handler declines (rule 3: "the faulting thread is inside a scope") and the process ends.
  4. In a second variant, T3 commits. The publish hook closes T1's scope on T3. The registry entry is removed from the wrong thread, which breaks the "the two never race" argument at lines 384–385, and T1's previous signal mask is applied to T3.
- **Impact:** the process ends where the text promises containment. The lock-free registry can also be corrupted.
- **Required correction:** choose one of these and record it among the dependencies outside gyldan-files and gyldan-mapped (alongside D1):
  - (a) While a commit's scope is open, every write call and the commit must run on the thread that opened it. A call from another thread is refused by name. This closes core decision 7 and Python decision 8 for write transactions.
  - (b) Open the scope for each writing call, on the calling thread. That is still one call per operation, not per page. The commit stays failed through the mark, which the text already keeps with the mapping.
- **Closure test:**
  - Begin a transaction on T1, `put` on T2 with `fail_page` armed, commit on T3.
  - Under (a), T2's `put` is refused by name.
  - Under (b), the commit fails with `MappedStoreFailed`.
  - In both cases the process survives.

### [P2-2] Re-installing the handler at scope open evicts SIGBUS handlers installed later, so declined faults no longer end "as they would without this"

- **Location:**
  - lines 143–145 (FILES-74: "puts it back if not");
  - lines 356–358 and 362–364 (rules 1 and 2: re-install, "still chaining to the original action", never to a later one);
  - line 161 (FILES-74: "ends the process as it would without this");
  - lines 249–250 (the test that asserts the eviction).
- **Violated invariant:** line 161. A fault meant for a handler installed after Gyldan's first scope would, without Gyldan, go to that handler.
- **State sequence:**
  1. A scope opens, and Gyldan installs its handler, recording action A0.
  2. A component installs H2 for SIGBUS. Examples: Python `faulthandler.enable()`, a crash reporter initialised late, or a runtime loaded later that recovers its own SIGBUS (JVMs on macOS use SIGBUS).
  3. The next scope opens. Rule 2 replaces H2 with Gyldan's handler.
  4. Every later SIGBUS outside Gyldan's mappings (rule 3 declines it) chains to A0, or to the default action.
  5. H2 never runs. Its recovery is lost, so the process ends. Its diagnostics are lost too: no `faulthandler` traceback and no crash report.
- **Impact:**
  - Containable faults belonging to other components become fatal, and real faults lose their diagnostics.
  - This is worse than the status quo for any process with a SIGBUS handler installed after Gyldan, and it hits exactly the hazard the Stakes name (third-party signal handlers).
  - V6 (lines 826–828) and the test at line 241 check only that the process ends.
- **Required correction:** choose one:
  - At scope open, chain to the action currently installed, guarded by a per-thread re-entry flag. If Gyldan's handler is re-entered while chaining the same fault, it falls back to A0. This avoids the `faulthandler` loop that rule 1 cites (`faulthandler` restores its saved action and raises, which arrives blocked).
  - Or keep eviction, but rewrite line 161 to except handlers installed after Gyldan, and state the loss of diagnostics in FILES-74 and in gyldan-python's documentation.
- **Closure test:** after Gyldan's first scope, install H2, which recovers with `siglongjmp` from its own SIGBUS on a mapping that is not Gyldan's. Open a scope and trigger H2's fault. H2 still recovers (first option), or the documented exception applies (second option). Also: a declined fault after `faulthandler.enable()`, made after Gyldan, prints the `faulthandler` traceback.

### [P2-3] Once the record is full, the refault guard has nothing to go on, so a tmpfs refault loops in the handler

- **Location:**
  - lines 393–395 (rule 5: refault → anonymous memory once, then decline);
  - lines 407–411 (rule 6: when full, "recording stops"… "a page already replaced is never replaced again"… "The refault guard uses the same record");
  - line 262 (the test requires more replaced pages than the record holds).
- **Violated invariants:** line 395, "A further fault on the same page is declined", and line 244, "Repeated faults on one page do not loop".
- **State sequence (tmpfs, which D6 keeps on the sparse route):**
  1. A failed commit replaces more pages than the table holds, so the mapping is flagged "whole" and recording stops.
  2. A store to a new page Q faults. Q is not in the record, so the handler does a private file remap of Q.
  3. The store restarts. The copy-on-write needs the tmpfs page, so it faults again; the probe measured this refault path (refaults 1 and 17).
  4. The guard looks Q up in the record, finds nothing, and does another private remap. This repeats forever.
- **Impact:** the process hangs in a signal handler instead of continuing or ending. It still holds the cross-process writer lock, so every other process's writer is stuck for good. That is worse than the process ending, because the lock is released on exit. The probe avoided this with a separate `g_last_swapped` slot (`probe.cpp:407, 461–465`), and the amendment drops it.
- **Required correction:** the refault guard keeps, per thread or per scope, the last replaced page and how it was replaced, independent of the record. Rule 5's "once to anonymous memory, then decline" uses that slot whether or not the record is full. Delete "The refault guard uses the same record."
- **Closure test:** on a full tmpfs, fill the record past capacity with `fill-remap-continue` semantics. Every further page is still contained, or declined so the process ends. No test run exceeds a time bound.

### [P2-4] Restore is assumed to fail atomically, but a failed `MAP_FIXED` or `mremap` can leave a hole under live readers

- **Location:**
  - lines 181–182 (FILES-75: "If restoring fails, the mapping stays marked");
  - lines 434–436 (restore is `MAP_SHARED | MAP_FIXED` of each page, or of the whole mapping);
  - lines 524–525 (MAP-96: restore failure leaves the open stale).
- **Violated invariants:** "stays marked", meaning the pages are still mapped with their contents. Also FILES-75 line 179: "pages that were not replaced, and the threads reading them, are untouched".
- **State sequence:**
  1. Abandonment runs restore.
  2. `mmap(MAP_FIXED)` fails, for example with `ENOMEM` for want of a VMA or of mapping slots. POSIX allows such a failure to have already unmapped part of the range. Linux `mremap(MREMAP_FIXED)` also unmaps the target before moving.
  3. In "whole" mode the hole can be the entire segment mapping, and the tail segment holds published objects.
  4. Generations snapshot readers on other threads share the writer's mappings (`provider_model.h:86–100`). A stale open keeps read access under SHR-100.
  5. Those readers either SIGSEGV, which is outside any scope and so fatal, or, after an unrelated `mmap` reuses the range, read foreign bytes without error.
- **Impact:** the path the text treats as contained ("goes stale") can end the process, or return wrong data silently to readers in this process.
- **Required correction:** make the restore step failure-atomic, or fail safe:
  - map the shared file range at a fresh address first, then move it into place with a call that leaves the original in place on failure;
  - or, where no such call exists, state that a failed restore call ends the process, the same limit as rule 5 at lines 398–401.
  - Also say that abandonment stays noexcept, as `abandon_publication`'s static assert requires, and that a restore failure is latched rather than thrown.
- **Closure test:** with a test hook that makes the restore call fail, a reader thread reading published bytes in the affected mapping either keeps reading the same bytes, or the process ends. It never gets SIGSEGV with the process continuing, and never reads changed bytes.

### [P3-1] Route (a) needs `/EHa` in every consumer translation unit, but nothing propagates or checks it

- **Location:** lines 740–747 and 763–767.
- **Gap:** the requirement covers downstream applications, yet the libraries are header-only `INTERFACE` targets. Engine already shows the means (`target_compile_options(gyldan_engine INTERFACE /bigobj)`), but the text does not say how a consumer gets `/EHa`. A consumer built with `/EHsc` receives a translated exception from a store that the compiler did not treat as throwing. Its destructors and RAII unlocks may not run, and D1 then keeps the session usable. The result is undefined behaviour, which is worse than the status quo's clean process end.
- **Remedy:** state that every target whose code runs inside a scope passes `/EHa` to consumers through `INTERFACE` compile options. Also state that implicitly noexcept functions, such as destructors, count under "no `noexcept` between a store and the scope's boundary".
- **Closure test:** a consumer that only links the targets compiles with `/EHa`, checked from the generated compile command.

### [P3-2] The FILES-76 hook also makes reads of the injected page fatal, unlike a real shortage

- **Location:** lines 189–192 ("fail as FILES-74 describes", "the same handler path as a real shortage") and lines 440–445.
- **Gap:** an overlay that maps past the end of a scratch file also faults on reads, and rule 3 declines reads. So any read of the injected page before its first write ends the process. That includes reads of published objects on the page that holds the base mark, by any thread, and read-before-write paths. A real shortage does not fault reads, except on tmpfs. Tests that inject the boundary page with a concurrent reader, as the takeover tests on lines 567–572 suggest, would end the process rather than test containment.
- **Remedy:** state that injection targets only pages with no published bytes, written before they are read, with no concurrent reader. Or exempt injected pages from the read decline.
- **Closure test:** a test injecting the base-mark page while a reader thread reads published bytes on it passes. Otherwise the restriction is documented in FILES-76.

### [P3-3] "Chaining to the original action" loops when that action is `SIG_IGN`

- **Location:** lines 353–355.
- **Gap:** if SIGBUS was set to `SIG_IGN` before Gyldan, chaining to it means returning from the handler. The faulting instruction re-runs and faults again, so the loop never ends. Without Gyldan, Linux forces the default action for a synchronous fault that is ignored, and the process ends. The probe's own decline sets `SIG_DFL` (`probe.cpp:470`).
- **Remedy:** define chaining to `SIG_IGN` or `SIG_DFL` as restoring the default action and letting the fault recur.
- **Closure test:** with SIGBUS ignored before Gyldan, a declined fault inside a scope ends the process.

### [P3-4] The POSIX handler is specified for macOS, where no file system faults at the store

- **Location:** lines 350–361, 374–379, 189–195 and 822–825. The amendment's own evidence is at lines 35–37 and 333–339.
- **Gap:** on macOS the handler contains only `fail_page` injections. It still brings the eviction hazard (P2-2) and the risk of a protection fault arriving as SIGBUS (V6) into processes where SIGBUS is in heavy use. This fails the necessity check under the operator's stance.
- **Remedy:** install no handler on macOS and exempt FILES-76 there, as Windows is exempted. Or name a macOS shortage that does fault at the store.
- **Closure test:** the text names the macOS route, either "no handler" or the justifying case.

### [P3-5] The memory bound "far below" the replacement-call limit is false at the target segment size on tmpfs

- **Location:** lines 398–401, 412–416 and 648–653.
- **Gap:** on tmpfs, each page refaults into anonymous memory moved by `mremap`. Such VMAs do not merge, so each page costs about two VMAs. One 1 GiB segment holds 262,144 4-KiB pages, while Linux's default `vm.max_map_count` is 65,530. The D2 bound of about one segment then ends the process at the rule 5 limit. The claim holds only at today's 4 MiB segments (1,024 pages, `types.h:223–225`).
- **Remedy:** say that the bound depends on segment size, and add pages per segment, measured against the map-count margin, to what D4 or D5 must settle before the size rises. Otherwise document this tmpfs limit.
- **Closure test:** the D5 text names the check.

## 2. Invariant analysis

These attacks failed. They are part of the result.

**Publication ordering**
- MAP-96's check placement matches the real code. The descriptor is stored inside the block that runs once. `prepare_checkpoint` and `prepare_head` make no stores through the mapping (`write_at` and in-memory encoding only). `prepare_publication` makes segments read-only only after the hook point. The GEN-63 journal step is the `BeforeVisible` hook, which runs after `prepare_publication`.
- No path publishes past a mark set on the same thread.
- A publish retry under GEN-63 adds no stores, because the descriptor is not stored again.
- I found no segment store outside a commit: creation and header writes use pwrite.

**Preparation retry and replay**
- In Shared, `drop_candidate` aborts the commit, which triggers `~Commit`, `abandon` and restore, and then drops the whole Space. Abort runs before `lease_.reset()` on every path I read (lines 361–368, 259–265 and 494–499). A mark on the dropped Space disappears with it, and the replay writes every operation again under a new scope. So the failure is absorbed safely, not lost.
- A stale open still cannot write: in Shared the writer Space is discarded, and `quarantined` latches in mapped.

**Restore against lock release, newer snapshots and sealing**
- These orderings hold: the writer lock serialises any other process that could write the replaced pages.
- Pages of the failed commit lie above the published mark (GEN-33 and GEN-65), so no process reads them.
- Published bytes on a page that straddles the mark are the same in the private copy (pread or page cache at replacement) and after restore. The swap-race probe measured no wrong reads for `private_remap` and the shared remap, on Linux and macOS.

**D1**
- Staged journal records without a commit chunk are never replayed (SHR-90).
- A failed abort chunk is very likely on a shared full volume, and it degrades to stale as stated.
- A failed catch-up blocks the writer before its own transaction (SHR-23), so no later commit can skip a committed transaction.
- CORE-149 discards transaction-scoped state wholesale, and Shared drops the backend with the candidate. I found no cross-transaction heap cache that a Windows exception thrown mid-store would leave corrupt.

**Windows**
- Multi-word stores left half done land only in memory above the mark, which is discarded.
- The mark persists, so a swallowed C++ exception still fails publish.
- Fail-fast in the translator does not affect exceptions an inner `__except` handles (ctypes).
- `StoredSegmentPtr::clone_word` and the related functions are `noexcept` stores (`segment_pointer.h:345–356`). D7 already counts their change as a cost.

**D8**
- glibc's `posix_fallocate` emulates the call when the file system lacks it.
- Overlayfs, tmpfs and drvfs all reach a working route, and Windows `FileAllocationInfo` works on NTFS, ReFS and FAT.
- The current callers' `create_file` and `cleanup_created` paths already leave nothing after an `allocate` failure. I found no current path that would break.

**Handler classification**
- `BUS_MCEERR_*` and `SI_USER`/`SI_TKILL` are declined by `si_code`.
- A real truncation gives a short pread, which rule 4 declines (the probe zero-filled; the amendment is stricter).
- Replacement inside the handler has no shared copy buffer on Linux, and macOS never copies.
- Using `mmap`, `mremap` and `pread` inside a handler is outside POSIX's async-signal-safe list, but each is a raw system call. The probe measured them on Linux.

**Residual, not filed:**
- `faulthandler.enable()` called while a scope is open is detected only at the next scope open. A contained fault in between becomes fatal after `faulthandler` prints. This is narrow.
- mapped's public `unmap()` takes no thread rule, while FILES-74 requires leaving a scope on the scope's thread. gyldan-mapped must refuse `unmap` of a mapping in a scope from another thread.
- Nested scopes: rule 3 should consult every open scope on the thread, not only the innermost.

**Where the store does not fault**
- The MAP-21 sentence is safe as long as V1 holds. A re-seal in a later open in the same boot computes its CRC through the mapping. If V1 fails, that CRC would certify lost data. This falls under V1, which is deferred.

## 3. Risks and next action

- **Blocking:** P2-1 (an unrecorded threading dependency), P2-2 (eviction of other handlers), P2-3 (a stuck loop with the lock held), P2-4 (restore failure leaving a hole). Each is fixed by text alone, with no new subsystem.
- **Non-blocking:** P3-1 to P3-5 are one or two sentences each.
- **Next action:** issue revision 4 with the corrections specified above and the closure tests added to the test lists in FILES-74, FILES-75 and FILES-76.
- **Coordination:** P2-1's correction has to be recorded against core decision 7 and Python decision 8, or as a per-call scope.
