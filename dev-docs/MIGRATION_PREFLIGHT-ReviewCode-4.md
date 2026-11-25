# Migration preflight — Code-axis final bounded re-review

**Verdict — GO for Phase 1 on `main` for alpha.** All three Code findings from the previous review are closed. This verdict accepts detached preparation and read-only preflight only.

## Settled object and scope

I reviewed workspace commit `980bed4335d871f06faf9d5825f2a632496bd240`, managed lock blob `aeeb01ebd42e6cfaa0d13d8096f01c26b222de9b`, against `fd7065e697520d02eb79c141e08fd10ab6dc79c0`. GWZ reported a clean `main` at entry and exit. The live member revisions matched the lock. The accepted contract and implementation plan remain byte-identical to `038f0e912296a95e67aa35cdda79d87ed8306e7a`. [Managed lock](/E:/projects/limbo/gyldan-wz/gwz.conf/gwz.lock.yml), [Third remediation plan](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_PREFLIGHT-RemPlan-3.md), [Prior Code review](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_PREFLIGHT-ReviewCode-3.md)

| Changed member | Settled revision |
| --- | --- |
| `gyldan-python` | `f37b6b51972d30622fa63e1a5c5be482eb002e71` |
| `gyldan-shared-py` | `eeeffd7cc0bcbd7620929b36abc48ce576957575` |
| `gyldan-test-py` | `cb395699c66ebdde2c8581c9d7dfd043e8c9b79a` |

The operator requires committed-view preflight before opening the publisher’s writer. The reported defects affected which executable artifacts that preflight attests, the property and key it identifies on failure, and whether equivalent provider calls invoke the converter. Each correction uses an existing boundary in an authorized member. The installed qualification exercises those boundaries through the existing runner and provider interfaces. The correction introduces no repository or infrastructure prerequisite. [Authorized boundary](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:64), [Phase 1 plan](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:817)

## Prior Code findings

| Finding | Independent closure |
| --- | --- |
| R3 P2-1 — A declared package can derive its export from an unverified artifact | **Closed.** A verified module’s ordinary imports now use the current built-in runner’s scoped importer throughout initialization and conversion. The loader records initializer dependency identities for reuse, including transitive identities reached through a cached export. The existing reproduction refused both cold and previously imported undeclared helpers and produced no detached output after changing only the helper bytes. A declared helper succeeded and a subsequent artifact replacement invalidated the initialized package. Relative imports, imports from a called helper function, ordinary host execution outside the migration scope, and explicit host attestation all passed. [Import scope](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:77), [Initializer evidence](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:405), [Regression cases](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/test_migration_runner.py:782) |
| R3 P2-2 — The same refused assignment loses its selector in Reference | **Closed.** Early Reference assignment refusals carry the attempted property, typed key and resolved definition when available. The installed Shared and Reference integration test compared complete report rows for excluded scalar and keyed operations and an unknown target name under both validator policies. A fresh same-reason exception after a caught refusal had no selector. The rejected operations preserved committed values and versions. [Reference assignment](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:638), [Matched provider regression](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_preflight_integration.py:214) |
| R3 P2-3 — Provider runtime checks disagree on canonical text returned by a string subtype | **Closed.** The Shared bridge now requires an exact Python string, matching Reference. Both providers accepted plain canonical text and invoked the runner once. A harmless string subtype returned `migration_runtime_mismatch` with an unreadable blocking row, an absent runtime digest and no further invocation. [Shared type check](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/migration_bridge.h:603), [Shared regression](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_bridge.py:160), [Reference regression](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:744) |

I found no new blocking Code finding in the focused re-review.

## Verification

The installed Python runner suite passed **31 tests**. The installed Shared and Reference selection passed **35 tests**. The three installed Python modules matched the checkout. The built and installed Shared extension both had SHA-256 `a83e245e29f5e049513215df6225df468356e1c0a4eb3727be5fa6509b865518`. I used the existing Windows build and test environment and left the checkout unchanged. [Build and test environment](/E:/projects/limbo/gyldan-wz/dev-docs/IMPLEMENTATION_STATUS.md:299)

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD
git diff fd7065e6 HEAD -- gwz.conf/gwz.lock.yml
git diff --exit-code 038f0e9 HEAD -- dev-docs/MIGRATION_CONTRACT.md dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md

suite=gyldan-shared-py/build/native/migration-preflight-corrected-env
dst="$suite/Lib/site-packages"
cmp gyldan-python/src/gyldan/migrations.py "$dst/gyldan/migrations.py"
cmp gyldan-test-py/src/gyldan_testing/migrations.py "$dst/gyldan_testing/migrations.py"
cmp gyldan-shared-py/src/gyldan_shared/_migration.py "$dst/gyldan_shared/_migration.py"
find gyldan-shared-py/build/native/Debug "$dst/gyldan_shared" -maxdepth 1 -name "_native*.pyd" -exec sha256sum {} +

export PYTHONDONTWRITEBYTECODE=1
"$suite/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-python/tests/test_migration_runner.py

export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw gyldan-shared-py/build/native/Debug/shared_py_fixture.exe)"
"$suite/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-test-py/tests/test_migration_preflight.py
```
