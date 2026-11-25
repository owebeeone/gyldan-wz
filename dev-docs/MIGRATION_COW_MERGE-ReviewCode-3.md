# Gyldan Phase 5 local COW migration and direct-parent merge — Code-axis re-verdict 3

**Verdict: GO** for Phase 5 on `main` / alpha. Code P2-6 closes on the settled revision. No Code-axis P0, P1, or P2 remains open.

**Review object:** Workspace `948bacc27029789b8211fe345ba3a99553ef05be`. Lock Git blob `6a9a48ed80ecc78e8fa255430b3e8fe27c192144`, lock SHA-256 `ae279a00773afd57f2b50edf51943b8bce02326f2656e37539f698fd7a9318c5`. Prior reviewed workspace `a8f8f02e5c69d7fbc284b758c7aed59a602ffc35`.

**Date and axis:** 2026-11-25. Independent, peer-blind, read-only Code and Surface re-review under the review-loop skill. Controlling authorities are `AGENTS.md`, `AGENTS_GWZ.md`, `dev-docs/MIGRATION_CONTRACT.md` §7.3 and G8, the approved per-hop implementation plan, and `dev-docs/MIGRATION_COW_MERGE-RemPlan-2.md`.

## Prior-finding closure table

| Code finding | Disposition | Verification on this revision | Status |
| --- | --- | --- | --- |
| P2-6 | Determine the receiving class and inherited subject in the prospective schema. Resolve the exact path from committed parent authority. | Re-ran the original Reference fixture from the second review with the success assertions below. One merge creates both original UUIDs, preserves the existing head, and writes a receiving created receipt. The child and its receipt remain unchanged. Repeat is a no-op. The installed Shared test exercised a native-authored class and record in one hop and verified read-only reopen and reconstruction from the journal. | Closed |
| P2-1 through P2-5 | Keep the first corrective patch's exact output precedence, selected dependency closure, schema guard, scalar coverage, and zero-effect behavior. | The complete 26-case Reference remediation module passed, together with the 9 migration/COW and 8 ordinary merge controls. Reviewed the new diff against the previously closed native empty-effect and schema-guard paths. | Remain closed |

## Changed-range analysis

Engine changes are confined to `gyldan-engine/include/gyldan/engine/migration_merge.h`. It now identifies the receiving subject from the prospective candidate and reads the approved path from the committed destination. If a conversion is required and its exact old definition lacks the actual class, it returns `migration_dependency_missing`. Empty effective keyed inputs need a selected stored tombstone or an applicable selected scalar.

Reference uses the same prospective-membership and committed-authority split in `gyldan-test-py/src/gyldan_testing/_migration_merge.py`. Its lookup checks the exact inherited head against the committed authority. For a newly admitted derived class, it compares the child's full committed subject chain against the receiving chain. If a mapped route is required, it still requires an exact source graph containing the class. Reference also recognizes real keyed tombstones and preserves scalar completeness. The Reference and Shared Py test changes add same-hop and refusal controls.

The change reuses the merge candidate, existing authority, receiving receipt and existing journal group. The Core and Python APIs and the contract text are unchanged. **No new architectural root found.**

## 0. Evidence base

| Member | Settled HEAD |
| --- | --- |
| Engine | `5fe303c84f01839328d90dc72ebe8705488189ae` |
| Reference | `5f904e3b7d36f3cafd2086dd579a796b813290b7` |
| Shared Py | `c7b475add2edd401d8fb3ccadbf563d7b017c0a3` |
| Core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| Shared | `3367e17b5da8ffb41e3706227a3860248f2d29e4` |
| Core Py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| Python | `837818a18845235531629ef524023a61ace6fd69` |

Ran `gwz status`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, `sha256sum gwz.conf/gwz.lock.yml`, and `gwz forall -- git rev-parse HEAD` at entry and exit. The workspace was clean and the settled coordinates matched. Compared the root against `a8f8f02`, Engine against `9d4714d`, Reference against `4bd83ab`, and Shared Py against `7ab2054`.

From the workspace root in Git Bash, used the source environment and exact selectors below. Results were 26 passed in 18.34 seconds, 9 passed with 47 deselected in 8.57 seconds, and 8 passed with 59 deselected in 0.32 seconds.

```bash
export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
p=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_merge_review.py
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
```

Also ran `"$p" -` with the original P2-6 fixture from `dev-docs/MIGRATION_COW_MERGE-ReviewCode-2.md`. Preserved its setup through `before = root.get_version()`. Replaced the expected refusal and two separate merges with the following success assertions after that setup. The probe exited 0.

```python
source = child.get_version()
change = child.merge()
assert change == before.layers[0].change_number + 1
assert root.get_version().layers[0].change_number == change
assert child.get_version() == source
assert root.get_instance(subject).get_property("migration_head").value == head
item = root.get_instance(record)
assert item.get_instance_id() == record and item.get_concept_id() == derived
assert item.get_property("minutes") == number(7)
assert item.get_property("remainder") == number(2)
pointer = root.get_keyed_property("migration_applied", f"{record}/{target}")
assert pointer != child_receipt
assert root.get_instance(pointer.value).get_property("kind") == metadata.text("created")
assert child.merge() == change
```

Verified the installed Shared Py extension SHA-256 `4374965da3a7afd38d901767452755ee9b0756b460caf27dc64def13f1a51944` and fixture SHA-256 `e529d9030b4fbab8953bbfd6acf46e74cf742353d68250d2661742ba132ab853` before running the test. The installed case passed in 221.23 seconds, including read-only reopen and journal reconstruction.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-r2-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
p="$suite_root/migration-preflight-env/Scripts/python.exe"
sha256sum "$stage"/shared_py_fixture.exe "$stage"/gyldan_shared/*.pyd
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-shared-py/tests/test_migration_merge_integration.py::test_merge_all_carries_a_current_derived_class_and_record_in_one_hop
```

## Problem, requirement provenance, and scope

CORE-22 and CORE-102–105 require an ordinary merge to carry the selected value owners and their needed concepts in one receiving change. The approved migration plan applies those rules against each direct parent's prospective schema and requires committed receiving authority for conversion. The operator explicitly confirmed that the new derived class in the same receiving transaction participates in validation and that a real last-key tombstone is a meaningful selection for a strict map. The previous P2-6 split-publication control isolated the defect to how the planner looked up the prospective class. The amended one-hop test, the separate-class control, and the old-record refusal exercise the existing merge route. They require no new API or storage dependency. Changes stay within authorized Engine and Reference planning and Shared Py qualification, with earlier-alpha compatibility and cross-record callback behavior outside this review.

## 2. Invariant analysis and Surface

- Same-hop merge carries the authored class, property definition and record by their original UUIDs. The approved parent head and child receipt remain exact. The receiving created receipt belongs to the parent. The native test checks this after read-only reopen and after forcing journal reconstruction of the receiver's working files.
- Reference controls exercise a two-edge committed path, the separate-class control, a receiver with an additive default tail, and an older record whose exact source graph omits the prospective class. The latter refuses before publication and leaves both versions unchanged.
- Reference strict-map controls exercise a selected real last-key tombstone, insufficient coverage when another key remains, and an invented key. They exercise merge-all and named selection where applicable. Mixed-slot control still requires its scalar selection.
- The documented `child.merge()` lifecycle and default direct parent apply to the new witness. No user-facing verb, option, or default changed.

## 3. Next action

File this Code-axis GO against the exact tuple and combine it with the independent State verdict for the Phase 5 acceptance decision.