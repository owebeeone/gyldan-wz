# Phase 5 COW chains and direct-parent migration merge — State-axis re-review

**Review object** — `main`, GyldanDB alpha, root `a8f8f02e5c69d7fbc284b758c7aed59a602ffc35`, lock Git blob `138ea5938c5fec09d9efd47f79ad506df5fa36e8`, lock SHA-256 `d6fb988bddbed768c8f9b360ff189d7ae800b5239e6bb26ce049d69b76774876`.

**Baseline** — Root `bb8ec212e6b9b6f47009acf1a1274452cbb04054`. Engine `934441cbae237344711e6aa10d3d85c40d81d794` → `9d4714d5256da1babbcaec026d52058832bbc204`, Reference `e32e5fc7b9a34a5c72d8e06254c81c9c570b5b62` → `4bd83aba866065119750525632e5fe140dc93be8`, Shared Py `b0323e71f8789090aa24f5c079f81677050c4c3d` → `7ab2054a33733b480c51088dbf107af254b9ca13`. Unchanged Core `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c`, Shared `3367e17b5da8ffb41e3706227a3860248f2d29e4`, Core Py `e74f51ef70544af82f2adde4466e82d8d30f7254`, Python `837818a18845235531629ef524023a61ace6fd69`.

**Date** — 2026-11-25, Australia/Sydney.

**Axis** — Independent, peer-blind State and Recovery. Reviewed read-only except filing this report. The other axis's current report did not inform this verdict.

**Verdict: NO-GO** — The four originating State findings close. One independently reproduced bounded P2 remains for the strict-map last-key removal. The evidence supports keeping the approved COW and merge architecture.

## Prior-finding closure table

| ID | Disposition from the remediation plan | Independent re-run of the original counterexample | Status |
| --- | --- | --- | --- |
| P2-1 | Recompute selection closure from surviving writes and dependencies. | A COW child created a Run with `seconds=421` and an optional reference to a new Task whose caption is `kept`. Selecting only `seconds` produced `minutes=7` and a receiving created receipt. The reference and Task remained absent through Reference reopen. Explicitly selecting the reference brought the Task and caption. The child stayed unchanged in both cases. | Closed |
| P2-2 | Retain named logical field intents until detached source projection establishes presence. | The fixed view of an unconverted child-only overlay record read `7/1`. A truly absent `title` selection took no change and created no owner. Selecting `minutes` and `remainder` committed `7/1`, the same record and concept, and a receiving created receipt. The original child layer and missing child receipt were preserved. Reference reopen and the installed Shared forced replay both passed. | Closed |
| P2-3 | Resolve complete owned legacy input against the immutable source and the approved receiving path. | The original lazy overlay edit `seconds=421` merged in one parent change without prior child materialization. The child kept its local version, old fixed value and missing receipt. Reference reopen read `7/1` and a converted receiving receipt. The installed same-edge witness independently exercised legacy merge-all and replay. | Closed |
| P2-4 | Declared mapped output has precedence over raw carry of that in-place input. | The exact transform on selected `seconds=421` wrote `842` and `minutes=14`. Repeat returned the existing change. Reference reopen recovered the same receiving converted receipt. The child still read `421` at the original version. The earlier compatible input-only case also passed. | Closed |

## Changed-range analysis

Engine now carries raw-absent named intents for managed owners, resolves an owned legacy selection through the receiver-recognized prefix, and permits an empty validated effect. Reference restricts expansion of a selected managed owner, prunes absent dependencies before staging, resolves anchored legacy inputs, and separates direct carry from declared output. Both route a compatible prospective schema tail through the existing protected publication guard. Shared Py adds native behavioral and recovery witnesses. The disputed strict-map predicate sits in the amended Reference keyed coverage function. Its empty-key branch already existed on the initial candidate. This is a newly demonstrated bounded correctness and parity defect, with no new architectural root cause identified on this axis.

## 0. Evidence base

At entry and exit, `gwz status`, `git status --porcelain=v1 --branch`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, `sha256sum gwz.conf/gwz.lock.yml` and `gwz forall -- git rev-parse HEAD` matched the same clean tuple. Reviewed workspace instructions, the review-loop skill and canonical template, `MIGRATION_CONTRACT.md` §7.3/G8, the approved plan lines 779–858, the implementation ledger and `MIGRATION_COW_MERGE-RemPlan.md`. Inspected both changed planner diffs and the current merge, receipt and direct publication guard paths. No new build or tracked file edit was performed.

Commands below ran in Git Bash at the workspace root.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_merge_review.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
```

Passed 15 remediation cases in 8.10 seconds, nine earlier focused cases in 7.21 seconds, and eight ordinary merge controls in 0.31 seconds. Four independent in-memory closure scripts used `"$source_python" -` with the same environment and the original input sequences summarized in the closure table.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-remediation-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export PYTHONPATH="$(cygpath -aw "$stage")"
cmp gyldan-test-py/src/gyldan_testing/_migration_merge.py "$stage/gyldan_testing/_migration_merge.py"
sha256sum "$stage/shared_py_fixture.exe" "$stage"/gyldan_shared/*.pyd
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -q --tb=short --showlocals -p no:cacheprovider gyldan-shared-py/tests/test_migration_merge_integration.py::test_same_edge_merge_uses_lazy_overlay_outputs_and_owned_legacy_input
```

The source comparison matched. The fixture SHA-256 was `9a20f207539daa3d4f6d37e87b28a17feadbd9d81a55cab540bee4d73c29ce00`, and the extension SHA-256 was `9feeeaf6429e1635fe8b50442bca60293e13c04b0344c7c8b8b16351dc6fd3df`. The installed witness passed 1/1 in 299.23 seconds. Each successful hop advanced only the receiving local layer. Both source overlays retained their local change coordinates and lacked applied receipts. The read-only reopen and forced root working-set reconstruction recovered the two exact parent writes and their own created and converted receipts without a configured runner. Nested and COW native runs from the initial review were not re-run independently on this tuple.

## Problem, requirement provenance, and scope

The operator authorized child-local COW migration over its birth ancestry, a separately published exact chain, and per-hop merge into only the direct receiver. CORE-100, CORE-102, CORE-103 and CORE-104 supply the visible selection, own-write selection, removals and dependency closure rules. Contract §7.3 and the approved plan line 806 authorize mapping a genuine selected removal through a complete exact path. That covers the single-record strict-map case. Reusing the private candidate, existing schema writer guard and existing receiving journal group addresses the observed state failures within Engine, Reference and Shared Py. Core, Shared, Core Py and Python remain reference-only here. No new API, alpha compatibility, transfer of child authority, cross-record enforcement or external prerequisite is required. The operator's subsequent authorization is limited to the separate prospective derived-class/record correction. It does not authorize a fix for this report's finding.

## 1. Findings

### [P2-5] Reference refuses a complete strict-map selection after removal of its final key

`gyldan-test-py/src/gyldan_testing/_migration_merge.py` lines 152–169 derives the required key set from visible entries. After removing the last key from a strict map, that set is empty, and the predicate `has_scalar and scalar in selected` always fails because a strict map cannot have a scalar. The predicate ignores the selected tombstone, which supplies the input field and fully specifies an empty effective map. `_authorize` at lines 172–175 then reports `migration_dependency_missing` before trying the exact path. CORE-103 and the approved plan require carrying a genuine selected removal through its mapped target semantics. The refusal is atomic, but it blocks a valid named merge and merge-all.

Exact in-memory probe, run using `"$source_python" -` with the source environment above.

```python
from test_live_migration import _world, _proposal, number, metadata
from test_reference_migration_merge_review import _publish
from gyldan_core import HandleEnum, NotAcceptable, PropertyKey, PropertyType as T

_, root, subject, (record, other), runner = _world()
root.start_transaction()
field = root.get_instance(subject).define_property("parts", T.NUMBER, False)
root.get_instance(field).set_property("shape", metadata.text("map"))
for identity in (record, other):
    root.get_instance(identity).set_keyed_property("parts", "only", number(50))
root.commit()
child = root.create_handle(HandleEnum.COW)
child.start_transaction()
child.get_instance(record).remove_keyed_property("parts", "only")
child.commit()

def flatten(old, new):
    new.set("total", number(sum(old.get("parts", key).value for key in old.keys("parts"))))

runner.converters["Flatten"] = flatten
target = _publish(root, subject, _proposal(root, subject, "flatten", add=("total",), drop=("parts",)), ("parts",), ("total",))
before = root.get_version()
for label, operation in (
    ("selected", lambda: child.merge_to_parent({PropertyKey(record, "parts", "only")})),
    ("all", child.merge),
):
    try:
        print(label, "merged", operation())
    except NotAcceptable as error:
        print(label, "refused", str(error), "receiving view unchanged", root.get_version() == before)
```

Both calls printed `refused migration_dependency_missing receiving view unchanged True`. The assessment and exact publication succeeded before the calls.

Positive native planner trace for the same state: `merge.h` lines 295–311 retain the absent raw value because the receiving record exists, and lines 360–369 supply either the own slot or the named slot. `migration_merge.h` lines 434–484 route the incompatible retired input through the receiving suffix. `migration.h` lines 81–92 permit the selected map key and disallow a scalar. `ModelView::keys` lines 346–371 marks the key seen at the tombstone and omits it from the visible key set. At `migration_merge.h` lines 169–199, the selected-key set contains `only`, the scalar gate is inapplicable, and all zero required visible keys are covered. The authorized definition reaches the detached trial at lines 226–254, which should produce `total=0` against the immutable empty map. This is a source trace for the strict-map case. The independently run installed witness exercised the different same-edge cases above.

A localized correction can separate selected admissible keyed intent from the required set of effective keys and still enforce any applicable scalar. Regression should exercise the selected last-key tombstone and merge-all on fresh copies, confirm the receiving `total=0` and exact receiving receipt survive reopen, and retain refusal when another effective key remains unselected. This gate has no authorization to apply that correction.

## 2. Invariant analysis

The original state failures now close through ordinary direct-parent APIs. Named projection never attached a child conversion in the passing tests. Merge-all consumed a complete old child-owned input while evaluating the receiver separately. Parent receipts, old fixed values and identity were intact after reopen and replay. The three-edge Reference COW witness on this tuple retained exact birth ancestry after an independent parent update and migration, discarded the late failing batch while retaining the caller attempt, and committed one ordered receipt after retry. The implementation diff leaves the durable group and replay grammar intact.

## 3. Risks and next action

Preserve this narrower failing case in the ledger. The operator may proceed with the independently authorized derived-class/record correction. The strict-map result remains a separate evidenced defect on `main` for alpha pending its own disposition.
