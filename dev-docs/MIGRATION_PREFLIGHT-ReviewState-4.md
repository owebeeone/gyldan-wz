# Migration preflight State re-review, final bounded correction

**State verdict — GO for Phase 1 read-only preparation and detached assessment on `main` for alpha.** The originating counterexample for State R3 P2-1 passed on both providers. The writer, recovery and capture controls also passed. This verdict covers Phase 1 only.

## Settled tuple

The reviewed workspace commit is `980bed4335d871f06faf9d5825f2a632496bd240`. The complete member tuple is recorded in managed lock blob `aeeb01ebd42e6cfaa0d13d8096f01c26b222de9b`. GWZ reported a clean workspace on `main` at entry and exit, and the member heads matched that tuple at both checks. The base was `fd7065e697520d02eb79c141e08fd10ab6dc79c0` with lock blob `7cb63fa59dc5cf1595014dc553842995a03e30e4`. The only member revision changes were:

| Member | Reviewed commit |
| --- | --- |
| `gyldan-python` | `f37b6b51972d30622fa63e1a5c5be482eb002e71` |
| `gyldan-shared-py` | `eeeffd7cc0bcbd7620929b36abc48ce576957575` |
| `gyldan-test-py` | `cb395699c66ebdde2c8581c9d7dfd043e8c9b79a` |

The accepted Phase 0 contract at `038f0e912296a95e67aa35cdda79d87ed8306e7a` matches the reviewed tree. No tracked edits or commits were made during this review. [Contract](MIGRATION_CONTRACT.md), [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md), [remediation plan](MIGRATION_PREFLIGHT-RemPlan-3.md), [prior State review](MIGRATION_PREFLIGHT-ReviewState-3.md).

## Problem, necessity, and authorized scope

Preflight must report the selector of the actual refused assignment when a selector applies. The excluded-output counterexample established a concrete Reference discrepancy. Reference now records the attempted name, typed key and optional resolved definition at its existing detached-write exception boundary. It raises before updating the detached candidate. The correction is confined to authorized Phase 1 components and requires no change to writer admission, durable formats, lower libraries, or alpha release compatibility. [Reference assignment boundary](../gyldan-test-py/src/gyldan_testing/migrations.py#L637), [Phase 1 plan](MIGRATION_IMPLEMENTATION_PLAN.md).

## Prior finding closure

| Prior finding | Independent result | Disposition |
| --- | --- | --- |
| State R3 P2-1, Reference dropped selectors for excluded outputs | Reran the originating probe against installed Shared and Reference. A direct assignment to excluded `amount` emitted one blocking `conversion_failed` row with reason `invalid_migration_result`, the `amount` definition, and `QueryKey(None)` in each provider under both retention policies. An unknown target retained its attempted name and key with an absent definition. The tracked regression compared complete rows for excluded scalar set, excluded boolean-key removal, unknown property with integer key, a fresh same-reason exception after a caught rejection, wrong key kind and wrong value type. Both providers preserved committed values and the Version. The rejected keyed removal also preserved the detached value. | Closed. |

The closure probe also verified that an actual escaping validator failure retained its selector across both retention policies and raw and stored runners, while a fresh exception with the same reason had no selector. A valid assignment after a caught rejection still passed.

The writer-free controls passed. Cold read-only and writable peers saw the committed child value inside report and converter callbacks while an independent writer held a pending edit. The child journal and working-file bytes stayed identical and ordinary access worked afterward. After a concurrent child commit, the prepared assessment retained Version A while a cold callback reader and read-only reopen saw Version B. The trusted-capture probe refused a durable tail missing from the mapped working set without altering bytes, then ordinary writable admission recovered the exact newer Version and value. It also confirmed that closing an endpoint while a converter was parked released its pending descendant writer.

No State findings remain open. The qualification was focused on the correction and its prior State controls on Windows. Live conversion, guarded publication, bulk conversion, and COW migration and merge remain later gates.

## Verification

Ran from `/e/projects/limbo/gyldan-wz` in Git Bash. The six selected pytest cases passed, and all three scratch probes exited successfully.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml fd7065e:gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD
git diff fd7065e HEAD -- gwz.conf/gwz.lock.yml
git diff 038f0e9 HEAD -- dev-docs/MIGRATION_CONTRACT.md

suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-corrected-env"
suite_site="$suite_env/Lib/site-packages"
cmp gyldan-python/src/gyldan/migrations.py "$suite_site/gyldan/migrations.py"
cmp gyldan-test-py/src/gyldan_testing/migrations.py "$suite_site/gyldan_testing/migrations.py"
cmp gyldan-shared-py/src/gyldan_shared/_migration.py "$suite_site/gyldan_shared/_migration.py"

unset PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"

"$suite_env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  --basetemp "$suite_root/preflight-state-r4-verify" \
  gyldan-shared-py/tests/test_migration_preflight_integration.py::test_raw_assignment_selectors_match_reference_and_installed_shared \
  gyldan-shared-py/tests/test_migration_preflight_integration.py::test_read_only_storage_checks_a_real_field_split_without_a_writer \
  gyldan-shared-py/tests/test_migration_bridge.py::test_assignment_selector_tracks_the_exact_escaping_exception \
  gyldan-shared-py/tests/test_migration_bridge.py::test_shared_mutations_refuse_reference_reports_and_authoring_callbacks

"$suite_env/Scripts/python.exe" -u "$suite_root/preflight-state-r3-closure.py"
"$suite_env/Scripts/python.exe" -u "$suite_root/preflight-state-r3-pin-advance.py"
"$suite_env/Scripts/python.exe" "$suite_root/preflight-state-r2-trusted-capture.py"
```
