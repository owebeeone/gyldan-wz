# Phase 2 live conversion Code review

**NO-GO on `main` for alpha.** Seven P2 findings reproduced on the settled candidate. They concern capture correctness, provider parity, and error propagation. Each has a bounded correction within the existing design. No P0 or P1 finding on this axis.

## Reviewed object and scope

- Workspace `95a133700ba7fc4dc1d7f208c731e1ccfa3aee83`
- GWZ lock blob `e24750d08f59a641e4a2fa18557a4cb253c4f96f`
- Accepted preflight ledger `5c0dde245d3844b0a6bc29c92c102d77bb83b063`

| Changed member | Reviewed commit |
| --- | --- |
| `gyldan-core` | `ffc99b0e10764fef22af283a381b3fba73e22cbf` |
| `gyldan-core-py` | `999f8b416a3f58ce4af5cee0229d4d9094177db1` |
| `gyldan-engine` | `4d20ec1f4d82fa664bdb84c3c6b0f0d7579f725e` |
| `gyldan-python` | `88fe55a1af4fa529d60f10336d81e29ade3d2745` |
| `gyldan-shared-py` | `549e8a27642c3926725dfbc6da5eeec07930cbdf` |
| `gyldan-test-py` | `c8d37f117415a950633aab8c58b74d7c9884107d` |

GWZ reported clean `main` at entry and exit. Every member matched the lock. The frozen Shared stage’s three Python source trees matched the settled member sources, and the staged fixture matched the built fixture by SHA-256. No tracked files changed during review.

The authorized behavior requires converted values before native matching and projection, canonical Python aliases on the owning endpoint, exact stored Python and definition authority, and caller-owned transaction lifecycle. The installed provider probe demonstrated that the existing Shared CPython host can execute stored Python below native matching. The Engine and replay suites demonstrated the existing per-unit journal route. The six changed members are within the implementation plan’s boundaries. Lower libraries and the application served as references. The reviewed gate uses privately published committed fixtures. Public guarded publication, bulk conversion, and COW local migration and merge remain subsequent gates. [Migration contract](E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:782) · [Implementation plan](E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md) · [Phase 2 ledger](E:/projects/limbo/gyldan-wz/dev-docs/IMPLEMENTATION_STATUS.md:346)

## Blocking findings

### P2-1 Reference cursor uses a conversion computed from newer inputs

**Bounded capture reuse defect.** `_evaluate` validates an accepted materialization by path alone, then returns its slots to the capture. `_attach` excludes an already materialized record from its observation checks. In the installed Reference provider, I captured a `minutes == 9` cursor in an explicit transaction while a separate settings record held `offset == 0`. I edited the offset to `9` and directly read the candidate, whose `new.reference(settings)` conversion staged `minutes == 9`. Advancing the old cursor yielded that candidate. Its predicate used an input outside its capture.

Compare the accepted baseline’s bindings, observed inputs, and affected outputs against the cursor capture before reusing its result, including dependencies reached through target references. Reject an incompatible capture before yielding, preserving the newer accepted result. The regression should assert `migration_capture_changed` in the sequence above and also prove reuse when a later edit leaves the captured conversion baseline applicable. [Reference reuse](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:514) · [Reference attachment](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:782) · [Contract §7.1](E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:795)

### P2-2 Reference tracked lens misses the first schema publication

**Bounded invalidation defect.** The Reference graph records concept descriptors as dependencies only when the migration vocabulary is visible in the original capture. I tracked an empty `Run` scan on future field `minutes`, installed the vocabulary, and published the split fixture. `advance` returned `affected=False` with an empty result. A fresh fixed evaluation at the same Version found the expected record.

Record the relevant concept and ancestry dependencies from the original scan regardless of vocabulary installation, or invalidate from a corresponding intervening migration-head change. Cover the sequence from before installation through publication and compare the resulting delta to a fresh evaluation. [Reference graph dependencies](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/queries.py:237) · [Core Py advancement](E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/graph.py:697)

### P2-3 Reference idle cursor refuses an eligible caller transaction

**Bounded ownership parity defect.** I created a cursor over committed lazy records while idle, started an explicit transaction at the unchanged base, and advanced the cursor. Reference raised `migration_capture_changed` before converting. The same sequence on frozen Shared yielded the record with the explicit attempt, base, origin, and logical revision unchanged. Reference always tries `_begin_migration` when the cursor has no bound attempt, and `_begin_migration` rejects any existing transaction.

Bind the previously unowned capture to an eligible same-base active attempt and verify relevant inputs and outputs before attachment. Add cross-provider coverage for unchanged and unrelated-edit controls, preserving the existing changed-base and ended-attempt refusals. [Reference cursor admission](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:450) · [Reference writer admission](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/storage.py:519) · [Native admission](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1359)

### P2-4 Shared opens an implicit writer before runtime attestation

**Bounded admission ordering defect.** I configured the split fixture’s runner to record `backend.transaction_info()` from `runtime_manifest()` and return `{}`. The callback saw a live `migration_read` attempt. The read then raised `migration_runtime_mismatch` and returned the endpoint to idle. The mismatch had already caused a transaction attempt. Reference’s existing regression verifies that a runtime mismatch creates no attempt. The accepted transaction state machine checks the runner before reserving an idle writer.

Attest the saved script runtimes before opening an implicit writer, under the callback mutation guard. Still validate the identity used for execution, and keep rejection atomic when an explicit caller attempt already exists. Add a Shared case covering both runtime and dependency mismatches, including a witness that the endpoint remained idle throughout. [Native read entry](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1541) · [Native attestation](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1407) · [Reference regression](E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_live_migration.py:698) · [Contract §6](E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:716)

### P2-5 Native callback reports the receiving Version as its source capture

**Bounded callback metadata defect.** A recording runner observed `old.duration_seconds == 125` and `source_schema.anchor` equal to the prepublication Version. Its `source_capture.version` equaled the postpublication receiving Version. Engine constructs the old proxy from the detached source but populates the exposed `source_capture` using `context.capture`. Reference exposes the actual receiving source ancestry used to read `old`.

Populate `source_capture` from the causal source used by the old proxy. Keep receiving endpoint and attempt identity in their dedicated fields. Qualify root and inherited overlay captures, including an overlay where the actual source combines the overlay’s own layer with an earlier parent coordinate. [Native invocation assembly](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1433) · [Reference invocation source](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:595) · [Invocation contract](E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:432)

### P2-6 Native target validation discards structured failure evidence

**Bounded error translation defect.** With the installed split fixture, I configured a runner that wrote `whole_minutes` and returned without writing required `remaining_seconds`. The read failed atomically and returned to idle, but raised plain `NotAcceptable("invalid_migration_result")`. The caller received no `MigrationFailed`, migration UUID, record UUID, validation phase, or offending property. `require_success` collapses the blocking trial row to a generic `ValueError`. Reference preserves the row context.

Carry the blocking validation row across the native error boundary and expose the required `MigrationFailed` fields. Keep the original cause when one exists. Add Shared coverage for a missing required slot and a validator refusal through the normal read path, with assertions on context and prior transaction state. [Native result handling](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_read.h:28) · [Reference result handling](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:616) · [Error contract](E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:1047)

### P2-7 Native outward lens drops a named migration failure

**Bounded failure propagation defect.** I configured the Shared split runner to raise `NotAcceptable("invalid_migration")`. A direct record read propagated `invalid_migration`. An outward lens using `Follow(Ids((record,)), (Step("related"),))` returned an empty selection. Core graph’s `ValueError` switch omits `invalid_migration` and treats it as absent. The Core Py fallback test already requires propagation for this reason.

Keep migration failures fail-closed in native relationship lookup while preserving ordinary missing relationships. Extend the native counterpart to cover `invalid_migration` and check that direct, predicate, and outward paths agree on the named failure and transaction cleanup. [Native relationship lookup](E:/projects/limbo/gyldan-wz/gyldan-core/include/gyldan/core/graph.h:407) · [Core Py regression](E:/projects/limbo/gyldan-wz/gyldan-core-py/tests/test_graph_migration.py)

## Nonblocking finding

### P3-1 Unknown attribute inspection now reaches closed storage

**Bounded ordinary Python behavior regression.** On an ordinary Reference-generated object, `hasattr(item, "unrecognized")` returned `False` while the storage was open and raised `NotAllowed("storage_closed")` after it closed. Phase 2 routes previously unknown attributes through provider reads. Before Phase 2, ordinary Python missing-attribute lookup never consulted storage. Preserve `AttributeError` for unknown attributes once the owner storage has closed, and cover the case alongside the existing behavior for actual field access and live migration rebinding. [Generated dispatch](E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:49)

## Verification

The installed Shared selections passed **17 tests with 1 skip**, including forced journal rebuild. The combined Reference, Core Py, and Python object suites passed **358 tests with 1 skip**. Engine passed **9/9**, Memory **2/2**, and Core **54 unit tests plus 4/4 CTest selections**. The first combined Python invocation reached 267 passes before pytest failed to create my scratch `--basetemp` because its parent directory was absent. The corrected full run passed. The independent counterexamples above used the frozen Shared stage and the private split fixtures from `test_migration_live_binding.py` and `test_live_migration.py`.

Commands from the GWZ workspace root in Git Bash:

```bash
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz status
gwz forall -- git rev-parse HEAD

suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-phase2-settled"
mkdir -p .gwz/review-code-phase2
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw "$stage")"
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  --basetemp .gwz/review-code-phase2/standard \
  gyldan-shared-py/tests/test_migration_live_binding.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph

export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
"$suite_root/round5-test-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  --basetemp .gwz/review-code-phase2/combined \
  gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests

ctest_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe"
"$ctest_path" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure \
  -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"
"$ctest_path" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure \
  -R "^memory[.]database$|Memory[.]SourceRules"
gyldan-core/build/r1-011-Windows/tests/Debug/core_tests.exe
"$ctest_path" --test-dir gyldan-core/build/r1-011-Windows -C Debug --output-on-failure \
  -R "^(MigrationEncoding|MigrationCallbacks)[.]|SourceRules"
```
