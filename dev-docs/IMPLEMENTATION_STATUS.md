# Migration implementation status

Updated 25 November 2026. Use `main` for migration work and alpha integration.

**Current state: Phase 0 active. Remediation awaits independent re-review.**
The concrete [MIGRATION_CONTRACT.md](MIGRATION_CONTRACT.md) defines source/target
schema identity, stored vocabulary/markers, C++/Core Py/Python signatures,
two-object Python execution, transaction adoption/lifetime/error defaults,
capture/read-set semantics and guarded single-parent publication. This is a
contract deliverable. Implementation streams are still pending.

The [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md) now includes the
approved explicit staging transaction, the stored-source examples, live
references following converted records, and the per-hop merge decisions.
The first review returned NO-GO on both axes at
`31841b8efc2e05fa0a1faa44e41df4225c1b3389`. The
[Consistency report](MIGRATION_CONTRACT-ReviewConsistency.md) and
[Safety report](MIGRATION_CONTRACT-ReviewSafety.md) independently identified
unsafe cursor attachment and stale lens tracking after lazy publication. The
[remediation](MIGRATION_CONTRACT-RemPlan.md) also settles transaction attempt
identity, closed views, overlay output ownership, COW adoption, report fields
and the Python callback boundary. Each blocking case awaits independent closure.

| Work | State | Next bounded assignment after contract freeze |
| --- | --- | --- |
| Phase 0 shared gate | First review NO-GO; revised draft ready for re-review | Retrace the original counterexamples and obtain both verdicts on the revised tuple. |
| A — authoring/assessment | Waiting for contract freeze; not launched | Python loader/facade, detached proposal/scan/report/token; G1/G2. |
| B — effective reads/metadata | Waiting for contract freeze; not launched | Core shapes/runner, Engine reader/copy/provenance/query capture/replay, Memory; G4/G5/G7. |
| C — transactions/publication | Waiting for contract freeze; not launched | Origin/adoption, implicit lifecycle, atomic batches/guards, Shared recovery; G3/G5/G6/G7. |
| D — bridge/conformance | Waiting for contract freeze; not launched | Core Py/Shared Py callback/proxies, ObjectHandle integration and independent reference cases; G1/G3/G4/G5/G7. |
| Merge/adoption integration | Waiting for basic read/publication gates | G8 dependency-closure and conflict cases after G1–G7. |

Verified by targeted source inspection: existing captured Version/query metadata,
tagged values/keys, atomic ordinary per-unit journals, unit authority, CPython
host and SHA-256 are viable extension points. No lower-dependency change has
been demonstrated necessary. Real Python native-query/capture, cross-process
guard and recovery proofs are pending; publication remains gated on them.

The phase 0 deliverables are the plan, contract and this status file.
Review the amended engineering choices before freezing the contract and
starting the implementation streams.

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
current Core Py `created_instances` method. The replacement run uses the
fresh CMake installation and current workspace Python sources.
