# Phase 2 live conversion Code review, round 3

**NO-GO on `main` for GyldanDB alpha.** The original Code P2-8 counterexample passes on the final installed Shared Debug stage. Two new P2s reproduce in the same stage during earlier-edge target reference lookup. Each changes predicate membership and stages the wrong output. Both are bounded defects in the existing detached reader and accepted-capture implementation. No new P0, P1, P3 or architectural root was established.

## Reviewed object

- Workspace `ce5c7efd7183e25481dc2967e2b6aaf6c0dd5469`
- GWZ lock blob `2a5d8866ff58f16e0d625c29cd7360f980de673f`
- Previous Phase 2 candidate `ef932e88a2f011b75a9f2f4f7bdd8cbb96cdab87`
- Accepted preflight ledger `5c0dde245d3844b0a6bc29c92c102d77bb83b063`

| Changed Phase 2 member | Reviewed commit |
| --- | --- |
| `gyldan-core` | `70db1d9112ba946407091efee45b54d0d541de14` |
| `gyldan-core-py` | `ed7800d0dced0cc1051f81c10f5515515a17c506` |
| `gyldan-engine` | `fd8d9ef4a524f8720998685f6cfd05d15548f742` |
| `gyldan-python` | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` |
| `gyldan-shared-py` | `c97bd1dbcf87dbdb9a389d2c3cebad40759c58fa` |
| `gyldan-test-py` | `4cbf6a38b008f1414875d0a225a7e780e00aa38d` |

GWZ reported clean `main` at entry and exit. The lock resolves the complete member tuple and all live member heads matched it. The contract and plan match the accepted preflight ledger. The three staged Python packages match tracked sources. The staged fixture and native extension match their Debug build outputs by SHA-256, respectively `685b9eb0702f3f058e230d3b590598ac7ce23d6e747147dbbd799be29cd8de6e` and `03e4f8e91819a1e2f8e5a01a43efc46f8b1291922ab164fd503bf779d9c9434e`. The installed stage was unchanged. This review used the earlier Code report and issued remediation plan and did not read the current State evidence.

## Problem, necessity and authorized scope

Phase 2 must execute stored Python through ordinary read entry points, maintain stable record and concept identities, and attach validated field writes and receipts to the caller's attempt. Queries and lenses need consistent captured values before they match or project. The frozen Shared tests exercise the existing CPython host and Engine reader directly. Engine's existing writer and journal save the accepted result and recover it without Python. No new storage record family, journal dependency, or parent write is necessary. The counterexample below concerns the internal target projection and can be corrected there.

The six changed members are within the approved plan. This re-review spans the incremental Engine, Shared Py fixture and Reference metadata changes. Lower libraries and the app serve as references. The native harness commits private schema/Migration fixtures for Phase 2. Guarded public publication, bulk conversion, COW local migration and per-hop merge qualification remain subsequent gates. The workspace's earlier-alpha compatibility policy applies to the main target. [Implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md#phased-deliverables-and-technical-gates) · [Contract](MIGRATION_CONTRACT.md) · [Status ledger](IMPLEMENTATION_STATUS.md) · [Remediation](MIGRATION_LIVE-RemPlan-2.md)

## Prior Code closure

| Finding | Closure on the frozen candidate |
| --- | --- |
| P2-1, accepted reference reused changed inputs | Closed on `ef932e8`. Rechecked Engine's accepted producing-step digest, indirect settings refusal and unrelated-edit reuse. The fresh Reference selection also rechecked the settings and indirect settings cases. |
| P2-2, tracked lens missed first migration head | Closed on `ef932e8`. Rechecked the selected Reference lens cases, including normal and generic tracking. |
| P2-3, eligible explicit attempt rejected an idle capture | Closed on `ef932e8`. Rechecked the Reference idle-capture cases and the Engine database same-base/changed-base controls. |
| P2-4, runtime mismatch admitted a writer | Prior independent closure remains recorded on `ef932e8`. |
| P2-5, runner received receiving rather than source Version | Prior independent closure remains recorded on `ef932e8`. |
| P2-6, target validation lost structured errors | Prior independent closure remains recorded on `ef932e8`. The current Engine migration-read binary also passed its structured error case. |
| P2-7, outward lens lost a named failure | Prior independent closure remains recorded on `ef932e8`. |
| P3-1, unknown attributes consulted closed storage | Closed on `ef932e8`. Rechecked the selected Python closed-object case. |
| P2-8, untouched target-reference fields used the old source | **Original counterexample closed.** The unchanged earlier scratch test produces the current inherited title, matches the expected row, and stages 20 in both fresh and already accepted routes. The expanded installed test retains the old title on `old.reference`, sees the current scalar and exact inherited key set from `new.reference`, respects a tombstone, preserves the old fixed data, and invokes each converter once per attempt. The detached test warms A→B→C before asking for B and then reads the B scalar and key through the A→B owner's target reference. The earlier memoized step runs once, its tombstone preserves the producing transition, and the old causal source remains unchanged. P2-9 and P2-10 below identify distinct earlier-edge routes. |

[Prior Code closure report](MIGRATION_LIVE-ReviewCode-2.md) · [Frozen Shared regression](../gyldan-shared-py/tests/test_migration_live_binding.py#L670) · [Engine warmed-prefix coverage](../gyldan-engine/tests/migration_read_test.cpp#L575) · [Engine accepted evidence and transitive checks](../gyldan-engine/tests/database_test.cpp#L449)

## P2-9 An intermediate target reference to an ordinary record improperly sees terminal data

**Bounded Code defect.** The exact earlier target backing is computed only while truncating the **referenced record's** stored path. A record without a Migration head returns the terminal receiving view immediately, even when `ending` names an earlier edge of the caller's chain. The earlier request and target snapshot are available from the invoking step. Trial currently also checks referenced existence in its terminal receiving view before resolving the actual target reference. These branches make an earlier-step target observation depend on writes after that step's target epoch. The Reference provider has the same ordinary-record fallback in `_reference_at`. [Native resolver](../gyldan-engine/include/gyldan/engine/migration_resolution.h#L170) · [Trial reference lookup](../gyldan-engine/include/gyldan/engine/migration.h#L827) · [Detached target request](../gyldan-engine/include/gyldan/engine/migration_read.h#L248) · [Reference fallback](../gyldan-test-py/src/gyldan_testing/_migration_live.py#L802)

Reproduction uses the frozen installed binding and two independently committed split/combine edges. An ordinary configuration record's title is `early` at both publications. Change it to `much later` in an ordinary commit after C. While materializing the dependent A→B→C in a caller transaction, its A→B callback reads the config via both proxy sides and writes the target title's length to `whole_minutes`. B→C combines that value into `total_seconds`. The A→B callback observes `old.reference(config) == "early"`, `new.reference(config) == "much later"`, and the same-subject target peer's `"peer early"`. The latter still follows the earlier migrated-peer path. A native predicate on total `300` misses the dependent record and its caller transaction holds `600`. Fixed B still reads `early`.

Make the invoking step's exact target projection drive backing and existence for target references, including references with no conversion or no Migration head. Preserve ordinary captured receiving visibility for a terminal target, unchanged causal source behavior, and detached slot producing steps for converted dependencies. Add the witnessed chain and predicate case, a later-born record existence control, and unchanged terminal scalar/key/tombstone controls. This correction is within the existing capture and detached resolver. It requires no public interface, journal, authority or transaction ownership change. [Frozen target-reference rule](MIGRATION_CONTRACT.md#5-pythoncore-py-contracts-and-oldnew-record-semantics) · [Ordered target projection](MIGRATION_CONTRACT.md#72-effective-provenance-and-guard-token)

## P2-10 A later read reruns an intermediate producer whose terminal conversion was already accepted

**Bounded Code defect.** The open transaction retains the accepted record's final slot projection only. `accepted_projection` disregards this baseline when an exact earlier selector ends before its terminal schema. Each `ConversionCapture` has its own prefix cache, so a caller reading the exact earlier result from a separate captured reader invokes the already accepted producer again. The terminal path then reuses the original final projection when resolving attachment. Thus the caller can observe two outputs for one invocation step under matching inputs and the same transaction. [Attempt baseline](../gyldan-engine/include/gyldan/engine/database.h#L486) · [Acceptance selector](../gyldan-engine/include/gyldan/engine/database.h#L1529) · [Local prefix memo and terminal dependency attachment](../gyldan-engine/include/gyldan/engine/migration_read.h#L130)

The installed Shared witness captures a C predicate cursor in an explicit transaction and then directly reads the peer. The peer's A→B sees a controlled external input of `7`, and its B→C accepts `420`. Change only the host input to `8` and resume the cursor. The dependent record's A→B target reference runs the peer's A→B again. Both peer invocations report the identical old `QueryView`, including the same Version and no transaction on the immutable source. The receiving caller attempt also stays unchanged. The cursor misses the expected dependent total of `421` and stages `481`, while the peer still reads its accepted `420`. The peer producer invocation count is two. Rollback ends the explicit attempt.

Keep the successful detached intermediate slots and their producing-step and dependency evidence with the accepted attempt baseline. Reuse an exact compatible prefix after the existing capture and transitive checks. Keep it out of attachment and durable state. The correction can extend the existing transient prefix and baseline data. The public API, receipt, immutable old source and ordinary journal remain sufficient. Add the delayed cursor witness with changing host input, equal causal `QueryView` and unchanged owner, predicate/staged value checks, and one invocation per producer. Also check the existing changed-dependency refusal and unrelated-edit reuse. [Once-per-capture rule](MIGRATION_CONTRACT.md#5-pythoncore-py-contracts-and-oldnew-record-semantics) · [Accepted baseline rule](MIGRATION_CONTRACT.md#71-logical-capture-versus-internal-materialization)

## Verification

- Native original scalar/predicate/staging counterexample passed in 117.08 seconds.
- The expanded native fresh/accepted inherited scalar, keyed and tombstone regression passed in 126.73 seconds.
- Both Windows Engine Release binaries passed, including terminal-warmed exact B backing, accepted producing-step evidence, and stale transitive dependency rejection.
- The focused Reference/Python regression selection passed 19 tests with 37 deselected in 5.20 seconds.
- The installed Shared earlier-edge ordinary target trace passed and the contract expectation failed as shown above (1 passed, 1 failed in 125.16 seconds).
- The installed Shared accepted-prefix contract test failed as shown above (1 failed in 96.09 seconds).
- The existing ledger records final native target, late nested overlay, two-edge inherited prefix and isolated forced root replay checks passing 4/4. It also records Engine Release 9/9 and the combined Python result of 382 passed with one skip. My reruns were focused. [Second remediation qualification](IMPLEMENTATION_STATUS.md#phase-2-second-remediation-qualification)

Commands ran from the GWZ root in Git Bash. Every probe has dedicated ignored fixture and temporary directories.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
git rev-parse ef932e88a2f011b75a9f2f4f7bdd8cbb96cdab87
gwz forall -- git rev-parse HEAD
git diff --quiet 5c0dde245d3844b0a6bc29c92c102d77bb83b063 HEAD -- \
  dev-docs/MIGRATION_CONTRACT.md dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md

suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-2-final"
for pair in gyldan-core-py:gyldan_core gyldan-python:gyldan gyldan-test-py:gyldan_testing; do
  member=${pair%%:*}
  package=${pair#*:}
  git -C "$member" ls-files -z "src/$package/*.py" | while IFS= read -r -d "" source; do
    cmp "$member/$source" "$stage/${source#src/}" || exit 1
  done || exit 1
done
sha256sum "$stage/shared_py_fixture.exe" "$suite_root/Debug/shared_py_fixture.exe" \
  "$stage/gyldan_shared/_native.cp313-win_amd64.pyd" "$suite_root/Debug/_native.cp313-win_amd64.pyd"

scratch=.gwz/liver3-code
mkdir -p "$scratch"/{engine,tmp-prior,tmp-current,tmp-intermediate,tmp-accepted}
cp .gwz/liver2-code/test_target_capture_both.py "$scratch/test_original_target_capture.py"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
pytest_exe="$suite_root/migration-preflight-env/Scripts/python.exe"
export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
trial_temp="$(cygpath -aw "$scratch/tmp-prior")"
TEMP="$trial_temp" TMP="$trial_temp" TMPDIR="$trial_temp" "$pytest_exe" \
  -m pytest -xq -p no:cacheprovider --tb=short --basetemp "$scratch/native-original" \
  "$scratch/test_original_target_capture.py"
trial_temp="$(cygpath -aw "$scratch/tmp-current")"
TEMP="$trial_temp" TMP="$trial_temp" TMPDIR="$trial_temp" PYTHONPATH="$(cygpath -aw "$stage")" "$pytest_exe" \
  -m pytest -xq -p no:cacheprovider --tb=short --basetemp "$scratch/native-current" \
  gyldan-shared-py/tests/test_migration_live_binding.py::test_native_target_reference_uses_captured_untouched_fields
trial_temp="$(cygpath -aw "$scratch/tmp-intermediate")"
TEMP="$trial_temp" TMP="$trial_temp" TMPDIR="$trial_temp" "$pytest_exe" \
  -m pytest -q -s -p no:cacheprovider --tb=short --basetemp "$scratch/native-intermediate" \
  "$scratch/test_intermediate_ordinary_target.py"
trial_temp="$(cygpath -aw "$scratch/tmp-accepted")"
TEMP="$trial_temp" TMP="$trial_temp" TMPDIR="$trial_temp" "$pytest_exe" \
  -m pytest -q -s -p no:cacheprovider --tb=short --basetemp "$scratch/native-accepted" \
  "$scratch/test_accepted_earlier_output.py"

(
  cd "$scratch/engine"
  ../../../gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_migration_read_test.exe
  ../../../gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe
)
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
"$suite_root/round5-test-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  --basetemp "$scratch/reference-select" gyldan-test-py/tests/test_live_migration.py \
  gyldan-python/tests/test_objects.py \
  -k "cursor_compares or lens_advance_sees or tracked_head or idle_cursor or unknown_attribute"

gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
```
