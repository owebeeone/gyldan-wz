# Phase 2 live conversion Code review, round 4

**NO-GO on `main` for GyldanDB alpha.** Both inherited Code counterexamples pass on the settled Shared stage. Two further in-scope P2s reproduce in the dependency and attachment paths on that same stage. Both are bounded corrections within the existing capture and receipt model. No P0, P1, P3 or new architectural root was established.

## Reviewed object

- Workspace `8944cd187a81615129abc779b6666be56f86dee8`
- GWZ lock blob `2cb3455bb349eb138e0de909f3f161625946c25c`
- Previous candidate `ce5c7efd7183e25481dc2967e2b6aaf6c0dd5469`
- Accepted preflight ledger `5c0dde245d3844b0a6bc29c92c102d77bb83b063`

| Phase 2 member | Reviewed commit |
| --- | --- |
| `gyldan-core` | `70db1d9112ba946407091efee45b54d0d541de14` |
| `gyldan-core-py` | `ed7800d0dced0cc1051f81c10f5515515a17c506` |
| `gyldan-engine` | `e9662e116cfe47731e795547075e822ddc8de66f` |
| `gyldan-python` | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` |
| `gyldan-shared-py` | `e89221e1d3e64a7cb1eeb2224e9b02358b2e9256` |
| `gyldan-test-py` | `45c6371035b3d7ad6c86c621d7c1029b78189534` |

GWZ reported clean `main` at entry and exit and all 31 member heads matched the managed lock. The contract and plan matched the accepted preflight ledger. The staged Core Py, Python and Reference sources matched tracked files. The staged Shared Debug fixture and extension matched their build outputs by SHA-256, respectively `f1988c56f7f31fd2e3ca8273200f85a2eadfb68838201c66a3a3aba5677aa60e` and `2ee2e547c0519efa8b45e61b32cf2d947cab0ea333f143ddcec646c5c8bbb45b`. The stage and tracked tree were read-only for this review. The earlier Code report and issued remediation plan provided the baseline. The current State report and current peer scratch were kept outside this review.

## Problem, necessity and authorized scope

Phase 2 must run exact stored Python through ordinary reads and preserve record and concept identity, query membership, captured views and rollback under the receiving transaction. Existing native Shared and Reference entry points run real Python on independently committed edges. Their fixture and ordinary receipt paths can prove the requirement without changing a lower dependency or public interface. A pending edit that leaves an earlier edge's exact target unchanged must permit attachment and accepted-prefix reuse. An inherited later-edge receipt can prove an overlay current only if the overlay can also inherit the predecessor result on which it depends. The counterexamples below use those existing routes.

The incremental Engine, Shared Python tests and Reference changes are within the approved implementation boundary. Core, Core Py and Python are unchanged from the preceding Phase 2 checkpoint. Lower libraries and the application serve as references for this review. Native private publication fixtures establish real committed exact schemas and Migration records for the current gate. Public guarded publication, bulk conversion and explicit COW local migration and merge qualification remain subsequent gates. The workspace's no-backward-compatibility policy for earlier alpha applies. [Plan](MIGRATION_IMPLEMENTATION_PLAN.md#phased-deliverables-and-technical-gates) · [Contract](MIGRATION_CONTRACT.md) · [Status](IMPLEMENTATION_STATUS.md#phase-2-bounded-cleanup-qualification) · [Remediation](MIGRATION_LIVE-RemPlan-3.md)

## Prior finding closure

| Finding | Original counterexample and controls on the settled candidate |
| --- | --- |
| Code P2-9, earlier ordinary target reference saw terminal data | **Original counterexample closed.** The unchanged original installed test sees old `early`, earlier new `early`, and `peer early`. The predicate yields the dependent record and stages 300. The frozen current test excludes the later-born record at the earlier target and sees both the updated ordinary data and newly born record at the terminal step. Engine's detached assignment regression rejects the earlier direct assignment with `invisible_reference` and accepts the terminal assignment. The installed legacy-peer control commits a B receipt after the exact B target snapshot. Reading that historical target in an A→B→C conversion uses its detached B output without borrowing the later receipt, while the peer's terminal conversion uses the committed B receipt and preserves it through rollback. |
| Code P2-10, accepted terminal conversion reran an earlier producer | **Original counterexample closed.** The unchanged originally filed installed test yielded and staged 421 after the host input changed and preserved peer 420 with one peer A→B invocation. The current installed node checked one A→B and B→C invocation per record, the same caller attempt, the same exact causal Version and detached source with no transaction UUID, historical data, and explicit rollback of both receipt pointers and receipt records. The Engine detached regression verifies proper prefix, producer step and read evidence. Code P2-11 below reproduces an additional same-attempt compatibility failure on the accepted-prefix route. |
| Code P2-8, earlier overlap for fresh and accepted target references | **Previously closed, rerun passed.** The installed test preserves compatible inherited scalar and key visibility and tombstones on both routes while retaining the earlier fixed input. Engine's previously warmed prefix test likewise preserves physical target backing and producing-step tombstone evidence. |
| Earlier Code dependency and capture checks | **Focused controls passed.** Engine's database test exercises direct and transitive accepted dependency evidence, refusal when changed, and unrelated-edit reuse. The Reference selection rechecked those changed dependency and unrelated-edit cases alongside idle owner, causal receipts, exact earlier peer receipt and accepted historical-only dependency cases. |

[Original closure and counterexamples](MIGRATION_LIVE-ReviewCode-3.md) · [Shared cases](../gyldan-shared-py/tests/test_migration_live_binding.py#L860) · [Engine assignment and capture cases](../gyldan-engine/tests/migration_read_test.cpp#L583) · [Reference cases](../gyldan-test-py/tests/test_live_migration.py#L1063)

## P2-11 Native accepted-prefix comparison treats a terminal pending edit as an earlier target change

**Bounded Code correctness and provider parity defect.** Native `same_observations` compares each evidence row against the two terminal logical views. An earlier-step target reference to an ordinary dependency has an exact historical target backing and sees neither terminal pending view. The native accepted-prefix branch submits the prefix's completed reads to that flat comparison. Reference explicitly excludes this comparison for earlier target reference rows. This violates capture compatibility under §7.1, where an unrelated edit permits attachment and an identical accepted conversion is reused. [Native observation comparison](../gyldan-engine/include/gyldan/engine/database.h#L1465) · [Accepted prefix reuse](../gyldan-engine/include/gyldan/engine/database.h#L1585) · [Reference comparison](../gyldan-test-py/src/gyldan_testing/_migration_live.py#L110) · [Contract §7.1](MIGRATION_CONTRACT.md#71-logical-capture-versus-internal-materialization)

The installed Shared probe captures a C predicate cursor in an explicit attempt, then changes an ordinary configuration field in that attempt. Direct peer conversion reads the configuration only via `new.reference` at the exact A→B target. That read sees its earlier value and the peer stages 420. B→C never reads that configuration. Change the external Python input from 7 to 8 and resume the cursor. When the dependent A→B requests the peer's earlier output, native refuses `migration_capture_changed` from inside `new.reference(peer)`. The callback trace contains exactly the peer's two completed edges and the dependent entering A→B. All traced callbacks agree on the immutable causal source Version. The Reference control at `test_delayed_reference_cursor_reuses_exact_accepted_prefix[True]` yields and stages 421, retains peer 420, preserves the pending edit and uses one producer invocation. [Reference success case](../gyldan-test-py/tests/test_live_migration.py#L1159)

Compare each accepted observation against the backing that can change it. Carry the exact step target coordinate through native compatibility and attachment, including when resolving transitive dependencies. Preserve refusal for genuine terminal or causal observation conflicts. Add the installed delayed cursor case with an unrelated terminal edit to a field read only at the earlier target, along with a corresponding fresh attachment control and existing relevant-terminal-change refusal. The existing capture and transient baseline can express these distinctions.

## P2-12 Native inherited suffix receipt skips the predecessor's causal provenance

**Bounded Code correctness and provider parity defect.** Native `applied_prefix` takes the largest visible ancestor receipt whose own reads pass the intervening overlays' cutover checks. A suffix-only ancestor receipt proves its own step. The current branch advances `first` to the suffix receipt's terminal index without chaining the predecessor receipt's source evidence. Reference checks its predecessor prefix recursively before accepting the suffix. This violates the ordered path and overlay source rule in §7.2. [Native prefix selection](../gyldan-engine/include/gyldan/engine/migration_resolution.h#L220) · [Reference proof](../gyldan-test-py/src/gyldan_testing/_migration_live.py#L375) · [Contract §7.2](MIGRATION_CONTRACT.md#72-effective-provenance-and-guard-token)

The installed Shared probe creates an overlay before A→B and changes only the title on a dependency of the converted record. A→B reads that dependency through `old.reference`. Materialize and commit root B with two whole minutes. Publish B→C separately, then materialize and commit root C with total 125 and receipt path `[B→C]`. The overlay has no local slot on the converted record. In the overlay's exact A→B source, the dependency title selects 70 whole minutes, so its correct C value is 4200. Shared instead returns root 125 with no transaction and no overlay callback. The separately executed Reference equivalent returns 4200 and stages both edges in the overlay. A stale derived value therefore becomes an ordinary live read even though the overlay never accepted that derivation.

Prove a suffix receipt's preceding effective prefix in the same receiving view before declaring the entire path present. Validate each inherited predecessor's own causal evidence at each applicable cutover. Continue ordinary inheritance where the full proof succeeds. Add the installed two-commit receipt case with a causal dependency divergence and an unchanged control. Check local conversion, rollback, commit and reopen or replay under the ordinary receipt and journal rules. The managed records already carry the necessary predecessor path and read evidence.

## Verification

| Independent command | Result |
| --- | --- |
| Two unchanged original Shared Code witnesses | 2 passed in 152.44 s |
| Installed earlier-target, accepted-prefix and fresh/accepted reference overlap | 3 passed in 278.24 s |
| Installed earlier target and later committed peer B receipt | 1 passed in 80.41 s |
| Engine Release migration-read and database binaries | Both exited 0 |
| Focused Reference selection | 24 passed, 26 deselected in 8.56 s |
| Native same-attempt historical-target pending-edit probe | Reproduced Code P2-11 in 53.85 s |
| Native inherited suffix provenance probe | Reproduced Code P2-12 in 70.52 s |
| Reference inherited suffix provenance probe | 1 passed in 0.75 s |

The status ledger records Engine Release 9/9, Memory Release 2/2, combined Python 396 passed with one skip and the installed receipt replay case. This Code re-review reran the focused checks above. All independent probes and logs are in the ignored `.gwz/liver4-code` directory. [Bounded cleanup qualification](IMPLEMENTATION_STATUS.md#phase-2-bounded-cleanup-qualification)

Commands ran from the GWZ root in Git Bash. Each pytest group used separate temporary and fixture directories.


```bash
scratch=.gwz/liver4-code
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-3-settled"
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
git diff --quiet 5c0dde245d3844b0a6bc29c92c102d77bb83b063 HEAD -- \
  dev-docs/MIGRATION_CONTRACT.md dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md
gwz forall -- git rev-parse HEAD > "$scratch/member-heads.txt" 2>&1
sed -n 's/^    path: //p; s/^    commit: //p' gwz.conf/gwz.lock.yml | paste - - | sort > "$scratch/locked-members.txt"
awk '/^=== / { name=$2; next } /^[[:xdigit:]]{40}$/ { print name "\t" $0 }' \
  "$scratch/member-heads.txt" | sort > "$scratch/actual-members.txt"
diff -u "$scratch/locked-members.txt" "$scratch/actual-members.txt"

for pair in gyldan-core-py:gyldan_core gyldan-python:gyldan gyldan-test-py:gyldan_testing; do
  member=${pair%%:*}
  package=${pair#*:}
  git -C "$member" ls-files -z "src/$package/*.py" | while IFS= read -r -d "" source; do
    cmp "$member/$source" "$stage/${source#src/}" || exit 1
  done || exit 1
done
sha256sum "$stage/shared_py_fixture.exe" "$suite_root/Debug/shared_py_fixture.exe" \
  "$stage/gyldan_shared/_native.cp313-win_amd64.pyd" "$suite_root/Debug/_native.cp313-win_amd64.pyd"

export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
native="$suite_root/migration-preflight-env/Scripts/python.exe"
reference="$suite_root/round5-test-env/Scripts/python.exe"
live=gyldan-shared-py/tests/test_migration_live_binding.py
staged_path="$(cygpath -aw "$stage")"
shared_path="$staged_path;$(cygpath -aw gyldan-shared-py/tests)"
reference_path="$staged_path;$(cygpath -aw gyldan-test-py/tests)"

execute_focused() {
  name=$1
  packages=$2
  python_exe=$3
  shift 3
  mkdir -p "$scratch/tmp-$name"
  trial_temp="$(cygpath -aw "$scratch/tmp-$name")"
  TEMP="$trial_temp" TMP="$trial_temp" TMPDIR="$trial_temp" PYTHONPATH="$packages" \
    "$python_exe" -m pytest -q -s -p no:cacheprovider --tb=short \
    --basetemp "$scratch/$name" "$@" > "$scratch/$name.log" 2>&1
}

execute_focused original "$shared_path" "$native" \
  '.gwz/liver3-code/test_intermediate_ordinary_target.py::test_target_reference_for_intermediate_edge_uses_its_own_capture[contract]' \
  .gwz/liver3-code/test_accepted_earlier_output.py
execute_focused installed "$staged_path" "$native" \
  "$live::test_native_earlier_target_reference_excludes_later_ordinary_state" \
  "$live::test_native_delayed_cursor_reuses_accepted_intermediate_output" \
  "$live::test_native_target_reference_uses_captured_untouched_fields"
execute_focused legacy-peer "$shared_path" "$native" "$scratch/test_legacy_peer_receipt.py"
execute_focused reference "$staged_path" "$reference" gyldan-test-py/tests/test_live_migration.py \
  -k "intermediate_target or delayed_reference_cursor or cursor_compares or tracks_actual or receipt_checks_causal or exact_detached_prefix or idle_cursor"
execute_focused historical-pending "$shared_path" "$native" "$scratch/test_historical_target_pending_edit.py"
execute_focused inherited-suffix "$shared_path" "$native" "$scratch/test_inherited_suffix_provenance.py"
execute_focused inherited-suffix-reference "$reference_path" "$reference" "$scratch/test_inherited_suffix_reference.py"

(
  cd "$scratch/engine" &&
  ../../../gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_migration_read_test.exe > ../engine-migration.log 2>&1 &&
  ../../../gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe > ../engine-database.log 2>&1
)

gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
```
