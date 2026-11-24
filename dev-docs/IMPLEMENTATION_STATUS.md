# Migration implementation status

Updated 25 November 2026. Use `main` for migration work and alpha integration.

**Current state: Phase 0 accepted on `main` for alpha. Read-only preflight implementation is active.**
The draft [migration contract](MIGRATION_CONTRACT.md) records proposed
schema identity, stored vocabulary, interfaces, transaction and capture
semantics, and guarded publication.

The [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md) now includes the
approved explicit staging transaction, the stored-source examples, live
references following converted records, and the per-hop merge decisions.
The first review returned NO-GO on both axes at
`31841b8efc2e05fa0a1faa44e41df4225c1b3389`. The
[Consistency report](MIGRATION_CONTRACT-ReviewConsistency.md) and
[Safety report](MIGRATION_CONTRACT-ReviewSafety.md) independently identified
unsafe cursor attachment and stale lens tracking after lazy publication. The
[remediation](MIGRATION_CONTRACT-RemPlan.md) addressed the original findings
on transaction attempt identity, closed views, overlay output ownership, COW
adoption, report fields and the Python callback boundary.

The [Consistency re-review](MIGRATION_CONTRACT-ReviewConsistency-2.md) and
[Safety re-review](MIGRATION_CONTRACT-ReviewSafety-2.md) both returned NO-GO
at `e94990210558b8980c65015fe6c33d4ed7ddb216`. The reviewers classified
three independent new architectural root causes in the revised contract:

| Finding | Impact |
| --- | --- |
| Safety P1-3 | An overlay can commit a converted value backed only by a virtual parent evaluation. Reopen can lose that accepted value or rerun the converter and return a different result. |
| Consistency P2-9 | In a single COW adoption of A→B→C, no committed child Version represents B. The draft cannot recover the exact intermediate graph and computed inputs for the second step. |
| Safety P2-6 | The COW adoption record names parent history outside the child's data ancestry. The draft does not tell journal recovery how to discover and validate that required prefix before replaying the child. |

The prior review loop stopped at the third new architectural root cause.
The operator authorized a focused redesign that keeps ordinary overlay and
COW semantics, separates schema publication from record conversion, and
addresses the outstanding digest, facade guard and proposal name findings.
The [redesign record](MIGRATION_CONTRACT-Redesign.md) maps each finding to
the replacement rule and its qualification case. The earlier verdicts apply
to their reviewed revisions.

At `baf427c8cc61bbf3b325e2c42c6578e4b0bff8af`, both redesign reviewers
verified that the replacement rules close the original counterexamples.
The [Consistency](MIGRATION_CONTRACT-Redesign-ReviewConsistency.md) and
[Safety](MIGRATION_CONTRACT-Redesign-ReviewSafety.md) verdicts found a
shared gap in effective reads at reused storage names. Safety also found an
ambiguity in recovery with descendant assessment evidence. The
[correction](MIGRATION_CONTRACT-Redesign-RemPlan.md) specifies projection
masks, replay dependency boundaries and the public runner clear operation.
The [Consistency re-verdict](MIGRATION_CONTRACT-Redesign-ReviewConsistency-2.md)
approved that correction at `c9891770c4eb2284e9520910bdb822a1530f062b`.
The [Safety re-verdict](MIGRATION_CONTRACT-Redesign-ReviewSafety-2.md) confirmed
both original Safety fixes and found that an initially empty slot could
hide a future incompatible parent fallback. The
[second correction](MIGRATION_CONTRACT-Redesign-RemPlan-2.md) adds the
structural fallback refusal.

**Phase 0 accepted at `038f0e912296a95e67aa35cdda79d87ed8306e7a`**
after the [Consistency](MIGRATION_CONTRACT-Redesign-ReviewConsistency-3.md)
and [Safety](MIGRATION_CONTRACT-Redesign-ReviewSafety-3.md) re-verdicts reported
GO on the same root and member tuple. Acceptance covers the contract and
implementation plan. Executable feature qualification is pending.

| Work | State | Next bounded assignment after contract freeze |
| --- | --- | --- |
| Phase 0 shared gate | Accepted at `038f0e9` | Implement and qualify read-only preflight first. |
| A — authoring/assessment | Waiting for contract freeze; not launched | Python loader/facade, detached proposal/scan/report/token; G1/G2. |
| B — effective reads/metadata | Waiting for contract freeze; not launched | Core shapes/runner, Engine reader/copy/provenance/query capture/replay, Memory; G4/G5/G7. |
| C — transactions/publication | Waiting for contract freeze; not launched | Origin/adoption, implicit lifecycle, atomic batches/guards, Shared recovery; G3/G5/G6/G7. |
| D — bridge/conformance | Waiting for contract freeze; not launched | Core Py/Shared Py callback/proxies, ObjectHandle integration and independent reference cases; G1/G3/G4/G5/G7. |
| COW local migration and merge | Waiting for basic read/publication gates | G8 birth-view, local chain, journal recovery and per-hop conflict cases after G1–G7. |

Verified by targeted source inspection: existing captured Version/query metadata,
tagged values/keys, atomic ordinary per-unit journals, unit authority, CPython
host and SHA-256 are viable extension points. No lower-dependency change has
been demonstrated necessary. Real Python native-query/capture, cross-process
guard and recovery proofs are pending; publication remains gated on them.

The plan, contract, reviews and status record the Phase 0 work. Migration
preflight, live conversion, guarded publication, the focused rollback and replay
pass, bulk conversion, COW local migration and merge qualification are pending.

## Existing behavior baseline

Commands are from the workspace root in Git Bash. These check the starting
implementation and do not qualify migrations.

```bash
gwz status
gwz forall -- git rev-parse HEAD
PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)" \
  gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -q -p no:cacheprovider gyldan-python/tests
```

GWZ reported a clean workspace on `main` at the initial review tuple.
The Python object suite ran on CPython 3.13.5 and passed all 90 tests.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$(cygpath -aw gyldan-core-py/src)" \
  gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -q -p no:cacheprovider gyldan-core-py/tests
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release \
  --target gyldan_engine_replay_test gyldan_engine_transaction_test gyldan_engine_model_view_test --parallel 2
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows \
  -C Release --output-on-failure -R "^engine[.](replay|transaction|model_view)$"
```

Core Py passed all 40 tests. After rebuilding the Windows Release Engine
targets, replay, transaction and model-view checks passed (3/3).

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)" \
  gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -q -p no:cacheprovider gyldan-test-py/tests
```

The reference provider passed 140 tests with 1 skip. Before the Validator
DLL path was configured, the regex case failed to load the native primitive.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-shared-py/build/native --config Debug \
  --target _native shared_py_fixture --parallel 2
"$cmake_path" --install gyldan-shared-py/build/native --config Debug \
  --prefix gyldan-shared-py/build/native/migration-baseline
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw gyldan-shared-py/build/native/Debug/shared_py_fixture.exe)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-shared-py/build/native/migration-baseline);$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_core_provider.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_native_contract_edges.py
```

The rebuilt Shared Python extension and fixture completed successfully. An
earlier run against the cached Shared package failed because it lacked the
current Core Py `created_instances` method. The broader baseline command
above was interrupted after the isolated reopen check exposed the reused
environment problem. The corrected baseline below covers the targeted cases.

With the same Shared environment, the focused history check passed both tests:

```bash
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -xq -p no:cacheprovider gyldan-shared-py/tests/test_history_binding.py
```

The reopen case uses a subprocess with `python -I`, which ignores
`PYTHONPATH`. Its first isolated invocation picked up the stale Shared
package from the reused environment. Installing the freshly built package
and current Python sources into a separate environment fixed the test entry
point. The fixed-history, rollback and validator-reopen checks then passed
all four tests:

```bash
suite_root=gyldan-shared-py/build/native
python -m venv --without-pip "$suite_root/migration-baseline-env" || exit
suite_site="$suite_root/migration-baseline-env/Lib/site-packages"
cp -R "$suite_root/round5-test-env/Lib/site-packages/." "$suite_site/" || exit
cp -R gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan "$suite_site/" || exit
cp -R "$suite_root/migration-baseline/gyldan_shared" "$suite_site/" || exit
cp -R gyldan-validator/python/gyldan_validator "$suite_site/" || exit
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
"$suite_root/migration-baseline-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider gyldan-shared-py/tests/test_core_provider.py::test_persistent_reopen_fixed_history_and_rollback gyldan-shared-py/tests/test_core_provider.py::test_property_validator_enforces_writes_and_persists_on_reopen gyldan-shared-py/tests/test_history_binding.py
```
