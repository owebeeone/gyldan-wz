# Phase 2 State re-review — NO-GO

Target `main` for GyldanDB alpha. Shared can durably convert a record using a parent layer newer than the stored source binding. Reference commits receipts that its standard keyed-store API cannot find. Both round-one State findings closed. The two new findings are bounded application correctness defects.

## Settled candidate

Workspace root `ef932e88a2f011b75a9f2f4f7bdd8cbb96cdab87`, lock blob `9aa5ce4919e97ffc890e35f51d3106826fc0453c`. I compared it with the prior live candidate `95a133700ba7fc4dc1d7f208c731e1ccfa3aee83` and lock blob `e24750d08f59a641e4a2fa18557a4cb253c4f96f`, and with accepted preflight ledger `5c0dde245d3844b0a6bc29c92c102d77bb83b063` and lock blob `aeeb01ebd42e6cfaa0d13d8096f01c26b222de9b`. GWZ reported a clean `main` before and after. The six changed member heads matched the settled lock.

| Member | Candidate commit |
| --- | --- |
| Core | `70db1d9112ba946407091efee45b54d0d541de14` |
| Core Py | `ed7800d0dced0cc1051f81c10f5515515a17c506` |
| Engine | `d0839c3d87c484c7adaf2cec6608eca9926406cb` |
| Python | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` |
| Shared Py | `4cb526b70152158d19d57108728611946f4d8d4c` |
| Test Py | `25a037a451affc1d90815128468474a15244ff8c` |

## Round-one closure

I acted as the replacement State reviewer and reran both original counterexamples.

| Finding | Actual closure evidence | Verdict |
| --- | --- | --- |
| State P0-1 | The copied Shared and Reference assignment probes returned the locally committed `99` on the next read, stayed idle, and preserved the callback count. The checked-in Shared case kept a target assignment and a tombstone effective during direct reads, query, ordinary read-only reopen, and forced child working-set rebuild. The overlay transaction remained idle and an untouched title followed the parent. The older overlay control read its committed pre-cutover value `245` through the exact recorded overlay source Version, converted to `4`, and rolled back. Reference's assignment and removal cross-product covered overlays born before and after cutover, retained reads, a later parent write, and ordinary reopen. | Closed |
| State P2-1 | The copied native `{}` witness observed exactly one idle callback. In the checked-in Shared case, malformed manifest, valid runtime difference, and valid dependency difference each observed only idle state on an idle read. The journal bytes stayed identical, the committed Version and converter call count stayed unchanged, and the refusal raised its expected name. With a caller transaction active, all three refusals preserved its exact transaction state and journal bytes, and its ordinary edit committed. The guard rejected a callback's attempt to start a transaction. The Reference witness preserved the complete attempt ledger, callback view, and active caller identity for the same three cases. | Closed |

## New findings

### P0-2 — A late nested overlay commits conversion output from the wrong parent Version

**Reproduction.** Make an overlay before the root's split and give it a local dependency title of `parent before cutover`. Publish the split, then change the dependency's title to `parent after cutover` in the same overlay, leaving the primary record lazy. Create a nested overlay and read the primary in it. A recording runner reads `old.reference(dependency).get("title")` and sets `whole_minutes` to `99` only when it sees the post-cutover value. Shared observed `parent after cutover`, staged `99`, and reopened at `99` without a runner. The expected source, staged value, and reopened value were `parent before cutover`, `2`, and `2`. The child committed the receipt and writes in its own transaction while both ancestors remained idle. The corresponding Reference control used the pre-cutover source, committed `2`, and still inherited the dependency's later title during ordinary current reads.

A second reproduction used a record under a derived concept defined only in that pre-cutover intermediate overlay. A post-cutover child with a configured runner raised `SchemaChanged` on the direct read in Shared. Reference converted the same shape and preserved the derived concept and exact parent portion of the invocation's source Version. [Native durable witness](/E:/projects/limbo/gyldan-wz/.gwz/liver2-state/test_nested_birth_durable.py:66) · [Native pair of witnesses](/E:/projects/limbo/gyldan-wz/.gwz/liver2-state/test_nested_birth_native.py:12) · [Reference controls](/E:/projects/limbo/gyldan-wz/.gwz/liver2-state/test_nested_birth_reference.py:8)

**Root cause and invariant.** Native `receiving_step` looks up the exact receiving handle, so a post-cutover receiver with no binding selects the publisher graph and anchor. `receiving_source` then fills the omitted intervening ancestor layers using their current frontier. The intermediate overlay already has the correct source and target snapshots in the stored transition. This applies the wrong graph for the child-only derived class and admits post-cutover ancestor values to an old reference read. The contract requires a derived binding based on the birth view and visible path, and source references resolve in the captured old view. [Engine binding resolution](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_resolution.h:64) · [Engine path selection](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_resolution.h:181) · [Binding contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:164) · [Source reference contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:615)

**Required correction and regression.** Resolve the inherited binding through the receiving handle's captured ancestry and prove its birth/cutover coordinates. Use the assessed ancestor's exact historic suffix for old reads and use consistent snapshot selection for path planning, local receipt lookup/validation, created markers, and replay. Keep the receipt owner and transaction on the receiving handle. Rerun both original reproductions and verify the child-only class, the old-reference value, and the committed value and receipt on reopen and forced child replay. Include a two-edge path with an inherited applied prefix and a local later-epoch edit as a receipt composition control. **Bounded provenance defect.** Existing saved bindings, ordinary birth ancestry, and local receipts supply the needed state.

### P2-2 — Reference receipts use a store key that the ordinary handle cannot resolve

**Reproduction.** Convert a split record in Reference and read the applied receipt through the handle's existing `get_keyed_property("migration_applied", f"{record}/{target}")`. I ran the lookup while staged, after commit, and after reopening. In each case the internal receipt resolver found the exact receipt UUID, while the public keyed-store lookup raised `NotThere("store_property")`. Rollback removed the staged receipt. A retry wrote a fresh receipt which the internal resolver restored on reopen. The corresponding public store lookup passed in the installed Shared replay cases. [Reference witness](/E:/projects/limbo/gyldan-wz/.gwz/liver2-state/test_reference_receipt_store.py:6) · [Shared replay lookup](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_live_binding.py:285)

**Root cause and invariant.** Reference attachment and internal lookup key the local store by the untagged Python string. The ordinary store getter looks up the tagged canonical text key `(4, value)`. The contract places the receipt in the existing handle-local keyed store, so regular Reference inspection must resolve the same committed marker as the migration reader and Shared. [Reference attachment](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:423) · [Reference receipt lookup](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_metadata.py:553) · [Standard store lookup](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/storage.py:472) · [Receipt contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:197)

**Required correction and regression.** Use the ordinary normalized store key for both Reference registration and lookup. Add a staged/rollback/commit/reopen assertion through `get_keyed_property`, including a descendant that cannot see the ancestor's handle-local store entry. Verify converted and created receipts. **Bounded key normalization defect.** Use the existing representation directly for this alpha target.

## State controls and scope

The copied mutable-host Shared case rolled back its first result of `20` and committed the retry at `35` while the parent was lazy. It retained `35` when the host result changed to `60` and the parent later assigned and removed the target field. Its untouched title followed the parent. Forced child working-set rebuild restored the accepted value and exact receipt without calling Python. The checked-in Shared forced-root case restored the committed patch and receipt, discarded the rolled-back receipt, and preserved the original fixed source values. Other installed cases exercised live reads, queries, lens projection, caller ownership, and refused/cancelled conversion.

The Reference controls exercised late-step and dependent-record failures with atomic batch cleanup, retention of a prior accepted batch in a caller transaction, and fixed historical reads. A separate two-edge nested-overlay control started one record at a proven inherited prefix then committed a local intermediate edit. It ran only the final edge for that record and the full chain for a still-old record, produced `485` and `187`, and recorded the ordered paths `[B→C]` and `[A→B, B→C]` respectively after rollback and retry.

The required outcome is live conversion with exact stored schema authority, immutable capture, caller-owned writes, and ordinary journal recovery. The installed fixture and Engine/Reference tests demonstrate the supported capture, transaction and recovery routes. Both reported remedies extend those routes locally. The lock changes are limited to the authorized Core, Engine, Core Py, Python, Shared Py, and Test Py members. The lower stores, journals, Query, Validator, and application repositories were reference dependencies. Guarded public publication, bulk conversion, and explicit COW local publication and per-hop merge follow the live gate.

## Exact commands and results

All commands ran from the workspace root in Git Bash. The installed Shared stage was used as settled. Review scripts were copied or added only under ignored `.gwz/liver2-state`. The original combined scratch-and-member pytest invocation stopped during collection due to duplicate registration of the Shared test fixture plugin. The separate commands below were used for results. Two single-case verbose Shared duplicates were started while the full live suite was still running and were still pending when the full run supplied the same evidence.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
git rev-parse 5c0dde245d3844b0a6bc29c92c102d77bb83b063:gwz.conf/gwz.lock.yml 95a133700ba7fc4dc1d7f208c731e1ccfa3aee83:gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD
git diff --name-status 5c0dde245d3844b0a6bc29c92c102d77bb83b063..HEAD
git diff 5c0dde245d3844b0a6bc29c92c102d77bb83b063..HEAD -- gwz.conf/gwz.lock.yml
git diff 95a133700ba7fc4dc1d7f208c731e1ccfa3aee83..HEAD -- gwz.conf/gwz.lock.yml
git diff --check 95a133700ba7fc4dc1d7f208c731e1ccfa3aee83..HEAD

cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure   -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"
# 9 passed

export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
reference_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$reference_python" -m pytest -q -p no:cacheprovider --basetemp .gwz/liver2-state/reference-base   .gwz/liver2-state/test_original_reference.py gyldan-test-py/tests/test_live_migration.py   gyldan-test-py/tests/test_migration_preflight.py gyldan-python/tests/test_live_migration_objects.py
# 62 passed
"$reference_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver2-state/reference-adversarial   .gwz/liver2-state/test_attest_reference.py .gwz/liver2-state/test_nested_birth_reference.py   .gwz/liver2-state/test_reference_receipt_store.py
# 4 passed, 1 failed (P2-2)

suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-settled"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
live_tests=gyldan-shared-py/tests/test_migration_live_binding.py
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver2-state/native-original   .gwz/liver2-state/test_original_native.py .gwz/liver2-state/test_host_replay.py
# 3 passed
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver2-state/native-live "$live_tests"
# 10 passed in 597.75s, including forced root and child replay
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver2-state/native-provider   gyldan-shared-py/tests/test_migration_bridge.py gyldan-shared-py/tests/test_session_lifetime.py   gyldan-shared-py/tests/test_history_binding.py   gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph   gyldan-shared-py/tests/test_migration_preflight_integration.py::test_raw_assignment_selectors_match_reference_and_installed_shared
# 13 passed, 1 skipped
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver2-state/native-birth   .gwz/liver2-state/test_nested_birth_native.py
# 2 failed (P0-2)
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver2-state/native-birth-durable   .gwz/liver2-state/test_nested_birth_durable.py::test_inherited_binding_pins_intervening_parent_inputs
# 1 failed (P0-2 persisted across reopen)

gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
```
