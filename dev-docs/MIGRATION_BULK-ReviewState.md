# Migration Phase 4 bulk conversion — State-axis review

**Review object** — Phase 4 explicit bulk migration on `main` for GyldanDB alpha, root `cb471af1d92ecffcbaf95beccede88dc9962361e`.  
**Baseline** — Workspace `ed08d92d9069f1bf4c2aed66a39dec82ff9a8119`. The baseline and candidate member mappings are in their committed GWZ locks.  
**Date** — 2026-11-25.  
**Axis** — Independent, peer-blind State and Recovery review.

**Verdict: NO-GO.** One P2 blocking recovery defect. The correction fits the existing commit and known-noncommit handling and does not require an architectural change. I pre-commit to GO on P2-1 closure as specified below.

## 0. Evidence base

The committed lock and working lock both had blob `f11fd56a4210dd256ed2d93ff71fd676e12154de`. The clean start and finish reported the following tuple.

| Role | Member | HEAD |
| --- | --- | --- |
| Core | gyldan-core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| Engine | gyldan-engine | `e9d805deed5b0fa901e26709ef38b8548d5a02ca` |
| Shared | gyldan-shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| Core Py | gyldan-core-py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| Reference | gyldan-test-py | `f66c867ac3133c06f7b8985c524c201bc0296e8d` |
| Python | gyldan-python | `34a34980ed031b3048bd356778105a51ec6cb5fc` |
| Shared Py | gyldan-shared-py | `719fc6bd1815b41b2e33be314adab3230aaeb826` |

All commands were run in Git Bash from `/e/projects/limbo/gyldan-wz`. I read the workspace instructions, the review-loop skill and canonical template, the bulk and failure clauses in migration contract §§4–7 and the implementation plan, and the Phase 4 status. This workspace has no `CurrentProgramCheckpoint.md`, `AgentProcessRules.md`, or `GwzProcessOptimization.md` in `dev-docs`.

```bash
gwz status
gwz status --porcelain
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
git hash-object gwz.conf/gwz.lock.yml
gwz forall -- git log -1 --format=%H
git diff --check ed08d92d9069f1bf4c2aed66a39dec82ff9a8119..HEAD
```

GWZ reported `main` without changes. The porcelain status and diff check produced no output. I inspected the committed member diffs from their baseline lock entries and line-numbered sources for attachment, failure handling, commit and replay.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-bulk-verified"
native_module="$(find "$stage/gyldan_shared" -maxdepth 1 -name '_native*.pyd' -type f -print -quit)"
printf '%s  %s\n' ec7cc4cb972d158c60623b8e3010353f4f06bb1044d14123eec313b0f630da74 "$native_module" 8d91bb226337046604e5a12fe621fd1378dadd04ba2dd9275919fffe7c84e66f "$stage/shared_py_fixture.exe" | sha256sum -c
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
shared_tests=gyldan-shared-py/tests
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$shared_tests/test_migration_bulk_integration.py"
```

Both installed hashes matched. The installed Shared bulk test passed in **225.69 seconds**. I independently byte-compared 62 tracked package files against the installed four package trees using `cmp "$member/$path" "$stage/${path#src/}"` for the output of `git -C "$member" ls-files "src/$package"`. Core Py matched 23 files, Python 14, Reference 15 and Shared Py 10.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k bulk
```

The Reference bulk test reported **1 passed, 46 deselected in 1.20 seconds**. I also ran a Reference probe with the same environment and `"$source_python" -`. Using `_world`, `_settings`, `_assess`, `_split_proposal` and `_stage` from the Reference publication test, it published the split, reopened root without a runner, began an attempt, staged an unrelated settings edit, and invoked `reopened.run_migrations(subject)`. The probe passed. The call raised `migration_runner_unavailable`, the attempt and settings edit remained, both receipts were absent, fixed input values remained 125 and 187, and rollback restored the pre-attempt settings and Version.

## Problem, requirement provenance, and scope

The operator authorized selecting a concept and its descendants in one caller capture, applying record-local migrations atomically to its existing transaction, and returning the number newly attached. The approved plan requires a later-record refusal to leave the earlier application and unrelated edits intact, then requires ordinary commit/rollback/reopen/replay and attempt outcome semantics. Migration contract §§4–7 fixes the ownership and failure boundaries. The Phase 2 operator acceptance limits converter record data to the record being migrated and leaves cross-record enforcement outside the gate. Fixed views, stable record/concept IDs and previously committed history remain part of the supported contract. The target is `main` for alpha with the workspace's alpha compatibility rule.

The six changed members supply the Core entry, captured Engine implementation, Python API, Reference provider and installed Shared wiring and tests. Native Shared and Memory use the existing Engine assembly. The Journal, storage, validator and recovery dependencies could remain on their pinned interfaces. No separate writer, journal format or installed component is needed. The existing attach route is suitable for ordinary batch staging and successful recovery. P2-1 is reachable through that route with only an authorized record-local field split and a later valid edit in the same attempt. The failing commit path was present in the baseline, and the new bulk entry exposes it to the same supported workflow. A localized adjustment at the Engine commit boundary can preserve the existing Shared protocol.

## 1. Findings

### [P2-1] Commit-time receipt staging skips the known-noncommit recovery protocol

**Location and invariant.** `gyldan-engine/include/gyldan/engine/database.h:1165,1208–1214,1291–1311`. Contract §6 at line 751 requires the existing `StagingIOError` and handle/attempt outcome protocol on commit-stage I/O. Same-session recovery from a definite append failure uses the affected unit's existing repair slot and the exact failed attempt. The root cause is the generic pre-change commit catch, which assumes the preceding work cannot stage Journal writes even though receipt finalization can. **Classification** — localized Engine error handling, non-architectural.

**Reproduction by source trace.**

1. Publish a record-local field split, open a caller transaction, and successfully run bulk conversion. Still inside that transaction, make a valid edit to a converted output. If the edit differs from the conversion output, the receipt's committed writes digest must change.
2. Make the receipt digest batch large enough to trigger a journal records append, then inject a definite append I/O failure after the application edits have staged and immediately before caller commit. A set of 1,025 changed digest slots supplies more than a 64 KiB buffer even before record framing. The existing `FaultOperations::fail_append` in `gyldan-shared/tests/native_fault_test.cpp:111–139` can inject a partial append. The default buffer is in `gyldan-journal/include/gyldan/journal/types.h:337–339`.
3. Caller commit executes `finalize_receipts` before assigning `change`. It attaches the digest edits through `Txn::accept` and `journal_.add_batch`. The native writer stops on the partial append. The Shared adapter records a staging failure and the router remembers that failed adapter for this attempt. The Engine then enters its `!change` catch, rolls back and releases the transaction. It exits that branch without setting the error's handle/attempt context or scheduling the stopped journal's repair.
4. The same storage session's next `start_transaction` reaches `recover_if_needed` with no scheduled repair. It then reaches the router's `begin_opened`, which refuses because its previous adapter remains failed. The installed bridge emits the underlying `OSError` without a typed attempt because the journal error lacks context. The Python object facade classifies the plain `OSError` as stale. Neither symptom is the expected typed definite staging failure and recoverable local writer state.

The chain is visible in `transaction.h:304–340`, `gyldan-journal/include/gyldan/journal/writer.h:269–291`, `gyldan-shared/include/gyldan/shared/journal_adapter.h:262–298`, `journal_router.h:105–114,242–261,275–286`, `database.h:695–728,1087–1098,1165–1172,1208–1214`, `gyldan-shared-py/native/module.cpp:275–327`, and `gyldan-python/src/gyldan/objects.py:982–991`. The regular mutation path already sets the context, records the outcome and schedules repair via `rollback_only` at `database.h:879–906,2338–2358`. The installed successful bulk and replay test does not inject this fault. The counterexample here is a source-traced state sequence.

**Impact.** The failed attempt is noncommitted. An otherwise recoverable staging failure leaves the unit unable to start a fresh writer in the same Shared session and the application loses the typed attempt error needed to distinguish the local failure. This is a recovery and diagnosability defect. The trace does not imply partial durable values.

**Required correction and closure.** Route definite staging failures from receipt finalization through the existing classification before the generic pre-publication release. Keep the original cause and attach the exact attempt/unit and known-noncommit outcome. Ensure the unit follows the standard failed-attempt acknowledgment and schedules native repair while preserving unrelated unit writers. Inject the fault at receipt finalization after a public bulk conversion and target edit. Assert the original context and classified error, successful same-session writer retry after acknowledgment, unchanged prior history, and journal-only replay with no values or receipts from the failed attempt. A small test buffer or a journal test double can target the exact stage, with a native fault witness to verify actual Shared router repair. An installed Python test should exercise the resulting typed boundary if the fixture exposes the fault.

## 2. Invariant analysis

- **Caller identity and reentry.** Engine `run_migrations` starts with `transaction()`, captures its pending view and asserts the same attempt. It never calls the implicit enlistment path. `Session::check(true)` protects native mutation and the Python facade and native dispatcher reject bulk reentry before mutation. The installed test observed one attempt across converter invocations and refused reentry through all three Python entry paths. [Engine entry](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:2677) · [Installed witness](E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_bulk_integration.py:47)
- **Detached evaluation and preservation.** Engine uses one captured selection and converter, with all accepted patches, receipts and baseline bookkeeping assembled before one `Txn::attach_migration_batch`. Journal admission precedes pending-state installation. Reference prepares a detached collection and replaces its transaction once. Late converter/validation failure attached no candidate receipts and preserved the earlier materialization and unrelated edit. Both provider witnesses returned the expected retry count and zero on rerun. No new committed Version or transaction lifecycle action was taken by a successful run. [Engine attachment](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1649) · [Reference attachment](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:1080)
- **Missing runner and no-op routes.** Native path evaluation reports `migration_runner_unavailable` before attachment when a Python evaluator is needed. The Reference probe confirmed the matching error and preserved state. The installed witness got zero with the runner removed after all selected records were current. These cases do not introduce a hidden begin/end, receipt or Version. [Engine trial failures](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_read.h:32)
- **Rollback and successful recovery.** The installed witness passed rollback of the complete first transaction, new attempt and new receipt identities on retry, preservation of the derived concept ID and original fixed values, exact committed receipt/value reopening with a read-only provider, and journal-only recovery after forced working-set displacement. Recovery found no discarded receipt instances and ran with the converter's external permit switched to failure. Engine replay applies resolved commits with the recorded record/receipt identities and writes. [Recovery witness](E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_bulk_integration.py:124) · [Engine replay](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:4197)
- **Durability and I/O.** An append failure while attaching the initial bulk batch follows the existing `mutate_in` and `rollback_only` flow. Ordinary commit publication still uses the existing attempt outcome and recovery machinery. The separate digest-write failure during commit is P2-1. The native partial-append and post-durability fault suite is listed as passed by the Phase 4 author, and its staging witness injects a normal property write. The independent installed run covers successful durable recovery. [Native fault witness](E:/projects/limbo/gyldan-wz/gyldan-shared/tests/native_fault_test.cpp:710)

## 3. Risks and next action

Remediate P2-1 before accepting this checkpoint for `main` / alpha and verify the original commit-stage counterexample. Cross-record converter reads remain in the operator's documented unsupported scope. COW local-migration and per-hop merge qualification and final platform qualification remain subsequent work. The review used existing binaries and source inspection and made no tracked changes.
