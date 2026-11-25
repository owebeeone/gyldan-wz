# Gyldan Phase 3 Reference writer reservations — State-axis re-review

**Review object:** Operator-authorized Reference writer-selection correction and Phase 3 acceptance review on `main` for GyldanDB alpha. Controlling evidence is `dev-docs/MIGRATION_PUBLICATION-RemPlan-4.md`, contract §7.2, and the corresponding qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** Prior workspace root `11690500672823d94a5ff9a856df832978d34acf`. Entry and exit checks matched the following clean tuple.

| Target | Reviewed revision |
| --- | --- |
| Workspace root | `1aa2ec00eec493a9cd5a1aced4fb7566c6e20a12` |
| Lock blob | `ce29c952cbc83ca7b3fc6a9a58e54e84a311b7b5` |
| gyldan-core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| gyldan-engine | `76b3785377bc330effe22f9b8791df99c7d3039a` |
| gyldan-shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| gyldan-core-py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| gyldan-test-py | `63376fff6e29806b1d8f6f60baa7efb9349f76c5` |
| gyldan-python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| gyldan-shared-py | `94abedeb0c1c5c400ecda527ed8424810b4f78f3` |

**Date:** 2026-11-25  
**Axis:** Reservation set stability, nonblocking release, attempt identity, frozen ancestry and publication durability. Independent, read-only and peer-blind for this round.

**Verdict: NO-GO** — The reported frozen-root writer contention is closed. One new, bounded State P2 blocks acceptance. I pre-commit to GO on a revision that closes State P2-6 and retains the verified writer-selection and recovery behavior.

---

## 0. Evidence base

I read the workspace instructions, RemPlan-4, contract §§6 and 7.2, status lines 1342–1368, and the Reference candidate diff. I traced `_migration_publication.py:143–191`, `415–469` and `551–590`, `migrations.py:245–301`, `state.py:116–142`, and `storage.py:556–613` and `678–692`. I compared Engine `database.h:2003–2023`, `2090–2138` and `3350–3410`.

`gwz status` reported `main` with no pending workspace changes on both checks.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD
```

The complete Reference publication file passed **43 tests in 14.20 seconds**. It includes the new ordinary frozen-root and live-parent cases, guarded staging across the frozen boundary, contention and seal checks, and caller rollback and reopen cases.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
reference_tests=gyldan-test-py/tests/test_reference_migration_publication.py
"$source_python" -m pytest -q -p no:cacheprovider --tb=short "$reference_tests"
```

The unchanged Shared installation matched the previously qualified extension SHA-256 `d2a28e51b22ef3b89638e0002f0889d0c7676368f1e49a71aca9ab8c5b7a2d5c` and fixture SHA-256 `2aead744a4f440f80427230cded3284ca6c0ae953e51028d3ac67cda36093124`. I used it for the independent frozen-root closure control below. The prior State field-split and forced journal replay evidence applies to the unchanged native members and artifacts.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-cleanup-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
sha256sum "$stage"/shared_py_fixture.exe "$stage"/gyldan_shared/*.pyd
```

## Problem, requirement provenance, and scope

The operator authorized a focused correction after Reference reserved a frozen outer root for an ordinary overlay commit. Contract §7.2 requires the caller's writer, nonblocking reservations for relevant participants, and exact assessment evidence across the captured ancestry. A live overlay below a COW handle sees the COW handle's current local state and the captured ancestry beyond it. An unrelated current action on the outer root can proceed without changing those captured coordinates.

The candidate uses the existing Reference reservation and transaction boundary and makes no native or journal format changes. The additional finding concerns which closure state enters the existing Reference evidence. The supported remedy is local to the Reference representation or projection of captured ancestry. Record-local conversion remains the Phase 3 scope. Cross-record callbacks retain their operator-documented unsupported status, and bulk conversion and per-hop merge remain later work.

## Prior closure disposition

| Finding | Disposition | Evidence |
| --- | --- | --- |
| Prior Code P2-6. Reference reserves a frozen ancestor for ordinary detachment | **Closed on the reported witness** | The ordinary overlay detachment committed while the unrelated outer-root attempt remained active. That root attempt subsequently committed its own value. The overlay retained its previous ancestor coordinates and fixed and reopened views. An active writer on the first COW unit still caused the expected `WriterBusy`, and the overlay succeeded after release. The separate guarded publication control also passed with the unrelated frozen-root writer active. |
| State P2-1 through P2-5 | **Closed, retained** | Reference publication reran the existing rollback, reopen, guarded-path, old-record, competing-head and receipt-scope checks. Engine and Shared member revisions and installed native hashes were unchanged from the prior verified tuple. Their field-split alias, exact-schema and Migration recovery, forced journal replay, rolled-back receipt and fixed-view proofs remain applicable. |

## 1. Findings

### [P2-6] Closing a frozen root can invalidate an otherwise unchanged Reference publication seal

`_migration_publication.py:150–158` excludes ancestors beyond the first COW unit from current writer reservations. `_capture_topology` in `migrations.py:274–301` reconstructs ancestor Versions from captured publications, but reads `unit.closed` from each mutable current unit. Final `verify` at `_migration_publication.py:454–461` compares that mixed evidence with the prepared tuple. Therefore an outer-root close that is allowed to proceed can invalidate the sealed Reference attempt even though the closure lies outside the COW capture.

I staged an identity migration in an overlay below a COW handle, closed the frozen outer root, and checked that the overlay's complete Version still matched the caller's base. Reference commit refused with `migration_token_stale`, ended the attempt, and released the live COW writer. A fresh assessment and commit succeeded with identical ancestry. The matching Shared control permitted the outer-root close and committed the local migration in the original attempt. A fresh read-only Shared open preserved the exact overlay Version and local Migration. Engine takes the ancestral closure bit from captured storage metadata at `database.h:2018–2023`.

**Classification:** Bounded Reference state and provider-parity defect. The Reference seal can discard a valid caller attempt because a current lifecycle flag changed outside its captured ancestry. Capture the applicable closure evidence across the COW boundary and use it consistently for preparation and seal verification. Keep current lifecycle checks for live participants. Add the close-after-stage witness and preserve the frozen-root and live-parent writer controls. No journal or reservation redesign is required.

### Exact Reference probe

Ran in the Reference environment above. It exited 0 and printed:

```text
frozen root close caused final Reference seal refusal: migration_token_stale
reassessment after the unrelated close committed with identical ancestry
```

```bash
"$source_python" - <<'PY'
from dataclasses import replace
from uuid import uuid4

from gyldan_core import HandleEnum, NotAllowed, PropertyDescriptor, PropertyType
from test_reference_migration_publication import _assess, _split_proposal, _stage, _world

_, root, subject, _, _ = _world()
cow = root.create_handle(HandleEnum.COW)
overlay = cow.create_handle(HandleEnum.OVERLAY)
before = overlay.get_version()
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
_stage(overlay, prepared, assessment)
assert overlay.transaction_info().base == before
root.close()
assert overlay.get_version() == before
try:
    overlay.commit()
except NotAllowed as failure:
    assert failure.reason == "migration_token_stale"
    print("frozen root close caused final Reference seal refusal:", failure.reason)
else:
    raise AssertionError("expected frozen root close to invalidate the Reference seal")
assert overlay.get_version() == before and not overlay.in_transaction()
cow.start_transaction()
cow.rollback()
prepared, assessment = _assess(overlay, proposal)
assert assessment.eligible
overlay.start_transaction()
_stage(overlay, prepared, assessment)
overlay.commit()
assert overlay.get_version().layers[1:] == before.layers[1:]
print("reassessment after the unrelated close committed with identical ancestry")
PY
```

### Exact Shared control

Ran in the Shared environment above against a system-temp catalog. It exited 0 and printed:

```text
Shared committed despite frozen root close, with identical ancestry
read-only reopen preserved the local Migration and frozen coordinates
```

```bash
"$native_python" - <<'PY'
import sys
sys.path.insert(0, "gyldan-shared-py/tests")

from conftest import _discard, _new_root, _seed
from gyldan import ObjectHandle
from gyldan.migrations import check_migrations, prepare_schema_change, stage_schema_change
from gyldan_core import HandleEnum, NotThere
from gyldan_shared import Catalog
from test_migration_publication_integration import RunWithNote, _head, _run_records

path = _new_root()
try:
    database, _ = _seed(path)
    catalog = Catalog(path)
    with catalog.open(database_id=database) as storage:
        root, _, _, _ = _run_records(storage, 125)
        cow = root.create_handle(HandleEnum.COW)
        overlay = cow.create_handle(HandleEnum.OVERLAY)
        handle = ObjectHandle(overlay)
        before = overlay.get_version()
        root_before = root.get_version()
        proposal = prepare_schema_change(handle, {"name": "note", "definition": RunWithNote})
        report = check_migrations(proposal)
        assert report.eligible and report.token is not None
        with handle.transaction() as attempt:
            stage_schema_change(attempt, proposal, report.token)
            root.close()
            assert root.get_version() == root_before
            assert overlay.get_version() == before
            assert overlay.transaction_info().attempt == attempt.attempt
        after = overlay.get_version()
        head = _head(overlay)
        assert after.layers[0].change_number == before.layers[0].change_number + 1
        assert after.layers[1:] == before.layers[1:]
        print("Shared committed despite frozen root close, with identical ancestry", flush=True)
        cow_id, overlay_id = cow.get_id(), overlay.get_id()
    with catalog.open(database_id=database, read_only=True) as storage:
        root = storage.get_handle("root")
        cow = next(item for item in root.iterator() if item.get_id() == cow_id)
        overlay = next(item for item in cow.iterator() if item.get_id() == overlay_id)
        assert overlay.get_version() == after and _head(overlay) == head
        try:
            _head(root)
        except NotThere:
            pass
        else:
            raise AssertionError("local Migration leaked to the frozen root")
        print("read-only reopen preserved the local Migration and frozen coordinates", flush=True)
finally:
    _discard(path)
PY
```

## 2. Invariant analysis

- **Reservation selection and stability.** The candidate keeps the full topology rows and filters frozen ancestors out of writer acquisition. The first COW unit remains in the live set. The sorted topology supplies a stable order. Acquisition is nonblocking, and a shifted set retries after releasing acquired writers in reverse order.
- **Attempt ownership and release.** Ordinary operations release their temporary reservations. Successful guarded staging transfers its reservations to the caller's sealed attempt, which releases them on commit or rollback. The 43-test run covered active attempts, contention, seal validation, and reopen. The new Reference probe additionally proved release after final seal refusal.
- **Frozen coordinates and durable state.** Ordinary detachment and guarded publication with an active frozen-root writer passed. The new Shared control proved both root lifecycle and local publication can complete in the same schedule while preserving the exact captured suffix. P2-6 is a Reference evidence mismatch at the closure boundary. The prior native field-split and forced replay evidence remains valid.

## 3. Risks and next action

Hold Phase 3 on `main` for alpha pending closure of State P2-6. Retain the live-writer contention and frozen-root data-commit controls when verifying the closure.
