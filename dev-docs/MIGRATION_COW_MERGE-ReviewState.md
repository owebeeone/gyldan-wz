# Phase 5 COW chains and direct-parent migration merge — State-axis review

**Review object** — `main`, alpha, root `bb8ec212e6b9b6f47009acf1a1274452cbb04054`, lock Git blob `568ca22b40e6a196b314e45de0a470ca8a417d84`, lock SHA-256 `0b775d7def205e680a711fcc807b7994ce98823452eed82399cb717394c6ac6c`.

**Baseline** — Accepted Phase 4 root `f3ea2b20de0336f9aa0b0cd96240a9231ca2b094`. The changed members move Engine `ddff5a539aad0e7886212361cdbe69cc8eb2386a` to `934441cbae237344711e6aa10d3d85c40d81d794`, Reference (`gyldan-test-py`) `f66c867ac3133c06f7b8985c524c201bc0296e8d` to `e32e5fc7b9a34a5c72d8e06254c81c9c570b5b62`, and Shared Py `719fc6bd1815b41b2e33be314adab3230aaeb826` to `b0323e71f8789090aa24f5c079f81677050c4c3d`. Reference-only authorities held Core `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c`, Shared `3367e17b5da8ffb41e3706227a3860248f2d29e4`, Core Py `e74f51ef70544af82f2adde4466e82d8d30f7254`, and Python `837818a18845235531629ef524023a61ace6fd69`.

**Date** — 2026-11-25, Australia/Sydney.

**Axis** — Independent, peer-blind State and Recovery. The workspace and pinned builds were read-only. The archive of this report is the sole workspace output.

**Verdict: NO-GO** — Four P2 findings block direct-parent merge acceptance. These are bounded implementation defects within the approved design. I pre-commit to GO on a revision that resolves P2-1 through P2-4 as specified and passes the focused state, reopen and replay checks.

## 0. Evidence base

- I read the workspace `AGENTS.md`, `AGENTS_GWZ.md`, the review-loop skill and canonical reviewer template, `dev-docs/MIGRATION_CONTRACT.md` §7.3 and G8, `dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md` lines 779–858 and the Phase 5 ledger in `dev-docs/IMPLEMENTATION_STATUS.md`. This workspace has no `CurrentProgramCheckpoint.md`, `AgentProcessRules.md` or `GwzProcessOptimization.md` under `dev-docs`. The migration ledger, workspace instructions and skill supply the applicable process.
- At entry and exit, `gwz status`, `git status --porcelain=v1 --branch`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, `sha256sum gwz.conf/gwz.lock.yml`, and `gwz forall -- git rev-parse HEAD` showed the same clean `main` tuple. The candidate touched the three changed member repositories listed above plus root documentation and GWZ-managed metadata.
- I inspected Engine `database.h` lines 136–156, 965–1003, 2179–2244, 3521–3721 and 3814–3915, 3952–3975, 4094–4120, 4237–4267, `merge.h` lines 242–334, `migration_merge.h` lines 93–255 and 268–583, `migration_resolution.h` lines 18–44, 73–106 and 276–392, and `migration_read.h` lines 264–437. I inspected Reference `merge.py` lines 46–181, `_migration_merge.py` lines 78–97 and 246–422, and `_migration_live.py` lines 501–545 and 779–806. I traced the installed COW and merge witnesses and the Engine witness at `gyldan-engine/tests/database_test.cpp` lines 845–963.

The following were run from the workspace root in Git Bash.

```bash
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe migration-merge
```

Passed, exit 0 in 7.46 seconds. The test executable SHA-256 was `a1fc503300cd7b960f6ff3b34ae6c298f0d16ad64919d650a130d5c24c655268`.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
cmp gyldan-test-py/src/gyldan_testing/_migration_merge.py "$stage/gyldan_testing/_migration_merge.py"
sha256sum "$stage/shared_py_fixture.exe" "$stage"/gyldan_shared/*.pyd
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -q --tb=short --showlocals -p no:cacheprovider gyldan-shared-py/tests/test_migration_merge_integration.py
```

`cmp` matched. The fixture SHA-256 was `2d406a0547ea6ffe558ceeef542d59b07797b12a066d25d197cbe39b5b545580` and the extension SHA-256 was `71ece13d30b8b811267dfae67d7329baf5350e1dbd72ddf1113f196301132db6`. The installed Shared witness passed 1/1 in 327.86 seconds through read-only reopen and forced working-set replay.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
```

The migration/COW cases passed 9/9 in 4.85 seconds. The ordinary merge controls passed 8/8 in 0.20 seconds. I also ran each finding witness independently in a fresh in-memory Reference catalog with `"$source_python" -` and the same source environment.

## Problem, requirement provenance, and scope

The operator authorized a child-local migration from the exact COW birth ancestry, three or more separately published exact edges before one caller conversion, rollback on late failure, stable fixed views and durable finalized values. The operator preserved ordinary overlay inheritance and direct-parent merge ownership. The merge must select values from the child's effective capture, validate the receiver's prospective interpretation, and use exact approved conversion when the selected meaning changes. CORE-100, CORE-102 and CORE-104 define visible selection, ownership selection and required creation closure. Contract §7.3 and the approved plan supply the mapping and receiving-authority rules. These requirements justify changes in Engine, Reference and Shared Py. The native callback bridge is needed for real stored Python in a private merge candidate. The observed old-provider rejection of a duration split establishes the need for a migration-aware merge handler. The focused route reuses existing storage scopes, transition records, transaction outcomes and replay. Earlier alpha compatibility work, bundled schema publication, broad ordinary copied-owner parity and cross-record traversal enforcement are outside this gate. The findings below concern the existing single-record merge surface and need no new public API, data format or infrastructure.

## 1. Findings

### [P2-1] Reference commits records reached only through discarded unselected fields

`gyldan-test-py/src/gyldan_testing/merge.py` lines 87–114 recursively includes the referenced identities from every slot on a child-created owner. `_migration_merge.py` lines 354–381 strips the primary owner's unselected slots but passes the original `candidate.created` and its unrelated records' edits back into staging. CORE-104 permits only creations needed to read the accepted selection.

Using `_world`, define optional `Run.related` as `T.CONCEPT_INSTANCE` and an ordinary `Task` with `caption`. Create a COW child. In one child commit create a `Task` with caption `kept` and a Run with old `seconds=421` referencing the Task through `related`. Publish `_publish_merge_split(root, run)` with `_split` as the runner. Select only `PropertyKey(incoming, "seconds", None)`. The receiver advances, the mapped Run has `minutes=7`, `related` is absent, and the previously absent Task is nevertheless committed with caption `kept`. The receiving state now contains a durable creation and write with no selected or mapped dependency. This is specific to migration-aware trimming and separable from the deferred ordinary copied-owner parity.

Build or prune the provisional creation closure from the accepted selected and mapped writes, preserving dependencies of surviving references and definitions. The Engine's `prune_unselected_creations` provides an existing model. The regression should assert no orphan identity, edits or receipt after the named merge and reopen, and positively check that explicitly selecting the surviving reference still brings its target. Re-run ordinary merge controls.

### [P2-2] Named merge drops logically present fields on a lazy child-only record

Reference `merge.py` lines 121–126 and 154–157 discard a selected slot absent from raw storage when the owner is absent in the receiver. The native collector has the same early elision in `gyldan-engine/include/gyldan/engine/merge.h` lines 293–301. Native `MergeReader::try_get` passes through to the physical `ModelView::try_get`, which resolves the raw slot. This happens before detached migration-aware selection can inspect the record.

With `_world`, create a live overlay and a child-only Run with old `seconds=421` in one ordinary local commit. Publish `_publish_merge_split(root, run)` using `_split`, inherited by the overlay. A committed fixed overlay snapshot reads `minutes=7` and `remainder=1` without leaving a receipt in the child. Named merge of both required target slots returns the old receiving change and leaves the record absent. The same selection succeeds after manually converting and committing the child record. CORE-100 selects the value the child reads, and CORE-104 requires the owner when those values are present. The old change number falsely reports a no-op.

Preserve selected managed logical field intents and the possible owner until detached source projection establishes presence or real absence. A genuine absent selection retains ordinary no-op behavior. The regression must keep the source lazy and unchanged, create the same record and concept in the receiver with both values and its own created receipt, and verify reopen and replay without issuing an earlier child conversion.

### [P2-3] Merge-all refuses a complete owned overlay input before using its exact approved path

Reference `_migration_merge.py` lines 263–272 and Engine `migration_merge.h` lines 395–410 treat a lazy child-owned legacy slot as a missing dependency when its name is no longer bound at the current effective head. Unlike P2-2, this intent is present in the raw owned selection and is rejected inside migration-aware planning.

The independent Reference witness used the same source environment, then ran the following with `"$source_python" -`.

```python
from test_live_migration import _world, _split, number
from test_reference_migration_publication import _publish_merge_split
from gyldan_core import HandleEnum, NotAcceptable, NotThere

_, root, run, (record, _), runner = _world()
child = root.create_handle(HandleEnum.OVERLAY)
child.start_transaction()
child.get_instance(record).set_property("seconds", number(421))
child.commit()
runner.converters["Split"] = _split
head = _publish_merge_split(root, run)
target = root.get_instance(head).get_property("target_schema").value
before = root.get_version()
try:
    child.get_keyed_property("migration_applied", f"{record}/{target}")
except NotThere:
    print("Overlay remains lazy under its inherited exact Migration")
try:
    print("Merge all result:", child.merge())
except NotAcceptable as error:
    print("Merge all refusal:", str(error), "root unchanged:", before == root.get_version())
child.start_transaction()
print("Overlay exact already-approved result:", child.get_instance(record).get_property("minutes").value)
child.commit()
print("Merge all after child materialization:", child.merge())
print("Root result:", root.get_instance(record).get_property("minutes").value)
```

The first hop refused `migration_dependency_missing` and left the root unchanged. The same approved converter read the owned overlay input and produced 7 minutes. After manual child materialization, merge-all succeeded at change 3 and the root had 7. The only declared input is fully selected by CORE-102. The path is common and has an exact capturing binding. Retirement removes the old field's authority after its step consumes it. It leaves the initially selected old binding available as an input to that step. The supported action is the direct receiving merge, with no child write required.

Resolve the actual immutable source and selection authority for a lazy owned input before applying retirement rules to its projected output. Keep fail-closed behavior for incomplete or absent approvals and do not copy child receipts. Prove this exact lazy merge-all case commits the receiving values and receipt, leaves child state unchanged, and replays without Python. Retain removal and already-materialized controls.

### [P2-4] Reference conflicts an approved in-place output with its raw source input

In `gyldan-test-py/src/gyldan_testing/_migration_merge.py` lines 274–313, an originally compatible binding that is a `forward_input` is always appended to `direct` even when the approved suffix also declares it an output. The map stage then compares its result to that automatically emitted raw child write and reports `migration_conflict`. Engine distinguishes these cases via `changes_value` before adding a direct write.

Using `_world`, create a COW child that owns `seconds=421`. Publish an exact `_proposal(root, run, "normalize", add=("minutes",))` that keeps the `seconds` binding, declares `seconds` the input, and declares `seconds` and `minutes` as outputs. The converter assigns `new.seconds = old.seconds * 2` and `new.minutes = old.seconds * 2 // 60`. Assessment was eligible. With only `PropertyKey(record, "seconds", None)` selected, Reference refuses `migration_conflict` and the receiver remains unchanged. One complete selected input authorized both writes. There is no competing user write to the receiving output.

Emit the declared converter output for a selected compatible binding when that binding is within the suffix's changed outputs. Keep an independent direct write for compatible selected inputs unchanged by the suffix. Regression should assert `seconds=842` and `minutes=14`, an owned receiving receipt, no child write, and retain the existing compatible-but-unchanged input control.

## 2. Invariant analysis

- **COW publication and rollback.** Engine's capture switches from current parent traversal to `creation_base` at each COW boundary. `pinned_version` refuses outside the visible frontier and `receiving_step` refuses a retained COW binding and checks creation coordinates. The Reference chain witness independently passes after a post-birth parent data update and independent parent migration. In the child, three separately committed transitions carry exact source and target anchors. The final-step failure reaches the last converter, preserves the caller transaction and leaves no receipt. Retry uses the same record and concept in the caller's attempt, yields a single ordered receipt, and preserves both the birth and the child's edited old views through reopen. The installed COW source witness additionally compares the exact graph and digest at each intermediate anchor, checks the Python `ValueError` cause, and displaces the working set with the converter permit revoked. I independently ran the Reference COW witness and inspected the installed COW witness.
- **Authority and serialization.** Engine holds source and receiving authorities before capture. It reserves ancestors still followed live and stops at the first frozen COW boundary, then checks both captures under the leases using per-layer handle, change and generation. Shared writer acquisition refuses contention and RAII releases partial reservations. The Reference `_pin` uses nonblocking acquisition and capture verification. The separate guards on prospective schema changes hold relevant affected views and avoid reacquiring endpoints already held.
- **Publication and recovery of the green witness.** In Engine the source private writer always aborts. Planning, validation, true no-op and logical refusal precede journal begin. The receiving journal group has source and destination coordinates, created identities, exact accepted field values and receipt index writes under one commit. A logical rejection before the group leaves no receiving journal entry. Durable publication failure follows the existing outcome path and never publishes the source. Replay, after validating the coordinate dependencies and the receiving patch and receipt metadata, applies stored operations and calls no converter. The independent installed witness checks lazy versus already-current receivers, the selected write boundary, the first commit surviving the incompatible second hop, repeat no-op, exact receipts, fixed values, source preservation, close/reopen and working-set replay. Its passing example does not exercise the four failing states above.

## 3. Risks and next action

The exact candidate remains held for one bounded remediation covering selection reachability, named logical source intent, lazy owned legacy inputs, and declared in-place output precedence. Rerun each original counterexample and the Engine, installed Shared, and Reference controls against the revised tuple. The COW evidence supports that part of the candidate and the accepted pre-Phase-5 scope remains intact. This review does not close G8 while the direct-parent merge defects remain.
