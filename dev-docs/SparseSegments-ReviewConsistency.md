# Sparse segments amendment — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, untracked, sha256 `5f529aca8f94b4e3fff4d0a35ca6d3e34587f37fff42d1628de810548af220ea`, 906 lines. Revision 3, with decisions D1–D8 recorded on 2026-11-23. The hash matched at the start and at the end of the review.
**Baseline:** gyldan-files `f0a2342`, gyldan-mapped `ae3bbfe`, gyldan-generations `913d38b`, gyldan-shared `6c513ed`, gyldan-core `b58360f`, gyldan-engine `a305cf3`, gyldan-python `fff5637`, gyldan-space-probe `e6489f7`. Each was read with `git -C <member> show|grep <sha>`, and each SHA resolved with `rev-parse`. gyldan-journal (for JRN-30/80/81) is not pinned in the tuple, so it was read at its HEAD, `a448acb`. Workspace `dev-docs/DEFERRED_STORAGE_FEATURES.md` was read at `5ef3337`, and `CPP_CODING_STANDARDS.md` from the working tree.
**Date:** 2026-11-23
**Axis:** Consistency. This checks the amendment against its controlling documents: internal contradictions, verbatim quotes, the superseded-text lists, whether its own tests can be met, and impacts on documents it does not cite. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — 0 P0, 0 P1, 2 P2, 11 P3. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

---

## 0. Evidence base

- **Object.** Read in full (lines 1–906). Stakes read in full.
- **gyldan-files.**
  - REQUIREMENTS: FILES-8 (52–55), FILES-40..49 (223–260), FILES-66 (313–315), FILES-70/71, the "Tests required" item at 348–349, "Out of scope" at 407–416.
  - API.md: 70–135, 145–196 and 430–480. These include the latch sentence at 454–455 and the `AllocationRoute` / `AllocationReport` enum at 113–114.
  - DESIGN.md: headings, 196–212, 240–256, 398–425, 586–590, 636–648, 728–768 and 780–887.
- **gyldan-files code.**
  - `types.h` 165–215 and 253–256.
  - `memory.h` 620–645.
  - `basic_file.h` 180–200.
  - `platform/{linux,macos,windows}/native_operations.cpp`, the `allocate` bodies.
- **gyldan-mapped.**
  - REQUIREMENTS: MAP-12/13/14/15 (75–110), MAP-83, MAP-20..29 (218–285), MAP-33..35, MAP-40..46, MAP-92..95, Tests (600–700).
  - API.md: 58–61.
  - DESIGN.md: 200–245, 296–310, 410–440, 536–570, 684–690, 708, 800.
  - grep across all mapped dev-docs for allocation wording.
- **gyldan-mapped code.**
  - `segment_files.h`: 695–708, 835–900, 1095–1105, 1203–1360.
  - `frozen_replay.h`: 45–75, 195–210, 278–290, 520–585, 625–640.
  - `physical_recovery.h`: 285–315.
- **gyldan-generations.**
  - REQUIREMENTS: GEN-29..36, GEN-48, GEN-62..67, GEN-95 and the interface block 590–612.
  - DESIGN: 205–222 and 615–625.
  - `writer.h`: 27–110, 200–365.
- **gyldan-shared.** REQUIREMENTS: 88–100, SHR-22..24, SHR-30..32, SHR-100, SHR-42/43/102, SHR-48/103, SHR-90/91. DESIGN: 440–503 and 760–764.
- **gyldan-core.** CORE-13, CORE-143, CORE-149 (136–212). CMake library types.
- **gyldan-engine.** ENG-30..38 (134–195).
- **gyldan-python.** PY-68 (249–252), plus a grep of all dev-docs for faulthandler, SIGBUS and crash wording.
- **gyldan-journal.** JRN-30, JRN-80, JRN-81, at HEAD.
- **gyldan-space-probe.** README.md read in full. `results/*.jsonl` checked for `commit-fail`/`verify` pairs, and outcomes counted by scenario and variant.

## Problem, requirement provenance, and scope

- **Requested outcome** (amendment lines 14–24): segments of about 1 GiB that take disk space only as they are used. Running out of space is an error to the caller and never ends the process. No per-page system call, reservation or pre-touch on the write path.
- **Observed problem.** Today's FILES-43 and MAP-12 require full allocation. This was verified verbatim at files REQUIREMENTS 236–242 and mapped REQUIREMENTS 75–82.
- **Necessity of the main pieces.**
  - **FILES-43 and MAP-12 (sparse route).** Required directly by the outcome.
  - **FILES-74 and FILES-75 (containment and restore).** Required by "never ends the process". The probe shows the process ends without a handler on every Linux file system and on NTFS/ReFS: README, "Other results", first bullet.
  - **FILES-76 and the heap-segment injection (D2).** The only way gyldan-mapped and gyldan-shared tests can reach the failure path without full volumes. This is coverage the outcome needs, not invented scope.
  - **D1** (CORE-149 extension, session stays usable). Required by "an error to the caller". Under today's ENG-32/37 the session would go stale. That is still not ending the process, so D1 is a decision the operator took, and it is recorded as such.
  - **D7** (`/EHa`). A decided cost. Its outcome is deferred.
  - **D8** (refuse length-only). A decided narrowing, in line with the alpha compatibility policy in AGENTS.md.
- **No unauthorized expansion found.** No new mechanism is beyond what the outcome needs.
- **Prerequisites.** D4 is correctly framed as gating a larger segment size, not this amendment. That is consistent with DEFERRED_STORAGE_FEATURES.md line 20 ("no one-gigabyte … constant is selected here").
- **Gaps** in carrying the outcome through the text are the findings below.

## 1. Findings

### [P2-1] FILES-74 and MAP-12 promise unconditional containment that the selected mechanism explicitly does not give

- **Location.**
  - FILES-74 at 146–148 ("That store does not end the process").
  - The exhaustive "Every other fault is not intercepted" list at 161–168.
  - MAP-12 at 473–475 ("never ends the process (MAP-96)").
  - "Why" at 23.
  - Against DESIGN rule 4 at 386–389 ("If `pread` fails or comes up short, the fault is declined") and rule 5 at 395 and 398–401 ("A further fault on the same page is declined"; "If the replacement call itself fails … the fault is declined and the process ends. This is the limit of the guarantee").
- **Violated invariant.** A requirement must not promise what its own selected design declares impossible. Every ending FILES-74 allows must be listed in FILES-74.
- **State sequence.**
  1. A writer in a scope stores into page P of a sparse segment on a full ext4 volume.
  2. SIGBUS arrives.
  3. The `MAP_PRIVATE | MAP_FIXED` replacement fails with `ENOMEM`, because the process is at its mapping-count limit.
  4. Rule 5 declines, and the process ends.
  5. FILES-74 says that store "does not end the process". The case is not in FILES-74's list of faults that still end the process. MAP-12 repeats the promise at the gyldan-mapped level.
- **Impact.**
  - The applied FILES-74 and MAP-12 would be false as written. No acceptance test can close them.
  - A reader of the requirements alone (gyldan-python, downstream applications) gets a guarantee the DESIGN disclaims. The stakes name exactly this cost: "faults that end the process where the text promises containment".
- **Required correction.**
  - Add the limit to FILES-74, for example: "unless the system cannot supply the memory or mapping needed to replace the page, or the file's bytes for it cannot be read; then the fault is declined and the process ends".
  - Reflect the same limit in MAP-12. "Why" may keep its goal wording.
  - Alternatively, remove the limit from rules 4 and 5.
- **Closure test.** The texts of FILES-74 and MAP-12 name every declined-store case that rules 4–5 name, and no rule in DESIGN ends the process for a backed-store failure that FILES-74 does not list.

### [P2-2] The failed-commit state is not reconciled with GEN-64 and the destructor and release paths, so MAP-96's restore-before-unlock can be bypassed

- **Location.** D2 at 640–644 ("GEN-63 and GEN-66 are amended … refuses publish and any further write by name"; "Abandoning a commit runs MAP-96's restore"). MAP-96 at 516–523 ("Abandoning a commit, for whatever reason, restores … before the writer's lock is released").
- **Controlling text.**
  - GEN-64 ("A commit that is destroyed or abandoned leaves the published generation as it was", generations REQUIREMENTS 405) is not listed for amendment.
  - GEN-66 (409) defines exactly three states: open, published, abandoned.
  - At `913d38b`, `writer.h` 102–104: `~Commit()` calls `abandon()` only `if (state() == CommitState::open)`.
  - `~Writer` (355–364) calls `Space::abandon_publication` only when the active commit is `open`.
  - `abandon()` itself begins with `require_open()` (306–307).
  - `abandon_publication` is required `noexcept` (309, 361).
- **Violated invariant.** MAP-96: every failed mapping is restored before the writer's lock is released, whatever ends the commit.
- **State sequence.**
  1. Process A's commit stores into page P. The store fails, and P is replaced with a private page.
  2. Per "GEN-66 is amended", the implementer adds a fourth state, `failed`, so `state() != open`.
  3. The `MappedStoreFailed` exception unwinds and destroys the Commit. `~Commit` skips `abandon()` because the state is not open, so no restore runs.
  4. The Writer releases the lock, through `release()` or `~Writer`, which also skips the abandon path because the state is not open.
  5. Process B takes the lock, commits into P and publishes.
  6. A's readers resolve B's published objects on P through A's still-private page. They read stale bytes for a published generation.
- **Impact.**
  - Wrong reads of published data in A. This is the exact hazard MAP-96's "Another process takes over the page" test (567–569) exists to exclude.
  - Every later commit in A fails at the scope check, because the mark stays. That contradicts D1's "the session stays usable" (617–621).
- **Required correction.**
  - State, in D2 and in the GEN amendment list, which `state()` a failed commit reports.
  - State that it remains abandonable despite GEN-66's refusals.
  - State that destroying a failed commit (GEN-64, `~Commit`) and destroying or releasing the writer perform MAP-96's restore through the existing `noexcept` `abandon_publication` path, with a restore failure recorded as staleness rather than thrown.
  - Add GEN-64 to the amended clauses.
- **Closure test.** Add a MAP-96 test:
  1. Inject a store failure with FILES-76 or a heap-segment failure.
  2. Let the exception destroy the commit without an explicit `abandon()`.
  3. Release the writer.
  4. A second process publishes into P.
  5. The first process's reader sees the second process's bytes, and the next commit in the first process succeeds.

### [P3-1] The gyldan-files "Text … to update" list mislocates one item and misses text that contradicts D8

- **Location.** Lines 306–322 and 593–594.
- **Evidence.**
  - Line 322 cites "Section 17's 'fallback routes of … FILES-43'". In files DESIGN `f0a2342`, that sentence is at 643–645, in "## 13. Implementation sequence and completion gates" (heading at 613). Section 17 (811–848) never mentions FILES-43.
  - Missed: DESIGN §16, line 795, row for `prop4/posix_linux/posix_backing.h`: "Retain only unsupported fallback". This directly contradicts D8 (removing the fallback).
  - Missed: §18, lines 852–854, which lists `posix_fallocate`/`F_PREALLOCATE` as "Implemented native routes" with no sparse route.
  - Missed: gyldan-generations DESIGN 621, "One capacity describes first-build physical storage". It is the same wording as GEN-35's "physical storage", which the amendment does flag (593–594).
- **Impact.** Anyone applying the list as written edits the wrong section and leaves a DESIGN row that tells implementers to keep the length-only fallback D8 removes.
- **Correction.** Change "Section 17" to "Section 13 (643–645)". Add §16 line 795, §18 lines 852–854, and generations DESIGN 621.
- **Closure test.** After the edits, a grep of each member's REQUIREMENTS, DESIGN, API and VALIDATION at its revision for `preallocat|length-only|unsupported fallback|physical storage` finds only text the amendment rewrites.

### [P3-2] The caller inventory mischaracterises frozen_replay.h and omits physical_recovery.h

- **Location.** Lines 281–286: "replay's private images: `allocated`"; "The callers are `segment_files.h` (root and segment) and `frozen_replay.h` (replay image)".
- **Evidence** (`ae3bbfe`).
  - `frozen_replay.h:204` is a private segment image.
  - `frozen_replay.h:285` is a private root image.
  - `frozen_replay.h:563` and `:580` install real segment files (`install_suffix`).
  - `frozen_replay.h:633` writes the repaired sealed segment of SHR-48.
  - `physical_recovery.h:303` (`write_control_to`) writes a root file and is not listed at all.
  - `install_suffix` copies `0..capacity` through `write_at` (564–565 and 581–582; the copy loop at 49–61). Every block of an installed segment is therefore written, whichever route `allocate` took.
- **Impact.**
  - With `AllocationPolicy` a required parameter, three call sites have no stated policy.
  - Segments installed by restart replay take their full capacity on disk, which defeats MAP-12's "takes storage only as the segment is written". This impact is not stated, and D4's list (689–696) covers only the cost of cloning images.
- **Correction.**
  - List all five `frozen_replay.h` sites and `physical_recovery.h:303`, each with its policy (root: `allocated`; installed and repaired segments: `sparse_if_qualified`).
  - Either make the install and repair copies skip the unused tail, or record the full-capacity copy as a known cost under D4.
- **Closure test.** Every `allocate(` call in gyldan-mapped at the applied revision passes a policy named in the API section, and an installed suffix segment's on-disk use is no more than its used extent plus headers, or is listed as a D4 cost.

### [P3-3] The StoreScope API lacks the close half of its lifecycle, which the text relies on

- **Location.**
  - API at 297–300: `StoreScope` with `check()`, `join`, `leave`.
  - FILES-74 at 141–142: "Closing the inner scope leaves the outer one in force".
  - D2 at 645–647: "There the provider closes the scope and checks it".
  - MAP-96 at 506–508: "It closes at a point that gyldan-generations provides".
- **Violated invariant.** An interface whose text depends on "close" and on "check after close" must define both.
- **Impact.**
  - If close is the destructor, D2's order (close, then check) calls `check()` on a destroyed object.
  - If close is explicit, the API omits it, and FILES-74 never says what `check()` reports on a closed scope.
  - Nesting semantics hang on an undefined operation.
- **Correction.** Add `close()` to the API, or define RAII close plus an explicit `check()` that is valid after close. State FILES-74's check-after-close semantics.
- **Closure test.** The API lists the operation used at D2's hook. A FILES-74 test checks a closed inner scope and a closed outer scope after a failure.

### [P3-4] The proposed errors do not fit the existing IoError model, and one claim about it is false

- **Location.** Lines 275–277 (`AllocationUnsupported`: "an `IoError` carrying the file system and the system's own code"). Lines 288–296 (`MappedStoreFailed`: "the signal and `si_code` on POSIX. This is the one case where FILES-8's 'the system's own error code' is not an `errno`").
- **Evidence** (files `f0a2342`).
  - `IoError` is built from `IoFailure(IoFault operation, std::error_code, IoSubject)` (`types.h` 165–215; API 70–81).
  - `IoSubject` is a file, a folder or a system resource. There is no file-system field and no mapping subject.
  - On Windows, every `IoError` already carries a Win32 `GetLastError()` code, for example `windows/native_operations.cpp` 557–566. Those are not `errno` values either.
- **Impact.**
  - The claim that this is "the one case" without an `errno` is false.
  - A (signal, `si_code`) pair and an NTSTATUS each need a `std::error_code` category that the amendment does not name.
  - No `IoFault` enumerator is named for either error.
  - "Carrying the file system" has no slot.
  - The proposed names cannot be implemented without unstated type changes.
- **Correction.** Name the `IoFault` values. State how NTSTATUS and (signal, `si_code`) map into `std::error_code`, or add explicit accessors on the subclasses. Put the file system on `AllocationUnsupported` as an accessor. Delete or correct the "one case" sentence.
- **Closure test.** The API declarations compile against `types.h`, and a test reads every field the amendment says each error carries.

### [P3-5] MAP-40 is declared unchanged and relied on, yet the amendment makes it conditional

- **Location.** 72–74 (relied on, unchanged), 543 ("Unchanged: … MAP-40, MAP-41"), 837 ("Not changed"). Against MAP-12 at 476–479: "MAP-40 holds there only as far as V1 establishes".
- **Controlling text.** MAP-40 (mapped REQUIREMENTS 419–422) is unconditional: "Within one boot of the system every process sees what any process wrote, synced or not".
- **Impact.** Once applied, MAP-40 read alone still promises same-boot visibility on APFS and on cloned or snapshotted blocks. The only qualification sits in MAP-12, which a reader of MAP-40 has no reason to consult.
- **Correction.** Amend MAP-40 to carry the V1 condition, or cross-reference it, and remove MAP-40 from the "unchanged" lists.
- **Closure test.** Every clause the amendment qualifies appears in an amended-clause list, and none appears in an "unchanged" list.

### [P3-6] FILES-43's "not fully allocated" qualifier contradicts the amendment's own evidence

- **Location.** Lines 129–130: "Running out of storage for a write through a writable mapping that is not fully allocated is handled as FILES-74 says".
- **Contradicting text in the amendment.**
  - Evidence at 62–68: "Copy-on-write file systems need new space even to overwrite … Preallocating does not help".
  - D3 at 662.
  - MAP-96 at 497–505: every writer store is scoped, including restart replay, whose images stay on the `allocated` route until D4 (284, 706).
- **Impact.** The applied FILES-43 implies that fully allocated mappings never run out. An implementation could reasonably limit FILES-74 to sparse mappings, which would leave replay images on btrfs or reflinked xfs uncontained, contrary to MAP-96.
- **Correction.** Drop "that is not fully allocated", or say "on any route, including copy-on-write overwrites of an allocated file".
- **Closure test.** FILES-43 and FILES-74 carry no route restriction that MAP-96's scope does not carry.

### [P3-7] Two incompatible rules on how a mapping leaves a scope before it is made read-only

- **Location.** FILES-74 at 139–140: "a mapping leaves every scope before it is unmapped or made read-only" (the caller does it, on the scope's thread only). Rule 3 at 372–373: "`make_read_only` updates the registry before it calls `mprotect`" (the library does it, on whichever thread calls). Rule 3 at 384–385 then relies on "entries join and leave only on the scope's own thread … the two never race".
- **Impact.**
  - If `make_read_only` is called off the scope's thread while the scope is open, rule 3's registry write breaks the no-race premise.
  - The calls that make mappings read-only are `prepare_publication`, `segment_files.h` 1285–1312, and the MAP-86 seal refresh.
  - Under FILES-74's rule, rule 3's update is redundant. Implementers get two contracts.
- **Correction.** Pick one. Either `make_read_only` refuses while the mapping is in any scope, or it performs the leave and is restricted to the scope's thread.
- **Closure test.** A test calls `make_read_only` from another thread on a mapping in an open scope and gets the chosen named behaviour.

### [P3-8] FILES-76's injected page has no removal unless a store triggers it

- **Location.** 187–196, 439–447. Restore covers "every page that FILES-74 replaced" (174–176, 434–436).
- **State sequence.**
  1. A test calls `fail_page(off)`. The page is now overlaid with a scratch page past EOF.
  2. The commit never writes that page, so the mapping is never marked and nothing is recorded.
  3. Abandonment restores nothing for that page.
  4. A later read of the page raises SIGBUS. Rule 3 declines the read, and the test process ends.
- **Impact.** The hook is one half of a lifecycle pair, and armed-but-untriggered injections leave a trap in a mapping that is otherwise healthy.
- **Correction.** Either `restore()` (or a `clear_injection`) also removes armed, untriggered overlays, or `fail_page` is defined to mark the mapping so that restore covers it.
- **Closure test.** Arm a page, abandon without writing it, restore, then read that page: it reads the file's bytes.

### [P3-9] The D8 "neither" test needs an in-memory capability that no requirement grants

- **Location.** 221–223: "simulated in memory and by the native fallback codes, making the file fails with the named error".
- **Evidence.**
  - FILES-66 (files REQUIREMENTS 313–315) only lets a memory file "fail being made at a length, as a full disk does".
  - `memory.h` 631–640 always reports `storage_reserved` and has no file-system identity.
- **Impact.** As written, the test cannot be met without an unstated memory-binding requirement to select a file system or route, which also bears on "The report names the route" (220).
- **Correction.** Amend FILES-66, or add a test-support clause, so a memory file can be told which routes its "file system" offers. Alternatively, restrict the test to native fault injection.
- **Closure test.** Every in-memory test in the replaced list traces to a FILES clause that grants the capability it uses.

### [P3-10] PY-68 and SHR-102 are cited for what they do not say

- **PY-68.**
  - **Location.** 627–628 and 826–828 ("PY-68 says calls 'never crash the interpreter'").
  - **Evidence.** PY-68 (python REQUIREMENTS 249–252) is about calls from several threads at once.
  - **Impact.** If it is read as a general no-crash promise, then D3 (root store fault), D6 (tmpfs read) and rule 5's limit all end the interpreter, and PY-68 is not in any amended list. If it is not general, V6's citation is wrong.
- **SHR-102.**
  - **Location.** 635–636 ("caught up again under SHR-22 or SHR-102").
  - **Evidence.** SHR-102 (shared REQUIREMENTS 369–380) makes a unit unavailable during a rebuild. Catch-up is SHR-22/23, and rebuild is SHR-43.
- **Correction.** Either state that PY-68 is amended to except D3, D6 and rule 5, or cite the correct gyldan-python clause. Replace SHR-102 with SHR-23/43, adding SHR-102 only for availability.
- **Closure test.** Each cited clause's text supports the sentence that cites it.

### [P3-11] D7's list of noexcept contracts to change omits the generations interface

- **Location.** 749–753 and 763–767: GEN-29 plus "the coding standard's `store(...) noexcept`".
- **Evidence.**
  - gyldan-generations REQUIREMENTS `913d38b` line 604 declares `StoredSegmentPtr::store(std::nullptr_t, …) noexcept`, a store into segment memory.
  - `segment_pointer.h` 349/354 and `store.h` 636/640 hold further `noexcept` segment-writing members.
- **Impact.** D7 requires "no `noexcept` function lies between a store into segment memory and the scope's boundary". The requirement-level interface would still mandate one after the amendment.
- **Correction.** Add the generations interface block (line 604) to D7's amended items.
- **Closure test.** A grep of generations REQUIREMENTS and API for `noexcept` on segment-writing members returns only amended entries.

## 2. Invariant analysis

**Attacks that failed** (the text holds):

- **Verbatim quotes.** These all match the member revisions:
  - FILES-43 (98–106) and MAP-12 (453–462);
  - the MAP-33 sentence (483–484);
  - the latch sentence ("Failed mapping sync latches refusal of later make_durable calls", API 454–455);
  - the files test item (211–213 vs REQUIREMENTS 348–349) and the mapped test item (547–549 vs 633–634);
  - files API lines 134–135, 192 and 444;
  - mapped API 60, and mapped DESIGN 203–204, 242–243, 687–688 and coverage row 708;
  - the DESIGN Section 5 text at 205–208;
  - the CORE-149 phrase "An I/O failure while staging a record";
  - the GEN-29 phrase.
- **Free IDs.** FILES-74..76 and MAP-96 are unused at their revisions.
- **Characterisation of cited clauses** (verified):
  - files: FILES-8, 40, 41, 42 (the exception is correctly declared), 44, 46–49, 66;
  - mapped: MAP-13, 20, 21, 24, 26, 41, 46, 83, 92, 95;
  - generations: GEN-29, 33, 35, 48, 63 ("can publish again", retry exists today), 64, 65, 66, 95;
  - core and engine: CORE-13, 143, 149; ENG-32, 34, 37, 38;
  - shared: SHR-22, 23, 43, 90, 100;
  - journal: JRN-30, 80, 81.
- **Code reality.**
  - **Native fallbacks.** The fallback codes named at 278–280 match the `allocate` bodies exactly: Linux `EOPNOTSUPP`/`ENOSYS`; macOS `ENOTSUP`/`EOPNOTSUPP`/`EINVAL`; Windows `ERROR_NOT_SUPPORTED`/`ERROR_INVALID_FUNCTION`.
  - **The publish path.** `Space::prepare_publication` exists and calls `mapping->make_read_only()` (`segment_files.h` 1285–1312). The publish order in `writer.h` 204–298 is: descriptor initialize, then `prepare_checkpoint` (which writes only through `File::write_at`), then `prepare_head` (which only encodes bytes), then `prepare_publication`, then the GEN-63 hook, then the publication store. So D2's hook point between descriptor and `prepare_publication` is real, and no segment-mapping store falls between the scope's close and publication.
  - **The root publication store** writes the head words through the root mapping inside a `noexcept` store (835–857). That is consistent with MAP-33's text and D3.
  - **Segment headers** are written through file writes at creation, not through the mapping. So creation outside a commit, including MAP-20's ahead-of-need creation, is not an unscoped mapping store.
  - **D7's INTERFACE claim** holds for generations, mapped, shared and engine (and core, store, journal). The only compiled translation unit in core is a trivial contract getter.
- **The MAP-21 added sentence (534–536)** agrees with mapped DESIGN step 2 (545–547: "On failure, do not write the seal; … retain the logical body freeze") and with shared DESIGN's failure-matrix row 503.
- **D1's premise** that segment stores happen at commit is confirmed by shared DESIGN step 3 (446–447: "Apply the records … into unpublished space"). "Reported during commit" therefore covers every route by which `MappedStoreFailed` can arrive.
- **Evidence section against the probe.**
  - The file-system table rows match the README.
  - "Every page stored before the fault" survived the remount in every pair. The `verify` later-pages-present count equals first-fault page minus 32 for every Linux and Windows `commit-fail` run: for example WSL ext4 1824−32=1792, RPi btrfs 64−32=32, NTFS 768−32=736.
  - The remount runs used only `anon-copy` and `seh`, as stated.
  - tmpfs had `verify-no-remount`.
  - The translator ran only `sparse-fill`.
  - `swap-race` gives zero wrong reads for `private-remap` on macOS and for both variants on Linux.
  - One note, not a finding: the claim "any of them, after a snapshot" (65) is not probe-tested. The README's "Not yet tested" list does not cover it.
- **Propagation of D1–D8.**
  - No leftover text assumes length-only, route (b) in FILES-74 or the API, `FS_NOCOW_FL` outside the alternative not taken, tmpfs on the allocated route, or a publish-only check.
  - Rule 7, MAP-96, D2 and the rolled-past test all carry the rollover check.
  - The replay route is consistent at 284 and 706.
  - The decision list (891–906) matches the body.
- **Tests that can be met as written:**
  - FILES-76's overlay of a page past the end of a scratch file then goes through rules 3–6, because rule 4 reads from the mapping's own descriptor;
  - "another process sees the file's bytes";
  - the APFS and cloned-ReFS seal test (MAP-24 makes an absent seal record unsealed);
  - the `faulthandler`-after-Gyldan decline, given rule 2's reinstall.

## 3. Risks and next action

- **Risks.**
  - P2-1 and P2-2 would make the applied text either promise containment it cannot give, or allow the lock to be released before a restore. The second is the stakes' wrong-read hazard. Both are bounded text fixes.
  - The P3 findings each cause concrete churn or ambiguity when the amendment is applied, in particular P3-1's leftover "Retain only unsupported fallback" and P3-2's unassigned call sites. None of them changes a decided outcome.
  - gyldan-journal was read at HEAD (`a448acb`), not at a pinned revision. A later lane commit could move JRN-30/80/81.
- **Next action.** Revise the amendment:
  - for P2-1, add the rule 4–5 limits to FILES-74 and MAP-12;
  - for P2-2, state the failed commit's state, amend GEN-64, and make destruction and writer release perform the restore;
  - fold in the P3 corrections listed above.

Return the revision to this reviewer for a re-verdict, with the revision's new sha256.
