# Migration implementation status

Updated 25 November 2026. Use `main` for migration work and alpha integration.

**Current state.** Phases 0 and 1 are accepted on `main` for alpha.
The operator [accepted Phase 2 for record-local live conversion](#phase-2-operator-acceptance).
[Phase 3 guarded publication is accepted](#phase-3-acceptance) at `5c1fb11`
after independent GO verdicts on the Reference frozen-boundary corrections.
[Phase 4 bulk conversion is accepted](#phase-4-acceptance) at `cae596d`.
[Phase 5 COW and direct-parent merge is accepted](#phase-5-acceptance) at
`948bacc` after both independent re-verdicts reported GO.
[Final Raspberry Pi qualification passed](#raspberry-pi-release-qualification)
on the same locked member revisions. The requested alpha migration
qualification is complete.

The [migration contract](MIGRATION_CONTRACT.md) records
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

| Work | State | Outstanding work |
| --- | --- | --- |
| Phase 0 shared gate | Accepted at `038f0e9` | |
| A — authoring/assessment | Phase 1 accepted | |
| B — effective reads/metadata | Phase 2 accepted for record-local live conversion at `8944cd1` by operator decision | |
| C — transactions/publication | Phase 3 accepted at `5c1fb11`. Phase 4 accepted at `cae596d`. | |
| D — bridge/conformance | Phases 1–5 accepted in the supported record-local scope. Windows and Raspberry Pi qualified. | |
| COW local migration and merge | Phase 5 accepted at `948bacc` | |

Verified by targeted source inspection: existing captured Version/query metadata,
tagged values/keys, atomic ordinary per-unit journals, unit authority, CPython
host and SHA-256 are viable extension points. No lower-dependency change has
been demonstrated necessary. Installed native query, capture and live
conversion replay results are recorded below. Cross-process publication guards
and publication recovery passed targeted Windows checks.

The focused Phase 3 rollback and replay pass, Phase 4 bulk conversion,
and Phase 5 COW local migration and per-hop merge are accepted. All three
plan examples passed on Reference and installed Windows Shared Python.
Raspberry Pi Release on external XFS passed 183 tests with seven skips
and no failures or errors. Cross-record converter reads remain outside
the supported alpha scope under the operator decision.

## Phase 1 read-only preflight

Windows Core built successfully. All 54 Core unit tests passed. The three
migration encoding and callback tests plus the source rules check passed
after rebuilding with the integration include-order regression.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-core/build/r1-011-Windows --config Debug --target core_tests --parallel 2
gyldan-core/build/r1-011-Windows/tests/Debug/core_tests.exe
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-core/build/r1-011-Windows \
  -C Debug --output-on-failure -R "^(MigrationEncoding|MigrationCallbacks)[.]|SourceRules"
```

The first installed Shared preflight run passed the public Python field split
from a read-only endpoint, the failing overlay validator under both policies,
and the default-only proposal without materializing a value (3/3). In that
environment existing Shared session-lifetime, history, rollback and reopen
checks passed 6 tests with 1 skip. Final provider qualification uses the
settled Phase 1 source.


The Windows Engine Release checks passed 7/7, including the installed package
consumer. The Memory facade and source rules passed 2/2. The Memory migration
test compared the committed Versions and captured journal before and after
assessment. Engine uses the existing `gyldan-json` package to validate
canonical native manifests.

```bash
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --parallel 2 \
  --target gyldan_engine_migration_test gyldan_engine_database_test \
  gyldan_engine_replay_test gyldan_engine_transaction_test gyldan_engine_model_view_test
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows \
  -C Release --output-on-failure \
  -R "^engine[.](migration|database|replay|transaction|model_view)$|^Engine[.]SourceRules$|^Consumer[.]package$"
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release \
  --target gyldan_memory_database_test --parallel 2
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-memory/build/release-Windows \
  -C Release --output-on-failure -R "^memory[.]database$|Memory[.]SourceRules"
```

The combined Core Py, reference-provider and Python object suites passed 293
tests with 1 skip before the final reference scope case was added. The final
migration-focused run passed 24 tests, including that additional case.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests

gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-core-py/tests/test_migration_identity.py gyldan-python/tests/test_migration_runner.py
```

The installed Shared preflight, bridge, lifetime, history, rollback and reopen
suite passed 10 tests with 1 skip. The separate environment uses the Python
dependencies from the existing migration baseline and the current member
sources. Build fixtures and environment are under the ignored build directory.

```bash
suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-env"
python -m venv --without-pip "$suite_env"
cp -R "$suite_root/migration-baseline-env/Lib/site-packages/." "$suite_env/Lib/site-packages/"
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-shared-py/build/native --config Debug --target _native shared_py_fixture --parallel 2 || exit
suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-env"
suite_site="$suite_env/Lib/site-packages"
cp -R gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$suite_site/" || exit
"$cmake_path" --install "$suite_root" --config Debug --prefix "$suite_site" || exit
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
"$suite_env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_persistent_reopen_fixed_history_and_rollback \
  gyldan-shared-py/tests/test_core_provider.py::test_property_validator_enforces_writes_and_persists_on_reopen
```

Independent [Code](MIGRATION_PREFLIGHT-ReviewCode.md) and
[State](MIGRATION_PREFLIGHT-ReviewState.md) reviews returned NO-GO at
`e71f5d0f8f21898fc13f0cfacb76462b7742f205`. They found concrete gaps in
nonrepairing admission, callback mutation, session close, captured writer state,
validation, canonical evidence and dependency attestation. The
[remediation plan](MIGRATION_PREFLIGHT-RemPlan.md) identifies each closure case.

The corrected Shared admission pins committed participant views without
opening a writer, installing an ordinary participant entry, or attempting
recovery. The installed Shared recovery case removes the child's derived
working set from discovery, verifies refusal and an untouched journal, and
then confirms ordinary writable recovery from that journal. Native and
reference assessments use the same canonical evidence for copied data,
rebound bindings, retained validator failures and retained COW views.

The Core and Memory commands above passed again on the remediation sources.
The Shared Release native-open and source rules checks passed 2/2.

```bash
"$cmake_path" --build gyldan-shared/build/release-Windows --config Release \
  --target shared_native_open_test --parallel 2
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-shared/build/release-Windows \
  -C Release --output-on-failure -R "^shared[.]native_open$|^SourceRules$"
```

The corrected Engine Release checks passed 7/7 using the same CTest
selection above, after rebuilding `gyldan_engine_migration_test` and
`gyldan_engine_database_test`. The installed Shared Debug command above
passed 13 tests with 1 platform skip after rebuilding both targets and
installing the current sources. This covers all four public preflight cases,
callback mutation and concurrent close, as well as the existing fixed-view,
rollback and reopen controls.

The focused Python migration command above passed 36 tests on the corrected
sources. It covers verified execution provenance, report truth conversion,
copied-target dependency reads, and preserving error attribution when a
converter catches an invalid assignment and later raises a separate error.

The combined Python regression on the first remediation passed 306 tests
with 1 skip. Use the same validator and source environment above:

```bash
gyldan-shared-py/build/native/migration-preflight-env/Scripts/python.exe \
  -m pytest -q -p no:cacheprovider gyldan-python/tests gyldan-core-py/tests gyldan-test-py/tests
```

The fresh [Code](MIGRATION_PREFLIGHT-ReviewCode-2.md) and
[State](MIGRATION_PREFLIGHT-ReviewState-2.md) reviews returned NO-GO at
`d7bde6b3563b5418884335d68ddc9e3e33fec8ab`. They verified the original recovery
and mutation counterexamples, and independently found that Shared could
misattribute a fresh converter failure to a previously caught assignment.
They also found unverified package-child imports, differing reference read
evidence and runtime reasons, and refusal of a supported cold callback read.
The [second remediation plan](MIGRATION_PREFLIGHT-RemPlan-2.md) tracks all
five corrections. Live conversion follows Phase 1 acceptance.

The second correction passed the Windows tests below. Native and reference
assessments produced byte-identical canonical read sets for reference
acquisition alone (14 rows) and with explicit schema reads (16 rows). Tests
also covered the named runtime/dependency refusal, an independent error with
the same reason as a caught assignment, and healthy callback reads before
ordinary child admission on both read-only and writable Shared peers.

Core passed 54 tests and the focused CTest selection passed 4. Memory and
native Shared each passed 2. The Engine Release selection passed 7 using the
same targets and commands as the first correction. Installed Shared Debug
passed 20 tests with 1 platform skip. The combined Python suites passed 321
tests with 1 skip.

```bash
suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-corrected-env"
python -m venv --without-pip "$suite_env"
cp -R "$suite_root/migration-baseline-env/Lib/site-packages/." "$suite_env/Lib/site-packages/"
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-shared-py/build/native --config Debug --target _native shared_py_fixture --parallel 2 || exit
suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-corrected-env"
suite_site="$suite_env/Lib/site-packages"
cp -R gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$suite_site/" || exit
"$cmake_path" --install "$suite_root" --config Debug --prefix "$suite_site" || exit
cmp gyldan-shared-py/src/gyldan_shared/_migration.py "$suite_site/gyldan_shared/_migration.py" || exit
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
"$suite_env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_persistent_reopen_fixed_history_and_rollback \
  gyldan-shared-py/tests/test_core_provider.py::test_property_validator_enforces_writes_and_persists_on_reopen
```

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

Independent Code and State re-reviews remain the Phase 1 gate.

The [Code](MIGRATION_PREFLIGHT-ReviewCode-3.md) and
[State](MIGRATION_PREFLIGHT-ReviewState-3.md) reviews both returned NO-GO at
`fd7065e697520d02eb79c141e08fd10ab6dc79c0`. Each confirmed its prior
cases and independently identified a missing selector on Reference's
forbidden-output diagnostic. Code also found an unattested ordinary
initializer import and a difference in accepted Python manifest text types.
The [third remediation plan](MIGRATION_PREFLIGHT-RemPlan-3.md) is confined
to these bounded corrections within the existing preflight interfaces.

A broader installed Shared Debug run of the first correction produced 135
passes, 8 skips and one harness failure: the manual environment
had no `gyldan-shared.exe` console launcher. The CLI case passed separately
after creating the project's existing launcher for that environment.

```bash
suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-env"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
"$suite_env/Scripts/python.exe" -m pytest -q -p no:cacheprovider gyldan-shared-py/tests
python - <<'PY'
from pathlib import Path
from pip._vendor.distlib.scripts import ScriptMaker

scripts = Path("gyldan-shared-py/build/native/migration-preflight-env/Scripts").resolve()
maker = ScriptMaker(None, str(scripts))
maker.executable = str(scripts / "python.exe")
maker.variants = {""}
maker.make("gyldan-shared = gyldan_shared.cli:main")
PY
export PYTHONDONTWRITEBYTECODE=1
gyldan-shared-py/build/native/migration-preflight-env/Scripts/python.exe -m pytest -q -p no:cacheprovider gyldan-shared-py/tests/test_model_cli.py::test_cli_help_and_argument_errors_do_not_load_native
```

The third correction passed 23 installed Shared Debug tests with 1 skip
and 329 combined Python tests with 1 skip. The focused Python selection
passed 59 tests. Full selector parity covers excluded and unknown outputs
under both validator policies. The manifest subtype now refuses before
invocation, and the runner verifies ordinary helper imports through
initialization and execution.

```bash
python - <<'PY'
from pathlib import Path
from pip._vendor.distlib.scripts import ScriptMaker

scripts = Path("gyldan-shared-py/build/native/migration-preflight-corrected-env/Scripts").resolve()
maker = ScriptMaker(None, str(scripts))
maker.executable = str(scripts / "python.exe")
maker.variants = {""}
maker.make("gyldan-shared = gyldan_shared.cli:main")
PY
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-shared-py/build/native --config Debug --target _native shared_py_fixture --parallel 2 || exit
suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-corrected-env"
suite_site="$suite_env/Lib/site-packages"
cp -R gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$suite_site/" || exit
"$cmake_path" --install "$suite_root" --config Debug --prefix "$suite_site" || exit
cmp gyldan-shared-py/src/gyldan_shared/_migration.py "$suite_site/gyldan_shared/_migration.py" &&
  cmp gyldan-python/src/gyldan/migrations.py "$suite_site/gyldan/migrations.py" &&
  cmp gyldan-test-py/src/gyldan_testing/migrations.py "$suite_site/gyldan_testing/migrations.py" || exit
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
"$suite_env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_persistent_reopen_fixed_history_and_rollback \
  gyldan-shared-py/tests/test_core_provider.py::test_property_validator_enforces_writes_and_persists_on_reopen \
  gyldan-shared-py/tests/test_model_cli.py::test_cli_help_and_argument_errors_do_not_load_native
```

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

**Phase 1 accepted at `980bed4335d871f06faf9d5825f2a632496bd240`**
with managed lock blob `aeeb01ebd42e6cfaa0d13d8096f01c26b222de9b`.
The originating [Code](MIGRATION_PREFLIGHT-ReviewCode-4.md) and
[State](MIGRATION_PREFLIGHT-ReviewState-4.md) reviewers reported GO
on the same root and member tuple. Acceptance covers read-only
preparation and detached assessment. Phase 2 qualifies live conversion.

## Phase 2 live conversion

The native transaction path stages converted slots and their local receipt
in one journal batch. Internal materialization preserves the captured
logical revision. The overlay transaction test verifies that a value equal
to an inherited value and an explicit tombstone both establish local
ownership, and that a failed multi-slot candidate attaches nothing.

Engine's committed fixture test exercises an explicit transaction, rollback
of two converted reads, an expired lazy cursor, adoption of an implicit
attempt, a later target-field edit, and fresh replay without a runner.
Replay retains the edited committed value, keeps the old history, and
leaves the other record unapplied. The reference provider and detached
Engine tests also cover a three-step path, independent target-reference
dependencies, and reuse of an accepted dependency result.

Windows Core passed 54 tests and its focused CTest selection passed 4.
Engine Release passed the nine selections below, including the installed
package consumer. Memory Release passed its two selections. The Memory
regression exposed a missing closed-session guard on cached fixed reads.
The guard was restored and both Memory selections then passed.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"
```

Use the same Core and Memory build and test commands in Phase 1 above.

The final combined Python suite passed 358 tests with 1 skip. This
includes outward graph failure propagation in the Core Python fallback
and the Reference named `schema_changed` refinement. A separate focused
live and preflight run passed 42. The Reference real-Python probe confirmed
that a held alias gained the converted fields, retained object identity
and converted again after rollback while its earlier fixed view kept the
source value.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_live_migration_objects.py
```

The frozen Windows Shared Python Debug stage passed six live tests. The
installed provider verified stored Python with caller-owned transactions,
lazy query attachment, lens rollback, named converter failures, and close
while a converter is parked. Forced journal rebuild restored the committed
value and receipt with the exact schema and stored source. The rolled-back
receipt and value remained absent. Shared bridge, lifetime, history and
native query regressions passed 11 tests with 1 Windows skip.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-phase2-settled"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture --parallel 2
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_live_binding.py -k "not rebuild"
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_live_binding.py::test_native_rebuild_replays_only_committed_migration_values_and_receipts
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_bridge.py gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph
```

The Phase 2 candidate uses committed schema and Migration records from
private test fixtures. The [Code](MIGRATION_LIVE-ReviewCode.md) and
[State](MIGRATION_LIVE-ReviewState.md) reviewers returned NO-GO on root
`95a133700ba7fc4dc1d7f208c731e1ccfa3aee83` with lock blob
`e24750d08f59a641e4a2fa18557a4cb253c4f96f`. State reproduced an ordinary
overlay target edit being replaced on the next read. Both axes reproduced
runtime mismatch after native writer admission. The [remediation plan](MIGRATION_LIVE-RemPlan.md)
records those defects and the remaining cursor, tracked lens, invocation and
failure propagation corrections. Phase 2 acceptance remained open at this
checkpoint.

### Phase 2 remediation qualification

The Windows Engine Release command above passed all nine selections on the
remediation. The database test rejects a cursor that predates a changed
transitive converter input and preserves the later accepted conversion. It
also verifies frozen reuse after an unrelated edit, the producing step in
canonical target-read evidence, and replay of an ordinary overlay assignment
and tombstone. Core again passed 54 unit tests and four CTest selections.
Memory Release passed its database and source rule selections (2/2).
The final Engine database rerun also verified that an idle capture reuses
an eligible caller attempt at the same base, and refuses at a changed base
without retaining a writer.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release \
  --target gyldan_engine_database_test --parallel 2
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows \
  -C Release --output-on-failure -R "^engine[.]database$"
```

The final Python, Core Python and Reference regression run passed 380
tests with one skip. The three focused suites passed 61 tests. They
exercise receiving-layer cutoff and birth, explicit same-base cursor
admission and later conflicting edits, dependency-aware reuse, and
first migration publication with both normal and generic lens tracking.
Both commands and their environment are the same as the combined and
focused Python commands above.

The fresh installed Shared Python stage passed the overlay assignment,
removal, old-source capture and forced child replay case. The malformed and
mismatched runtime, structured target validation and named graph refusal
selection passed all three tests. The provider and preflight regression
selection passed 13 tests with one Windows skip.
The isolated forced root replay passed. The fresh [Code](MIGRATION_LIVE-ReviewCode-2.md)
and [State](MIGRATION_LIVE-ReviewState-2.md) reviews verified all ten live
cases and closed all original findings on root
`ef932e88a2f011b75a9f2f4f7bdd8cbb96cdab87` with lock blob
`9aa5ce4919e97ffc890e35f51d3106826fc0453c`. Both returned NO-GO on new
bounded defects. State reproduced a wrong old reference value that persisted
through reopen, and a Reference receipt inaccessible through the existing
keyed-store API. Code reproduced a wrong untouched target-reference value in
both fresh and accepted dependency projections. The [second remediation plan](MIGRATION_LIVE-RemPlan-2.md)
records the required closures.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-settled"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture --parallel 2
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
live_tests=gyldan-shared-py/tests/test_migration_live_binding.py
"$native_python" -m pytest -xq -p no:cacheprovider \
  "$live_tests::test_native_overlay_preserves_current_edits_and_uses_its_exact_old_source"
"$native_python" -m pytest -xq -p no:cacheprovider "$live_tests" \
  -k "runtime_refusals or validation_failures or propagate_invalid_migration"
"$native_python" -m pytest -xq -p no:cacheprovider "$live_tests" \
  -k "not (overlay_preserves or runtime_refusals or validation_failures or propagate_invalid_migration)"
"$native_python" -m pytest -xq -p no:cacheprovider --tb=short \
  "$live_tests::test_native_rebuild_replays_only_committed_migration_values_and_receipts"
"$native_python" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_bridge.py gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph \
  gyldan-shared-py/tests/test_migration_preflight_integration.py::test_raw_assignment_selectors_match_reference_and_installed_shared
```

The Raspberry Pi controller probe passed. Release qualification on XFS
with one set of wheels and four pytest processes remains scheduled after
the implementation gates.

```bash
gyldan-gci/.venv/Scripts/gyldan-gci.exe probe --repo gyldan-shared-py --platforms rpi
```

### Phase 2 second remediation qualification

Reference now uses the ordinary handle-local keyed-store encoding for
converted and created receipts. The combined Python suite passed 382 tests
with one skip using the combined command above. With the same environment,
add the absolute Reference test directory to `PYTHONPATH` for the review's
focused probes. This run passed all 68 tests.

```bash
export PYTHONPATH="$PYTHONPATH;$(cygpath -aw gyldan-test-py/tests)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq \
  -p no:cacheprovider --tb=short .gwz/liver2-state/test_reference_receipt_store.py \
  .gwz/liver2-state/test_attest_reference.py .gwz/liver2-state/test_nested_birth_reference.py \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_live_migration_objects.py
```

The Windows Engine Release selection passed 9/9 and Memory Release passed
2/2 using the commands above. The focused Engine migration-read and
source-rule selections also passed 2/2. The detached case verifies fresh and accepted target projection,
an earlier exact target after warming the terminal path, unchanged causal
old reads, and a keyed tombstone retaining its producing step.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release \
  --target gyldan_engine_migration_read_test --parallel 2
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release \
  --output-on-failure -R '^engine[.](migration_read)$|^Engine[.]SourceRules$'
```

The final installed Windows Shared Debug stage passed the fresh and
accepted target-reference case, the late nested overlay with exact old
binding through forced child replay, the two independently committed
edges with an inherited applied prefix and a local later-epoch edit,
and isolated forced root replay (4/4). The broader provider and preflight
selection above passed 13 tests with one Windows skip using this final
stage and `-q --tb=short`. The preview stage also passed three existing
overlay, query and replay cases with
`-k "overlay_preserves or query_materializes or rebuild_replays_only"`.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-2-final"
rm -f "$suite_root/_native.dir/Debug/module.obj" \
  "$suite_root/shared_py_fixture.dir/Debug/native_fixture.obj"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture --parallel 2
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
live_tests=gyldan-shared-py/tests/test_migration_live_binding.py
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  "$live_tests::test_native_target_reference_uses_captured_untouched_fields"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  "$live_tests::test_native_late_nested_overlay_replays_exact_inherited_binding"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  "$live_tests::test_native_nested_overlay_composes_a_two_edge_path_after_local_edit"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  "$live_tests::test_native_rebuild_replays_only_committed_migration_values_and_receipts"
```

The fresh [Code](MIGRATION_LIVE-ReviewCode-3.md) and [State](MIGRATION_LIVE-ReviewState-3.md)
reviews closed the preceding findings at root
`ce5c7efd7183e25481dc2967e2b6aaf6c0dd5469` and lock blob
`2a5d8866ff58f16e0d625c29cd7360f980de673f`. Three new bounded
counterexamples returned NO-GO. The [bounded cleanup](MIGRATION_LIVE-RemPlan-3.md)
covers an earlier target's ordinary reference, reuse of an already accepted
detached prefix, and the effect of old referenced inputs on an inherited
receipt. The Phase 2 gate remained open at this checkpoint.

### Phase 2 bounded cleanup qualification

The Windows Engine Release selection passed 9/9 and Memory Release passed
2/2 using the earlier commands. The final detached test validates values,
existence and direct reference assignment at the step's exact target.
An earlier assignment reports `invisible_reference` for a later-born
record. The terminal assignment succeeds. The delayed cursor control
reuses a completed prefix after the host input changes and keeps its
producing step and caller attempt.

The installed Windows Shared Debug stage passed all three new live cases.
The earlier reference staged 300, and the delayed cursor staged 421 with
one peer producer invocation and an unchanged peer value of 420. The
inherited-receipt case preserved the overlay's 70 through commit, reopen
and forced child replay while the parent retained 2. Its unchanged and
target-epoch-only dependency controls followed ordinary inheritance.

The final combined Reference, Core Python and Python selection passed 396
tests with one skip using the combined command above. The focused
selection passed 84 tests. It includes the old-reference receipt witness,
an exact earlier target with a late overlay, earlier reference assignment,
accepted-prefix reuse and an earlier snapshot that predates a committed
peer receipt. Add the absolute Reference test directory to the Python
environment above for the focused selection.

```bash
export PYTHONPATH="$PYTHONPATH;$(cygpath -aw gyldan-test-py/tests)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq \
  -p no:cacheprovider --tb=short .gwz/liver3-state/test_inherited_read_evidence_reference.py \
  .gwz/liver3-state/test_attest_reference.py .gwz/liver3-state/test_nested_birth_reference.py \
  .gwz/liver3-state/test_original_reference.py .gwz/liver3-state/test_reference_receipt_store.py \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_live_migration_objects.py
```

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-3-settled"
rm -f "$suite_root/_native.dir/Debug/module.obj" \
  "$suite_root/shared_py_fixture.dir/Debug/native_fixture.obj"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture --parallel 2
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
live_tests=gyldan-shared-py/tests/test_migration_live_binding.py
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  "$live_tests::test_native_earlier_target_reference_excludes_later_ordinary_state"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  "$live_tests::test_native_delayed_cursor_reuses_accepted_intermediate_output"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  "$live_tests::test_native_ancestor_receipt_requires_unchanged_earlier_reference_input"
```

The same installed stage passed the remaining 13 live cases and the
provider and preflight selection passed 21 tests with one Windows skip.
Together the six live selections passed 16/16. The staged Python packages,
native extension and fixture matched the exact submitted sources or binary
outputs.

```bash
"$native_python" -m pytest -q --tb=short -p no:cacheprovider "$live_tests" \
  -k "migration_vocabulary or query_materializes or lens_reads or failed_native_conversion"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider "$live_tests" \
  -k "close_withdraws or runtime_refusals or validation_failures or propagate_invalid_migration"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider "$live_tests" \
  -k "target_reference_uses_captured_untouched_fields or rebuild_replays_only_committed or overlay_preserves_current_edits or late_nested_overlay_replays or nested_overlay_composes"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_bridge.py gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph \
  gyldan-shared-py/tests/test_migration_preflight_integration.py
```

### Phase 2 final review stop

**The reviewers returned NO-GO for Phase 2 on `main` for GyldanDB alpha.** The final
[Code](MIGRATION_LIVE-ReviewCode-4.md) and
[State](MIGRATION_LIVE-ReviewState-4.md) reviews closed the previous three
findings and returned NO-GO on root
`8944cd187a81615129abc779b6666be56f86dee8` with lock blob
`2cb3455bb349eb138e0de909f3f161625946c25c`.

| Open finding | Independently reproduced result |
| --- | --- |
| Code P2-11 | An unrelated terminal pending edit causes Shared to refuse a cursor reusing an accepted earlier prefix with `migration_capture_changed`. The earlier observation and caller attempt still match. |
| Code P2-12 | Shared accepts an ancestor's suffix receipt without proving the predecessor under the receiving overlay's source. The overlay inherits 125 where its own path yields 4200. |
| State P2-4 | Both providers lose the causal input of an earlier detached producer in a dependent receipt. The overlay inherits 185 where its own path yields 245. The State reviewer classified the loss of exact producer association as architectural. |
| State P2-5 | Both providers omit an observed retained target-reference field from receipt eligibility. The overlay inherits 2 where its own path yields 70. |
| State P2-6 | Shared opens an overlay writer for an unchanged effective key observation when an unrelated key already has an absent tombstone. |

The lane owner independently reproduced Code P2-11 on the same installed
stage in 57.77 seconds, using the environment above with the absolute
Shared test directory appended to `PYTHONPATH`.

```bash
export PYTHONPATH="$PYTHONPATH;$(cygpath -aw gyldan-shared-py/tests)"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  .gwz/liver4-root/test_prefix_terminal_edit.py::test_cursor_reuses_earlier_target_after_unrelated_terminal_edit
```

The review-loop remediation allowance was exhausted at this checkpoint.
The State review identifies a route to investigate causal evidence for
cross-record conversions using existing exact receipts and histories.

### Phase 2 operator acceptance

**Accepted by operator decision for record-local live conversion on
`main` for GyldanDB alpha** at root
`8944cd187a81615129abc779b6666be56f86dee8` with lock blob
`2cb3455bb349eb138e0de909f3f161625946c25c`.

The supported guarantee covers converters whose record data comes wholly
from the record being migrated. Converter reads of other records are
outside that guarantee. All five final-review reproductions depend on
such a read. The operator overrode the two NO-GO verdicts for the narrower
scope. The filed findings and qualification results retain their original
revisions and scope.

The callback API still permits cross-record reads. The operator accepted
this as a known unsupported behavior. A converter that reads another
record has no guarantee of correct or consistent results. The operator
added no enforcement requirement or implementation gate for this
limitation.

## Phase 3 guarded publication

The operator approved proceeding on `main` for alpha. The application prepares
and assesses the change without a write transaction. The application then
stages the exact proposal and eligible assessment into its own active attempt
and chooses whether to commit or roll back. Live reads convert on demand after
publication when a record needs a published transition. Reads leave commit and
rollback with the caller. Cross-record converter reads remain outside the
supported scope under the Phase 2 decision.

The candidate binds staging to the original runtime endpoint, committed base,
assessment and transaction attempt. It holds ordinary unit writer authority
over the live receiving topology, checks versions, physical generations and
pending source effects, and seals the approved graph. The publisher stages
schema changes and the exact Migration record in one journal batch. Staged
class metadata is visible for affected existing concepts in the caller's
attempt. Fixed views and other sessions keep their captured schema. Compatible
direct additions keep the existing Migration head and record epoch.

### Windows Core and initial Engine qualification

Core Debug passed 54 tests and four migration encoding, callback and source-rule
checks. Initial Engine Release qualification passed all three checks, including
an explicit caller attempt, an overlay observer and a journal rebuild. The
full release regression is tracked separately below.

```bash
cmake_dir="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build gyldan-core/build/r1-011-Windows --config Debug --target core_tests --parallel 2
gyldan-core/build/r1-011-Windows/tests/Debug/core_tests.exe
"$cmake_dir/ctest.exe" --test-dir gyldan-core/build/r1-011-Windows -C Debug --output-on-failure -R '^(MigrationEncoding|MigrationCallbacks)[.]|SourceRules'
"$cmake_dir/cmake.exe" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_migration_metadata_test --parallel 2
"$cmake_dir/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R '^engine[.]database$|^engine[.]migration_metadata$|^Engine[.]SourceRules$'
```

### Windows Shared authority qualification

Shared Debug passed all five tests. The subprocess checks used the same
catalog authority as normal unit writes, child creation, closure and both merge
roles. A held reservation blocked these operations on the protected units.
The unrelated unit could write, and the protected operations succeeded once the
reservation was released.

```bash
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build gyldan-shared/build/attempt-inline-debug-Windows --config Debug --target shared_native_process_test shared_authority_test shared_native_factory_test shared_native_open_test --parallel 2
"$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure -R '^(shared\.(authority|native_process|native_factory|native_open)|SourceRules)$'
git -C gyldan-shared diff --check
```

### Windows Engine and Memory regression

Engine Release passed all nine checks. The database case covers query-schema
scope and journal replay in addition to staging and rollback. The ordinary
transaction, model-view and replay suites and the installed package check also
passed. Memory Release passed both the provider database and source-rule checks.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2 >gyldan-engine/build/release-Windows/migration-publication-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R '^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$'
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release --target gyldan_memory_database_test --parallel 2 >gyldan-memory/build/release-Windows/migration-publication-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure -R '^memory[.]database$|Memory[.]SourceRules'
```

### Windows Reference and Python qualification

The focused source run passed 101 tests. It covered a caller-owned field
split through held objects, default-only publication, strict and retaining
validator policies, exact runtime and attempt checks, topology reservations,
pending-source refusals, compatible direct tails, rollback and reopen. A
separate Core Py and Python facade run passed all 193 tests, including six
staging cases for buffered edits, callback guards and staging-I/O cleanup.
The complete Reference, Core Py and Python source suites passed 420 tests
with one skip.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider gyldan-core-py/tests gyldan-python/tests
export PYTHONPATH="$PYTHONPATH;$(cygpath -aw gyldan-test-py/tests)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider --tb=short \
  gyldan-test-py/tests/test_reference_migration_publication.py gyldan-test-py/tests/test_live_migration.py \
  gyldan-test-py/tests/test_migration_preflight.py gyldan-python/tests/test_migration_publication.py \
  gyldan-python/tests/test_live_migration_objects.py
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

### Windows installed Shared Python qualification

The installed field split passed with exact stored Python source, class,
source snapshot and target snapshot. Held aliases refreshed within the caller
attempt. The independent observer stayed on the old schema until commit.
Runtime attestation rejected a changed environment during final preparation.
Reopen and forced replay preserved the committed conversion and its Migration
record and omitted both the rejected publication and rolled-back conversions.

The default-only tail, validator tightening and stale-token group passed all
three tests. The two-process group passed both tests. Changes to descendant
writes and child creation or closure invalidated an earlier assessment. The
publisher's reservations excluded those operations while staged and released
them after rollback or commit. With an overlay as publisher, a competing
ancestor write invalidated the prior assessment and was separately blocked
while staging held the ancestor's authority. Only the publishing overlay
advanced its own version.

The overlay case initially exposed a stale Shared Python cache entry that survived an
implicit conversion rollback. Its pre-attachment capture identity could match
the idle view again. The Shared reading bridge now keeps the reported capture
identity and withholds that reusable cache token. Its internal tokens also
distinguish reads that can attach from fixed and committed-only reads. The
external-input case passed. After rollback, both held aliases refreshed from
7 to 8 on retry. The committed local value and exact receipt survived a later
parent assignment to 99, read-only reopen and forced child replay without a
runner. An untouched field continued to inherit the parent's new value.
Ordinary current readings retained cache reuse. All seven Phase 3 Shared
Python tests passed.

One preview-process run refused an ordinary publisher transaction with
`journal_missing` before the staging call. The preview rerun and final
descendant and ancestor checks passed without that refusal.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-verified"
rm -f "$suite_root/_native.dir/Debug/module.obj" "$suite_root/shared_py_fixture.dir/Debug/native_fixture.obj"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture --parallel 2
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
"$native_python" -m pytest -q --showlocals --tb=short -p no:cacheprovider \
  "$publication_tests::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --showlocals --tb=short -p no:cacheprovider \
  "$publication_tests::test_publication_overlay_keeps_the_accepted_external_value_across_replay"
"$native_python" -m pytest -q --showlocals --tb=short -p no:cacheprovider "$publication_tests" \
  -k "default_only_tail or validator_tightening or stale_tokens"
"$native_python" -m pytest -q --showlocals --tb=short -p no:cacheprovider "$publication_tests" \
  -k "across_processes or cross_process_descendant or reserves_the_live_ancestor"
```

The rebuilt native extension SHA-256 is
`69a585972b7278b7fe52bd2e218cfb34167c28b557d19059b4aedbcc94f42caa`.
The replay fixture SHA-256 is
`2edb4a9b7a44de5b6413844875ac07c2f22e14c65273989b397dbbfab4bac004`.
The installed package trees matched their sources byte for byte after testing.

The existing bridge, session lifetime, history, query and provider-preflight
regressions passed 21 tests with one Windows skip using the same installation.

```bash
"$native_python" -m pytest -xq --tb=short -p no:cacheprovider \
  --basetemp "$suite_root/migration-publication-regression-provider-tmp" \
  gyldan-shared-py/tests/test_migration_bridge.py gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph \
  gyldan-shared-py/tests/test_migration_preflight_integration.py
```

The five focused live query, lens, rollback and replay regressions passed.
The parallel Shared provider selection passed 26 tests with one Windows skip.

```bash
"$native_python" -m pytest -xq --tb=short -p no:cacheprovider \
  --basetemp "$suite_root/migration-publication-regression-live-tmp" \
  gyldan-shared-py/tests/test_migration_live_binding.py \
  -k 'query_materializes or lens_reads or rebuild_replays_only_committed or overlay_preserves_current_edits or failed_native_conversion'
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_bridge.py gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-shared-py/tests/test_core_provider.py::test_combined_reading_cache_view_and_transaction_revision \
  gyldan-shared-py/tests/test_core_provider.py::test_close_rejects_retained_handles_cursors_and_cached_values \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph \
  gyldan-shared-py/tests/test_migration_live_binding.py::test_native_query_materializes_filtered_candidates_as_the_cursor_advances \
  gyldan-shared-py/tests/test_migration_live_binding.py::test_native_lens_reads_migrated_membership_and_projection_then_rolls_back \
  gyldan-shared-py/tests/test_migration_live_binding.py::test_migration_vocabulary_uses_the_callers_transaction_and_reopens
```

### Phase 3 first independent review

The [Code](MIGRATION_PUBLICATION-ReviewCode.md) and
[State](MIGRATION_PUBLICATION-ReviewState.md) reviewers returned NO-GO on
`b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc`. The focused State pass
independently verified the caller's live references, fixed views, rollback,
exact schema and Migration recovery in the publishing journal, persistence of
committed conversions, and absence of rolled-back conversions. Both
subprocess guard checks passed during the independent verification.

The reviewers found that an ordinary local schema commit could incorrectly
require a fresh parent pin or the journal of an unrelated COW child. Shared
could also reuse a committed-only cache entry for a live read-only request
that should refuse conversion. A parent could publish a schema while an
affected overlay's local Migration head made the new transition unreachable.
The [remediation plan](MIGRATION_PUBLICATION-RemPlan.md) records the corrections
and focused closure tests, including setup for the public authoring examples.

### Phase 3 first remediation qualification

Windows Engine Release passed the nine selected CTest checks and
Memory Release passed both checks. The Engine database case exercises a
pinned ordinary overlay commit, a blocked shadowing Migration head, and
the independent unsafe-fallback refusal when that overlay has a protected
binding.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2 >gyldan-engine/build/release-Windows/migration-publication-remediation-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R '^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$'
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release --target gyldan_memory_database_test --parallel 2 >gyldan-memory/build/release-Windows/migration-publication-remediation-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure -R '^memory[.]database$|Memory[.]SourceRules'
```

The Windows Shared Debug fault and source-rule checks passed. The parent
committed a new empty concept while its unadmitted COW child's journal was
displaced. The child remained unadmitted, its journal remained displaced, and
a fresh read-only parent view saw the committed concept.

```bash
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build gyldan-shared/build/attempt-inline-debug-Windows --config Debug --target shared_native_fault_test --parallel 2 &&
  "$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure -R '^(shared\.native_fault|SourceRules)$'
git -C gyldan-shared diff --check
```

The corrected Reference provider passed 23 guarded-publication tests and
106 focused migration and facade tests. The combined source suites passed
425 tests with one skip. The tests preserve the independently committed
overlay head and receipt across refusal and reopen. They also cover the
pinned ordinary schema commit with and without a separate Migration head,
incompatible fallback through a protected overlay, and a compatible tail
while a retained COW writer is active.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
reference_tests=gyldan-test-py/tests/test_reference_migration_publication.py
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests" \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_migration_publication.py gyldan-python/tests/test_live_migration_objects.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short \
  gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

The updated authoring example ran against a fresh Reference database. Setup
committed a record at 125 seconds. Rolling back left the record and version
at 125 seconds and change 3. Committing advanced to change 4 and exposed
2 minutes and 5 seconds through the same record. The fixed view kept 125
seconds.

```bash
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe - <<'PY'
from pathlib import Path
import re

from gyldan import ObjectHandle, instance_id
from gyldan_testing import MemoryStorage

path = Path("dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md")
text = path.read_text(encoding="utf-8")
workflow = text.split("## Authoring examples", 1)[1].split("### Add a field with a default", 1)[0]
setup, original, target, assess, abort, publish = re.findall(
    r"\x60{3}python\n(.*?)\n\x60{3}", workflow, re.S,
)
storage = MemoryStorage()
handle = ObjectHandle(storage.get_handle("root"))
scope = {"handle": handle}

def run_example(code):
    exec(compile(code, str(path), "exec"), scope)

run_example(setup)
run_example(original)
held = scope["run"]
identity = instance_id(held)
source = handle.get_version()
assert not handle.in_transaction()
print(f"setup committed: duration_seconds={held.duration_seconds}, change={source.layers[0].change_number}")

run_example(target)
run_example(assess)
run_example(abort)
assert not handle.in_transaction() and handle.get_version() == source
assert handle.get(identity) is held and not hasattr(held, "whole_minutes")
print(f"rollback: duration_seconds={held.duration_seconds}, change={source.layers[0].change_number}")

run_example(publish)
published = handle.get_version()
assert not handle.in_transaction() and published != source
assert handle.get(identity) is held
assert instance_id(scope["fixed_run"]) == identity
assert (held.whole_minutes, held.remaining_seconds, scope["fixed_run"].duration_seconds) == (2, 5, 125)
print(f"commit: whole_minutes={held.whole_minutes}, remaining_seconds={held.remaining_seconds}, "
      f"fixed_duration_seconds={scope['fixed_run'].duration_seconds}, change={published.layers[0].change_number}")
PY
```

On the first installed candidate, the three new Python witnesses reproduced
the cached read-only bypass, the eligible parent proposal despite a shadowing
overlay head, and `migration_capture_changed` on the ordinary overlay
commit. All three witnesses passed against the corrected installation.
All 10 corrected installed publication tests passed, including the field-split
and external-input overlay replays, both two-process guards, and the default,
validator and token controls. The additional bridge, session, history and
combined-reading regression selection passed 12 tests with one Windows skip.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-remediation-settled"
rm -f "$suite_root/_native.dir/Debug/module.obj" "$suite_root/shared_py_fixture.dir/Debug/native_fixture.obj"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture --parallel 2
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k "read_only_live_migration_refusal or committed_local_overlay_head or ordinary_overlay_schema_commit"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$publication_tests::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$publication_tests::test_publication_overlay_keeps_the_accepted_external_value_across_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k "cross_process_descendant or reserves_the_live_ancestor"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k "default_only_tail or validator_tightening or stale_tokens"
"$native_python" -m pytest -xq --tb=short -p no:cacheprovider \
  --basetemp "$suite_root/migration-publication-remediation-regression-tmp" \
  gyldan-shared-py/tests/test_migration_bridge.py gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_combined_reading_cache_view_and_transaction_revision \
  gyldan-shared-py/tests/test_core_provider.py::test_close_rejects_retained_handles_cursors_and_cached_values
```

The corrected native extension SHA-256 is
`a8eec88e1195461144989426513536a68d375eb2d91c5013f893e75ce2c419b5`.
The replay fixture SHA-256 is
`98eb898f948f35a630b606d039cedf01738a0ffbd82e2fb26e4d4e9d7a73201d`.

The corrected installation also passed the 26-test provider and live
regression command above, with one Windows skip. It used the same selector
and environment with `stage="$suite_root/migration-publication-remediation-settled"`.

### Phase 3 first re-review and second remediation

The [Code](MIGRATION_PUBLICATION-ReviewCode-2.md) and
[State](MIGRATION_PUBLICATION-ReviewState-2.md) reviewers closed all original
findings on `2633cf647b5c4d0a495a4fa4bd167c5afd134d11`. The State reviewer
independently repeated the corrected field-split and overlay rollback and
replay checks, including the exact schema, accepted receipt and discarded
state. Both reviewers returned NO-GO on a new bounded issue. An ordinary
`extends` write could commit a new migrated ancestor for an already
populated concept. Its old record then failed with `schema_changed` on
current access and reopen. The fixed pre-edit view remained readable.

The [second remediation](MIGRATION_PUBLICATION-RemPlan-2.md) checks existing
concepts against both receiving graphs. Its focused tests cover direct and
indirect inheritance, preservation of the existing record through replay,
and ordinary extensions for unrelated or initially empty concepts.

The Engine case keeps existing records in their original migration epoch,
preserves their fixed and replayed values after a refused extension, and
allows the first record to be created before or after a valid extension in
one ordinary transaction. An overlay created after the stored transition
also keeps its own new record current through journal replay. Windows
Engine Release passed nine checks. Memory Release and Shared Debug passed
two checks each.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2 >gyldan-engine/build/release-Windows/migration-publication-remediation-2-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R '^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$'
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release --target gyldan_memory_database_test --parallel 2 >gyldan-memory/build/release-Windows/migration-publication-remediation-2-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure -R '^memory[.]database$|Memory[.]SourceRules'
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build gyldan-shared/build/attempt-inline-debug-Windows --config Debug --target shared_native_fault_test --parallel 2 >gyldan-shared/build/attempt-inline-debug-Windows/migration-publication-remediation-2-build.log 2>&1 &&
  "$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure -R '^(shared\.native_fault|SourceRules)$'
```

Reference passed seven focused inheritance cases and 113 migration and
facade checks. The combined source run passed 432 tests with one skip.
The focused cases include an older record owned only by a
receiving overlay, an indirect change with the same flattened fields, and
both creation orders on an initially empty class in a root or late overlay.
The same current reads and reopened views left the handles idle.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
reference_tests=gyldan-test-py/tests/test_reference_migration_publication.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests" -k "unproven or empty_concept"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests" \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_migration_publication.py gyldan-python/tests/test_live_migration_objects.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short \
  gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

The installed Shared test reproduced the successful invalid commit against
the first remediation. All 11 corrected installed publication tests passed.
The new case preserves the original record and relationship state through
live and fixed access, read-only reopen and forced replay. Its ordinary
nonmigrating extension and empty root and late-overlay controls also passed.
The corrected installation uses the same build and
environment commands as the preceding qualification, with
`stage="$suite_root/migration-publication-remediation-2-final"`.
The rebuilt extension SHA-256 is
`01b4979f0a2a9fa12bde7836c9a4c6cb032a2d9a7987fe2a71efe00777e22eca`.
The replay fixture SHA-256 is
`c8d3fa2952646a2d11af0aa2fc0c7664aa3b965df34a8484b2ce123c068230ad`.
Both binaries and all four Python package trees matched the build
outputs or member sources byte for byte.

```bash
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$publication_tests::test_ordinary_inheritance_refuses_an_unproved_migration_for_existing_records"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$publication_tests::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$publication_tests::test_publication_overlay_keeps_the_accepted_external_value_across_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k "cross_process_descendant or reserves_the_live_ancestor"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k "read_only_live_migration_refusal or committed_local_overlay_head or ordinary_overlay_schema_commit"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k "default_only_tail or validator_tightening or stale_tokens"
"$native_python" -m pytest -q --tb=short -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_live_binding.py \
  -k "late_nested_overlay_replays or nested_overlay_composes"
```

Both supplemental inherited replay cases passed. The earlier 26-test
provider and live regression command also passed on this installation with
one Windows skip.

### Phase 3 second re-review and bounded cleanup

The [Code](MIGRATION_PUBLICATION-ReviewCode-3.md) and
[State](MIGRATION_PUBLICATION-ReviewState-3.md) reviewers closed the prior
inheritance finding at `316c5726526f97e3f504dc2cc4b9dd0408822bbf`. The State
reviewer independently verified the installed inheritance, field-split
rollback, and replay cases. Both reviewers found that an ordinary transaction
could publish the first record of a concept that reached two competing
Migration heads. Shared then refused to read the record in the live session
and after reopen. The Code reviewer also verified that Reference allowed
valid empty detachment where Shared refused it. Both findings were
classified as bounded ordinary admission corrections.

The [bounded cleanup](MIGRATION_PUBLICATION-RemPlan-3.md) checks unique paths
in the prospective publisher and receiving overlay graphs. An ordinary
detachment of an empty concept can commit with valid final ancestry. Older
records and pending receipts still require a valid Migration scope. The
qualification includes an attach and detach within one transaction so a
pending receipt cannot survive a change that restores the original graph.

The preceding installed candidate reproduced both reported cases against
the new tests. It committed the competing-head transaction and refused the
valid empty detachment. The rebuilt Engine database test exercises both
creation orders, a new class whose competing heads are visible only from
a receiving overlay, valid empty detachment, refusal of obsolete pending
receipts, and forced replay. Windows Engine Release passed nine checks.
Memory Release and Shared Debug passed two checks each.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release   --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2   >gyldan-engine/build/release-Windows/migration-publication-bounded-cleanup-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure   -R '^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$'
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release --target gyldan_memory_database_test --parallel 2   >gyldan-memory/build/release-Windows/migration-publication-bounded-cleanup-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure   -R '^memory[.]database$|Memory[.]SourceRules'
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build gyldan-shared/build/attempt-inline-debug-Windows --config Debug --target shared_native_fault_test --parallel 2   >gyldan-shared/build/attempt-inline-debug-Windows/migration-publication-bounded-cleanup-build.log 2>&1 &&
  "$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure   -R '^(shared\.native_fault|SourceRules)$'
```

The final Reference, Core Py, and Python source run passed 442 tests in
211.14 seconds with one skip. The two focused receiving-view cases passed
in 1.20 seconds. They exercise both conflicting live overlay heads and
the retained COW birth view.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short   gyldan-test-py/tests/test_reference_migration_publication.py -k checks_competing_heads
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short   gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

The exact installed Shared Python build passed both new closure cases.
The competing-head case passed in 251.76 seconds and the detachment case
passed in 174.76 seconds, including fixed access, reopen and journal
rebuild. The default-only, failing-validator and stale-token cases passed
all three checks in 220.36 seconds. The installed field-split, external
input overlay and populated inheritance cases passed three checks in
618.80 seconds. The cross-process and related refusal cases passed five
checks in 421.44 seconds. All 13 installed publication tests passed. The
separate provider selection passed 26 tests in 332.31 seconds with one
Windows skip for the unavailable `resource` module.

The native extension SHA-256 is
`d2a28e51b22ef3b89638e0002f0889d0c7676368f1e49a71aca9ab8c5b7a2d5c`.
The replay fixture SHA-256 is
`2aead744a4f440f80427230cded3284ca6c0ae953e51028d3ac67cda36093124`.
Both binaries and all four Python package trees matched the build
outputs or member sources byte for byte.

```bash
cmake_path="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-cleanup-verified"
rm -f "$suite_root/_native.dir/Debug/module.obj" "$suite_root/shared_py_fixture.dir/Debug/native_fixture.obj"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
shared_tests=gyldan-shared-py/tests
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$publication_tests::test_ordinary_inheritance_refuses_competing_migrations_for_empty_and_new_concepts"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$publication_tests::test_ordinary_detachment_preserves_empty_scope_and_refuses_to_invalidate_receipts"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k 'public_field_split or accepted_external_value or unproved_migration'
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k 'cross_process_descendant or reserves_the_live_ancestor or read_only_live_migration_refusal or committed_local_overlay_head or ordinary_overlay_schema_commit'
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" \
  -k 'default_only_tail or validator_tightening or stale_tokens'
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$shared_tests/test_migration_bridge.py" "$shared_tests/test_session_lifetime.py" \
  "$shared_tests/test_history_binding.py" "$shared_tests/test_migration_preflight_integration.py" \
  "$shared_tests/test_core_provider.py::test_combined_reading_cache_view_and_transaction_revision" \
  "$shared_tests/test_core_provider.py::test_close_rejects_retained_handles_cursors_and_cached_values" \
  "$shared_tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph" \
  "$shared_tests/test_migration_live_binding.py::test_native_query_materializes_filtered_candidates_as_the_cursor_advances" \
  "$shared_tests/test_migration_live_binding.py::test_native_lens_reads_migrated_membership_and_projection_then_rolls_back" \
  "$shared_tests/test_migration_live_binding.py::test_migration_vocabulary_uses_the_callers_transaction_and_reopens"
```

The earlier candidate counterexamples used the same first two pytest
commands with `stage="$suite_root/migration-publication-remediation-2-final"`.

### Phase 3 final re-review and stop

Final verdict for guarded publication on `main` for alpha is **NO-GO** at
workspace `11690500672823d94a5ff9a856df832978d34acf` with lock blob
`4d5851fa210af4da381bdad06d87edd3216487a5`. Both reviewers closed the
previous ordinary admission findings. The [State re-review](MIGRATION_PUBLICATION-ReviewState-4.md)
reported GO and independently verified the installed competing-head
and empty-detachment cases and the field-split rollback, reopen, and
forced-replay case. The field-split witness verified both live aliases
inside the caller's transaction, stable fixed views, removal of rolled-back
conversion state, and exact recovery of the two definitions, stored Python
Migration, and committed conversion and receipt. The report records the
independent commands and times.

The [Code re-review](MIGRATION_PUBLICATION-ReviewCode-4.md) reported one
new bounded P2. Publish a Migration on the root and make an existing empty
concept inherit it. Create a COW child from that root state, then a live
overlay under the COW child. In the overlay, remove the inheritance edge
in an ordinary transaction while the root holds an unrelated record write
in a second transaction. Reference also tries to reserve the frozen root
and returns `WriterBusy`. The overlay version and edge remain unchanged.
Installed Shared commits the overlay edit while the root writer is active.
Only the overlay advances and it still reads the original root data through
the COW birth view after the root writer commits. The affected operation
uses a record-local Migration and ordinary transactions.

The review loop's two remediation rounds and additional bounded cleanup
are complete. Phase 3 remains unaccepted. Further work awaits an operator
decision on a focused Reference writer-selection correction and re-review.
The proposed closure keeps frozen ancestry in the evidence, excludes it
from current writer reservations, and verifies that a genuinely live
ancestor can still cause contention. No later gate has started.

### Operator-authorized Reference writer reservation correction

The operator authorized the [focused correction](MIGRATION_PUBLICATION-RemPlan-4.md)
and a new review, keeping the prior NO-GO as the decision for its reviewed
tuple. Reference now preserves the full captured topology while reserving
the live ancestry through the first COW unit and the existing receiving
participants. Both ordinary schema admission and guarded staging use that
selection.

The new ordinary regression reproduced `WriterBusy` on the prior Reference
source with an outer root writer. The corrected focused selection passed
eight checks, and the complete Reference publication file passed 43.
Tests verify that the overlay commits its empty detachment while the frozen
root retains its unrelated writer, that a live writer still causes contention,
and that versions, fixed views and reopened state retain the frozen root.
A guarded stage and commit also succeeds while the frozen root holds its writer.
The combined source suite and both verdicts are recorded in the next section.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -q -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "overlay_detachment_reserves_only or contended_reservations or current_committed_topology or does_not_reserve_retained_cow"
"$source_python" -m pytest -q -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

### Reference frozen-closure correction and re-review

The [Code review](MIGRATION_PUBLICATION-ReviewCode-5.md) reported GO on
`1aa2ec00eec493a9cd5a1aced4fb7566c6e20a12` with lock blob
`ce29c952cbc83ca7b3fc6a9a58e54e84a311b7b5`. It reproduced independent
root and overlay commits in both corrected Reference and installed Shared.
The combined source suite passed 445 tests with one skip in 143.36 seconds.
The [State review](MIGRATION_PUBLICATION-ReviewState-5.md) closed the
writer-contention case and reproduced one related Reference seal defect.
Closing a root beyond the COW boundary changed its current closure flag
while its captured Version remained the same. Reference refused the
publication. Shared closed the root, committed the local Migration and
reopened with the same captured coordinates.

The [closure correction](MIGRATION_PUBLICATION-RemPlan-5.md) snapshots
ancestor closure with the COW birth view. Both pre-stage and final seal
checks use that evidence. On the prior source the new cases reproduced
`migration_token_stale` after preflight and after staging. The corrected
selection passed 11 checks, including the case where the root was already
closed at COW creation, plus true live contention and stale topology controls.
The combined source suite passed 448 tests with one skip in 130.41 seconds.
The independent re-verdicts are recorded below.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -q -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "uses_frozen_ancestor_closure or overlay_detachment_reserves_only or current_committed_topology or contended_reservations or guarded_overlay_publication_uses_the_same_frozen_boundary"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

### Phase 3 acceptance

**Phase 3 accepted at `5c1fb11b963e0fde45853302e876899ee37276a1` with lock
blob `4f3d7e66c231ed520810b5852baedf546649de37` on `main` for alpha.**
The independent [Code](MIGRATION_PUBLICATION-ReviewCode-6.md) and
[State](MIGRATION_PUBLICATION-ReviewState-6.md) reviewers both reported GO
on the same clean tuple. They closed the frozen-ancestor lifecycle finding
and retained the original two-writer parity closure. Code verified nested
COW birth closure, ordinary layering and unsupported multi-parent migration
refusal. State independently repeated the original after-stage witness,
verified valid closure before birth and after preflight, and confirmed
stale assessment and contention for a live boundary writer. The State
report also retains the verified native rollback, reopen and journal
replay evidence for the unchanged Shared installation.

Acceptance covers explicit caller-owned schema and exact Migration
publication and the record-local live conversion and recovery scope.
Cross-record callback reads remain an unsupported known limitation.
Explicit bulk conversion, COW local chains and per-hop merge, final
examples and Raspberry Pi qualification remain pending.

## Phase 4 bulk conversion

Phase 4 adds `run_migrations(handle, concept)` to the Python facade and the
corresponding provider operations. It resolves a concept and its descendants
in one caller capture. The provider evaluates the whole batch and then
attaches the conversions and receipts together. It returns the number of
newly converted records. The caller owns commit and rollback.

The new Engine, Reference and installed Shared witnesses use a failure on
a later selected record. They check that none of the explicit run's work
attaches on failure while an earlier successful read and ordinary edit
remain in the same transaction. They also check retry, zero-count repeat,
derived record identity, rollback, and recovery of committed outputs.

The Windows Core Debug build passed all 61 CTests in 12.91 seconds after
rebuilding both test targets. The initial run had one manifest failure
from the stale manifest helper, which the clean rebuild corrected.
Memory Release passed both database and source checks in 0.95 seconds.
Core Py and the Python facade passed 193 tests in 15.44 seconds. The
extended source migration selection passed 130 in 34.46 seconds. The
final Reference, Core Py and Python suite passed 449 with one skip in
170.22 seconds. Engine Release passed all nine selected checks in 47.10
seconds. Shared Debug passed its native-fault and source checks in 28.03
seconds. The initial Engine test was corrected to compare the attempt
fields and to inject the named migration fault expected by the witness.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-core/build/r1-011-Windows --config Debug --target core_tests core_manifest_dump --parallel 2 >gyldan-core/build/r1-011-Windows/phase4-bulk-core.log 2>&1 && "${cmake_path%/*}/ctest.exe" --test-dir gyldan-core/build/r1-011-Windows -C Debug --output-on-failure
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2 >gyldan-engine/build/release-Windows/migration-bulk-build.log 2>&1 &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release --target gyldan_memory_database_test --parallel 2 >gyldan-memory/build/release-Windows/migration-bulk-build.log 2>&1 &&
"C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure -R "^memory[.]database$|Memory[.]SourceRules"
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build gyldan-shared/build/attempt-inline-debug-Windows --config Debug --target shared_native_fault_test --parallel 2 >gyldan-shared/build/attempt-inline-debug-Windows/migration-bulk-build.log 2>&1 &&
  "$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure -R '^(shared\.native_fault|SourceRules)$'
```

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider gyldan-core-py/tests gyldan-python/tests
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py gyldan-python/tests/test_migration_publication.py gyldan-python/tests/test_live_migration_objects.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

The installed native candidate rebuilt both the extension and replay fixture.
The extension SHA-256 is
`ec7cc4cb972d158c60623b8e3010353f4f06bb1044d14123eec313b0f630da74`.
The fixture SHA-256 is
`8d91bb226337046604e5a12fe621fd1378dadd04ba2dd9275919fffe7c84e66f`.
Both artifacts and all four Python package trees matched their build outputs
or member sources byte for byte. The installed stored-Python bulk witness
passed in 280.08 seconds. The caller-alias field split, rollback and replay
control passed in 138.79 seconds. The external-input overlay recovery and
replay control passed in 258.45 seconds. The installed provider selection
passed 26 tests with one Windows skip in 272.58 seconds.
The independent verdicts and remediation are recorded below.

```bash
cmake_path="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-bulk-verified"
rm -f "$suite_root/_native.dir/Debug/module.obj" "$suite_root/shared_py_fixture.dir/Debug/native_fixture.obj"
"$cmake_path" --build "$suite_root" --config Debug --target _native shared_py_fixture
"$cmake_path" --install "$suite_root" --config Debug --prefix "$stage"
cp "$suite_root/Debug/shared_py_fixture.exe" "$stage/shared_py_fixture.exe"
cp -a gyldan-core-py/src/gyldan_core gyldan-python/src/gyldan gyldan-test-py/src/gyldan_testing "$stage/"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
shared_tests=gyldan-shared-py/tests
pub="$shared_tests/test_migration_publication_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$shared_tests/test_migration_bulk_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_publication_overlay_keeps_the_accepted_external_value_across_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider \
  "$shared_tests/test_migration_bridge.py" "$shared_tests/test_session_lifetime.py" \
  "$shared_tests/test_history_binding.py" "$shared_tests/test_migration_preflight_integration.py" \
  "$shared_tests/test_core_provider.py::test_combined_reading_cache_view_and_transaction_revision" \
  "$shared_tests/test_core_provider.py::test_close_rejects_retained_handles_cursors_and_cached_values" \
  "$shared_tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph" \
  "$shared_tests/test_migration_live_binding.py::test_native_query_materializes_filtered_candidates_as_the_cursor_advances" \
  "$shared_tests/test_migration_live_binding.py::test_native_lens_reads_migrated_membership_and_projection_then_rolls_back" \
  "$shared_tests/test_migration_live_binding.py::test_migration_vocabulary_uses_the_callers_transaction_and_reopens"
```

### Phase 4 initial review and receipt recovery correction

At `cb471af1d92ecffcbaf95beccede88dc9962361e` the independent
[Code and Surface review](MIGRATION_BULK-ReviewCode.md) reported GO.
It reran 53 source tests and the Engine database executable and verified
the public call with both supported concept selectors. The
[State review](MIGRATION_BULK-ReviewState.md) independently repeated the
installed Shared bulk, rollback and replay witness and reported one bounded
NO-GO for commit-time journal failure recovery.

An attempt that converts a record and then edits an owned output refreshes
the receipt's digest during commit. A definite journal append failure
there occurred before a change number was selected for publication. The
generic pre-publication failure path released the attempt without its
staging error context or journal repair. The targeted Engine test
reproduced the missing context on the initial candidate. The
[correction](MIGRATION_BULK-RemPlan.md) uses the same attempt-scoped
staging recovery as an ordinary write. Code's public documentation finding
is included in the same package. Corrected verification follows.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test --parallel 2 >gyldan-engine/build/release-Windows/migration-bulk-receipt-baseline.log 2>&1 &&
  gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe bulk-receipt-staging-fault
```

The direct Engine fault witness passed after the correction. It checks
the original cause and caller attempt, a rollback-only state at the
unchanged Version, sticky acknowledgment, and same-session repair before
a fresh bulk attempt. Engine Release passed all nine checks in 60.17
seconds. Memory Release passed both checks in 1.04 seconds.

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2 >gyldan-engine/build/release-Windows/migration-bulk-remediation-build.log 2>&1 &&
  gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe bulk-receipt-staging-fault &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release --target gyldan_memory_database_test --parallel 2 >gyldan-memory/build/release-Windows/migration-bulk-remediation-build.log 2>&1 &&
"C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure -R "^memory[.]database$|Memory[.]SourceRules"
```

The Python [package walkthrough](../gyldan-python/README.md) and callable
help explain concept name and same-handle object selection, descendant
coverage, the count, and explicit commit and rollback. The Reference
README example passed install, assessment, guarded publication, rollback,
retry, and the committed zero-count case. The existing diagnostics example
compiled. The following command runs the exact example checks.

```bash
export ASTICHI_LOWER_ENGINE=python
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
python_path=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$python_path" -m pydoc gyldan.migrations.run_migrations &&
"$python_path" - <<'PY'
from pathlib import Path
import re

from gyldan.migrations import run_migrations

path = Path("gyldan-python/README.md")
examples = re.findall(r"\x60{3}python\n(.*?)\n\x60{3}", path.read_text(encoding="utf-8"), re.S)
assert len(examples) == 3
book_example, migration_example, diagnostics_example = [
    compile(code, str(path), "exec") for code in examples
]
exec(book_example, {})
print("README object and query example passed")
scope = {}
exec(migration_example, scope)
handle = scope["handle"]
assert scope["note"].text == "First draft" and not handle.in_transaction()
with handle.transaction():
    assert run_migrations(handle, "Note") == 0
print("README migration example passed: rollback, retry, commit and committed no-op")
print("README diagnostics example compiles")
PY
git -C gyldan-python diff --check
```

The Shared native fault test forced a physical partial append while
commit was refreshing the receipt digest. The error retained its phase,
cause and original attempt. The root returned to its pinned base while
a separate child committed. Acknowledgment preserved the original error.
Same-session repair and retry committed a fresh receipt, and journal-only
replay kept the accepted receipt and prior history. The failed receipt
and padding write were absent. The native fault and source checks passed
two tests in 113.61 seconds. The physical outcome check ran after repair
made the torn journal readable. The Engine witness checks the immediate
attempt outcome in its owner.

```bash
native_root=gyldan-shared/build/attempt-inline-debug-Windows
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build "$native_root" --config Debug --target shared_native_fault_test --parallel 2
"$cmake_dir/ctest.exe" --test-dir "$native_root" -C Debug --output-on-failure -R '^(shared\.native_fault|SourceRules)$'
```

Rebuilding the installed Shared sequence above with
`stage="$suite_root/migration-bulk-remediation-verified"` produced
extension SHA-256 `5cf0856804d521f30773a97ff1f12fb45f0d6606e38b4a932fccc85954fc4a6d`
and fixture SHA-256 `403d12405a63ff4844dc7a28e1a5ddb5992d14b9c6d6817e3d8035fcfe9a42f5`.
All four installed Python package trees matched their tracked sources.
The same four pytest commands passed the bulk witness in 258.78 seconds,
the field-split rollback and replay control in 118.90 seconds, the overlay
reopen and replay control in 235.63 seconds, and 26 provider checks with
one Windows skip in 250.98 seconds.

### Phase 4 acceptance

**Phase 4 accepted at `cae596d4c968daeab8316ac8d2b60cff4e7917ad` with
lock blob `faee82959d18a47382e2f6b0c0d6c78e9573b5c4` on `main` for alpha.**
Both the independent [Code](MIGRATION_BULK-ReviewCode-2.md) and
[State](MIGRATION_BULK-ReviewState-2.md) re-reviews reported GO on the same
clean tuple. Code ran the public README examples, pydoc, 53 focused Python
tests and the Engine fault selector. State independently reran the Engine
counterexample and Shared physical partial-append and replay tests.
The Shared checks passed two tests in 104.87 seconds.

Acceptance covers caller-controlled bulk conversion and its rollback,
reopen, replay and definite staging-failure recovery in the supported
record-local scope. Later COW and merge qualification remains Phase 5.

## Phase 5 local copy-on-write migration and per-hop merge

The Reference and installed Shared witnesses each publish three exact
transitions in a COW child and keep the old application record lazy until
an explicit caller read. The child uses its frozen creation ancestry and
its own old-field edit. The parent independently advances its data and
schema outside that ancestry. A final-step failure attaches no receipt
and preserves the caller attempt. Retry commits one ordered receipt and
the original record and concept IDs. Reference reopens without a runner.
Shared read-only reopen and forced child-journal replay restore the exact
committed result with the converter's external test permit revoked.

The focused Reference case passed in 1.19 seconds and the publication, live
and layering suite passed 109 tests in 28.17 seconds. The installed Shared
COW baseline witness passed in 274.26 seconds against the Phase 4 accepted
native installation. Candidate-wide qualification follows merge integration.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k cow_publishes_and_materializes
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_layers.py
```

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-bulk-remediation-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -q --tb=short --showlocals -p no:cacheprovider gyldan-shared-py/tests/test_migration_cow_integration.py
```

### Direct-parent merge implementation and qualification

Each hop captures the child and its direct receiving parent independently.
An unchanged binding uses ordinary selected-value semantics and validation.
A mapped merge follows an approved receiving path over the child's
captured values. It checks complete declared input fields, including all
applicable keyed entries, and carries authorized outputs. A definition that
loses its binding also loses its earlier selection authority.

If the parent still needs its own conversion, the merge evaluates the
parent's base separately. A true no-op leaves that record lazy. An effective
hop publishes the receiving conversion and mapped edits together. An
already-current parent keeps its receipt. A child identity new to the
parent gets a receiving created receipt. The merge does not transfer child
Migration records or receipts. An incompatible second hop leaves the first
commit intact. The journal records the receiving writes and receipts for
replay without running Python.

On the accepted pre-G8 Shared build, the new nested test reached the
first selected old-field merge and refused with `wrong_value_kind`.
Reference passed nine migration and COW cases, eight ordinary merge
cases, and 458 combined source tests with one skip in 184.10 seconds.
The Reference witnesses include keyed complete and partial inputs, two
approved steps in one merge, retained ordinary fields and retired
definition authorization. Engine Release passed its nested selected/all
merge and journal replay witness and all nine selected checks in 60.17
seconds. Memory Release passed both selected checks in 1.10 seconds.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
```

```bash
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_database_test gyldan_engine_transaction_test gyldan_engine_replay_test gyldan_engine_model_view_test gyldan_engine_migration_test gyldan_engine_migration_metadata_test gyldan_engine_migration_read_test --parallel 2 >gyldan-engine/build/release-Windows/migration-cow-merge-final-build.log 2>&1 &&
  gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe migration-merge &&
  "${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"
cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"$cmake_path" --build gyldan-memory/build/release-Windows --config Release --target gyldan_memory_database_test --parallel 2 >gyldan-memory/build/release-Windows/migration-cow-merge-final-build.log 2>&1 &&
"C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure -R "^memory[.]database$|Memory[.]SourceRules"
cmake_dir="/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin"
"$cmake_dir/cmake.exe" --build gyldan-shared/build/attempt-inline-debug-Windows --config Debug --target shared_native_fault_test --parallel 2 >gyldan-shared/build/attempt-inline-debug-Windows/migration-cow-merge-final-build.log 2>&1 &&
  "$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure -R '^(shared\.native_fault|SourceRules)$'
```

The installed Shared Debug candidate uses the Phase 4 build and copy steps
with `stage="$suite_root/migration-cow-merge-verified"`. Its extension
SHA-256 is `71ece13d30b8b811267dfae67d7329baf5350e1dbd72ddf1113f196301132db6`
and its fixture SHA-256 is
`2d406a0547ea6ffe558ceeef542d59b07797b12a066d25d197cbe39b5b545580`.
All four installed Python trees and both binaries matched their sources
or build outputs. The installed ordinary merge controls passed three cases
in 8.93 seconds. The guarded split alias, rollback and replay case passed
in 143.11 seconds, the accepted external overlay replay case in 275.88
seconds, and the bulk rollback and replay case in 299.33 seconds. The
Shared Debug native fault and source checks passed two tests in 139.10
seconds. An earlier installed merge preview passed in 430.34 seconds.
The exact installed COW and nested merge tests passed in 334.13 and
397.50 seconds, respectively. State independently ran the same nested
merge test against the verified installed artifacts in 327.86 seconds.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
cmp gyldan-test-py/src/gyldan_testing/_migration_merge.py "$stage/gyldan_testing/_migration_merge.py"
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
tests=gyldan-shared-py/tests
pub="$tests/test_migration_publication_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_migration_cow_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_migration_merge_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_core_provider.py::TestNativeModel::test_child_snapshot_local_counters_merge" "$tests/test_core_provider.py::TestNativeModel::test_selected_inherited_cow_value"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_migration_bulk_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_publication_overlay_keeps_the_accepted_external_value_across_replay"
```

### Phase 5 initial review and bounded remediation

The [Code](MIGRATION_COW_MERGE-ReviewCode.md) and
[State](MIGRATION_COW_MERGE-ReviewState.md) reports returned NO-GO at
`bb8ec212e6b9b6f47009acf1a1274452cbb04054`, lock Git blob
`568ca22b40e6a196b314e45de0a470ca8a417d84`. Both independently
reproduced an in-place converter output colliding with its own input and a
selected Reference merge publishing an unselected reference target. Other
findings covered compatible schema additions, scalar tombstones, empty
mapped output, and two lazy overlay selection paths. The
[remediation](MIGRATION_COW_MERGE-RemPlan.md) maps the bounded defects to
their corrections and closure cases. The earlier COW and merge passes
remain evidence for the initial candidate.

The correction preserves a named logical selection through detached
materialization, and resolves a complete owned legacy input from its exact
captured source using receiving authority. It preserves genuine absence as
a no-op. Reference uses effective receiving writes to retain selected
dependencies. Both providers allow the existing receiving compatible-tail
guard to check prospective schema additions. An incompatible projected
overlay binding returns the named merge conflict. The receiving journal
and the public merge entry points retain their existing formats.

Reference passed 15 review regression cases and nine prior migration and
COW controls. The ordinary Reference merge selection passed eight tests.
The original Code cases were also re-run from their archived probe. The
combined Reference, C++ and installed Shared checks on the correction are
recorded with the resulting re-verdict.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_merge_review.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
```

### Phase 5 first re-verdict and second correction

The [Code](MIGRATION_COW_MERGE-ReviewCode-2.md) and
[State](MIGRATION_COW_MERGE-ReviewState-2.md) reviewers closed the original
findings at `a8f8f02e5c69d7fbc284b758c7aed59a602ffc35`, lock Git blob
`138ea5938c5fec09d9efd47f79ad506df5fa36e8`. Both returned NO-GO. Code
reproduced an atomic Reference refusal when a child merges a new derived
concept and its already-current record together. State independently
reproduced an atomic Reference refusal of a selected last-key tombstone
on a strict map. The operator confirmed that both cases should work. The
[second correction](MIGRATION_COW_MERGE-RemPlan-2.md) preserves the parent’s
committed approval while using the merge's prospective schema, and
recognizes genuine last-key deletion without granting authority to an
invented key.

The earlier corrected Reference combined suite passed 473 tests with
one skip in 204.75 seconds. Engine Release passed nine CTest checks and
the direct migration merge witness. Memory Release and the Shared Debug
native fault and source checks each passed two CTest checks. On installed
Shared Python all eleven tests passed. These included compatible schema
tails and collision refusal, conditional empty output, genuine absent
and lazy overlay selections, nested merge and COW replay, ordinary merge
controls, and the field-split, default-only and failing-validator examples.
The reviewers independently ran the original counterexamples and
reported exact commands in their re-verdicts.

```bash
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-remediation-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
tests=gyldan-shared-py/tests
merge="$tests/test_migration_merge_integration.py"
pub="$tests/test_migration_publication_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_merge_accepts_compatible_schema_tails_and_refuses_an_overlay_collision"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_merge_with_no_authorized_output_preserves_receiving_receipt"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_same_edge_merge_uses_lazy_overlay_outputs_and_owned_legacy_input"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_cow_merge_maps_an_older_source_only_into_its_receiving_parent"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_migration_cow_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_core_provider.py::TestNativeModel::test_child_snapshot_local_counters_merge" "$tests/test_core_provider.py::TestNativeModel::test_selected_inherited_cow_value"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_default_only_tail_keeps_the_applied_epoch_and_record_history"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_validator_tightening_refuses_strict_and_retains_existing_overlay"
```

Reference reproduced both original refusals before the second correction.
Its final focused selection passed 11 cases, including the two original
cases, the class-first control, an already-approved ordered path, a
compatible receiving default, an invented key, incomplete coverage and
mixed scalar coverage. The previous installed Shared build independently
refused the derived concept and record together. It already accepted real
strict-map tombstones and incomplete-key refusal. The second correction
also aligns rejection of an invented empty-map key in both providers.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_merge_review.py -k "prospective_derived or before_receiving or strict_map or receiving_default_tail or mixed_last_key"
```

### Phase 5 acceptance

**Accepted at `948bacc27029789b8211fe345ba3a99553ef05be` on `main` for
GyldanDB alpha**, lock Git blob `6a9a48ed80ecc78e8fa255430b3e8fe27c192144`.
The [Code](MIGRATION_COW_MERGE-ReviewCode-3.md) and
[State](MIGRATION_COW_MERGE-ReviewState-3.md) reviewers returned GO on that
same clean tuple with no open blocking findings. Each re-ran the original
counterexample on its axis. Acceptance covers local COW migration over the
captured birth ancestry and selected and full direct-parent merge using
the receiving schema and its approved paths.

Reference passed 26 review cases, nine earlier migration/COW controls and
eight ordinary merge controls. The exact combined Reference, Core Py and
Python suite passed 484 tests with one skip in 249.66 seconds. The public
plan snippets independently passed on Reference. The split rolled back
at 125 seconds, then committed 2 minutes and 5 seconds while its fixed
view kept 125. The default-only addition returned `batch` with the same
record history and receipt. The read-only validator report left the
overlay's invalid value intact. After publication, explicit invalid
writes refused and a valid replacement committed.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_merge_review.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
"$source_python" .gwz/migration-plan-examples-final.py
sha256sum .gwz/migration-plan-examples-final.py
```

The local example harness SHA-256 was
`f1ae45540bf9dca46f23e20fa709b79794086d48d2c6ab0c9b6c387e6cf2b1c6`.
Engine Release passed the direct `migration-merge` witness and all nine
selected CTest checks in 71.04 seconds. Memory Release passed both
selected CTest checks in 0.93 seconds. Shared Debug passed both native
fault and source checks in 186.08 seconds. These reruns used the commands
under [direct-parent merge qualification](#direct-parent-merge-implementation-and-qualification)
with `migration-cow-merge-remediation2-final-build.log` as the build log
basename.

The installed Windows Shared debug fixture SHA-256 was
`e529d9030b4fbab8953bbfd6acf46e74cf742353d68250d2661742ba132ab853`.
The extension SHA-256 was
`4374965da3a7afd38d901767452755ee9b0756b460caf27dc64def13f1a51944`.
The four installed Python package trees matched their tracked sources,
and the two installed binary files matched the build outputs. The
derived-concept merge passed in 226.45 seconds and recovered the same
IDs, values and receiving receipt through read-only reopen and forced
journal replay. The last-key merge passed in 207.44 seconds and recovered
its exact receiving values and receipts on reopen. The field split,
default-only addition and failing-validator installed cases passed in
181.35, 105.82 and 101.23 seconds, respectively. The compatible-tail and
collision check passed in 174.65 seconds, and the valid empty-output
check in 89.26 seconds. The lazy overlay replay, nested receiving merge
and three-edge COW replay controls passed in 343.67, 450.24 and 387.19
seconds. The three ordinary merge cases passed in 11.43 seconds.
Overall, the exact installed Windows qualification passed 13 tests.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-r2-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
cmp gyldan-test-py/src/gyldan_testing/_migration_merge.py "$stage/gyldan_testing/_migration_merge.py"
sha256sum "$stage/shared_py_fixture.exe" "$stage"/gyldan_shared/*.pyd
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
tests=gyldan-shared-py/tests
merge="$tests/test_migration_merge_integration.py"
pub="$tests/test_migration_publication_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_merge_all_carries_a_current_derived_class_and_record_in_one_hop"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_merge_maps_last_key_tombstones_and_requires_the_remaining_map_entries"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_merge_accepts_compatible_schema_tails_and_refuses_an_overlay_collision"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_merge_with_no_authorized_output_preserves_receiving_receipt"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_same_edge_merge_uses_lazy_overlay_outputs_and_owned_legacy_input"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$merge::test_cow_merge_maps_an_older_source_only_into_its_receiving_parent"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_migration_cow_integration.py"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$tests/test_core_provider.py::TestNativeModel::test_child_snapshot_local_counters_merge" "$tests/test_core_provider.py::TestNativeModel::test_selected_inherited_cow_value"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_default_only_tail_keeps_the_applied_epoch_and_record_history"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$pub::test_public_validator_tightening_refuses_strict_and_retains_existing_overlay"
```

### Raspberry Pi Release qualification

The full installed Shared Python suite passed on the Raspberry Pi at
`c703ea5cc6966f3d9efecb5ec95aaf714a408655`, the documentation acceptance
commit with the same locked members as the reviewed Phase 5 source.
The configuration used Linux ARM64, GCC 14.2.0, Python 3.13.5 and a
Release build with Unix Makefiles. The locked source, build, wheel
preparation, installed environment and test fixtures used the external
XFS volume. All four pytest processes reused the same installed wheels
and used separate fixtures and pytest temporary directories. The
controller verified installed package origins, the native extension
bytes and generator provenance before collecting tests.

| Process | Collected | Passed | Skipped |
| --- | ---: | ---: | ---: |
| 1 | 48 | 45 | 3 |
| 2 | 48 | 47 | 1 |
| 3 | 47 | 46 | 1 |
| 4 | 47 | 45 | 2 |
| **Total** | **190** | **183** | **7** |

There were zero failures and errors. Configure, build and wheel
preparation took 585.629 seconds. The parallel pytest stage took
125.181 seconds. The installed extension SHA-256 was
`c094c241784f5d17f2917d995fcf5166aeca9bdf8c87dba4a40c3adabbf4addc`.
The source snapshot digest was
`08c6b188bdfcc587998de8fb496a6c25b4db6aafaabcaf0425611d4971f13066`.

Commands from the workspace root in Git Bash used the configured private
GCI Raspberry Pi profile and the local qualification controller.

```bash
PYTHONDONTWRITEBYTECODE=1 gyldan-gci/.venv/Scripts/python.exe .gwz/migration-rpi-qualification/controller.py --dry-run --expected-root c703ea5cc6966f3d9efecb5ec95aaf714a408655
PYTHONDONTWRITEBYTECODE=1 gyldan-gci/.venv/Scripts/python.exe .gwz/migration-rpi-qualification/controller.py --run --expected-root c703ea5cc6966f3d9efecb5ec95aaf714a408655
```

The local [qualification summary](../.gwz/migration-rpi-qualification/runs/20261125-181716-g9q0exst/summary.json)
and [worker log](../.gwz/migration-rpi-qualification/runs/20261125-181716-g9q0exst/rpi.log)
record the exact remote configure, build and four pytest commands, wheel
and fixture hashes, shard durations and JUnit results. The controller
exited zero. No further implementation or qualification is open in the
agreed record-local scope.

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
