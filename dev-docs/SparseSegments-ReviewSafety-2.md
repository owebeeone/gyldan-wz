# Sparse segments amendment: safety-axis re-verdict, round 1 remediation

**Review object:** `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, revision 4, sha256 `fd7e3c028cf76504b44ff9f7a2b4fda7853a8d833ac4f2fece008e9f536804e6`, 1052 lines. It is untracked and settled by content hash. I checked the hash at the start and again at the end, and it had not changed.
**Baseline:** the member revisions are unchanged: gyldan-files `f0a2342`, gyldan-mapped `ae3bbfe`, gyldan-generations `913d38b`, gyldan-shared `6c513ed`, gyldan-core `b58360f`, gyldan-engine `a305cf3`, gyldan-python `fff5637`, gyldan-space-probe `e6489f7`. I read member sources only with `git show` or `git grep` at those revisions. The inputs were `SparseSegments-Triage.md`, `SparseSegments-RemPlan.md` and `SparseSegments-r3-to-r4.diff`, plus my own filed report.
**Date:** 2026-11-23
**Axis:** Safety: what the text allows to go wrong. This round re-checks the round-1 findings and attacks the changed range. The review is independent, adversarial and read-only. Nothing here relies on the consistency axis. The lane owner files this report verbatim.

**Verdict: NO-GO.** Findings: 0 P0, 0 P1, 2 P2, 2 P3. All four are new, and they come from the changed range. None is a new architectural root cause: each is a bounded text gap inside the remediation's own mechanisms (the refault slot, closing a scope, D9's refusal). Every round-1 finding is closed, or its outcome was decided by the operator. I pre-commit to GO on a revision that resolves P2-5 and P2-6 as specified.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P2-1 (scope tied to one thread, but a transaction may move) | Fixed with option (a): new D9 | I re-ran the counterexample "T1 begins, T2 `put`". MAP-96 (lines 579–583) and D9 (lines 904–911) now refuse the T2 write by name, and the test is at lines 647–648. The scope is no longer closed on the wrong thread: closing from another thread only marks it closed (lines 144–149). The layer that refuses is not named: see P3-6. | **Closed.** The outcome is the operator's decision, D9. |
| P2-2 (re-install evicts later SIGBUS handlers) | Fixed by documenting it (operator) | FILES-74 at lines 183–188 states the exception and the loss of diagnostics. D1 lists it among what gyldan-python documents. Line 175's claim ("as it would without this") is now qualified by the exception that follows it. | **Closed.** The outcome is the operator's decision. |
| P2-3 (refault guard blind once the record is full) | Fixed | I re-ran "full record, tmpfs, page Q refaults". The guard is now a separate per-thread slot (lines 474–477, rule 5 at 451–453), so Q is replaced with anonymous memory once, then declined. There is no loop. The slot is never reset, which adds a new defect: see P2-5. | **Closed** for the original sequence. |
| P2-4 (failed restore leaves a hole) | Fixed | FILES-75 (lines 203–207), MAP-96 (line 605), D1 and the DESIGN restoring section (line 501) now say a failed restore call ends the process, and restoring never throws, so abandonment stays `noexcept`. I re-ran "a reader on an unmapped range": the process ends, so it never continues past a hole. | **Closed** |
| P3-1 (`/EHa` not passed to consumers) | Fixed | D7 now passes `/EHa` through `INTERFACE` compile options and counts destructors as noexcept frames. | **Closed** |
| P3-2 (injection makes reads fatal) | Fixed | FILES-76, "What a test may arm" (lines 218–220). | **Closed** |
| P3-3 (chaining to `SIG_IGN` loops) | Fixed | Rule 1 (lines 410–413) restores the default action for `SIG_DFL`, `SIG_IGN` or none. The test is at line 270. | **Closed** |
| P3-4 (handler on macOS contains only injections) | Rejected (operator) | The rejection and its reasons are recorded in Triage line 53. The amendment text is unchanged, as expected. | **Closed.** Rejection recorded. |
| P3-5 (map-count bound fails at 1 GiB on tmpfs) | Accepted and recorded | Rule 5 (lines 466–470), D2 (line 748) and D5 (lines 815–817) now name the bound and the check before the size rises. | **Closed** |

## Changed-range analysis

These are the attacks the coordinator named:

- **Scope closed from another thread, against the handler.** The closed flag is written on T2 and read by the handler on T1. One atomic flag is enough, and T1 is not storing while its transaction is being destroyed, since a live call holds a reference. That attack failed.
  - Marking closed does not release the scope's hold on its mappings, while unmapping a mapping "in a scope" is refused. Abandonment on the owning thread does not say it closes the scope at all. Both lead to P2-6.
- **A failed restore call ending the process.** Abandonment stays noexcept, the process ends rather than leaving a hole, and the lock goes when the process ends. No path continues past a hole. Sound.
- **The per-thread refault guard.** It fixes the loop, but the slot survives restore and later scopes, which leads to P2-5.
- **Refusing `make_read_only` and unmap inside a scope.**
  - `prepare_publication`: the scope closes at the D2 hook first (`writer.h:262–276` against MAP-96 at lines 584–586). Unaffected.
  - MAP-86 seal refresh: Shared asks for it when it takes the writer's lock, before the commit begins (mapped REQUIREMENTS line 292). `admit`'s `make_read_only` (`segment_files.h:577–580`) runs before a segment can have joined a scope. `frozen_replay.h:253` makes a clone read-only before `Space::admit`. Unaffected.
  - Shared's `drop_candidate` unmaps the whole candidate Space (`space_.reset()`) on the preparation retry, on rollback, and on destruction. Nothing in the text closes the scope first: P2-6.
- **The `failed` commit state and destroy or release restoring.** Shared's `drop_candidate` calls `abort()` whenever the commit is unpublished and the publication has not moved, and `~Commit` calls `abandon()`. With `failed` still abandonable (lines 734–737), restore runs before `lease_.reset()` on every path I read. Sound.
- **D9's refusal.** The text assigns it to MAP-96, but gyldan-mapped sees no write calls (P3-6). Explicit abandon from another thread is refused while destruction from another thread is allowed (P3-7).

**Architectural classification:** none. Each new finding is fixed by a sentence in a clause revision 4 added.

## 0. Evidence base

| Evidence | Source |
|---|---|
| The diff from revision 3 to revision 4 (550 lines), checked against the revision 4 text at lines 136–188, 408–432, 468–480, 574–612 and 904–911. | `SparseSegments-r3-to-r4.diff`; the amendment itself |
| Shared's `drop_candidate()` is noexcept: abort, then reset `writer_`, `backend_`, `base_`, `space_`. `restore()` uses it on the preparation retry. `~Writer` calls it. | gyldan-shared `6c513ed:include/gyldan/shared/native_store.h`, lines 244–257, 339–371, 406–417 |
| Generations `CommitData` is shared and kept by the Writer (`active_ = data`). `~Commit` calls `abandon()`. | gyldan-generations `913d38b:include/gyldan/generations/writer.h`, lines 102–110, 313–330 |
| `admit` makes a segment read-only when it finds a fresh seal, before admission completes. | gyldan-mapped `ae3bbfe:include/gyldan/mapped/segment_files.h`, lines 566–590 |
| MAP-86: Shared asks for seal refresh when it takes the writer's lock. | gyldan-mapped `ae3bbfe:dev-docs/REQUIREMENTS.md`, lines 286–292 |
| The space of an abandoned commit is reused (GEN-64, GEN-95), so the next commit stores to the same addresses. | gyldan-generations REQUIREMENTS, lines 405–406; amendment lines 606–607 |
| The probe's `g_last_swapped` is likewise never cleared. | gyldan-space-probe `e6489f7:probe.cpp`, lines 407, 461–465 |

## Problem, requirement provenance, and scope

- **The outcome is unchanged:** sparse segments, a shortage is an error rather than the end of the process, and nothing added per page.
- **D9 is a new operator decision.** It narrows core decision 7 and Python decision 8 for write transactions. The operator authorised it in triage, so it is a scope change with authority, not an expansion. The "explicit abandon" clause in D9 was added in drafting; the triage row names only write calls (Triage line 35). That clause is in scope for this review: P3-7.
- **No new mechanisms beyond the outcome.** The separate refault slot restores what the probe had. The rule refusing unmap or read-only inside a scope came from the consistency review's P3-7.
- **No unauthorised dependency or infrastructure change.**
- **Unclear authority:** which member implements D9's refusal (P3-6).

## 1. Findings

### [P2-5] The refault-guard slot is never reset, so the first fault on a restored page counts as a refault (new)

- **Location:** rule 6, lines 474–477 ("Each thread keeps the last page it replaced and how, in its registry entry"), and rule 5, lines 451–453. Nothing clears the slot at restore (FILES-75, lines 194–211; DESIGN restoring, lines 497–501) or when a scope opens (rule 2).
- **Violated invariant:** FILES-74, "That store does not end the process", within the stated limit. The limit at lines 160–164 covers a page that "faults again after its one replacement", not a fresh fault in a later commit.
- **State sequence (full tmpfs; D6 keeps tmpfs sparse):**
  1. A small transaction on thread T writes into page P.
  2. P faults. It is replaced with a private file mapping, then refaults and is replaced with anonymous memory. The slot now holds (P, anonymous).
  3. The publish check fails, the commit is abandoned, and P is restored to shared.
  4. D1 keeps the session usable, and the caller retries the same transaction on T. The space is reused (GEN-64/95), so the first store again lands in P, which faults.
  5. The guard sees "last page P, anonymous" and declines. The process ends.
  - Variant on Linux ext4: the slot holds (P, private), so the retry's first fault goes straight to anonymous memory. It is contained, but by the wrong path.
  - Variant on macOS with `fail_page` re-armed on P: the guard declines, and the test process ends.
- **Impact:** a containable shortage ends the process on the obvious retry path that D1 sets up.
- **Required correction:** clear the thread's slot when a scope opens and when a mapping holding that page is restored. Equivalently: the slot applies only within the scope, and the restore, that recorded it.
- **Closure test:** on a full tmpfs, a one-page transaction fails at P (private, then anonymous), is abandoned and restored, and is retried on the same thread. The retry is contained again, and the process survives.

### [P2-6] Abandonment does not close the scope, so the refusal to unmap inside a scope blocks Shared's noexcept teardown (new)

- **Location:**
  - FILES-74, lines 140–149: unmapping while "in a scope" is refused by name. A scope destroyed on another thread is only marked closed, and its own thread discards it later.
  - MAP-96, lines 579–586: the scope closes only at the publish hook. Destruction on another thread "closes the scope as FILES-74 allows".
  - D2, lines 734–737.
  - Nothing says that abandonment on the owning thread closes the scope, or that a scope marked closed releases its mappings.
- **Violated invariants:** D9, line 909, "Destruction on another thread … still abandons and restores". MAP-96: abandonment works "for whatever reason" and stays `noexcept`.
- **State sequence:**
  1. A write fails, or Shared's preparation retry fires before the publish hook, so the scope is still open.
  2. Shared runs `drop_candidate()`, which is noexcept (`native_store.h:244–257`): `abort()` (abandon and restore), then `space_.reset()`, which unmaps every segment of the candidate Space.
  3. Under the text, those mappings are still in the open scope. If the scope lives with the shared `CommitData` that `Writer::active_` keeps, it outlives the `Commit`. On the D9 path, where Python's garbage collector destroys the transaction on T2, the scope is only marked closed and still holds its mappings.
  4. The unmap is refused by name inside a noexcept function, so `std::terminate` ends the process.
  5. Alternatively, the implementation unmaps anyway, contradicting line 143. The owning thread's later "discard" would then touch mapping objects that have already been destroyed, if scope membership is tracked on the mapping.
- **Impact:** the remediation's own rule turns rollback, the preparation retry and D9's garbage-collector destruction into process termination. This is the stuck-or-terminate class the text set out to remove.
- **Required correction:**
  - Abandonment, including by destruction or release, closes the commit's scope before it returns: on the owning thread it closes it, and on another thread it marks it closed.
  - A scope marked closed no longer counts any mapping as being in a scope. Marking it closed releases its membership atomically.
  - The owning thread's later discard touches only that thread's own registry state and signal mask, never the mappings.
  - Mappings may be unmapped only after that.
- **Closure tests:**
  - In Shared, a failed commit destroyed on a second thread: it is restored, the scope is marked closed, the candidate Space is dropped and unmapped without refusal, the process survives, and the owning thread's next scope opens cleanly.
  - The same with a preparation retry while the scope is open.

### [P3-6] D9's refusal is assigned to MAP-96, but no member that sees write calls is named (new)

- **Location:** MAP-96, lines 579–581, and D9, lines 906–908 ("refused by name (MAP-96)").
- **Gap:** gyldan-mapped sees no `put` or `erase`. Engine code stores through pointers it already holds. The refusal therefore has to sit at the outermost write entry, which is Shared's `Writer` (whose `require_open()` checks only the process today) or core's transaction calls. That point is not named, and neither is the error.
- **Consequence:** an implementation placed only at generations `allocate` or `write` misses stores through pointers already obtained on T1, which are then outside any scope.
- **Remedy:** name the member and clause that refuse (for example Shared's `Writer` entry points and core's transaction calls) and the named error, alongside the clauses D1 lists.
- **Closure test:** the D9 test (lines 647–648) runs at that layer, with a store into an object allocated earlier in the commit.

### [P3-7] Explicit abandon from another thread is refused, while destruction from another thread is allowed (new)

- **Location:** MAP-96, lines 579–580 ("… and an explicit abandon run on the thread that opened the scope"), and D9, lines 906–907. The triage row covers only write calls.
- **Gap:** if the owning thread exits with the transaction still referenced, `rollback()` from any other thread is refused. Only dropping every reference releases the writer lock, and until then other processes' writers wait. Destruction on another thread already does everything an abandon does (restore, then mark the scope closed), so refusing the explicit call gains no safety.
- **Remedy:** allow explicit abandon from any thread, handled exactly as destruction on another thread.
- **Closure test:** begin on T1, T1 exits, `rollback()` on T2 restores, releases the lock, and another process commits.

## 2. Invariant analysis

These attacks failed. They are part of the result.

**Publication safety**
- The D2 hook is still after the descriptor and before `prepare_publication`, and that is where the scope closes. The new refusal to make a mapping read-only therefore never fires on the publish path.
- `failed` refuses publish, and stays abandonable.
- D9 adds no publish path.

**Restore**
- Ending the process when a restore call fails removes the hole: the kernel releases the lock, the private pages vanish, and nothing is published.
- Restore on another thread runs while the owning thread is not storing, because a live call holds a reference.

**Handler**
- The closed flag is one atomic word written by another thread and read in the handler. That is async-signal safe and allocates nothing.
- Consulting every open scope covers nesting.
- `SIG_IGN` and `SIG_DFL` now end the process as they would without Gyldan.

**MAP-86 and `admit`**
- Seal refresh runs when the writer's lock is taken, before any scope.
- `admit` makes a segment read-only before it can join a scope.

**D7**
- Passing `/EHa` through `INTERFACE` options matches engine's existing `/bigobj` precedent.

**Caller table**
- Segments installed by rebuild and repair are written by pwrite copies, so a shortage there is an ordinary I/O error on either route.
- The full-capacity copy is recorded as a D4 cost, not a safety issue.

**D1**
- A failed restore call now ends the process rather than going stale, which is consistent with FILES-75.
- Losing the abort chunk still leaves the session stale.

## 3. Risks and next action

- **Blocking:** P2-5 and P2-6. Each needs one or two sentences in a clause revision 4 added: reset the refault slot, and close the scope at abandonment, with marking closed releasing membership.
- **Non-blocking:** P3-6 and P3-7.
- **Classification:** none of the four is a new architectural root cause, so the two-round cap is not triggered.
- **Next action:** revision 5 with those sentences and the closure tests above.
