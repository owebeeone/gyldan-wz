# Sparse segments amendment: safety-axis re-verdict, remediation round 2 (final)

**Review object:** `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, revision 5, sha256 `62517df7548730f64534850b5ae2e756c0fde279d952e47ba562779ca7bc3c7b`, 1106 lines. It is untracked and settled by content hash. I checked the hash at the start and again at the end, and it had not changed.
**Baseline:** the member revisions are unchanged: gyldan-files `f0a2342`, gyldan-mapped `ae3bbfe`, gyldan-generations `913d38b`, gyldan-shared `6c513ed`, gyldan-core `b58360f`, gyldan-engine `a305cf3`, gyldan-python `fff5637`, gyldan-space-probe `e6489f7`. I read member sources only with `git show` or `git grep` at those revisions. The input was `SparseSegments-RemPlan-2.md`. No diff from revision 4 to revision 5 survived, so I found the changes from the plan's passage names and the "Revision 5" entry in the revision notes (lines 1092–1106).
**Date:** 2026-11-23
**Axis:** Safety: what the text allows to go wrong. This round re-checks P2-5, P2-6, P3-6 and P3-7 and attacks the changed passages. The review is independent, adversarial and read-only. Nothing here relies on the consistency axis. The lane owner files this report verbatim.

**Verdict: GO.** Findings: 0 P0, 0 P1, 0 P2, 1 P3. All four round-2 findings are closed. One new P3 (P3-8) remains open. It is not a new architectural root cause: it is a missing precondition on the any-thread abandon that revision 5 added, and one sentence fixes it. A P3 does not block GO under the severity contract.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P2-5 (refault slot never reset) | Fixed | I re-ran the sequence. Commit 1 on a full tmpfs leaves the slot at (P, anonymous); commit 1 is abandoned and P restored; commit 2 on the same thread faults at P. Rule 6 (lines 483–488) now clears the slot "when a scope opens on the thread, and when the mapping holding that page is restored". So commit 2's fault at P is a first fault: P is replaced with a private mapping, and any refault goes to anonymous memory once. It is contained. The test (lines 286–288) runs three cycles, natively on tmpfs too. | **Closed** |
| P2-6 (abandonment does not close the scope; unmap refused in Shared's noexcept teardown) | Fixed | I re-ran both the same-thread teardown and the teardown on Python's garbage-collector thread. MAP-96 (lines 596–598) now says "Abandonment closes the scope … before any of its mappings is unmapped or made read-only", and D2 (line 758) repeats it. FILES-74 (lines 144–152) says marking a scope closed "releases its mappings at once" and holds none for the refusal, and the owning thread's discard touches "only its own registry entry and signal mask, never the mappings", including when the thread exits. Shared's `drop_candidate()` (`native_store.h:244–257`) runs `abort()` (abandon, restore, close or mark closed) before `space_.reset()`, so the unmap is no longer refused. Where `abort()` is skipped because the publication moved, `writer_.reset()` destroys the commit, `~Commit` abandons it (`writer.h:102–106`), and the scope closes before `space_.reset()`. Tests are at lines 284–285 and 668–672. | **Closed** |
| P3-6 (D9's refusal layer not named) | Fixed | D9, "Where it is enforced" (lines 936–941): gyldan-generations refuses `Commit` write operations and publish from another thread with a named reason in GEN-66 (D2, lines 755–757). That is implementable: `allocate`, `write`, `set_root` and `rewind` all pass through `require_mutable()` (`writer.h:49–54`, 141–197), whatever the checking form. D9, "What it cannot catch" (lines 942–945), states that unchecked stores from another thread are uncontained and documented. The test covers a store into an object allocated earlier in the commit (lines 662–664). | **Closed** |
| P3-7 (explicit abandon refused from another thread) | Fixed | MAP-96 (lines 593–595) and D9 (lines 946–948): abandoning, explicitly or by destruction, may run on any thread. I re-ran "T1 exits, then T2 rolls back": the lock is released and another process commits (test at lines 665–667). The concurrency precondition is missing: see P3-8. | **Closed** |

## Changed-range analysis

These are the attacks the coordinator named:

- **Marking closed releases the mappings while the handler may read them.**
  - When the owning thread is idle or has exited, no handler runs on it, so releasing the mappings cannot race.
  - The owning thread's later discard touches only its own entry, so it never touches a mapping that has been destroyed.
  - The handler treats a closed scope as absent (rule 3, line 431), so a stale set is never acted on.
  - The only remaining race is when the owning thread is in the middle of a store, which needs an abandon running alongside a write in flight: P3-8.
- **The guard reset.** It is cleared at scope open and at restore. A refault restarts the store immediately, so no scope opens or restore runs between the first fault and its refault. Clearing therefore cannot break rule 5's "once with anonymous memory, then decline". When the clear at restore runs on another thread, it writes the owning thread's entry, which is safe while that thread is idle (see P3-8 for the in-flight case).
- **Abandon on any thread.** It removes the stuck lock from P3-7. It also lets an abandon on T2 run while T1 is part-way through a write call that has already passed its GEN-66 check: P3-8.
- **GEN-66's refusal.** It is a check at entry, on calls that already exist, so it adds no state that can get stuck. Publish is refused from another thread, but abandon is allowed from any thread, so a transaction whose thread has exited can always be released. Before the first store, no scope exists, so the first writing call fixes which thread owns the commit. Sound.
- **Publish path.** The D2 hook still closes the scope before `prepare_publication`. A retried publish after the hook adds no stores. An abandon after the hook closes a scope that is already closed. The new rule refusing unmap or read-only inside a scope does not touch publish.

**Architectural classification:** none.

## 0. Evidence base

| Evidence | Source |
|---|---|
| Revision 5's changed passages. | Amendment lines 144–152, 280–288, 483–488, 590–598, 660–672, 754–766, 928–953, 1092–1106 |
| `require_mutable()` guards every writing `Commit` operation; `~Commit` calls `abandon()`. | gyldan-generations `913d38b:include/gyldan/generations/writer.h`, lines 49–54, 102–106, 141–197 |
| `drop_candidate()` order: abort, then reset `writer_`, then reset `space_`. `~Writer` calls it. | gyldan-shared `6c513ed:include/gyldan/shared/native_store.h`, lines 244–257, 406–417 |
| PY-68: calls from several threads at once never corrupt a database. Core decision 7 is still open for calls other than writes. | gyldan-python `fff5637` REQUIREMENTS, lines 249–252; gyldan-core `b58360f` REQUIREMENTS, lines 1204–1206 |

## Problem, requirement provenance, and scope

- **The outcome and authority are unchanged.** Revision 5 adds no mechanism.
  - Clearing the slot, closing the scope at abandonment and releasing the mappings when a scope is marked closed are each one sentence inside a clause revision 4 added.
  - D9's enforcement point is a check on existing generations calls.
  - Abandon on any thread brings D9's drafting into line with the triage row.
- **No scope expansion, and no unsupported prerequisite.**

## 1. Findings

### [P3-8] Abandon on any thread does not exclude a write call in flight on the owning thread (new, not architectural)

- **Location:**
  - MAP-96, lines 593–595 ("Abandoning, explicitly or by destruction, may run on any thread: it restores, and closes the scope, or marks it closed");
  - D9, lines 946–948;
  - FILES-74, lines 146–152;
  - rule 6, lines 486–488.
- **Violated invariant:** PY-68, "never corrupt a database", for calls made from several threads at once. Also FILES-74's containment inside an open scope.
- **State sequence:**
  1. T1 is inside `put`. It has passed GEN-66's check and is storing through pointers it already holds.
  2. T2 calls `rollback()`. That restores the pages, marks T1's scope closed, releases its mappings and clears T1's refault slot.
  3. In Shared, T2 then drops the candidate Space, or the writer's lock is released.
  4. T1's next store into an unbacked page now meets a closed scope. The handler treats it as absent and declines, so the process ends.
  5. Alternatively, once the lock is gone, another process publishes into a page that T1 then overwrites with late stores.
- **Impact:** for that misuse, a containable fault ends the process, or a peer's data can be overwritten. This is bounded:
  - Calling on one transaction from two threads at once is already outside "one thread at a time" (core decision 7).
  - Shared's `drop_candidate` already destroys `writer_` under a concurrent caller at the baseline, so this is not created by the amendment.
  - Revision 5 does, however, invite abandon from any thread without saying it must not overlap a write.
- **Required correction:** one sentence in MAP-96 and D9. An abandon from another thread runs only while no `Commit` operation is in progress on the owning thread: it waits for that operation, or is refused by name until it ends. Destruction already implies no call is in progress.
- **Closure test:** T1 is blocked inside a write call, for example on a test barrier. A `rollback()` on T2 waits, or is refused by name. After T1 returns, the rollback restores, closes the scope and releases the lock, and the process survives.

## 2. Invariant analysis

These attacks failed. They are part of the result.

**Publication safety**
- The check comes before `prepare_publication`, and `failed` refuses publish.
- Abandonment now closes the scope before any unmap or read-only, and the restore runs before the lock is released, on every Shared path I read.
- No interleaving publishes a failed store.

**Teardown**
- The preparation retry, rollback, destruction on another thread and the forked child's leak path (`~Writer` catch) all unmap only after the scope is closed or marked closed, or not at all.
- The owning thread's discard at exit touches only its own state.

**Refault guard**
- The original loop sequence (P2-3 in round 1) and the retry sequence (P2-5) are both contained.
- Clearing cannot happen between a fault and its refault.

**Restore**
- A failed restore call ends the process (FILES-75, unchanged since revision 4), so no hole is left.

**D9**
- The refusal sits on calls that every writing path already makes.
- Unchecked stores from another thread are stated and documented as uncontained, rather than claimed as contained.

**Residual, not filed:** on Windows, the owning thread's translator stays installed between a remote mark-closed and its discard. With no open scope it has nothing to accept, and the text's fail-fast applies only "while a scope is open". The implementation should therefore pass such exceptions through unchanged, which is the status quo under `/EHa`.

## 3. Risks and next action

- **No blocking findings.** P3-8 is a one-sentence precondition and can be fixed when the amendment is applied, without a further review round.
- **Still open, deferred by the stakes:** validations V1–V7, and the outcomes of operator decisions D1–D9.
- **Next action:** the lane owner merges the verdicts. The amendment may be applied to gyldan-files and gyldan-mapped, with P3-8's sentence added to MAP-96 and D9.
