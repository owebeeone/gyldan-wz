# Gyldan Phase 3 guarded publication — State-axis second re-review

**Review object:** Second remediation of GyldanDB Phase 3 guarded publication on `main` for alpha. Controlling documents are `dev-docs/MIGRATION_CONTRACT.md`, `dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md`, `dev-docs/MIGRATION_PUBLICATION-RemPlan-2.md`, and the second-remediation qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** The first-remediation baseline was root `2633cf647b5c4d0a495a4fa4bd167c5afd134d11`. Entry and exit checks returned the same clean second-remediation tuple.

| Target | Candidate |
| --- | --- |
| Workspace root | `316c5726526f97e3f504dc2cc4b9dd0408822bbf` |
| Lock blob | `323ec912348e2b32245d62cfca213223871463de` |
| gyldan-core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| gyldan-engine | `a9a9089bd502c958735e46922d737385cab01188` |
| gyldan-shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| gyldan-core-py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| gyldan-test-py | `91581c606dbf411a663f812994f30973e3d8b0a9` |
| gyldan-python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| gyldan-shared-py | `5bb3a726c753b2199e8aa865d8793dfa521f6949` |

**Date:** 2026-11-25  
**Axis:** Durable state, rollback and replay, and the exact history used to establish a record's migration epoch. Independent, read-only and peer-blind for this round.

**Verdict: NO-GO** — State P2-4 is closed and the three earlier State closures stand. One new, bounded P2 blocks the gate. I pre-commit to GO on a settled revision that closes P2-5 as specified and retains the passing closure evidence.

---

## 0. Evidence base

- Read the workspace instructions, the second remediation plan and status lines 1089–1177. Checked Core requirements CORE-80–85 and contract §§6 and 7. Read the remediation diffs and traced Engine `migration_publication.h:143–176` and `338–430`, `migration_resolution.h:14–125` and `275–393`, `migration_metadata.h:1023–1085`, and `database.h:2141–2176`. Traced Reference `_migration_publication.py:458–540` and `_migration_live.py`'s path, source, and suffix resolution.
- Read the installed inheritance witness in `gyldan-shared-py/tests/test_migration_publication_integration.py:820–930`, the field-split and external-overlay tests in the same file, and the focused Engine and Reference cases. The final qualification ledger records the external-overlay replay passing on the final installation, along with both process guards and the prior cache and overlay-head witnesses. The external-overlay case passed independently on the preceding settled installation in 254.25 seconds. I inspected its exact final test and qualification evidence for this round.
- Independently reran the installed inheritance closure, one passed in 167.59 seconds, and installed field-split rollback and replay, one passed in 128.17 seconds. The Reference inheritance selection passed seven tests with 23 deselected in 2.99 seconds. The Engine Release database executable exited 0.
- The final installed native extension SHA-256 `01b4979f0a2a9fa12bde7836c9a4c6cb032a2d9a7987fe2a71efe00777e22eca` and fixture SHA-256 `c8d3fa2952646a2d11af0aa2fc0c7664aa3b965df34a8484b2ce123c068230ad` matched the qualification ledger. The review used the existing installation and system-temp test fixtures.

Ran the following Git Bash commands at entry and exit. `gwz status` reported `main` with no pending workspace changes.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD
```

The independent test commands were:

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-remediation-2-final"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
sha256sum "$stage"/shared_py_fixture.exe "$stage"/gyldan_shared/*.pyd
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests::test_ordinary_inheritance_refuses_an_unproved_migration_for_existing_records"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe
```

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
reference_tests=gyldan-test-py/tests/test_reference_migration_publication.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests" -k "unproven or empty_concept"
```

## Problem, requirement provenance, and scope

The operator authorized an atomic schema and Migration publication in the caller's transaction, with read-only preparation first, stable record identity and historical views, and exact record-local conversion and recovery. Contract §7.2 requires ambiguous conversion paths to be refused. The second remediation preserves Core's ordinary schema operations when they can establish a valid effective epoch. CORE-80 permits multiple parents between concepts, and CORE-81 defines the ordinary keyed `extends` write.

P2-5 uses those ordinary operations and two independent identity migrations with disjoint fields. It requires one root, no concurrent writers and no converter execution. Existing guarded publication already has a competing-head check. The ordinary prospective graph and writer admission supply enough evidence to apply an equivalent check there. This is within the authorized Engine and Reference scope and requires no lower-library, format, or compatibility change. Bulk conversion, COW local migration, per-hop merge and final platform qualification remain later work.

## Prior-finding closure

| State finding | Disposition | Evidence |
| --- | --- | --- |
| P2-1. Parent cutover can leave an affected overlay on a shadowing local head | **Closed, retained** | The first-remediation closure proved the blocking overlay conflict and preservation of the existing head, receipt, and fixed views across reopen. The second remediation preserves the guarded receiving-head check. The final installed ledger retains the witness and the normal inherited cutover control. |
| P2-2. A committed-only cache token bypasses live read-only refusal | **Closed, retained** | The installed witness showed both fixed and committed cache entries refused under live read-only and callback modes, with legitimate cache reuse preserved. The cache implementation and witness did not change. The final installed ledger records that selection passing. |
| P2-3. Ordinary schema commits require the journal of an unrelated retained child | **Closed, retained** | The independent first-remediation Shared fault run committed an empty concept with the child journal displaced and verified the parent after reopen. The retained-COW exclusion and early ordinary-creation route remain in place. The final Shared Debug ledger records both fault and source-rule checks passing. |
| P2-4. An ordinary `extends` edit can make existing records depend on an unproved migration path | **Closed** | The installed witness attempted the original populated-concept extension. It refused before the Version advanced, left ancestry and receipt absent, and preserved the old caption in live and fixed views, on read-only reopen, and after forced owner journal rebuild. The Engine and Reference reruns also passed. Reference cases covered an indirect extension with unchanged flattened definitions and an older record owned by a receiving overlay. Ordinary nonmigrating extension and the valid single-head, initially empty controls remained usable. |

## 1. Findings

### [P2-5] An ordinary commit can publish a first record under two incompatible migration heads

`gyldan-engine/include/gyldan/engine/migration_publication.h:375–405` detects a change in reachable head membership, then uses only the committed record set to decide whether that change must refuse. For an initially empty concept the prospective check does not test whether the resulting head set is ambiguous. Once both `extends` writes have been made, `migration_resolution.h:47–69` refuses a live record's two applicable subjects with `migration_conflict`. That refusal precedes the exact-source birth check at lines 349–366.

I reproduced this on the installed candidate. I published separate identity migrations on `MigrationRun` and `ProbePeer`, with disjoint property names. In one ordinary root transaction, I created the first `ProbeTask` record before writing its `extends` entries to both concepts. The commit advanced the Version and published the two ancestry entries. The new record's `caption` read then refused with `migration_conflict` both in the same session and after a fresh read-only open. No transaction opened on either read. The ordinary commit therefore persisted a record that normal current reads could not resolve. This reproducer uses an existing empty concept and the same create-before-extension ordering that the remediation explicitly supports for a valid single head.

**Classification:** Bounded correctness defect. The ordinary commit must apply the same prospective path rule as guarded publication before it can put records under competing subjects. `migration_publication.h:143–176` already checks competing subjects in the guarded route. Account for pending creations and any newly defined concepts through which they can enter such a path. Preserve the valid single-head empty-concept controls and ordinary inheritance that does not involve migrations. This correction needs no new transaction, journal format or authority architecture.

**Closure:** Repeat the sequence through Engine, Reference and installed Shared. A failed ordinary publication must preserve the Version, leave both relationship entries and the pending record absent, and leave no receipt through healthy reopen and forced replay. Exercise both creation orders and a new concept defined in the same transaction. Keep the current single-head tests passing.

**Exact independent probe:** Ran the following in the final installed environment above with the existing system-temp catalog fixture. It exited 0 and produced:

```text
ordinary commit advanced the root Version with the first record and two heads
committed record read refused: migration_conflict
committed record read refused: migration_conflict
```

```bash
"$native_python" - <<'PY'
import sys
sys.path.insert(0, "gyldan-shared-py/tests")

from conftest import _discard, _new_root, _seed
from gyldan import concept
from gyldan.migrations import check_migrations, prepare_schema_change, stage_schema_change
from gyldan_core import NotAcceptable, PropertyType, PropertyValue
from gyldan_shared import Catalog
from test_migration_publication_integration import ProbeTask, RunWithNote, _run_records

@concept(name="ProbePeer")
class ProbePeer:
    detail: str

@concept(name="ProbePeer")
class ProbePeerTarget:
    detail: str
    peer_note: str

def expect_conflict(reader, identity):
    try:
        reader.reading(identity, "caption")
    except NotAcceptable as refusal:
        assert refusal.reason == "migration_conflict"
        assert reader.transaction_info() is None
        print(f"committed record read refused: {refusal.reason}", flush=True)
    else:
        raise AssertionError("expected conflicting reachable migration heads")

root = _new_root()
try:
    database, _ = _seed(root)
    catalog = Catalog(root)
    with catalog.open(database_id=database) as storage:
        backend, handle, _, _ = _run_records(storage, 125)
        with handle.transaction():
            handle.define(ProbeTask)
            handle.define(ProbePeer)
        for name, definition in (("add_note", RunWithNote), ("add_peer_note", ProbePeerTarget)):
            proposal = prepare_schema_change(handle, {"name": name, "definition": definition})
            report = check_migrations(proposal)
            assert report.eligible and report.token is not None
            with handle.transaction() as attempt:
                stage_schema_change(attempt, proposal, report.token)
        parents = tuple(
            backend.get_concept(name).get_instance_id() for name in ("MigrationRun", "ProbePeer")
        )
        task = backend.get_concept("ProbeTask").get_instance_id()
        before = backend.get_version()
        with backend.transaction():
            record = backend.create_record("ProbeTask", {"caption": "first caption"})
            for parent in parents:
                backend.get_instance(task).set_keyed_property(
                    "extends", parent, PropertyValue(parent, PropertyType.CONCEPT_INSTANCE)
                )
        after = backend.get_version()
        assert after.layers[0].change_number == before.layers[0].change_number + 1
        assert all(backend.concept_is_a(task, parent) for parent in parents)
        print("ordinary commit advanced the root Version with the first record and two heads", flush=True)
        expect_conflict(backend, record)
    with catalog.open(database_id=database, read_only=True) as storage:
        reader = storage.get_handle("root")
        assert reader.get_version() == after
        assert all(reader.concept_is_a(task, parent) for parent in parents)
        expect_conflict(reader, record)
finally:
    _discard(root)
PY
```

## 2. Invariant analysis

- **Exact birth evidence.** Engine resolves the stored path and validates the exact publisher and receiving source and target snapshots before skipping any step. For an owner in the edge's receiving ancestry, it uses record absence at the pinned source. For an owner below the saved target, `receiving_step` requires the intervening layer's recorded creation Version to contain that target. This prevents newer prepended local data from standing in for the exact source. Reference likewise verifies the epoch graphs and exact source history and checks the owning layer's captured birth ancestry before skipping. The populated direct, indirect and overlay-owned witnesses check that the correction does not treat an older record as newly born.
- **Attempt, rollback and historical isolation.** The latest installed field split again showed the same live aliases changing in the exact caller attempt, with an independent observer and fixed historical views retaining their old state. Rollback removed candidate schema and receipt state, and a later read-triggered rollback did not advance the published Version.
- **Publication and conversion recovery.** Healthy reopen and forced owner replay restored exact source and target snapshots and the stored Migration, together with the committed record patch and receipt. Rejected and rolled-back effects were absent. The final external-input ledger records the local overlay value surviving later parent assignment and replay without another conversion, with untouched fields continuing to inherit. The read paths that reject P2-5 run before writer enlistment.

## 3. Risks and next action

Keep Phase 3 gated on `main` for alpha. Close the bounded prospective-path defect before advancing to bulk conversion or later qualification. The focused original-finding closures and rollback, reopen and replay evidence remain in place.
