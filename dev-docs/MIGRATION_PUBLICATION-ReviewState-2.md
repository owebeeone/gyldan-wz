# Gyldan Phase 3 guarded publication — State-axis re-review

**Review object:** First remediation of GyldanDB Phase 3 guarded publication on `main` for alpha. The controlling documents are `dev-docs/MIGRATION_CONTRACT.md`, `dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md`, `dev-docs/MIGRATION_PUBLICATION-RemPlan.md`, and the Phase 3 remediation qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** The first candidate was workspace root `b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc`. I read the remediation diffs and candidate sources on the following clean tuple, verified at entry and exit.

| Target | Corrected revision |
| --- | --- |
| Workspace root | `2633cf647b5c4d0a495a4fa4bd167c5afd134d11` |
| Lock blob | `abe717b03ee050465864d8538605b3a1d04a595b` |
| gyldan-core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| gyldan-engine | `b4cd10a687884d54083c5b727cd722f121366125` |
| gyldan-shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| gyldan-core-py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| gyldan-test-py | `855cc7d860575db7197df61a6a8c2148527985a0` |
| gyldan-python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| gyldan-shared-py | `3b2297953e2f71164a433febd5ea44e43a13efcd` |

**Date:** 2026-11-25  
**Axis:** Durable transitions, rollback, replay, writer authority and read-capture boundaries. Independent, read-only and peer-blind for this round.

**Verdict: NO-GO** — All three original State findings are closed. One new P2 blocks the gate. I pre-commit to GO on a revision that resolves P2-4 as specified and retains the original closure evidence.

---

## 0. Evidence base

- Read the workspace instructions, remediation plan and status lines 915–1083. Checked contract §§6 and 7, including compatible ordinary schema changes, and Core requirements CORE-80–85. Traced the corrected Engine admission and graph checks in `database.h:2024–2066`, `2141–2176` and `2734–2765`, and `migration_publication.h:143–176`, `198–223` and `338–411`. Traced Reference `_migration_publication.py:458–533` and `migrations.py`'s receiving-path check. Checked the Shared Python cache selector in `native/core_provider.h:418–442`, `1122–1150` and `1195–1199`.
- Read the installed closure witnesses in `gyldan-shared-py/tests/test_migration_publication_integration.py:644–811` and the COW fault witness in `gyldan-shared/tests/native_fault_test.cpp:522–545`. The corrected extension SHA-256 `a8eec88e1195461144989426513536a68d375eb2d91c5013f893e75ce2c419b5` and replay fixture SHA-256 `98eb898f948f35a630b606d039cedf01738a0ffbd82e2fb26e4d4e9d7a73201d` matched the ledger. The installed provider Python file matched its source by SHA-256.
- `gwz status` reported `main` and no pending workspace changes at entry and exit. Both tuple checks matched the table above.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD
```

- The installed Shared closure selector passed three tests with seven deselected in 170.96 seconds. The field-split rollback and replay case passed in 139.33 seconds. The external-input overlay rollback and replay case passed in 254.25 seconds. Shared Debug `shared.native_fault` and `SourceRules` both passed in 31.67 seconds total. These commands used the existing installation and binaries.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-remediation-settled"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
sha256sum "$stage"/shared_py_fixture.exe "$stage"/gyldan_shared/*.pyd
sha256sum gyldan-shared-py/src/gyldan_shared/core_provider.py "$stage"/gyldan_shared/core_provider.py
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" -k "read_only_live_migration_refusal or committed_local_overlay_head or ordinary_overlay_schema_commit"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests::test_publication_overlay_keeps_the_accepted_external_value_across_replay"
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure -R '^(shared[.]native_fault|SourceRules)$'
```

## Problem, requirement provenance, and scope

The operator authorized read-only preparation and assessment followed by atomic publication of the exact schema and Migration in the caller's transaction. Record-local conversion must preserve identity and history, and committed results and receipts must recover together. Contract §7.2 limits ordinary post-migration schema changes to proven compatible additions and requires the proof to cover the receiving views. CORE-81 supplies the ordinary `extends` route that exposed P2-4.

The corrected receiving-path check, cache selector and ordinary commit guard use the existing provider and journal boundaries. The new failure requires one ordinary root transaction after a successful identity migration. It needs no cross-record callback, concurrency, merge, COW local migration, or store damage. A prospective affected-set check in Engine and Reference can close it within the authorized Phase 3 components. The journal, catalog, mapped store and validator remain reference dependencies. Later bulk, merge and platform gates remain outside this re-review.

## Original-finding closure

| Original State finding | Disposition | Independent closure evidence |
| --- | --- | --- |
| P2-1. Parent cutover can leave an affected overlay on a shadowing local head | **Closed** | The installed test committed an independent overlay note transition and receipt. Parent split assessment was ineligible with a blocking `migration_conflict` on the overlay. Both Versions, the overlay's head and receipt, and fixed initial views remained intact before and after reopen. Engine checks effective head ownership and competing subjects at assessment and checks the pinned evidence again under the staging reservations. The ordinary inherited parent cutover remained covered by the external-input overlay test. |
| P2-2. Committed-only cache token bypasses the live read-only refusal | **Closed** | The installed test reused both a committed-only and a fixed transient reading against the same live read-only request. Cached and uncached live reads refused with `migration_requires_write` and opened no transaction. The callback case refused with `migration_transaction_control`. Equivalent committed, fixed, writable-current and already-current read-only observations still reused the cache. The native selector separates live, live read-only, live callback and transient reads while preserving the reported capture identity. |
| P2-3. Ordinary schema commit requires an unrelated retained child's journal | **Closed** | The installed Shared fault case displaced an unadmitted COW child's journal and committed a new empty concept on the parent. The child remained unadmitted, the journal stayed displaced, and a fresh read-only parent open saw the new concept. Engine skips these captures for new schema records that leave prior bindings alone and excludes retained COW descendants from ordinary direct-tail captures. The installed ordinary overlay test also preserved its original pinned ancestry after a parent data write. |

## 1. Findings

### [P2-4] An ordinary `extends` commit can make existing records depend on an unproved migration path

Engine builds both graphs in `gyldan-engine/include/gyldan/engine/migration_publication.h:350–365`, but the direct-tail guard selects protected concepts solely by derivation in the **before** graph at lines 375–384. A previously unrelated existing concept can therefore gain a migrated ancestor without entering the compatibility proof. When the migrated ancestor itself has no change, the guard reports no need for authority and `database.h:2163–2165` lets the ordinary commit continue. Reference uses the same pre-edit selection in `_migration_publication.py:458–482`.

On the corrected installed Shared candidate, I created `ProbeTask` with an existing `caption` value, independently published an identity migration adding an optional `note` to `MigrationRun`, and then committed `ProbeTask extends MigrationRun` through the ordinary API. The commit advanced the root Version. The next current read of the existing task's unchanged `caption` raised `schema_changed` with no open transaction. A fresh read-only open at the new Version repeated the refusal. The fixed pre-edit view remained readable in both sessions.

The live reader discovers `MigrationRun` as the effective migration subject after the commit. It then rejects the added ancestry when comparing the exact previous target with the effective graph for the existing record. See `gyldan-engine/include/gyldan/engine/migration_resolution.h:292–300` and `347–375`, and `migration_metadata.h:975–1003`. The failure makes the existing record inaccessible through normal current reads even though the publication reported success.

Classify previously existing concepts from both graphs and check effective migration participation before an ordinary commit is considered unrelated. Refuse a newly reachable migration path for existing records if the commit cannot establish the exact compatible path. Preserve ordinary unrelated commits and the new empty-concept path. This is a bounded guard defect. A closure fix can use the existing graph comparison and requires no journal or public interface redesign.

Add the witness to the Engine/Shared and Reference qualification. Assert that the ordinary invalid extension refuses before advancing Version, exposes no partial ancestry or receipt, and leaves the existing caption readable in the live handle, a fresh reopen and a forced journal rebuild. Retain a successful ordinary extension with no migration involvement.

**Exact probe.** Ran in the installed environment above, using only a temporary catalog created and removed by the test fixture. The command exited 0 and printed the successful ordinary commit followed by two `schema_changed` refusals.

```bash
"$native_python" - <<'PY'
import sys
sys.path.insert(0, "gyldan-shared-py/tests")

from conftest import _discard, _new_root, _seed
from gyldan import concept, instance_id
from gyldan.migrations import check_migrations, prepare_schema_change, stage_schema_change
from gyldan_core import PropertyType, PropertyValue, SchemaChanged
from gyldan_shared import Catalog
from test_migration_publication_integration import RunWithNote, _run_records

@concept(name="ProbeTask")
class ProbeTask:
    caption: str

def expect_refusal(reader, record):
    try:
        reader.reading(record, "caption")
    except SchemaChanged as refusal:
        assert refusal.reason == "schema_changed"
        assert reader.transaction_info() is None
        print(f"existing record current read refused: {refusal.reason}", flush=True)
    else:
        raise AssertionError("existing record remained readable")

root = _new_root()
try:
    database, _ = _seed(root)
    catalog = Catalog(root)
    with catalog.open(database_id=database) as storage:
        backend, handle, _, _ = _run_records(storage, 125)
        with handle.transaction():
            handle.define(ProbeTask)
        with handle.transaction():
            task = instance_id(handle.create("ProbeTask", caption="prior caption"))
        run = backend.get_concept("MigrationRun").get_instance_id()
        proposal = prepare_schema_change(
            handle, {"name": "add_note", "definition": RunWithNote}
        )
        report = check_migrations(proposal)
        assert report.eligible and report.token is not None
        with handle.transaction() as attempt:
            stage_schema_change(attempt, proposal, report.token)
        before = backend.get_version()
        assert backend.reading(task, "caption").value.value == "prior caption"
        with handle.transaction():
            backend.get_concept("ProbeTask").set_keyed_property(
                "extends", run, PropertyValue(run, PropertyType.CONCEPT_INSTANCE)
            )
        after = backend.get_version()
        assert after.layers[0].change_number == before.layers[0].change_number + 1
        print("ordinary extends commit advanced the root Version", flush=True)
        expect_refusal(backend, task)
        assert backend.at(before).reading(task, "caption").value.value == "prior caption"
    with catalog.open(database_id=database, read_only=True) as storage:
        reopened = storage.get_handle("root")
        assert reopened.get_version() == after
        expect_refusal(reopened, task)
        assert reopened.at(before).reading(task, "caption").value.value == "prior caption"
finally:
    _discard(root)
PY
```

## 2. Invariant analysis

- **Exact caller ownership and rollback.** The installed field-split case verified that held aliases exposed the converted fields in the caller's attempt while an independent reader saw the old state. Explicit rollback removed the staged Migration and receipt and restored the old fields on the held object. The separate implicit rollback removed its staged receipt and left the publication Version in place. Fixed historical reads retained the captured values.
- **Whole publication and conversion recovery.** Ordinary reopen and forced owner journal replay recovered the exact schema snapshots and stored Migration together with the accepted record values and receipt. Rejected publication state and rolled-back conversions were absent. Replay of the accepted state succeeded without a runner.
- **Ordinary overlay ownership.** After implicit rollback, the changing external input was read again and both live aliases acquired the accepted value of 8. The committed local value and exact receipt survived a later parent write of 99, read-only reopen and forced child rebuild. The untouched title still inherited the parent's latest value.
- **Limits of the independent runs.** The corrected subprocess authority and broader Reference results are recorded in the qualification ledger. This re-review independently exercised the COW fault, installed closure witnesses and the two replay cases. The new `extends` probe exercised a healthy reopen. Its forced rebuild is a proposed closure test.

## 3. Risks and next action

Keep Phase 3 gated on `main` for alpha. Correct the direct-tail affected-set check for existing concepts that newly inherit a migration, then verify P2-4 on the settled tuple while retaining the passing publication, rollback and replay cases.
