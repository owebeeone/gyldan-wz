# Gyldan Phase 3 Reference frozen closure — State-axis re-review

**Review object:** Operator-authorized Reference frozen-closure correction and Phase 3 acceptance review on `main` for GyldanDB alpha. Controlling evidence is `dev-docs/MIGRATION_PUBLICATION-RemPlan-5.md`, contract §7.2, and the associated qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** Prior workspace root `1aa2ec00eec493a9cd5a1aced4fb7566c6e20a12`. Entry and exit checks matched the following clean tuple.

| Target | Reviewed revision |
| --- | --- |
| Workspace root | `5c1fb11b963e0fde45853302e876899ee37276a1` |
| Lock blob | `4f3d7e66c231ed520810b5852baedf546649de37` |
| gyldan-core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| gyldan-engine | `76b3785377bc330effe22f9b8791df99c7d3039a` |
| gyldan-shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| gyldan-core-py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| gyldan-test-py | `3523effd37175b286e9db2fb6443c0d4efccee97` |
| gyldan-python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| gyldan-shared-py | `94abedeb0c1c5c400ecda527ed8424810b4f78f3` |

**Date:** 2026-11-25  
**Axis:** Frozen closure evidence, live lifecycle invalidation, caller attempt ownership, and reopen and replay. Independent, read-only and peer-blind for this round.

**Verdict: GO** — State P2-6 is closed. Prior closures remain verified, and no new blocking root was found.

---

## 0. Evidence base

I read the workspace instructions, RemPlan-5, contract §7.2 and status lines 1371–1400. I traced Reference birth capture in `storage.py:884–945`, the captured closure selector in `state.py:124–151`, and its use in `migrations.py:275–303` and `_migration_publication.py:143–191,415–469`. I inspected both `_Unit` creation sites and the closure cases in `test_reference_migration_publication.py:754–795`.

`gwz status` reported `main` with no pending workspace changes on both checks.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD
```

The focused Reference run passed **11 tests with 35 deselected in 2.49 seconds**. The complete Reference publication file passed **46 tests in 12.09 seconds**. The two independent probes below both exited 0.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
reference_tests=gyldan-test-py/tests/test_reference_migration_publication.py
"$source_python" -m pytest -q -p no:cacheprovider --tb=short "$reference_tests" -k "uses_frozen_ancestor_closure or overlay_detachment_reserves_only or current_committed_topology or contended_reservations or guarded_overlay_publication_uses_the_same_frozen_boundary"
"$source_python" -m pytest -q -p no:cacheprovider --tb=short "$reference_tests"
```

The native members remain at the prior verified revisions. The installed hashes still match the last Shared control and field-split rollback and forced replay runs. The extension hash is `d2a28e51b22ef3b89638e0002f0889d0c7676368f1e49a71aca9ab8c5b7a2d5c`. The fixture hash is `2aead744a4f440f80427230cded3284ca6c0ae953e51028d3ac67cda36093124`.

```bash
stage=gyldan-shared-py/build/native/migration-publication-cleanup-verified
sha256sum "$stage"/shared_py_fixture.exe "$stage"/gyldan_shared/*.pyd
```

## Problem, requirement provenance, and scope

The operator authorized a correction because Reference's final seal compared a mutable outer-root closure flag with previously captured assessment evidence. Contract §7.2 requires exact evidence across the captured COW ancestry and current lifecycle checks on live participants. The candidate saves the applicable closure when the COW unit takes its creation view. Preparation and both publication checks use the same captured evidence beyond that boundary. Existing writer selection and ordinary commit paths supply the rest of the proof. The correction changes only Reference and its tests, with no public interface, native code or journal-format changes.

The scope remains Phase 3 record-local publication on `main` for alpha. Earlier-alpha compatibility, cross-record enforcement, bulk conversion and per-hop merge are outside this correction.

## Prior-finding closure

| Finding | Disposition | Evidence |
| --- | --- | --- |
| State P2-6. Closing a frozen root invalidates the Reference seal | **Closed** | I reran the original direct root → COW → overlay sequence with the corrected expectation. After the root closed, the overlay kept the same active attempt and complete base Version. Commit advanced only the overlay coordinate, released the COW writer and reopened the exact local Migration. The committed tests also passed when the outer root closed after prepare and when it was already closed at birth. |
| Prior Code P2-6. Reference reserves a frozen-root writer | **Closed, retained** | The focused rerun preserved independent root and overlay commits. The first COW unit still causes genuine writer contention. The separate live lifecycle probe below tested the same boundary. |
| State P2-1 through P2-5 | **Closed, retained** | The full Reference publication rerun covered rollback, reopen, guarded paths, older records, competing heads and receipt scope. Unchanged native revisions and hashes retain the previously verified Shared alias, Python Migration and exact-schema recovery, fixed history, and committed and rolled-back receipt evidence. |

## 1. Closure probes

Ran the original direct frozen-root sequence in the Reference environment above. It printed:

```text
Reference committed in the original attempt after frozen root close
reopen preserved the local Migration and identical frozen coordinates
```

```bash
"$source_python" - <<'PY'
import sys
sys.path.insert(0, "gyldan-test-py/tests")

from dataclasses import replace
from uuid import uuid4

from gyldan_core import HandleEnum, PropertyDescriptor, PropertyType
from test_reference_migration_publication import _assess, _split_proposal, _stage, _world

catalog, root, subject, _, _ = _world()
cow = root.create_handle(HandleEnum.COW)
overlay = cow.create_handle(HandleEnum.OVERLAY)
before = overlay.get_version()
root_before = root.get_version()
current = overlay.schema(subject)[subject]
field = PropertyDescriptor(str(uuid4()), "note", PropertyType.STRING, False, None)
proposal = replace(
    _split_proposal(overlay, subject),
    name="note",
    script=None,
    target_graph=(replace(current, properties=(*current.properties, field)),),
)
prepared, assessment = _assess(overlay, proposal)
assert assessment.eligible
overlay.start_transaction()
attempt = overlay.transaction_info().attempt
_stage(overlay, prepared, assessment)
assert overlay.transaction_info().base == before
root.close()
assert root.get_version() == root_before
assert overlay.get_version() == before
assert overlay.transaction_info().attempt == attempt
step = overlay.get_instance(subject).get_property("migration_head")
committed = overlay.commit()
after = overlay.get_version()
assert committed == before.layers[0].change_number + 1
assert after.layers[1:] == before.layers[1:]
assert not overlay.in_transaction()
cow.start_transaction()
cow.rollback()
reopened = catalog.open(name="reference").get_handle("root")
recovered = next(item for item in reopened.iterator() if item.get_id() == overlay.get_id())
assert recovered.get_version() == after
assert recovered.get_instance(subject).get_property("migration_head") == step
print("Reference committed in the original attempt after frozen root close")
print("reopen preserved the local Migration and identical frozen coordinates")
PY
```

The first COW unit is still a live participant. This control verified that its close before staging invalidates the assessment while preserving the caller transaction, and that the same close after staging is blocked until rollback. It printed `live COW parent close invalidated unsealed evidence and was blocked while sealed`.

```bash
"$source_python" - <<'PY'
import sys
sys.path.insert(0, "gyldan-test-py/tests")

from gyldan_core import HandleEnum, NotAllowed, WriterBusy
from test_reference_migration_publication import _assess, _note_proposal, _stage, _world

for when in ("before_stage", "after_stage"):
    _, root, subject, _, _ = _world()
    cow = root.create_handle(HandleEnum.COW)
    overlay = cow.create_handle(HandleEnum.OVERLAY)
    prepared, assessed = _assess(overlay, _note_proposal(overlay, subject))
    assert assessed.eligible
    overlay.start_transaction()
    attempt = overlay.transaction_info()
    if when == "before_stage":
        cow.close()
        try:
            _stage(overlay, prepared, assessed)
        except NotAllowed as error:
            assert error.reason == "migration_token_stale"
        else:
            raise AssertionError("live parent close did not stale assessment")
        assert overlay.transaction_info() == attempt
    else:
        _stage(overlay, prepared, assessed)
        try:
            cow.close()
        except WriterBusy as error:
            assert error.reason == "writer_busy"
        else:
            raise AssertionError("the live parent closed under reservation")
        assert overlay.transaction_info().attempt == attempt.attempt
    overlay.rollback()
    if when == "after_stage":
        cow.close()
print("live COW parent close invalidated unsealed evidence and was blocked while sealed")
PY
```

## 2. Invariant analysis

- **Captured closure follows the COW birth view.** Reference records the ancestor closure set alongside the immutable COW birth ancestry under the owner lock. At the first COW layer it takes the current closure of that layer and the saved closure of the ancestors beyond it. The before-birth test proved that an already-closed ancestor is represented as closed in the evidence. The after-prepare and after-stage tests proved that a later outer-root close leaves the captured evidence and Version stable.
- **Live lifecycle changes remain effective.** A live parent close before staging staled the token and left the caller attempt intact. After staging, the live parent writer prevented the close. Rollback released that writer, after which close succeeded. The prior nonblocking set and release proofs remain in place.
- **Publication and recovery remain attempt-owned.** The direct probe committed the original local Migration with the exact frozen suffix and recovered it on reopen. The full Reference rerun checked caller rollback and reopened authority. The unchanged Shared build retains the prior independent checks for exact old and new schema snapshots, stored Python source and class, visible caller aliases, fixed views, committed conversion receipts and absence of discarded receipts after replay.

## 3. Next action

The State axis supports acceptance of record-local Phase 3 on the exact `main` alpha tuple above. Record the merged verdict once the independent Code verdict and remaining qualification are filed.
