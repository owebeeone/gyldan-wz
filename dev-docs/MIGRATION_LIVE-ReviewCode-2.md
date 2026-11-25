# Phase 2 live conversion Code review, round 2

**NO-GO on `main` for GyldanDB alpha.** The original Code counterexamples passed on the remediation. A new bounded P2 reproduced on frozen Shared with both fresh and already accepted dependency conversions. No new P0, P1, P3 or architectural finding on this axis.

## Reviewed object

- Workspace `ef932e88a2f011b75a9f2f4f7bdd8cbb96cdab87`
- GWZ lock blob `9aa5ce4919e97ffc890e35f51d3106826fc0453c`
- Prior Phase 2 candidate `95a133700ba7fc4dc1d7f208c731e1ccfa3aee83`
- Accepted preflight ledger `5c0dde245d3844b0a6bc29c92c102d77bb83b063`

| Changed member | Reviewed commit |
| --- | --- |
| `gyldan-core` | `70db1d9112ba946407091efee45b54d0d541de14` |
| `gyldan-core-py` | `ed7800d0dced0cc1051f81c10f5515515a17c506` |
| `gyldan-engine` | `d0839c3d87c484c7adaf2cec6608eca9926406cb` |
| `gyldan-python` | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` |
| `gyldan-shared-py` | `4cb526b70152158d19d57108728611946f4d8d4c` |
| `gyldan-test-py` | `25a037a451affc1d90815128468474a15244ff8c` |

GWZ reported clean `main` at entry and exit. The member heads matched the managed lock, and the contract and plan matched the accepted preflight ledger. The three staged Python source trees matched tracked member sources. The staged native extension and private fixture matched their Debug build outputs by SHA-256. I used the frozen stage unchanged and reviewed independently of the current State report.

## Problem, necessity and authorized scope

Phase 2 must make the exact stored Python conversion visible through ordinary objects, direct reads, predicate matching and lens projection, with values and receipts owned by the receiving transaction and fixed views preserved. The previous defects affected that existing path. Native predicates and outward lenses exercise the Shared CPython callback from within Engine. Those paths can see converted values before matching, and the installed replay probe restores accepted writes through the ordinary per-unit journal. The implementation uses an existing runner host, reader and journal path. The correction below fits the same reader and attachment design.

The six changed members are in the approved plan. Memory and the lower storage libraries were used as references or regression targets. The app and lower libraries were reference-only. The privately authored committed test fixtures are appropriate for this Phase 2 gate. Guarded publication, bulk conversion and COW local migration and merge remain later gates. I reviewed the unchanged COW birth view as a control. The target is alpha on `main` under the workspace policy for earlier alpha revisions. [Plan and repository boundary](MIGRATION_IMPLEMENTATION_PLAN.md) · [Contract](MIGRATION_CONTRACT.md) · [Remediation plan](MIGRATION_LIVE-RemPlan.md) · [Status ledger](IMPLEMENTATION_STATUS.md)

## Original finding closure

| Prior Code finding | Result on this tuple |
| --- | --- |
| P2-1, Reference capture reused newer inputs | Closed for the original counterexample. The original settings-offset sequence and the indirect dependency sequence both refused `migration_capture_changed` before yielding when the offset changed, preserving the newer accepted value, transaction and invocation count. Both unrelated-edit controls reused the accepted result. Engine `database` checked accepted producer-step digest, indirect settings rejection, and unchanged compatible reuse. The newly found wrong physical backing for untouched target-reference slots is P2-8 below. |
| P2-2, first migration head was invisible to a tracked Reference lens | Closed. A lens captured before vocabulary installation, in normal and explicit generic mode, advanced to the same result as a fresh fixed evaluation. Base scan, derived scan and record-read ancestry cases passed. A separate generic COW birth-view case remained unaffected after root vocabulary installation and publication. |
| P2-3, idle cursor could not attach to an eligible explicit attempt | Closed. Reference accepted the idle capture at a same-base attempt with and without unrelated work, preserving owner, invocation attempt and public transaction info. A conflicting edit refused without attaching, a newer base refused without running conversion, and replacement of an ended attempt refused `migration_context_ended`. Native Engine independently passed the same-base caller and obsolete capture controls. |
| P2-4, known runtime mismatch admitted an implicit writer | Closed. Frozen Shared rejected malformed manifest, distinct Python runtime and distinct dependency environment with the expected reasons. The manifest callback saw idle for every implicit refusal and the unchanged caller attempt for explicit refusal. Its attempted reentry was guarded. No journal change or invocation occurred, and unrelated explicit work committed. |
| P2-5, native callback reported receiving Version as source | Closed. The installed recording runner saw the actual prepublication root Version and captured mixed overlay ancestry beside the exact old schema and source value, including the overlay's local `245` against the root's `90`. The source had no transaction UUID. The receiver and live attempt remained separate. |
| P2-6, native target validation dropped structured failure evidence | Closed. A missing `remaining_seconds` raised `MigrationFailed` with migration, receiving handle, record, `validate`, scalar key and property, and released the implicit attempt. An invalid `whole_minutes` assignment preserved those coordinates with phase `execute` and the original `NotAcceptable("validator_failed")` cause. The explicit attempt and unrelated work survived. |
| P2-7, native outward lens dropped a named failure | Closed. Direct read, native predicate and outward lens all propagated `invalid_migration` and released their implicit attempts. A fixed ordinary missing relationship produced an empty selection. |
| P3-1, unknown attribute consulted closed storage | Closed. Live, committed and fixed generated objects returned ordinary missing attribute semantics for an unrecognized name after close. Actual field reads still reported closed storage. |

[Reference counterexamples](../gyldan-test-py/tests/test_live_migration.py) · [Native lifecycle and refusal tests](../gyldan-shared-py/tests/test_migration_live_binding.py) · [Engine database and producer proof](../gyldan-engine/tests/database_test.cpp) · [Object close test](../gyldan-python/tests/test_objects.py)

## P2-8 Native target-reference projection reads untouched fields at the source cutoff

**Bounded Code defect.** A target reference needs the referenced record's exact target capture. Native Engine projects converted writes with their actual step, then resolves untouched slots through the same physical view used to construct the earlier old record. A fresh dependency carries `path.source` in `Memo.physical`; the already accepted dependency route also returns `path.source`. The raw lookup therefore falls back to a prepublication value even when a compatible untouched slot normally inherits the current parent value in the captured target. This is a distinct observation error from P2-1. [Contract target-reference rule](MIGRATION_CONTRACT.md#5-pythoncore-py-contracts-and-oldnew-record-semantics) · [Fresh projection](../gyldan-engine/include/gyldan/engine/migration_read.h) · [Accepted projection](../gyldan-engine/include/gyldan/engine/database.h) · [Native projected slot lookup](../gyldan-engine/include/gyldan/engine/migration.h)

Reproduction on frozen Shared starts with two records in one split migration. Before publication the overlay changes the peer's duration from 185 to 246, so it has a genuine old local input. After publication the root updates the peer's compatible, untouched title from `185 seconds` to `current target title`. The overlay opens its caller transaction and captures a cursor. The other record's converter reads `new.reference(peer).get("title")` and writes its length to `whole_minutes`. Run the cursor once with the overlay peer still lazy, and once after directly materializing the peer in the same attempt. In the second run, direct lookup sees the locally converted minutes `4` and the current inherited title.

In both native runs the converter read `185 seconds`, the predicate for `whole_minutes == 20` yielded no row, and the owning transaction held the wrong staged value `11`. The Reference control read `current target title` and yielded the candidate. This can save an incorrectly derived value and receipt on an ordinary caller commit. Target-side evidence also attributes the read to the receiving capture while digesting the value from the old source cutoff.

Resolve target fallback slots and key sets against the exact target-side physical capture for the requested epoch while preserving the converter's immutable old input and each projected output's producing step. A terminal target needs ordinary captured target inheritance. An earlier target in a chain needs its exact earlier target coordinate and detached outputs. Maintain exclusion masks and reject incompatible bindings. Add a native parity regression for the reproduction with both fresh and accepted peer conversion, including the captured inherited update, predicate membership, staged value and unchanged historical source. Cover a keyed slot or tombstone control at the same boundary.

Concrete locations in the reviewed tree are `migration_read.h:237–254,318–321`, `database.h:1529–1551`, and `migration.h:863–874,1158–1166,1225–1232`.

## Verification

- Frozen Shared Debug selection passed 23 tests with one skip in 665.17 seconds. It includes all 10 live tests, forced root and child working-set rebuild, bridge, lifetime, history, native query and the preflight assignment-selector parity case.
- Reference, Core Py and Python passed 380 tests with one skip. The original-counterexample selection and scratch COW/target-reference controls passed 21 tests with 35 deselected.
- Engine Release passed 9/9 including database, transactions, model views, replay, migration metadata, migration read, source rules and installed consumer. Memory Release passed 2/2. Core Debug passed 54 unit tests and 4/4 focused CTest selections.
- The focused Shared stale-target reproduction failed as expected in 74.90 seconds. The stronger fresh/reuse reproduction confirmed the wrong staged value in both paths in 117.72 seconds. The Reference counterpart passed. The first scratch native attempt gave the fixture inconsistent temporary directory variables and refused before publication. Rerunning with the repository test environment reproduced the product defect.
- A separate frozen Shared overlay witness passed in 112.80 seconds. It used external inputs 7 for rollback, 8 for committing, and 15 after the overlay closed. It verified the parent remained idle and unconverted through the overlay work, 8 shadowed later parent assignment 99 and a parent tombstone, compatible title inherited, the earlier fixed duration stayed 125, and reopen and forced child rebuild returned 8 without Python. My first probe checked for rebuilt files before selecting the child. The corrected probe selects the child first, which is when Shared opens the rebuilt working set.

Commands ran from the GWZ workspace root in Git Bash.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD
git diff --quiet 5c0dde245d3844b0a6bc29c92c102d77bb83b063 HEAD -- \
  dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md dev-docs/MIGRATION_CONTRACT.md

suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-settled"
mkdir -p .gwz/liver2-code/tmp-probe
for member_and_package in gyldan-core-py:gyldan_core gyldan-python:gyldan gyldan-test-py:gyldan_testing; do
  member=${member_and_package%%:*}
  package=${member_and_package#*:}
  git -C "$member" ls-files -z "src/$package/*.py" | while IFS= read -r -d "" source; do
    cmp "$member/$source" "$stage/${source#src/}" || exit 1
  done || exit 1
done
sha256sum "$stage/shared_py_fixture.exe" "$suite_root/Debug/shared_py_fixture.exe" \
  "$stage/gyldan_shared/_native.cp313-win_amd64.pyd" "$suite_root/Debug/_native.cp313-win_amd64.pyd"

export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
trial="$suite_root/migration-preflight-env/Scripts/python.exe"
export PYTHONPATH="$(cygpath -aw "$stage")"
"$trial" -m pytest -xq -p no:cacheprovider --basetemp .gwz/liver2-code/shared-focus \
  gyldan-shared-py/tests/test_migration_live_binding.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_native_queries_derived_classes_and_folder_graph \
  gyldan-shared-py/tests/test_migration_preflight_integration.py::test_raw_assignment_selectors_match_reference_and_installed_shared

export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
"$trial" -m pytest -xq -p no:cacheprovider --tb=short \
  --basetemp .gwz/liver2-code/target-capture-native .gwz/liver2-code/test_target_capture.py
"$trial" -m pytest -xq -p no:cacheprovider --tb=short \
  --basetemp .gwz/liver2-code/target-capture-both .gwz/liver2-code/test_target_capture_both.py
probe_temp="$(cygpath -aw .gwz/liver2-code/tmp-probe)"
TEMP="$probe_temp" TMP="$probe_temp" TMPDIR="$probe_temp" "$trial" \
  -m pytest -xq -p no:cacheprovider --tb=short \
  --basetemp .gwz/liver2-code/external-overlay .gwz/liver2-code/test_overlay_external.py

ref="$suite_root/round5-test-env/Scripts/python.exe"
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
"$ref" -m pytest -xq -p no:cacheprovider --basetemp .gwz/liver2-code/python-all \
  gyldan-test-py/tests gyldan-core-py/tests gyldan-python/tests
export PYTHONPATH="$PYTHONPATH;$(cygpath -aw gyldan-test-py/tests)"
"$ref" -m pytest -xq -p no:cacheprovider --basetemp .gwz/liver2-code/target-capture-reference \
  .gwz/liver2-code/test_target_capture_reference.py gyldan-test-py/tests/test_live_migration.py \
  gyldan-python/tests/test_objects.py \
  -k "target_reference_capture or pre_vocabulary_cow or cursor_compares or lens_advance_sees or tracked_head or idle_cursor or unknown_attribute"

ctest_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe"
"$ctest_path" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure \
  -R "^engine[.](database|transaction|replay|model_view|migration|migration_metadata|migration_read)$|^Engine[.]SourceRules$|^Consumer[.]package$"
"$ctest_path" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure \
  -R "^memory[.]database$|Memory[.]SourceRules"
gyldan-core/build/r1-011-Windows/tests/Debug/core_tests.exe
"$ctest_path" --test-dir gyldan-core/build/r1-011-Windows -C Debug --output-on-failure \
  -R "^(MigrationEncoding|MigrationCallbacks)[.]|SourceRules"
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
```
