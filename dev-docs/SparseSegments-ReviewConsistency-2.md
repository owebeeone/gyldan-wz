# Sparse segments amendment — CONSISTENCY-AXIS RE-VERDICT (round 1 remediation)

**Review object:** `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, revision 4 (2026-11-23), untracked, sha256 `fd7e3c028cf76504b44ff9f7a2b4fda7853a8d833ac4f2fece008e9f536804e6`, 1052 lines. The hash matched at the start and at the end of this review.
**Baseline:** unchanged from round 1: gyldan-files `f0a2342`, gyldan-mapped `ae3bbfe`, gyldan-generations `913d38b`, gyldan-shared `6c513ed`, gyldan-core `b58360f`, gyldan-engine `a305cf3`, gyldan-python `fff5637`, gyldan-space-probe `e6489f7`. All were read with `git show` or `git grep` at those SHAs. Inputs: `SparseSegments-Triage.md`, `SparseSegments-RemPlan.md`, `SparseSegments-r3-to-r4.diff`, and my round-1 report `SparseSegments-ReviewConsistency.md`.
**Date:** 2026-11-23
**Axis:** Consistency. This checks the revised document against its controlling documents: each round-1 counterexample re-run on revision 4, then the changed range. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — 0 P0, 0 P1, 1 P2 (new), 4 P3 (3 new, 1 left over from P3-2). All 13 round-1 findings are closed except P3-2, which is partly closed. None of the new root causes is architectural. Each one comes from how a remediation was worded, and each is fixable in the text. I pre-commit to GO on a revision that resolves P2-3 as specified.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P2-1 | fix: state the rule 4–5 limits in FILES-74 and MAP-12 | Re-ran the counterexample: replacement fails with `ENOMEM`. It is now listed at 163–167 ("cannot supply the memory or mapping needed to replace the page"). The `pread` short-read case and the refault after anonymous replacement are listed too. MAP-12 now says "within the limit FILES-74 states". The new restore-failure limit is stated in FILES-75 and in MAP-96 at 604, with "the same limit as FILES-74's". | **Closed** |
| P2-2 | fix: `failed` state, amend GEN-64, destroy and release restore | Re-ran the counterexample: a failed commit destroyed by unwinding, then the writer released. D2 (730–737) amends GEN-63, GEN-64 and GEN-66. A `failed` commit can still be abandoned. Destroying an open or failed commit, and destroying or releasing the writer while the commit is open or failed, each run the `noexcept` `abandon_publication`. MAP-96 (595–603) includes these paths. A new test at 643–646 matches my round-1 closure test. | **Closed** |
| P3-1 | fix the update lists | Section 13 at 643–645, §16 at 795 and §18 at 852–854 are each now cited at the right place, and generations DESIGN 621 is added. All were confirmed in round 1 against `f0a2342` and `913d38b`. | **Closed** |
| P3-2 | fix the caller list; accept the install copy as a D4 cost | The table at 322–334 covers all eight call sites, and the lines match `ae3bbfe`. But the labels and the cost statement are wrong for two paths; see P3-13. | **Partly closed** (residual P3-13) |
| P3-3 | fix: name `close()` and check-after-close | The API names `close()` and says the destructor closes, with `check()` valid after `close()`. FILES-74 at 144–149 states the same. | **Closed** |
| P3-4 | fix: fit the errors to `IoError` | `AllocationUnsupported` uses the existing `IoFault::allocate` (used today in every `native_operations.cpp`), the file as subject, and a file-system accessor. `MappedStoreFailed` uses a new `IoFault::mapped_store` and a `std::error_code` in a category Gyldan defines. The false "one case" sentence has been replaced by an accurate one (Win32 codes are not `errno` either). | **Closed** |
| P3-5 | fix: cross-reference MAP-40 | A new "MAP-40 (cross-reference added)" section exists. MAP-40 is removed from the mapped "Unchanged" and "Not changed" lists. Its entry under "relies on" (74) says what changes. | **Closed** |
| P3-6 | fix: drop "not fully allocated" | FILES-43 now says "on either route", and gives the copy-on-write reason. | **Closed** |
| P3-7 | fix: refuse `make_read_only` and `unmap` inside a scope | FILES-74 (141–143) and rule 3 (428–432) now agree, and the registry-update sentence is gone. A test is added. | **Closed** (new interaction: P3-12) |
| P3-8 | fix: restore removes armed pages | FILES-75, the DESIGN restoring paragraph and a test now cover pages armed and never written. | **Closed** |
| P3-9 | fix: narrow the test to native route selection | The test now runs through native route selection with each fallback code. No in-memory capability is required. | **Closed** |
| P3-10 | fix the citations | PY-68 is no longer cited in D1 or V6. SHR-102 is replaced by SHR-23 and SHR-43. D1 lists what gyldan-python documents as still ending the interpreter. | **Closed** |
| P3-11 | fix: add the generations `noexcept` store to D7 | D7 names `StoredSegmentPtr::store(std::nullptr_t, …) noexcept` at REQUIREMENTS line 604 (`913d38b`), plus the other `noexcept` members of `segment_pointer.h` and `store.h`. All were verified in round 1. | **Closed** |

## Changed-range analysis

All hunks of the r3→r4 diff were read against the triage dispositions.

- **D9 (899–914) and MAP-96 "One thread" (579–583).**
  - The open decisions D9 cites exist: core REQUIREMENTS 1203 (decision 7, threads) and python REQUIREMENTS 1043 (decision 8, threads).
  - The decision itself is a deferred outcome.
  - How it is carried through is not complete: nothing names where the refusal is enforced → **P3-14 (new)**.
- **FILES-74: a scope closed from another thread (144–149).**
  - The scope's own thread discards a closed scope lazily, and this interacts with the P3-7 refusal → **P3-12 (new)**.
  - The "nested scope" test at 279 asserts more than FILES-74 says → **P3-15 (new)**.
- **FILES-75: a failed restore ends the process.**
  - This is consistent with MAP-96 (604), D1 (705–707) and the DESIGN restoring paragraph.
  - Windows "cannot fail" agrees with "nothing was replaced".
  - D1's list for gyldan-python names "the FILES-74 limit", and FILES-75 calls the restore failure "the same limit as FILES-74's". That is acceptable.
- **Refault guard (rule 5 at 454–455, rule 6 at 474–477).**
  - Moving the guard to a per-thread slot fixes the loop when the record is full.
  - The slot is never reset → **P2-3 (new)**.
- **API call-site table.** The line numbers are correct. Two labels and one cost statement are wrong → **P3-13 (residual)**.
- **Errors and `close()`.** These fit the existing model; see the closure table. "The destructor closes" and "only marked closed" on another thread do not conflict, because a scope marked closed is closed as far as the handler is concerned.
- **Rule 1 (`SIG_DFL`/`SIG_IGN`/none → restore the default and return).** The text and the new test agree.
  - Note: the triage gives a stale reason for rejecting S-P3-4 ("rule 3 updates the registry before `mprotect`"). Revision 4 removed that sentence.
  - The conclusion still holds through the new refusal: a mapping inside a scope cannot be read-only.
  - The triage is not the object, so this is not a finding.
- **D7 `/EHa` through INTERFACE options.** The precedent exists: gyldan-engine `a305cf3` CMakeLists line 44 passes `/bigobj` as an `INTERFACE` option.
- **Accepted and recorded items** (D2 "at today's segment size", rule 5, the D5 map-count check). These are deferred outcomes (S-P3-5), and the text is consistent with them.
- **GEN-64 under "relies on, unchanged" (79).** D2 now amends GEN-64. The property relied on (the published generation stays as it was) is unchanged, so this is a note, not a finding.
- **Leftover grep on revision 4.**
  - No "treats it as lost", no "PY-68 says", no SHR-102, no "Section 17", no "not fully allocated".
  - "stale" now appears only in D1's description of today's contracts and in its abort-chunk case.
  - Route (b), length-only and `FS_NOCOW_FL` appear only as alternatives not taken.

## 0. Evidence base

- **Object.** The r3→r4 diff was read in full (550 lines). These revision-4 passages were read at their final line numbers: 141–171, 322–334, 428–434, 454–478, 579–604, 705–716, 730–737, 793–795 and 899–914.
- **Inputs.** Triage (60 lines) and RemPlan (41 lines) read in full.
- **New reads this round.**
  - gyldan-mapped `frozen_replay.h` 596–640: `repair_target`, `Purpose::repair`.
  - The function and purpose index of `frozen_replay.h`: `install_suffix` at 533–534 requires `Purpose::restart`.
  - gyldan-core REQUIREMENTS 1203–1212 and gyldan-python REQUIREMENTS 1043–1048.
  - gyldan-engine CMakeLists line 44.
- **Reused from round 1, at the same SHAs.**
  - generations `writer.h` 102–104, 204–312 and 355–364;
  - mapped `segment_files.h` 1285–1360;
  - files `types.h` and `native_operations.cpp`;
  - GEN-32, GEN-34 and GEN-65.

## Problem, requirement provenance, and scope

- **Outcome and authority** are unchanged from round 1.
- **D9** narrows threading for write transactions. It closes core decision 7 and python decision 8 for that case. The operator decided it in triage, and it is needed because a scope belongs to one thread (FILES-74). It is authorized, not an expansion.
- **The tests added in revision 4** each trace to a disposed finding: nested scopes, cross-thread close, `SIG_IGN`, armed pages, a failed commit destroyed, a write from another thread. No mechanism beyond the dispositions was added.
- The scope gaps that remain are in how D9 is carried through (P3-14), not in whether it is needed.

## 1. Findings

### [P2-3] The per-thread refault guard is never reset, so a deterministic retry of the same page is wrongly declined (NEW, not architectural)

- **Location.**
  - Rule 6 at 474–477: "Each thread keeps the last page it replaced and how, in its registry entry".
  - Rule 5 at 454–455: "A further fault on the same page is declined. The refault guard of rule 6 decides this".
  - FILES-74 limit at 163–167. MAP-12, "within the limit FILES-74 states".
  - FILES-75 restore (clears "the mark and the record", but not the guard).
- **Violated invariant.** FILES-74's limit applies to a fault on a page *after its one replacement in the same failure*. A new shortage after FILES-75 restored the mapping is a new store and must be contained. D1 says the session stays usable.
- **State sequence.** This works on any POSIX file system, using FILES-76:
  1. A test arms page P. Commit 1 writes P. The handler replaces P with a private file page, and the guard records (P, private).
  2. The commit fails, is abandoned, and FILES-75 restores P. The guard is not cleared.
  3. The caller retries. GEN-32 and GEN-34 make the same allocations land at the same place, so commit 2 writes P again (re-armed).
  4. The guard sees "last page P, private", treats the fault as a refault, and replaces P with anonymous memory. The guard now records (P, anonymous).
  5. Restore, then commit 3 writes P. The guard sees "P, anonymous" and declines. The process ends.
  6. On a full tmpfs the native path reaches step 5 on the second attempt, because the first episode already ends on anonymous memory.
- **Impact.** On a full volume with D1's usable session, a caller's ordinary retry ends the process. FILES-74 and MAP-12 promise this case is contained. This is the stakes cost "faults that end the process where the text promises containment".
- **Required correction.** State when the guard is reset. For example: it is cleared when a scope opens on the thread and when the mapping is restored. Or key it to the current failure episode, for example a counter bumped by FILES-75.
- **Closure test.** Add a FILES-74 POSIX case: arm page P, fail, abandon, restore, and repeat three times on the same P. Each attempt is contained and reports `MappedStoreFailed`. Repeat natively on a full tmpfs.

### [P3-12] A scope closed from another thread keeps its mappings "in a scope", so the P3-7 refusal can block publication indefinitely (NEW, not architectural)

- **Location.**
  - FILES-74 at 141–149: the refusal "while it is in a scope"; the closed scope is "only marked closed", and is discarded only "when [its own thread] next opens or closes a scope".
  - Rule 3 at 428–432.
  - MAP-96 and D9 at 579–583 and 909–912: "Destruction on another thread still abandons and restores, and closes the scope as FILES-74 allows".
- **Violated invariant.** D1 says the session stays usable after a `MappedStoreFailed`. `prepare_publication` calls `Mapping::make_read_only` on rolled-past segments (`segment_files.h` 1285–1312), which the refusal must not block once no open scope holds the mapping.
- **State sequence.**
  1. Thread T1's commit fails in segment N, with its scope still open.
  2. A garbage collector on T2 destroys the commit. It abandons and restores, and marks T1's scope closed.
  3. A new transaction on T2 (D9 allows one thread per transaction) rolls past N and publishes.
  4. `prepare_publication` calls `make_read_only(N)`. N is still listed in T1's closed, undiscarded scope.
  5. FILES-74 does not say whether a closed scope counts. If it does, the call is refused by name, and every publish fails until T1 opens or closes a scope. If T1 has exited, that never happens.
- **Impact.** Commits are refused, which contradicts D1. The text leaves this ambiguous, so an implementation can land on the blocking reading.
- **Required correction.** State that a scope marked closed holds no mapping for the refusal: the refusal counts only open scopes. State what happens to a scope whose thread exits.
- **Closure test.** T1 fails a commit in segment N. T2 destroys it. T2 then commits, rolls past N and publishes, both with T1 idle and with T1 exited. The publish succeeds.

### [P3-13] The caller table and D4 misattribute the full-capacity copy (residual of P3-2)

- **Location.**
  - The table at 328: `frozen_replay.h:563`, `:580` is labelled "segment installed by rebuild".
  - 332–334: "Installing and repairing copy a segment's whole capacity".
  - D4 at 793–795: "rebuild and repair install a segment by copying its whole capacity (`frozen_replay.h` `install_suffix`)".
- **Evidence** (`ae3bbfe`).
  - `install_suffix` (533–534) refuses unless `purpose == Purpose::restart`. Those two sites are restart replay, not rebuild.
  - `repair_target` (603–604, `Purpose::repair`) writes the file at 633–638. It copies only `0..layout.body` (the headers) and then `write_at(first_object, body)`, where `body` is `used_end − first_object` bytes (612–615). Repair does not copy the whole capacity.
- **Impact.** The D4 cost record overstates repair and names the wrong path. Whoever sizes D4 would chase a rebuild copy that does not happen and miss that the cost lies in restart replay.
- **Correction.** Relabel 563/580 as "segment installed by restart replay (`install_suffix`)". Limit the full-capacity statement in the table note and in D4 to `install_suffix`. Describe repair as writing only its headers and used body.
- **Closure test.** Each table label names the `Purpose` that its call site requires, and D4's cost statement matches the copy extents in `frozen_replay.h`.

### [P3-14] D9's refusal "by name" has no assigned enforcement point, and raw unchecked stores cannot be refused (NEW, not architectural)

- **Location.** MAP-96 at 579–581 ("A write call from another thread is refused by name"). D9 at 904–907. The test at 647–648. The D2 amendment list (730–737) adds no thread check.
- **Controlling text.**
  - Write calls go through the generations `Commit` API: `allocate` and the write operations in `writer.h` and `store.h`.
  - Unchecked pointer stores refuse nothing. GEN-65 has only "the checked form" refuse writes, and GEN-29 permits no throw from an unchecked pointer operation beyond its listed exceptions.
  - gyldan-mapped, where MAP-96 lives, cannot intercept either kind of write.
- **Impact.**
  - As written, the refusal cannot be implemented for raw stores.
  - For API calls, the clause that owns the refusal is not named. The GEN-66/67 named-reason list would need it.
  - A store from another thread in the unchecked form is simply outside the scope. Under FILES-74 ("a fault on another thread") a shortage there ends the process, which D9 does not say.
  - D9 also "closes" core decision 7 and python decision 8 without listing those texts, or Shared's writer check, as dependent changes.
- **Correction.**
  - Name the generations clause that refuses `Commit` operations from another thread, with a named reason.
  - State that raw stores from another thread are not refused and fall under FILES-74's "fault on another thread".
  - List core decision 7, python decision 8 and Shared's writer as dependent texts.
- **Closure test.** The D9 refusal traces to a GEN clause with a named reason. The test at 647–648 exercises a `Commit` API call. D9 states what happens to an unchecked store from another thread.

### [P3-15] The nested-scope test asserts reporting that FILES-74 does not state (NEW, not architectural)

- **Location.** The test at 279: "A failure in a nested scope is reported by the outer scope's check". FILES-74 at 168–170: a mark is reported by "a check of a scope the mapping has since left, and … every scope opened over that mapping".
- **Impact.** If the failed mapping is only in the inner scope, FILES-74 gives the outer scope's check no reason to report it, so the test can be met only under a per-thread reading of `check()` that the text does not state. An implementer cannot tell whether `check()` is per scope set or per thread.
- **Correction.** Either state that `check()` reports any mark raised on its thread while the scope was open, or restrict the test to a mapping that is in both scopes.
- **Closure test.** The test's precondition and FILES-74's reporting rule describe the same set of mappings.

## 2. Invariant analysis

**Attacks that failed** (the text holds):

- **Round-1 counterexamples.** All 13 were re-run against revision 4. Eleven fail to reproduce. P3-2 and P3-7 are closed as filed, but their fixes introduced P3-13 and P3-12.
- **FILES-75 restore failure.** It now ends the process consistently across FILES-75, MAP-96, D1 and the DESIGN restoring paragraph. No leftover text says "goes stale" for a restore failure.
- **Rule 3 against the macOS write-to-read-only case.** A read-only mapping cannot be in a scope, so the handler declines whatever `si_code` says. The rejection of S-P3-4 stays consistent with the text.
- **Error model.** Every field the two errors carry has a slot in the `IoError(IoFault, std::error_code, IoSubject)` model plus subclass accessors.
- **Caller table line numbers.** All eight sites exist at `ae3bbfe` with the stated file roles. Only P3-13's labels are wrong.
- **Rule 6, "a page already replaced is never replaced again" when the record is full.** It survives inside one failure episode: a page that has been replaced only refaults straight away (the tmpfs retry after private-remap), and the per-thread last-page slot catches that. The defect is only across episodes (P2-3).
- **D7 additions.** The INTERFACE precedent is real. Counting destructors as `noexcept` frames is consistent with the requirement that no `noexcept` frame lie between a segment store and the scope's boundary.

## 3. Risks and next action

- **Classification.** None of the new root causes is architectural. Each is a sentence or clause that is missing or wrong:
  - P2-3: when the refault guard resets;
  - P3-12: whether closed scopes count for the refusal;
  - P3-13: labels and the cost statement;
  - P3-14: where D9 is enforced;
  - P3-15: whether `check()` is per scope or per thread.
- **Risk.** P2-3 is the only blocking item. It turns D1's "usable session" into the process ending on the second or third deterministic retry against a full volume.
- **Next action.** Make one text revision covering P2-3, plus the four P3 corrections, and return it with its sha256 to the same reviewers.
