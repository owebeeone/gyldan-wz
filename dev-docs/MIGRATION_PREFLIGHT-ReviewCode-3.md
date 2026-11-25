# Migration preflight — Code-axis second remediation review

**Verdict — NO-GO for Phase 1 on `main` for alpha.** The four original counterexamples pass on the second correction. Three bounded defects remain in dependency attestation, assignment diagnostics, and runtime manifest parity. This verdict covers only detached preparation and read-only preflight.

## Review object and scope

I reviewed workspace commit `fd7065e697520d02eb79c141e08fd10ab6dc79c0`, managed lock blob `7cb63fa59dc5cf1595014dc553842995a03e30e4`, against the first correction at `d7bde6b3563b5418884335d68ddc9e3e33fec8ab` and initial Phase 1 at `e71f5d0f8f21898fc13f0cfacb76462b7742f205`. The contract and implementation plan are byte-identical to the accepted Phase 0 at `038f0e912296a95e67aa35cdda79d87ed8306e7a`. GWZ reported a clean `main` at entry and exit. The member revisions from GWZ matched the managed lock. [Contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md), [Phase 1 plan](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:817), [Second remediation](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_PREFLIGHT-RemPlan-2.md), [Managed lock](/E:/projects/limbo/gyldan-wz/gwz.conf/gwz.lock.yml)

| Changed member | Settled revision |
| --- | --- |
| `gyldan-core` | `518d138275678b871abd3fee15c4f2bfc3f91173` |
| `gyldan-engine` | `25948f0ce05cebb27673423fbdb0d54f7b3b0d08` |
| `gyldan-python` | `73ea9d22362f9b3e15628a505ead7be2d71c6003` |
| `gyldan-shared` | `40ce48db4dcf23e6c058b2d4c2a8bf3b35f23d1f` |
| `gyldan-shared-py` | `daf2fb6b21b5c914efabf043aeb99eedad365903` |
| `gyldan-test-py` | `edd8933ca95a97df5e7e4b9fb6a3bfd9fd6a823e` |

The operator requires detached assessment of committed effective views before the publisher opens a writer. Verifying executable dependency identity, reporting rejected writes with their selectors, and agreeing on equivalent evidence and named refusals are necessary to make that result usable. The six changed members are within the authorized upper stack. The cold-read correction reuses Shared’s committed inspection route. Lower storage, journal, query and validator members and the client application remain reference dependencies. The findings below can be addressed at existing upper-layer boundaries. Live conversion and writer publication follow their own gates. [Authorized component boundary](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:64), [Required reporting](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:51), [Shared inspection](/E:/projects/limbo/gyldan-wz/gyldan-shared/include/gyldan/shared/native_open.h:487)

## Prior Code findings

| Prior finding | Independent rerun and disposition |
| --- | --- |
| R2 P2-1 — Undeclared package child | **Original counterexample closed.** The installed runner refused both the original undeclared `from package import child` and the variant with different child contents under the same manifest. The child stayed unloaded and no output was written. Declared children, replacement, stale aliases and ordinary package exports were covered. R3 P2-1 concerns a separate import path through a normal dependency initializer. [Runner cases](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/test_migration_runner.py:590) |
| R2 P2-2 — Reference observation timing | **Closed.** Old and new readers record existence on acquisition and schema on observation. The matched native and Reference fixtures agreed on the 14 acquisition rows and 16 rows after schema access, including the read-set, scan and assessment digests. UUID and concept access alone preserved the acquisition digest. [Engine fixture](/E:/projects/limbo/gyldan-wz/gyldan-engine/tests/migration_test.cpp:713), [Reference fixture](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:283) |
| R2 P2-3 — Fresh error inherits a caught assignment selector | **Original counterexample closed.** A fresh failure with the same reason carried no selector. An actual escaping assignment or rethrow retained its own selector, and a later valid write was accepted after the caught refusal. Reference exercised both validation policies and Shared exercised raw and stored runners. R3 P2-2 covers a separate assignment refusal path. [Native bridge cases](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_bridge.py:57), [Reference cases](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:591) |
| R2 P2-4 — Changed dependency evidence classified as runtime mismatch | **Original counterexample closed.** The two providers separated environment and module changes from interpreter changes. Selected malformed results produced `migration_runtime_mismatch` before converter invocation. R3 P2-3 covers a remaining difference in what the providers accept as manifest text. [Native bridge cases](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_bridge.py:160), [Reference cases](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:675) |

## Blocking findings

### R3 P2-1 — A declared package can derive its export from an unverified artifact

**Bounded dependency attestation defect.** The built-in resolver checks a declared package’s own bytes and declared descendants. Its source loader executes the package initializer with ordinary module import handling. The finder delegates an undeclared top-level import back to Python, and `_check_descendants()` only considers names under the declared package. The converter’s `from`-member check accepts an ordinary scalar from that package. [Loader and descendant check](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:278), [Finder delegation](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:319), [Member verification](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:382), [Runtime contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:692)

The source path permits a declared package whose initializer does `from converter_helper import VALUE`, where `converter_helper` is a separate application module. A stored converter imports `VALUE` from the package. A fresh host with changed helper bytes can produce different output under the same built-in manifest. The built-in environment digest covers its pinned runtime and intrinsic packages, and the declared module digest covers the unchanged initializer. This is a change in executable artifact identity. The contract separately permits outputs to vary with external data and other runtime inputs. The existing initializer test covers a package’s own `.child` dependency. [Environment inputs](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:195), [Existing descendant case](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/test_migration_runner.py:663)

Require the built-in verification path to attest dependencies reached by ordinary imports in a verified initializer, or require explicit host attestation when the built-in resolver cannot establish provenance. Add a fixture with a declared package importing a separate helper, then vary only the helper artifact. Require a named refusal without certified output when the helper is undeclared, plus a declared-helper control. This finding follows from source inspection. I ran no new probe.

### R3 P2-2 — The same refused assignment loses its selector in Reference

**Bounded report parity defect.** A runner can attempt to assign a valid typed value to a known target property excluded by the proposal’s nonempty `output_definitions`. Native `Trial::assign()` attaches the definition, property and key when refusing the assignment. Reference checks the output declaration before entering its typed exception handler and creates a generic failure row without any selector. This contradicts the plan’s property-level diagnostics and the remediation’s full-row comparison. The same divergence exists for the attempted name and key when the definition is missing. [Native assignment](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:874), [Native row mapping](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1284), [Reference assignment](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:636), [Reference row mapping](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:828)

Carry the attempted name and key with the optional definition through Reference’s existing assignment error path. Add a matched provider test that declares one output and attempts a write to a different known scalar or keyed output. Assert the full row, `invalid_migration_result`, and absence of accepted writes. Include a missing-property control. This finding follows from source inspection. I ran no new probe.

### R3 P2-3 — Provider runtime checks disagree on canonical text returned by a string subtype

**Bounded input and refusal parity defect.** A configured Python runner can return canonical manifest text in an ordinary `str` subtype. Shared’s bridge accepts it through `PyUnicode_Check`, extracts its Unicode bytes and can reach converter invocation. Reference calls `_text`, whose exact-type check rejects that same return and yields `migration_runtime_mismatch` without invoking the converter. The `runtime_manifest() -> str` protocol gives the two providers one shared return shape. [Protocol](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:577), [Shared bridge](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/migration_bridge.h:603), [Reference validation](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:153), [Core Py text check](/E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/values.py:41)

Use one type rule at the runner return boundary. Extend the existing provider test matrix with canonical text wrapped in a plain `str` subtype and assert identical invocation count, report and runtime digest. This finding follows from source inspection. I ran no new probe.

## Verification

The installed Python import selection passed **10 tests**. The installed Shared and Reference selection passed **7 tests**. Engine Release `engine.migration` passed **1/1**. The three installed Python modules matched the checkout. I made no tracked edits, ran no rebuild and used only existing qualification tests. [Build and environment record](/E:/projects/limbo/gyldan-wz/dev-docs/IMPLEMENTATION_STATUS.md:227)

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD
git diff --exit-code 038f0e9 HEAD -- dev-docs/MIGRATION_CONTRACT.md dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md
git diff d7bde6b HEAD -- gwz.conf/gwz.lock.yml
git diff e71f5d0 HEAD -- gwz.conf/gwz.lock.yml

suite=gyldan-shared-py/build/native/migration-preflight-corrected-env
export PYTHONDONTWRITEBYTECODE=1
"$suite/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-python/tests/test_migration_runner.py \
  -k "from_import or package_initializer or host_resolver_dotted"

export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw gyldan-shared-py/build/native/Debug/shared_py_fixture.exe)"
"$suite/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-test-py/tests/test_migration_preflight.py \
  -k "assignment_selector or report_context or manifest or reference_acquisition"

ctest="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe"
"$ctest" --test-dir gyldan-engine/build/release-Windows -C Release \
  --output-on-failure -R "^engine[.]migration$"

dst="$suite/Lib/site-packages"
cmp gyldan-python/src/gyldan/migrations.py "$dst/gyldan/migrations.py"
cmp gyldan-test-py/src/gyldan_testing/migrations.py "$dst/gyldan_testing/migrations.py"
cmp gyldan-shared-py/src/gyldan_shared/_migration.py "$dst/gyldan_shared/_migration.py"
```

**Phase 1 remains at its acceptance gate.** The remaining findings are localized to the existing resolver, detached assignment diagnostic, and runner-return boundaries. I found no need to widen the release or repository scope.
