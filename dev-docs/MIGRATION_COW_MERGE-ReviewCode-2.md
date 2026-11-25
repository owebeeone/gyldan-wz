# Gyldan Phase 5 local COW migration and direct-parent merge — Code-axis re-verdict

**Verdict: NO-GO** for `main` / alpha. The five original Code findings close on this revision. One new bounded P2 remains in prospective receiving authority for a merge that introduces a derived class and its record together.

**Review object:** Settled workspace `a8f8f02e5c69d7fbc284b758c7aed59a602ffc35`. Lock Git blob `138ea5938c5fec09d9efd47f79ad506df5fa36e8` and lock SHA-256 `d6fb988bddbed768c8f9b360ff189d7ae800b5239e6bb26ce049d69b76774876`. Prior reviewed workspace `bb8ec212e6b9b6f47009acf1a1274452cbb04054`.

**Date and axis:** 2026-11-25. Independent, peer-blind Code and Surface re-review against `dev-docs/MIGRATION_COW_MERGE-RemPlan.md`, `MIGRATION_CONTRACT.md` §7.3 and G8, and the approved implementation plan.

## Prior-finding closure table

| Previous finding | Disposition | Verification on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | The receiving declaration controls an in-place mapped output. | Re-ran the original Reference 181-to-182 example by selecting `seconds`. The parent commits 182 and `counted=1`; the child stays at 181 and the repeated selection returns the same parent change. The focused immutable-receipt test also passed. | Closed |
| P2-2 | Retain the creations reachable from the selected result. | Re-ran the original new Run with an unselected companion reference. The parent receives the mapped value and neither the field nor the companion. The focused test checked the same negative and positive reference cases through reopen. | Closed |
| P2-3 | Send a compatible ordinary tail to the receiving guard with held writers. | Re-ran the original optional `team` addition and selected merge in Reference and installed Shared. The receiving definition ID and exact existing head were preserved. Focused Reference exercises COW and overlay modes, both merge forms, and incompatible and live-overlay collision refusals. The installed Shared schema-tail and overlay-collision integration test passed. | Closed |
| P2-4 | Complete mixed-slot coverage includes an applicable scalar tombstone. | Re-ran the original scalar removal and keyed update. Keyed-only selection refused with `migration_dependency_missing` and left the version unchanged. Adding the scalar selection committed `total=50`. | Closed |
| P2-5 | A successful detached trial with no authorized writes is a no-op. | Re-ran the original conditional zero-duration case in Reference and installed Shared. Both preserved `total=125` and the receiving version. The native run also checked the existing receipt. The installed Shared no-authorized-output integration test passed. | Closed |

## Changed-range analysis

- Engine changes run through `database.h`, `merge.h`, `migration_merge.h`, and `migration_publication.h`. They retain relevant physical-absence intents, distinguish source-owned legacy inputs from current field writes, accept empty detached effects, and admit compatible tails to the guarded publication path.
- Reference changes update mapped precedence and mixed-slot coverage, recompute selected creation reachability, and pass acquired reservations through the existing guard. Its equivalent exact legacy-source path and projected named fields remain within the merge entry points. The Shared Py delta adds qualification to the installed integration suite.
- Contract text, Core and Python interfaces, and the receiving publication format remain unchanged in this remediation. The prospective derived-class and record case in P2-6 exposes a receiving-projector omission in the amended schema path. **New bounded root; no new architectural finding.**

## 0. Evidence base

| Member | Settled HEAD |
| --- | --- |
| Engine | `9d4714d5256da1babbcaec026d52058832bbc204` |
| Reference | `4bd83aba866065119750525632e5fe140dc93be8` |
| Shared Py | `7ab2054a33733b480c51088dbf107af254b9ca13` |
| Core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| Shared | `3367e17b5da8ffb41e3706227a3860248f2d29e4` |
| Core Py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| Python | `837818a18845235531629ef524023a61ace6fd69` |

- Ran `gwz status`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, `sha256sum gwz.conf/gwz.lock.yml`, and `gwz forall -- git rev-parse HEAD` at entry and exit. The root and all member coordinates matched the lock and the workspace was clean.
- Inspected the workspace diff from `bb8ec212`, Engine from `934441c`, Reference from `e32e5fc`, and Shared Py from `b0323e7`. Re-read the applicable GWZ rules, the merged remediation plan, and the controlling per-hop contract. Used the previously inspected Core API and requirements for the Surface checks.
- From Git Bash at the workspace root, used the original report's source environment and ran the following. The results were 15 passed in 9.81 seconds, 9 passed with 47 deselected in 7.33 seconds, and 8 passed with 59 deselected in 0.31 seconds.

```bash
export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
p=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_merge_review.py
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
```

- Ran the original Reference and Shared repro scripts from the first review via Python stdin, changing the assertions to the closure outcomes above. Fixture setup and the data that produced the original outcomes were retained. Both runs exited 0. Verified the installed Shared Py extension SHA-256 `9feeeaf6429e1635fe8b50442bca60293e13c04b0344c7c8b8b16351dc6fd3df` and native fixture SHA-256 `9a20f207539daa3d4f6d37e87b28a17feadbd9d81a55cab540bee4d73c29ce00`. The installed selection passed 2 tests in 198.62 seconds, with 2 deselected.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-remediation-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
p="$suite_root/migration-preflight-env/Scripts/python.exe"
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-shared-py/tests/test_migration_merge_integration.py -k "schema_tails or no_authorized_output"
```

## Problem, requirement provenance, and scope

The operator requires existing merge entry points to preserve child identity, COW birth ancestry and ordinary selected/all semantics, while resolving each hop against its prospective receiving schema using receiving-approved exact migration edges where necessary. The first Phase 5 review showed real mapping, selection, and guard defects. The revised paths close those counterexamples without changing the existing migration authority or introducing new dependencies. That provenance also keeps ordinary concept-and-record dependency closure in scope under CORE-22 and CORE-102–105. For P2-6 the receiving parent already owns the single exact head. The ordinary new class inherits it. Applying the completed parent schema to the record therefore needs the existing committed edge and the prospective class, with neither a child migration to import nor a series of new schema transitions to publish. The two-step positive control shows that the existing receiving path can read and receipt the record once the class is visible. Cross-record converter data, earlier-alpha compatibility, and new publication APIs remain outside this work.

## 1. Findings

### [P2-6] Receiving authority uses the pre-merge class graph for a record whose class is created in the same hop

**Location:** `gyldan-test-py/src/gyldan_testing/_migration_merge.py:279–283` takes definitions from the prospective receiving candidate, then `_migration_live.py:636` calls `_path(self.authority, actual)` with the committed parent view. The prospective class is missing from that view and `metadata.heads` ultimately raises `not_concept`. Engine `gyldan-engine/include/gyldan/engine/migration_merge.h:344–346` likewise looks up the receiving subject in `destination` after projecting the creation into `receiving`. It obtains an empty receiving path, leaving a nonempty source tail for the approved output fields and reaching `missing_dependency` at lines 468–484.

**Reproduction:** Use the Reference source environment above and pipe this to `"$p" -`.

```python
from gyldan_core import HandleEnum, NotAcceptable, PropertyKey
from test_live_migration import _world, _split, number, metadata
from test_reference_migration_publication import _publish_merge_split
from test_reference_migration_merge_review import _ordinary_task

_, root, subject, _, runner = _world()
runner.converters["Split"] = _split
head = _publish_merge_split(root, subject)
child = root.create_handle(HandleEnum.COW)
child.start_transaction()
derived = _ordinary_task(child, parent=subject)
builder = child.get_instance(derived).get_concept_builder("")
builder.set_property("minutes", number(7))
builder.set_property("remainder", number(2))
builder.set_property("title", metadata.text("new derived record"))
record = builder.build()
child.commit()
target = root.get_instance(head).get_property("target_schema").value
child_receipt = child.get_keyed_property("migration_applied", f"{record}/{target}")
before = root.get_version()
try:
    child.merge()
except NotAcceptable as exc:
    assert exc.reason == "not_concept"
    assert root.get_version() == before
else:
    raise AssertionError("expected reproduced refusal")
assert child.merge_to_parent({PropertyKey(derived, "name", None)}) == before.layers[0].change_number + 1
assert child.merge() == before.layers[0].change_number + 2
assert root.get_instance(record).get_property("minutes") == number(7)
assert root.get_keyed_property("migration_applied", f"{record}/{target}") != child_receipt
```

The same-batch Reference call raised `NotAcceptable("not_concept")` and kept the parent version. Publishing the same concept by selected merge then merging the record succeeded as changes 3 and 4. The parent had the same record UUID and its own receipt. The native variant's fixture stopped before merge. Creating the new derived record with the Core builder raised `wrong_value_kind`. The Engine side of this finding is therefore a source trace, with the Reference refusal verified end to end.

**Invariant and impact:** CORE-102 selects all child creations. CORE-104 requires their concepts and definitions in the receiving change, and the plan evaluates them against the prospective parent. The caller has supplied the complete compatible dependency set. Both the record and its class should enter the receiver as one change. The workaround requires two public changes and leaves the class visible if the second fails.

**Correction and closure:** Resolve prospective class membership from the candidate and resolve the inherited head from the receiving parent's committed authority. Use the existing receiving created-receipt route. In both providers, exercise merge-all with the class and record in one hop, check exact head, the same class and record UUIDs, and one receiving change and receipt after reopen. Keep the guard's refusal for divergent head participation. **Bounded.**

## 2. Invariant analysis and Surface

The repaired original selection paths preserve the ordinary no-op return value, exact head under a compatible tail, child state, and receiving receipt. The pre-existing split, COW chain, and ordinary merge selections passed. The new refusal occurs via the documented no-argument `child.merge()` operation on a normal current child and contradicts the same prospective receiving behavior that supports the separate selected concept and record control. There is no change to command placement, API defaults, or lifecycle pairs.

## 3. Next action

Resolve P2-6 in one settled patch using the existing prospective graph and committed receiving authority, and re-run the same-batch witness and original closure controls.