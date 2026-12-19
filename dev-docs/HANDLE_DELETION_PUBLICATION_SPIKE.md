# Structural publication and drain feasibility

Target `main` for GyldanDB alpha. Source baseline is workspace `aead39b`.
This design experiment refines [steps 0–5](HANDLE_DELETION_IMPLEMENTATION_PLAN.md)
within the [accepted contract](HANDLE_DELETION_DESIGN.md). It adds a model
and test plan only. Production components, dependencies and data remain
untouched. No destructive operation is part of this milestone.

**Recommendation.** Share one structural admission protocol between birth
and merge. Start it before taking writers, enforce it at both journal staging
methods and check it independently during adoption. A commit callback alone
cannot cover these paths.

## Evidence and proposed boundaries

| Path | Evidence | Consequence |
| --- | --- | --- |
| Birth | Engine [database.h](../gyldan-engine/include/gyldan/engine/database.h#L4122) reserves the owner and selected live overlay nodes. [NativeFactory](../gyldan-shared/include/gyldan/shared/native_factory.h#L611) takes writers. Engine allocates the attempt at 4170, makes child storage at 4217 and records the birth in the parent at 4221. | Writer reservations omit frozen captures. Compute dependencies from every link and its full capture graph. Treat the child as the new identity, the parent as publisher. Register before making child storage. |
| Merge | [Engine](../gyldan-engine/include/gyldan/engine/database.h#L4471) takes source and destination writers, then optional migration ancestors. At 4657–4663 the destination journals both versions. | Enter before either writer. Include both graphs and validate the selected destination even for a secondary parent. Keep migration reservations distinct from the evidence set. |
| Staging | [JournalRouter](../gyldan-shared/include/gyldan/shared/journal_router.h#L145) forwards single and batch records. [Journal writer](../gyldan-journal/include/gyldan/journal/writer.h#L210) can flush during staging. Router's durable observer runs afterwards. | Validate the structural header and proof before forwarding any part of either call. Reject an ordinary attempt containing a structural record, including one late in a batch. |
| Recovery | [Replay planner](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L364) validates changes, inserts adoptions and follows captures and extra coordinates. [Checkpoint adoption](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L206) can satisfy dependencies without replaying the birth. | Load Main evidence first. Validate before either adoption path or following a retired birth. A normal target-driven replay plan alone cannot prove absence of incoming dependencies from unopened journals. |

## First milestone

1. **Classify and reserve.** Engine proposes dependency UUIDs from captures
   and recovery coordinates. Compare against replay's traversal at lines
   164–204 and 405–417, including frozen layers and zero-change births.
   Prove ordinary Begin records only reference already covered relationships
   before exempting them. Check root/bootstrap, migration and close separately.
   Close of Main shares lifecycle serialization. Keep ordinary writes free
   of the structural gate. Refuse unclassified evidence.
2. **Register.** Under shared catalog capture authority acquire structural
   authority, ordered UUID gates, then required writers without waiting.
   Revalidate the candidate after acquisition. Drop and retry on a changed
   set or busy writer. Separate UUID allocation from the existing
   [LifecycleAttempt](../gyldan-engine/include/gyldan/engine/database.h#L926)
   constructor as needed so only one attempt is used. Protect the Main
   registration for the exact publisher, attempt and dependencies. A failed
   or uncertain registration permits no child preparation or dependency append.
   Release short gates once pending evidence is durable. Keep publisher
   exclusion through its outcome.
3. **Stage and resolve.** Bind a non-transferable proof to the publisher
   writer and exact attempt. Recheck the final graph against the registration.
   For a Main publisher use the same Main authority, with separate sequential
   registration, publication and resolution transactions. Avoid recursively
   opening a writer or overwriting the router's per-unit
   [recovery slot](../gyldan-shared/include/gyldan/shared/journal_router.h#L291).
   If resolution needs fresh short gates, leave the intent pending, release
   writers and reacquire in order. Reread the exact attempt under authority.
4. **Recover.** Stabilize the pinned publisher journal, even when unopened.
   A readable commit alone cannot clear pending evidence. Protect the commit
   and make its edge visible at that frontier before clearing. For absence
   or abort, exclude late commits and reject reuse of the closed attempt.
   Retain durable resolution evidence for replay. Leave uncertainty pending.
   A missing or mismatched registration for a new-format structural outcome
   blocks adoption. Coordinate converted historical evidence with step 8.
5. **Demonstrate drain independently.** Use a fixture marker and a
   non-destructive exclusive lock probe. Remove the target from the strong
   [unit registry](../gyldan-shared/include/gyldan/shared/native_factory.h#L103).
   Track leases through [view guards](../gyldan-engine/include/gyldan/engine/database.h#L1798),
   snapshots, retained writers and native tasks. The [seal worker](../gyldan-shared/include/gyldan/shared/seal_executor.h#L163)
   unlocks around execution and later uses its iterator. Let the worker
   remove a running task after return. Settle writer outcomes before
   suppressing derived retries. Continue serving other units.

## Evidence to advance

Run `python3 -B dev-docs/handle-deletion/check_protocol.py` from the workspace.
The [in-memory model](handle-deletion/check_protocol.py) explores one publisher,
one candidate incoming edge, one target and one retained mapping. The baseline
reaches 35 states, including successful publication and successful exclusive
access. No state combines retirement with a protected dependency or exclusive
access with a live mapping. Each weakened rule produces a short failing trace.

| Weak rule | Counterexample to reproduce in native fixtures |
| --- | --- |
| Clear while publisher lives | Register, clear absent, append, protect, retire. |
| Treat readable tail as absent | Append under intent, kill publisher, discard evidence, recover and protect the commit, retire. |
| Clear before projection catches up | Protect the commit, resolve while the index is stale, retire. |
| Use wrapper lifetime | Retire, close wrapper, obtain exclusive access while a mapping survives. |

The model assumes atomic registration and retirement, abstract writer
exclusion and correct dependency extraction. It cannot prove lock ordering,
filesystem durability, liveness or the native implementation.

For the production milestone, extend Shared's [process harness](../gyldan-shared/tests/native_process_test.py),
[fault tests](../gyldan-shared/tests/native_fault_test.cpp) and
[replay planner tests](../gyldan-shared/tests/native_replay_plan_test.cpp).
Use [existing observers](../gyldan-shared/include/gyldan/shared/types.h#L204)
where possible. Add deterministic pauses at registration protection,
child preparation, readable commit before sync, protected commit before
resolution and resolution before derived refresh. Repeat for Main and
non-Main publishers, birth and merge where applicable. Force sync failure,
tail loss, absent and mismatched attempts, busy writers and a dormant sibling.
Require equivalent decisions on checkpoint and journal-only recovery.

In parallel exercise two processes, same-process sessions, cancelled native
reads, inherited snapshots, idle caches and queued, running and failing seals
using the [executor fixtures](../gyldan-shared/tests/seal_executor_test.cpp).
Require exclusive access only after the last owner exits and unrelated commits
throughout. Keep destructive work gated on the remaining plan checks.

**Open engineering questions.** Demonstrate Main control records interleaved
with ordinary publication without disturbing recovery marks or model history.
Prove the fast path for ordinary records cannot add a previously uncovered
dependency. Verify native resource destruction order on each qualified platform.
These are implementation gates. The bounded experiment does not close them.
