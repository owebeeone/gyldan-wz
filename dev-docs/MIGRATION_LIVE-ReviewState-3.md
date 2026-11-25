# Phase 2 State re-review — NO-GO

Target branch **main**, release level **GyldanDB alpha**. Both open State findings from the previous review closed. One new bounded defect lets a parent receipt establish an overlay epoch even when the converter read a dependency that the overlay overrode before cutover.

## Settled candidate

- Workspace root `ce5c7efd7183e25481dc2967e2b6aaf6c0dd5469`, lock blob `2a5d8866ff58f16e0d625c29cd7360f980de673f`.
- Prior live review root `ef932e88a2f011b75a9f2f4f7bdd8cbb96cdab87`, lock blob `9aa5ce4919e97ffc890e35f51d3106826fc0453c`.
- Accepted Phase 1 ledger `5c0dde245d3844b0a6bc29c92c102d77bb83b063`, lock blob `aeeb01ebd42e6cfaa0d13d8096f01c26b222de9b`.

The materialized member heads matched the settled lock. The full live candidate changes the six members below. The latest remediation changes Engine, Shared Py, and Test Py. GWZ reported a clean main at entry and exit.

| Member | Candidate commit |
| --- | --- |
| Core | `70db1d9112ba946407091efee45b54d0d541de14` |
| Core Py | `ed7800d0dced0cc1051f81c10f5515515a17c506` |
| Engine | `fd8d9ef4a524f8720998685f6cfd05d15548f742` |
| Python | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` |
| Shared Py | `c97bd1dbcf87dbdb9a389d2c3cebad40759c58fa` |
| Test Py | `4cbf6a38b008f1414875d0a225a7e780e00aa38d` |

The frozen Shared Python stage was `gyldan-shared-py/build/native/migration-live-remediation-2-final`. Its native extension had SHA-256 `03e4f8e91819a1e2f8e5a01a43efc46f8b1291922ab164fd503bf779d9c9434e` and its test fixture executable had SHA-256 `685b9eb0702f3f058e230d3b590598ac7ce23d6e747147dbbd799be29cd8de6e`. Installed Reference migration files matched the locked source files byte for byte.

## Prior-finding closure

I acted as the replacement State reviewer. I ran the original open witnesses from the prior report against the installed candidate. I also ran the tracked regressions and the relevant overlap with round-one findings.

| Finding | Actual closure evidence | Disposition |
| --- | --- | --- |
| State P0-2 | The original late-child derived-class, exact old dependency, and durable reopen witnesses passed. They resolved the intermediate overlay's own class and pinned the old ancestry to that overlay's full pre-cutover Version. The tracked combined case staged and committed the child-only derived record using the old dependency title, preserved record and concept IDs and exact receipt coordinates, reopened read-only, and rebuilt the child's displaced working set without Python. A fixed old source still read duration 245 and the old dependency title. The currently inherited title followed the later parent write. | Closed |
| State P2-2 | The original Reference witness resolved the same converted receipt through the internal and ordinary keyed-store routes when staged, committed and reopened. The tracked test exercised both receipt kinds through the normal store getter. Rollback removed the receipt, retry generated a fresh receipt ID, descendants lacked the ancestor's local entry, and reopen preserved values and exact committed pointers. | Closed |
| State P0-1 | The tracked native overlap preserved a local target assignment at 99 and a tombstone through direct and query reads, read-only reopen and forced child replay. The pre-cutover overlay converted its own 245 input under its exact old binding. The installed Reference overlap passed its assignment and removal lifecycle cases. | Previously closed, no regression observed |
| State P2-1 | Native malformed, mismatched runtime and dependency attestation cases kept the journal unchanged and observed idle state before refusal. The active caller kept its exact attempt and committed an ordinary edit. The installed Reference overlap preserved the idle and caller-attempt invariants. | Previously closed, no regression observed |

## New finding

### State P2-3 — An ancestor receipt can suppress conversion of a different overlay source

**Reproduction.** Create a root application record at 125 seconds and a separate dependency record. Before the root split, write a different title for the dependency in an overlay. Give the primary record no local slots. The stored conversion splits duration and reads the dependency title through an old reference. It produces 70 minutes when the callback sees the overlay title. The overlay reads 70 before the root materializes, then rolls back. The root sees its own title, stages 2 minutes and commits. The overlay still owns the dependency's pre-cutover title, but its primary record now reads 2. Shared and Reference reproduced the same sequence using ordinary application databases. [Shared witness](/E:/projects/limbo/gyldan-wz/.gwz/liver3-state/test_inherited_read_evidence.py:11) · [Reference witness](/E:/projects/limbo/gyldan-wz/.gwz/liver3-state/test_inherited_read_evidence_reference.py:6)

**Root cause and invariant.** Native `applied_prefix` checks `has_local_source` for the primary UUID in each intervening layer, then treats a matching ancestor receipt as sufficient. Reference's `_already_current` and `_had_local_input` do the same. Both checks omit actual observed old inputs outside the primary UUID. The contract confines an ancestor receipt to its own layer and requires local source evidence to establish whether the receiving overlay can inherit that epoch. An assigned converter output depends on the entire invocation read set. The same immutable pre-cutover override changes the result of a child invocation, so the ancestor's receipt cannot establish the child's epoch in this case. The consequence is a wrong-value read and a skipped local conversion. [Native receipt prefix](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_resolution.h:127) · [Reference receipt prefix](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:288) · [Contract `3.2](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:197) · [Contract `7.2](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:881)

**Required correction and regression.** Account for each ancestor receipt's causal old-read observations against the relevant intervening receiver captures before using it as evidence of a prefix. A pre-cutover local override or tombstone that changes an observed old-reference input must prevent that receipt from proving the step for the receiver. Use the matching committed edge and exact cutover per layer. Preserve ordinary inheritance for an unchanged input and for a dependency edited only in the target epoch. Preserve valid local receipts and independently proven prior prefixes. Test both providers with the exact witness, unchanged-input controls, and the child-owned value and receipt through commit and reopen. Include forced native child replay.

**Classification.** Bounded receipt-eligibility defect. The path already records exact snapshots and ancestry. The applied receipt carries a typed invocation read set naming the observed record, property, key and step. These inputs and the existing capture path support a localized correction. The ownership, transaction and recovery design remains applicable. [Read evidence schema](/E:/projects/limbo/gyldan-wz/gyldan-core/include/gyldan/core/migration.h:65) · [Receipt decoding](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_metadata.h:1278)

## State controls and scope

The installed native two-edge exercise runs one edge for a record with a proven ancestor prefix and a local intermediate edit, and both edges for a record still old. It stages 485 and 185 with exact paths [B→C] and [A→B, B→C], removes both staged receipts on rollback, creates distinct receipts on retry, and recovers the exact values and receipts after forced child replay. The B-era fixed view keeps its local value of 8. Reference produces 485 and 187 from its own fixtures and checks the same ordered paths. The forced native root replay recovers the committed value, exact Migration and schema snapshots, and accepted receipt. The rolled-back receipt record and keyed entry remain absent, and fixed source values stay 125 and 185.

The copied mutable-host native control rolled back 20, committed 35 on retry while the parent was still lazy, and retained 35 through later parent assignment and removal and forced child replay. Its untouched title followed the parent. An additional native control committed a concurrent ancestor edit while a child transaction held one converted record and one created derived record. The active child retained the captured title, the subsequent live child inherited the newer ancestor title, and the child's held 2 shadowed the root's 99. Both child receipts recovered after working-set displacement, with exact kind, owner and path, and remained absent from the grandchild's local store. [Concurrent witness](/E:/projects/limbo/gyldan-wz/.gwz/liver3-state/test_concurrent_ancestor.py:12)

The required outcome is live conversion from exact schema authority and immutable captures, atomic caller-owned writes and receipt, ordinary overlay inheritance and ordinary store and journal recovery. Normal database reads and forced recovery demonstrate the supported route. The remediation uses the authorized Engine, Shared Py and Test Py members and workspace evidence. The broader Phase 2 candidate also touches Core, Core Py and Python. Provider stores, lower journals, Query, Validator and application repositories serve as reference dependencies. The correction can use the existing state and journal shape for this alpha target. Guarded public publication, bulk conversion and COW local migration and merge follow the live gate.

## Exact commands and results

Commands ran from the workspace root in Git Bash on Windows. I used unique ignored `.gwz/liver3-state` review outputs and the native catalog fixture's ordinary temporary directories. The installed stage stayed unchanged.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml HEAD^
git rev-parse HEAD^:gwz.conf/gwz.lock.yml 5c0dde245d3844b0a6bc29c92c102d77bb83b063:gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD
git diff HEAD^ HEAD -- gwz.conf/gwz.lock.yml
git diff 5c0dde245d3844b0a6bc29c92c102d77bb83b063..HEAD -- gwz.conf/gwz.lock.yml
git diff --check HEAD^ HEAD
git -C gyldan-engine diff --check HEAD^ HEAD
git -C gyldan-test-py diff --check HEAD^ HEAD
git -C gyldan-shared-py diff --check HEAD^ HEAD

mkdir -p .gwz/liver3-state
git check-ignore .gwz/liver3-state
cp .gwz/liver2-state/test_{nested_birth_native,nested_birth_durable,nested_birth_reference,reference_receipt_store,host_replay,attest_reference,original_reference,original_native}.py .gwz/liver3-state/

export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-2-final"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
reference_python="$suite_root/round5-test-env/Scripts/python.exe"
live_tests=gyldan-shared-py/tests/test_migration_live_binding.py

export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/native-original \
  .gwz/liver3-state/test_nested_birth_native.py \
  .gwz/liver3-state/test_nested_birth_durable.py::test_inherited_binding_pins_intervening_parent_inputs
# 3 passed in 153.41s

"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/native-host \
  .gwz/liver3-state/test_host_replay.py
# 1 passed in 80.66s

"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/native-concurrent \
  .gwz/liver3-state/test_concurrent_ancestor.py
# 1 passed in 117.09s

"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/native-evidence \
  .gwz/liver3-state/test_inherited_read_evidence.py
# 1 failed in 40.96s (P2-3, actual 2 after parent commit)

export PYTHONPATH="$(cygpath -aw "$stage")"
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/native-replay \
  "$live_tests::test_native_late_nested_overlay_replays_exact_inherited_binding" \
  "$live_tests::test_native_nested_overlay_composes_a_two_edge_path_after_local_edit" \
  "$live_tests::test_native_rebuild_replays_only_committed_migration_values_and_receipts"
# 3 passed in 403.90s

"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/native-overlap \
  "$live_tests::test_native_overlay_preserves_current_edits_and_uses_its_exact_old_source" \
  "$live_tests::test_native_runtime_refusals_precede_implicit_writer_admission"
# 2 passed in 189.69s

export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-test-py/tests)"
"$reference_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/reference-closure \
  .gwz/liver3-state/test_reference_receipt_store.py .gwz/liver3-state/test_nested_birth_reference.py \
  .gwz/liver3-state/test_original_reference.py .gwz/liver3-state/test_attest_reference.py \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_live_migration_objects.py
# 69 passed in 15.82s

"$reference_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp .gwz/liver3-state/reference-evidence \
  .gwz/liver3-state/test_inherited_read_evidence_reference.py
# 1 failed in 0.43s (P2-3, actual 2 after parent commit)

gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml HEAD^
```
