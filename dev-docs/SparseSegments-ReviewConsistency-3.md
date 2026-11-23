# Sparse segments amendment — CONSISTENCY-AXIS RE-VERDICT (round 2 remediation, final)

**Review object:** `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, revision 5 (2026-11-23), untracked, sha256 `62517df7548730f64534850b5ae2e756c0fde279d952e47ba562779ca7bc3c7b`, 1106 lines. The hash matched at the start and at the end of this review.
**Baseline:** member revisions unchanged: gyldan-files `f0a2342`, gyldan-mapped `ae3bbfe`, gyldan-generations `913d38b`, gyldan-shared `6c513ed`, gyldan-core `b58360f`, gyldan-engine `a305cf3`, gyldan-python `fff5637`, gyldan-space-probe `e6489f7`. No member source was re-read this round; the code facts cited come from rounds 1 and 2 at those SHAs. There is no r4→r5 diff, so changes were located from the passage names in `SparseSegments-RemPlan-2.md` and from the "Revision 5" notes (1094–1106).
**Date:** 2026-11-23
**Axis:** Consistency. Each round-2 counterexample (P2-3, P3-12..P3-15) was re-run on revision 5, and the changed passages were checked against the dispositions. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — 0 P0, 0 P1, 0 P2, 1 P3 (new, not architectural). All five round-2 findings are closed. No new architectural root cause.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P2-3 | fix: refault guard covers one failure; cleared when a scope opens and at restore | Rule 6 (486–488) now clears the guard "when a scope opens on the thread, and when the mapping holding that page is restored". Re-ran the sequence: arm P, fail, abandon, restore, retry. The retry's scope opens before its first store, so the guard is empty when P faults, and the fault is handled as a first fault, on any file system and on tmpfs. The test at 286–288 is the round-2 closure test, natively on full tmpfs too. The guard is never cleared mid-failure, because a refault is the immediate retry of the faulting store and no scope can open in between. | **Closed** |
| P3-12 | fix: a closed scope holds no mapping; discard touches only its own entry; thread exit | FILES-74 (144–152): "a scope marked closed holds no mapping, for the handler or for the refusal above, so the mappings can be made read-only or unmapped", with discard "when it next opens or closes a scope or when it exits". Re-ran the sequence: T1 fails in segment N, T2 destroys the commit, T2 commits past N and publishes. `make_read_only(N)` is no longer refused. Tests at 284–285 (owner idle and owner exited) and 669–673 (teardown, Space unmapped without refusal). | **Closed** |
| P3-13 | fix: label `install_suffix` as restart replay; repair writes headers and used body | Table row at 337 reads "segment installed by restart replay (`install_suffix`, `Purpose::restart`)". The note at 341–343 and D4 at 821–824 limit the full-capacity copy to `install_suffix`, and state "Repair copies only its headers and used body". This matches `frozen_replay.h` 533–534 and 603–638 at `ae3bbfe` (verified in round 2). | **Closed** |
| P3-14 | fix: refusal in GEN-66; unchecked stores stated as uncontained; dependent texts listed | D9 "Where it is enforced" (936–941) puts the named reason in GEN-66, covering allocation, the checked write operations and publish. D2 (746–748) carries it. "What it cannot catch" (942–946) states that unchecked stores from another thread fall under FILES-74's "a fault on another thread". Dependent texts are listed: core decision 7, python decision 8, Shared's writer check. MAP-96 (590–595) cites GEN-66. The test at 662–664 names a `Commit` write into an object allocated earlier. | **Closed** |
| P3-15 | fix: `check()` reports every mapping that was in the scope; nested test uses a mapping in both scopes | FILES-74 at 145–146: "`check()` reports the mark of every mapping that was in the scope". The test at 282–283 uses a mapping in both an inner and an outer scope. The rule and the test now describe the same set. | **Closed** |

## Changed-range analysis

- **FILES-74 "Opening, checking and closing" (144–152).**
  - These agree with each other: the closed-scope release, the discard rule, MAP-96's "Abandonment closes the scope" (596–598), D2 "Abandoning closes the commit's scope before it returns" (749), and the teardown test (669–673).
  - The release from another thread makes rule 3's "never race" argument stale → **P3-16 (new)**.
- **Rule 6 refault guard (483–488).** Consistent with rule 5's "decided by the guard of rule 6" (463–464) and with the FILES-74 limit, which covers a refault "after its one replacement" within one failure.
- **MAP-96 "One thread (D9)" and "Abandonment closes the scope"; D9 bullets; new tests at 662–673.**
  - Abandon on any thread (S-P3-7) is consistent across MAP-96, D9 and FILES-74 ("marks it closed when it runs on another thread").
  - "Restoring happens at abandonment … before the writer's lock is released" still holds. GEN-62's single open commit per writer means no new commit can overlap a restore running on another thread, so clearing the guard at restore cannot race a fault in a new commit.
- **Caller table and D4.** See P3-13.
- **Status line (3) and revision notes (1094–1106).** They match the changed passages. The single remaining "revision 4" occurrence is the Revision 4 note heading.
- **Outside the dispositions.** Nothing else changed in the passages read. No operator decision (D1–D9) is altered.

## 0. Evidence base

- **Object (revision 5).** These passages were read: 1–8, 138–182, 276–292, 330–346, 446–456, 460–492, 586–620, 655–673, 742–760, 815–826, 925–955 and 1090–1106. Further grep checks covered "never race", "revision 4" and the passage names.
- **Plan.** `SparseSegments-RemPlan-2.md` read in full.
- **Code facts carried from earlier rounds, at the pinned SHAs.**
  - `frozen_replay.h`: `install_suffix` at 533–534 requires `Purpose::restart`; `repair_target` at 603–638 writes headers and used body only.
  - `segment_files.h` 1285–1312: `prepare_publication` calls `make_read_only`.
  - generations `writer.h`: single open commit; destructor and abandon paths.

## Problem, requirement provenance, and scope

- The outcome and authority are unchanged.
- Every revision-5 change sits inside a clause that a disposed round-2 finding names.
- The new tests each trace to a disposed finding: guard reset, closed-scope release, abandon from another thread, teardown, `Commit` write from another thread.
- D9 drafting is widened to explicit abandon on any thread (S-P3-7). That carries an operator decision through, rather than adding scope.
- No unauthorized expansion or unsupported prerequisite found.

## 1. Findings

### [P3-16] Rule 3's lock-free "never race" argument no longer covers the cross-thread writes revision 5 allows (NEW, not architectural)

- **Location.**
  - Rule 3 at 452–453: "Because entries join and leave only on the scope's own thread, and the handler acts only for that thread, the two never race."
  - FILES-74 at 140 ("join and leave the set only on the scope's own thread") against 146–150: a scope "can also be closed from another thread … Marking it closed releases its mappings at once".
  - Rule 6 at 486–488: the guard is cleared "when the mapping holding that page is restored". MAP-96 (590–595) and D9 (947–949) let restore run on any thread.
- **Violated invariant.** The stated justification for the handler reading the registry without a lock must cover every writer of that registry.
- **Consequence.**
  - Two cross-thread writes into the owning thread's registry entry now exist: the closed mark and release, and the guard clear. The argument as written denies both.
  - An implementer relying on that argument could implement the release as a non-atomic rewrite of the mapping set rather than one atomic "closed" flag.
  - The owner's handler would then read a torn set. In practice that needs the owner to fault while another thread abandons its commit, which is caller misuse, so the consequence is bounded.
- **Correction.**
  - State that closing from another thread, and clearing the guard at restore, are single atomic stores: a closed flag and an empty guard slot.
  - State that the handler reads them with acquire ordering and never reads a released set.
  - Reword the no-race sentence to say this.
- **Closure test.** Rule 3's concurrency statement names every writer of a registry entry, and each cross-thread write is a single atomic store.

## 2. Invariant analysis

**Attacks that failed** (the text holds):

- **The P2-3 retry sequence**, at one, two and three cycles, on the injected path and on tmpfs. It is contained at every cycle, because the scope opens before the faulting store and clears the guard.
- **Clearing the guard mid-failure** cannot reintroduce the loop. A refault is the immediate retry of the faulting instruction, so no scope can open between the two faults.
- **P3-12 publication-blocking sequence.** Not reproducible: a closed scope holds no mapping for the refusal, with the owner idle or exited.
- **Restore on another thread racing a new commit** is excluded. Restore precedes the lock release (MAP-96), and the writer allows one open commit at a time.
- **The D9 refusal** traces to a named generations clause (GEN-66). The unchecked path is stated as uncontained and is consistent with FILES-74's list. The dependent texts are named.
- **`check()` reporting (145–146)** agrees with "What stays marked" (171–173) and with the nested test.
- **Caller table and D4** match the `Purpose` of each call site.

## 3. Risks and next action

- **Remaining.** P3-16 only. It is a documentation correction to rule 3, does not block, and needs no further review round.
- **Carried forward.** Validations V1–V7 still have to run before acceptance, as the amendment states. "Not yet validated" is out of scope for this verdict.
- **Next action.** The lane owner may fold P3-16 into the revision that is applied, and then apply the amendment to the requirement files of gyldan-files and gyldan-mapped.
