# Phase 2 State review — NO-GO

Target `main` for GyldanDB alpha. A live read can silently replace a committed overlay edit. The native provider also opens a writer before rejecting a known runtime mismatch. Both defects are in the Phase 2 live path and block guarded publication.

## Settled candidate

Root `95a133700ba7fc4dc1d7f208c731e1ccfa3aee83`, lock blob `e24750d08f59a641e4a2fa18557a4cb253c4f96f`, compared with accepted preflight ledger `5c0dde245d3844b0a6bc29c92c102d77bb83b063`. GWZ reported a clean `main` at the start and end. The other member coordinates match the candidate lock.

| Changed member | Candidate commit |
| --- | --- |
| Core | `ffc99b0e10764fef22af283a381b3fba73e22cbf` |
| Core Py | `999f8b416a3f58ce4af5cee0229d4d9094177db1` |
| Engine | `4d20ec1f4d82fa664bdb84c3c6b0f0d7579f725e` |
| Python | `88fe55a1af4fa529d60f10336d81e29ade3d2745` |
| Shared Py | `549e8a27642c3926725dfbc6da5eeec07930cbdf` |
| Test Py | `c8d37f117415a950633aab8c58b74d7c9884107d` |

## Findings

### P0-1 — A read durably overwrites an overlay’s committed target edit

**Reproduction.** Materialize and commit a parent split with `whole_minutes=2`. Create an overlay and read the inherited `2` with no transaction. In an ordinary overlay transaction, set `whole_minutes=99` and commit. The next overlay read invokes the converter and returns `2` inside a fresh `migration_read` attempt. Commit that read-only attempt and clear the overlay’s runner. The overlay still reads `2`. I reproduced the complete sequence in frozen Shared Py and the Reference provider. Each run committed the application edit before the read and committed the replacement afterward.

**Root cause.** The setter first checks the record’s inherited current epoch, which correctly requires no conversion. It then writes the target value locally. When the next read walks the ancestry, any relevant local slot terminates the search before the parent’s applied receipt. The classifier has lost the distinction between a pre-cutover override and an ordinary edit accepted under the current target schema. The same defect affects a local tombstone and can overwrite other fields in the converter’s patch. The approved plan explicitly says target-epoch local edits override inherited or virtual output and removals must stay removed. [Engine epoch selection](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_resolution.h:175) · [Engine mutation](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:2396) · [Reference epoch selection](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:246) · [Approved plan](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:570)

**Correction and closure.** Determine local slot epoch from durable receiving-layer provenance and the inherited epoch visible when the mutation was accepted. Preserve conversion of genuinely old local inputs. Add matching Native and Reference regressions for an assignment and a removal after inherited materialization. Verify that reads and queries stay idle, the converter stays uncalled, and reopen/replay retain the assignment or tombstone while the record’s untouched fields continue inheritance. Keep the old local override as a control. **Bounded provenance defect.** The existing per-unit history and captured ancestry provide a route to distinguish the cases. A new persistent receipt kind or public lifecycle would change the frozen contract and needs separate review.

### P2-1 — Native runtime mismatch reserves and begins an implicit writer

**Reproduction.** Use the split fixture on an idle Shared endpoint. Replace its configured runner’s `runtime_manifest` with a callback that records the endpoint’s `transaction_info()` and returns `{}`. Read the old record. It raises `migration_runtime_mismatch` and ends idle, but the callback observed a fresh `MIGRATION_READ` attempt with logical revision zero. No converter ran. The checked-in Reference regression verifies the opposite admission rule, including an unchanged attempt ledger.

**Root cause.** Engine checks that a runner exists and binds the migration attempt before verifying its runtime and dependency identity. For an idle read, binding reserves the writer and calls `journal.begin`. The failed callback causes rollback after those lifecycle effects have already occurred. This violates §6’s pre-admission check and unnecessarily contends for the unit writer on a refusal that can be established while idle. [Engine admission](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1547) · [Engine runtime check](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1407) · [Reference regression](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_live_migration.py:698) · [Contract §6](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:716)

**Correction and closure.** Attest the configured runner against the known applicable path before opening a new writer. Keep callback guards, exact-base rechecks on admission, and validation for any dependency discovered during conversion. Test malformed and valid-but-different manifests in the installed native provider. Verify the callback sees no transaction, no attempt or journal `BEGIN` is created, and a caller-owned transaction remains active on refusal. **Bounded admission-order defect.**

## Scope and evidence

The approved outcome requires durable application slot writes and a local receipt in the existing caller transaction. The candidate demonstrably uses the existing Engine transaction, Shared writer, and ordinary journal replay routes. The lock comparison shows no changes to Query, Validator, lower storage members, or the application repository. I found no basis for changing them to fix either defect.

The Engine selection passed **9/9**, the focused Reference and Python selection passed **42**, and the frozen Shared selection passed **17 with 1 skip**. Those tests cover caller ownership and adoption, rollback, fixed views, stale cursors, real Python query and lens evaluation, session close while a callback is parked, and root recovery of committed conversion values and receipts without Python.

A separate frozen Shared overlay probe passed. A host-controlled result of `20` rolled back. A subsequent `35` committed in the child while the parent was still lazy. The child retained `35` after the host value changed to `60` and after a parent assignment and tombstone. Its untouched title inherited. After removing only the child’s derived working files, rebuild restored the child’s value and exact receipt without a runner. This verifies ordinary conversion ownership and replay independently of P0-1. The fixture stores one exact root edge. Guarded publication, cross-process reservations, bulk conversion, and COW local publication and merge remain later gates.

## Commands

All commands ran from the workspace root in Git Bash. The review left tracked files untouched. The three additional probes are in the ignored `.gwz` directory.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
git diff --name-status 5c0dde245d3844b0a6bc29c92c102d77bb83b063..HEAD
git diff 5c0dde245d3844b0a6bc29c92c102d77bb83b063..HEAD -- gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD

cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows \
  -C Release --output-on-failure \
  -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"

export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -xq -p no:cacheprovider gyldan-test-py/tests/test_live_migration.py \
  gyldan-test-py/tests/test_migration_preflight.py gyldan-python/tests/test_live_migration_objects.py
PYTHONPATH="$PYTHONPATH;$(cygpath -aw gyldan-test-py/tests)" \
  gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -xq -p no:cacheprovider .gwz/live-phase2-state-overlay-reference.py

stage=gyldan-shared-py/build/native/migration-live-phase2-settled
native_python=gyldan-shared-py/build/native/migration-preflight-env/Scripts/python.exe
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export PYTHONPATH="$(cygpath -aw "$stage")"
"$native_python" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_live_binding.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph

export PYTHONPATH="$PYTHONPATH;$(cygpath -aw gyldan-shared-py/tests)"
"$native_python" -m pytest -q -p no:cacheprovider .gwz/live-phase2-state-overlay-native.py
"$native_python" -m pytest -xq -p no:cacheprovider \
  .gwz/live-phase2-state-overlay-native.py::test_post_conversion_overlay_edit
"$native_python" -m pytest -xq -p no:cacheprovider .gwz/live-phase2-state-overlay-replay.py
```
