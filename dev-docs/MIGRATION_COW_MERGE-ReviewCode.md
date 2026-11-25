# Gyldan Phase 5 local COW migration and direct-parent merge — Code-axis review

**Verdict: NO-GO** for `main` / alpha. Five bounded P2 findings block acceptance. Each remedy fits within the existing exact-transition, detached planning, and guarded receiving-publication model.

**Review object:** Settled workspace `bb8ec212e6b9b6f47009acf1a1274452cbb04054`, lock blob `568ca22b40e6a196b314e45de0a470ca8a417d84`. Phase 4 baseline `f3ea2b20de0336f9aa0b0cd96240a9231ca2b094`.

**Date and axis:** 2026-11-25. Independent, peer-blind Code and Surface review. The work used committed sources, installed binaries, and disposable test fixtures.

## 0. Evidence base

| Member | Settled HEAD |
| --- | --- |
| Core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| Engine | `934441cbae237344711e6aa10d3d85c40d81d794` |
| Shared | `3367e17b5da8ffb41e3706227a3860248f2d29e4` |
| Core Py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| Reference | `e32e5fc7b9a34a5c72d8e06254c81c9c570b5b62` |
| Python | `837818a18845235531629ef524023a61ace6fd69` |
| Shared Py | `b0323e71f8789090aa24f5c079f81677050c4c3d` |

- Ran `gwz status`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, and `gwz forall -- git rev-parse HEAD` at entry and exit. The root and all member coordinates matched the settled lock and the workspace was clean at both checks.
- Read `AGENTS.md`, `AGENTS_GWZ.md`, the review-loop skill and template, `MIGRATION_CONTRACT.md` §7.3 and G8, `MIGRATION_IMPLEMENTATION_PLAN.md` authorization and per-hop rules, Phase 5 of `IMPLEMENTATION_STATUS.md`, and Core requirements CORE-22 and CORE-100–109.
- Compared the Engine, Reference, and Shared Py member diffs against `ddff5a539aad0e7886212361cdbe69cc8eb2386a`, `f66c867ac3133c06f7b8985c524c201bc0296e8d`, and `719fc6bd1815b41b2e33be314adab3230aaeb826`, respectively. Traced Engine `merge.h` and `migration_merge.h`, `database.h` direct guards and merge assembly, Reference `merge.py`, `_migration_merge.py`, and the Shared Py `native/core_provider.h` callback dispatch.
- From Git Bash at the workspace root, set `PYTHONDONTWRITEBYTECODE=1`; set `GYLDAN_VALIDATOR_NATIVE` from the Windows absolute path of `.gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll`; and set `PYTHONPATH` to the Windows absolute, semicolon-separated `gyldan-core-py/src`, `gyldan-python/src`, `gyldan-test-py/src`, and `gyldan-test-py/tests`. With `p=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe`, ran the following selections.

```bash
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$p" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe migration-merge
```

The first selection passed 9 tests in 4.82 seconds with 47 deselected. The second passed 8 in 0.18 seconds with 59 deselected. The Engine witness exited 0. Additional probes ran through `"$p" -` with the same source environment. The installed native probes ran with `gyldan-shared-py/build/native/migration-preflight-env/Scripts/python.exe -`, `PYTHONPATH` pointing at `gyldan-shared-py/build/native/migration-cow-merge-verified` and `gyldan-shared-py/tests`, and `GYLDAN_SHARED_PY_FIXTURE` pointing at that stage's `shared_py_fixture.exe`. The native run used the existing seed and cleanup helpers. The individual procedures and outcomes appear below. The exact stdin probes are archived in `.gwz/migration-cow-merge-ReviewCode-probes-reference.py` (P2-1 through P2-5, including the positive no-op control) and `.gwz/migration-cow-merge-ReviewCode-probes-native.py` (P2-3 and P2-5). From the workspace root, run them with the source and installed environments above, respectively.

```bash
"$p" - < .gwz/migration-cow-merge-ReviewCode-probes-reference.py
gyldan-shared-py/build/native/migration-preflight-env/Scripts/python.exe - < .gwz/migration-cow-merge-ReviewCode-probes-native.py
```

## Problem, requirement provenance, and scope

The operator requires a COW child to keep its exact birth ancestry, independently publish local transitions, and preserve identity and committed history across a chain. Each merge hop must assess its own receiving parent. CORE-22 and CORE-100–109 define ordinary selected and all-fields behavior. The approved per-hop rules require exact receiving authority for a mapped write and coherent validation of any selected receiving schema effect. The pre-G8 Shared failure at the first nested old-field merge and the passing focused witness establish the need for a migration-aware path in the existing merge operation.

The settled changes touch Engine planning and publication, Reference planning and provider tests, the Shared Py callback bridge and integration tests, and the workspace contract and qualification notes. Their purpose follows the original task. Core, Shared, Core Py, Python, and storage dependencies did not change for this phase. Existing `PropertyKey` selection, receiving snapshot resolution, compatible-tail checks, and guarded publication provide the necessary routes. The findings require corrections to those routes. The task leaves cross-record callback data unsupported and uses the alpha policy for stored formats.

## 1. Findings

### [P2-1] Reference treats an approved in-place mapped output as a conflicting direct write

**Location:** `gyldan-test-py/src/gyldan_testing/_migration_merge.py:273–313`. `compatible` compares field bindings alone. The `elif forward_input` branch adds a direct write even when an exact receiving edge declares the same binding as an output.

**Reproduction:** Start with a `Run` record whose `seconds` is 125. Create a COW child and write 181. Approve and commit a parent proposal adding `counted`. Declare the existing `seconds` identity as an input and output, plus `counted` as an output. The converter increments `seconds` and assigns `counted`. The parent's ordinary conversion produced 126. The child's selection of `PropertyKey(record, "seconds", None)` then raised `NotAcceptable("migration_conflict")` without publishing. The direct write of 181 collided with the approved output of 182. Engine's binding-and-path check at `migration_merge.h:418–436` routes this case to the mapped path.

**Invariant and impact:** The complete input selection authorizes the declared outputs. Exact mapped overwrites must work when a converter reads and changes a field that retains its definition identity. A legal publication produces an unusable merge route in Reference.

**Required correction and closure:** Distinguish a compatible input-only carry from an output changed by the receiving path. Add a selected merge test that commits 182 and the declared accompanying output in one parent change, preserves the child at 181, and confirms idempotence on retry. **Bounded.**

### [P2-2] Reference selected conversion publishes dependencies of discarded raw fields

**Location:** `gyldan-test-py/src/gyldan_testing/merge.py:87–114` expands references for every field of a newly required owner. `_migration_merge.py:350–411` filters the selected owner's fields after expansion and leaves all expanded creations in the candidate.

**Reproduction:** Define optional reference `Run.companion` and a separate concept in the parent before creating the COW child. In the child, create one companion record and a new `Run` pointing at it, with old `seconds=181`. Publish the approved seconds split in the parent. Merge only the new Run's `seconds` selection. Reference publishes the mapped duration, and `Run.companion` is absent as expected. The parent nevertheless also acquires the companion UUID, which was reachable solely through the unselected discarded field.

**Invariant and impact:** CORE-104 permits only instances needed to read the merged result. CORE-105 copies only selected properties of an owner created for a selection. The selection leaks a separate child-created identity into the receiving parent. Engine has post-mapping pruning at `migration_merge.h:93–130,528–530`.

**Required correction and closure:** Base selected-merge creation closure on effective writes, declared mapped outputs, and their real definition and reference dependencies. Add a witness that the unselected companion remains absent and a positive control that a selected carried reference still copies its dependency whole. **Bounded.**

### [P2-3] The preliminary graph veto rejects a compatible selected receiving schema tail

**Location:** `gyldan-engine/include/gyldan/engine/migration_merge.h:319–325` vetoes a differing graph whenever either view identifies it as managed. The check precedes `database.h:3624–3644`, which invokes the existing receiving compatible-tail guard. Reference has the equivalent unconditional veto in `gyldan-test-py/src/gyldan_testing/_migration_merge.py:99–133`, ahead of the compatible-tail validation in `_migration_publication.py:500–527,551–589`.

**Reproduction:** Approve and commit a parent migration. Create a COW child from that current parent. In a regular child transaction, define optional string `team` with default `"unassigned"`, leaving the same migration head in effect. Reference refuses both `child.merge()` and the explicit `PropertyKey(subject, "properties", "team")` selection with `migration_conflict`. Installed Shared refuses the explicit selection with the same reason. The rejected calls keep the receiving version. A control on each provider adds the same compatible tail directly in the receiving parent, where the existing guard accepts it, and the same stored migration head remains in effect.

**Invariant and impact:** The per-hop schema rule assesses a prospective schema and carries compatible selected changes with their dependencies. This is one ordinary optional addition under a shared exact head, with no new migration edge or imported authority. The blanket veto excludes a valid ordinary CORE-22 selection before the receiving guard checks it.

**Required correction and closure:** Permit the supported compatible tail through the receiving guard using the complete candidate and applicable writer reservations. Preserve the veto on importing child migration authority and refuse an incompatible selected schema effect atomically. Test both selection modes for the compatible addition, an incompatible control, and an inheriting live overlay with a binding collision. **Bounded.**

### [P2-4] Reference grants mapped field authority without the applicable scalar tombstone

**Location:** `gyldan-test-py/src/gyldan_testing/_migration_merge.py:157–173`. The keyed-selection branch treats raw scalar absence as enough to omit the scalar from the selection. This loses the distinction between an inapplicable scalar and an explicitly removed scalar for an ordinary definition supporting both scalar and keyed slots.

**Reproduction:** In the parent, define ordinary numeric `parts` with scalar default 7, store scalar 4 and keyed entry `a=10`, and create the COW child. The child removes the scalar and writes `a=50`. The parent approves an exact `parts` to `total` conversion reading both the scalar and key `a`. Select only `PropertyKey(record, "parts", "a")`. Reference commits `total=50` using the scalar absence, although the applicable scalar tombstone was outside the selection. Engine checks scalar origin, default and requiredness at `migration_merge.h:182–187`.

**Invariant and impact:** Section 7.3 requires every effective keyed entry and any applicable scalar slot for a complete mapped input. The caller selected one entry. Reference also authorized the effect of a separate scalar removal, changing the receiving record.

**Required correction and closure:** Apply the same applicability rule to Reference using slot presence, including an explicit removal, and ordinary-definition metadata. Verify that keyed-only selection refuses before publication and that explicitly selecting the scalar and key together commits the intended total. **Bounded.**

### [P2-5] Engine refuses a successful mapped trial with zero authorized writes

**Location:** `gyldan-engine/include/gyldan/engine/migration_merge.h:250–254`. The helper rejects a valid detached patch solely because its slots are empty, before the no-effect handling in the receiving planner.

**Reproduction:** The parent record starts with duration 125. A COW child writes duration 0. The parent approves a migration dropping duration and adding optional `total`; the converter declares exact duration input and total output and writes total only for a positive duration. Materialize the receiver at total 125. Select only the child's old duration. The trial for zero legitimately produces no assignments. Reference returns the current receiving change number and leaves total 125. Exact installed Shared returns `NotAcceptable("migration_dependency_missing")` with the same unchanged version.

**Invariant and impact:** An approved, fully authorized trial that emits no writes is an empty merge effect under CORE-101. The caller receives an erroneous missing-dependency failure on Shared, despite a valid path, selection, and trial.

**Required correction and closure:** Accept an empty result from a successfully validated patch and let the existing no-effect handling return the receiving change. Keep failures for missing path or incomplete selection. Verify parity, unchanged version, and unchanged receipt for the already-current case. **Bounded.**

## 2. Invariant analysis

- The COW chain witness exercises three committed transitions in the child, independent later parent changes, bounded historical views, and failure in a late step. The focused run passed.
- For mapped selected and all-fields inputs with the usual split, the receiving path resolves committed authority from that parent and the nested reverse hop refuses. The Reference and Engine witnesses passed. The candidate excludes child Migration records and receipts from ordinary copied metadata. It assigns a receiving receipt to converted or new receiving records and preserves a current receiving receipt.
- The selected nested split witness confirms that a valid first-hop publication changes only its direct receiver. The incompatible second hop leaves the first commit intact. Existing Reference controls include a partial keyed-input refusal and a dropped binding that cannot authorize a later edge without a declared producer. The additional mixed-slot probe exposes the gap in P2-4.
- The bridge invokes the existing pinned callback dispatch at `gyldan-shared-py/native/core_provider.h:747–749,1287–1292`. The installed native probes reached real converter behavior and validated the refusal paths on the frozen Shared build.

## Surface

Read `gyldan/docs/handles-and-overlays.md`, `gyldan/docs/python-reference.md`, and `gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md` before the merge implementation. They expose child creation in COW or overlay mode, the default direct parent, `merge()` for all changes, and `merge_to_parent(keys)` for selections. The published workflow submits one parent change outside active transactions and keeps the child accessible. The probes use those same entry points. No command or option was added. For migrated records, the observed discrepancies with the selected merge workflow are P2-1 through P2-5.

## 3. Risks and next action

Remediate P2-1 through P2-5 in one settled patch, with the focused reproductions as regression tests. Keep the receiving exact-path, capture and publication invariants under the existing gates. My re-verdict can focus on the five original counterexamples and the ordinary merge controls.