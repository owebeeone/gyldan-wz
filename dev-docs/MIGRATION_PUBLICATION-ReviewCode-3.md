# Gyldan Phase 3 guarded publication — Code-axis re-review

**Review object:** Second Phase 3 remediation on `main` for GyldanDB alpha at workspace root `316c5726526f97e3f504dc2cc4b9dd0408822bbf`. The review covers `dev-docs/MIGRATION_PUBLICATION-RemPlan-2.md`, its implementation and the corresponding qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** First-remediation Code review at `2633cf647b5c4d0a495a4fa4bd167c5afd134d11`. Reviewed the changed members' first-parent diffs and the corrected sources at this tuple.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `316c5726526f97e3f504dc2cc4b9dd0408822bbf` |
| Core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| Engine | `a9a9089bd502c958735e46922d737385cab01188` |
| Shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| Core Py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| Test Py | `91581c606dbf411a663f812994f30973e3d8b0a9` |
| Python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| Shared Py | `5bb3a726c753b2199e8aa865d8793dfa521f6949` |

**Date:** 2026-11-25

**Axis:** Code with prior Surface closure retained. Independent, peer-blind and read-only. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Code P2-3 is closed. Two newly reproduced P2 findings block. Both have bounded corrections within ordinary schema admission. Neither requires an architectural change. I pre-commit to GO on a revision that resolves Code P2-4 and P2-5 as specified.

---

## 0. Evidence base

- `gwz status`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, and `gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD` returned the same clean `main` tuple at entry and exit. The lock blob was `323ec912348e2b32245d62cfca213223871463de`.
- Read the second remediation plan, contract §7.2 and `IMPLEMENTATION_STATUS.md:1089–1177`. Traced Engine `migration_publication.h:350–430`, `migration_resolution.h:47–106,299–384`, `migration_metadata.h:975–1003,1042–1084` and `database.h:1891–1909,2141–2176`. Compared Reference `_migration_publication.py:458–537` and `_migration_live.py:429–478,577–591`. Read the new Engine, Reference and Shared Python inheritance witnesses and their replay or reopen assertions.
- Ran the existing Engine Release database executable. It exited 0. Ran the exact Reference closure and focused commands from the status document. **7 passed, 23 deselected** and **113 passed**. The 11-test installed Shared publication gate and its replay results are filed evidence on this tuple.
- With separate authorization, ran inline public-API probes against the Reference source and `gyldan-shared-py/build/native/migration-publication-remediation-2-final`. The probes installed vocabulary, independently published identity transitions for two unrelated concepts, and exercised the two empty-concept cases below. They used `MemoryStorage` for Reference and a fixture-seeded system temporary database for Shared. Both completed without a build, source edit, or probe script file.

```bash
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe

export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
reference_tests=gyldan-test-py/tests/test_reference_migration_publication.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests" -k "unproven or empty_concept"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests" \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_migration_publication.py gyldan-python/tests/test_live_migration_objects.py
```

## Problem, requirement provenance, and scope

The operator authorized caller-owned, record-local guarded publication and preservation of ordinary behavior where an inheritance edit can prove that existing records keep a valid migration epoch. Code P2-3 identified a direct schema edit that placed old records under a Migration they had never participated in. The correction compares committed and prospective ancestry for each existing concept and checks for committed records in every affected receiving view.

CORE-80–84 establishes ordinary inheritance and removal. Contract §7.2 requires unambiguous migration paths and preserves ordinary definition and first-record creation for compatible empty concepts. CORE-1 requires provider parity. The probes used those existing public operations and two independently committed identity transitions. They exposed a missing prospective single-path check and a provider disagreement on empty detachment. Both can be resolved with the existing graph, transaction and reservation machinery. No new lower-layer prerequisite, persisted format, ancestry-changing converter API, or earlier-alpha compatibility path is needed. Cross-record callbacks, bulk conversion, COW merge and final platform qualification remain outside this review.

## Prior-finding closure

| Finding | Disposition | Verified closure |
| --- | --- | --- |
| Code P2-3 | **Closed** | Engine and Reference reject an ordinary direct or indirect inheritance edit that would give an existing record a new Migration route. The Reference cases include an existing record owned only by an overlay and an indirect change with equal flattened fields. The Engine executable preserved the prior live, fixed and replayed values. The filed installed Shared witness also verifies read-only reopen and forced replay. |
| Code P2-1 | **Remains closed** | The direct probe and authority boundary from the first remediation are retained. The Engine and Reference regression cases for an unrelated parent commit and incompatible protected fallback pass. The installed Shared ordinary overlay control also passes in the filed gate. |
| Code P2-2 | **Remains closed** | The native cache-mode implementation is unchanged from the first remediation. The filed installed Shared gate repeats the cached and uncached read-only refusal control. |
| Code P3-1 | **Remains closed** | The Python requirements and authoring examples retain the verified setup, rollback and commit workflow. The authoring surface is unchanged. |

## 1. Findings

### [P2-4] An empty branch can commit two Migration heads and its first record

**Location.** `gyldan-engine/include/gyldan/engine/migration_publication.h:376–406` retains only whether any head is reachable and whether participation changed. The empty exception has no check for more than one prospective head. `gyldan-test-py/src/gyldan_testing/_migration_publication.py:467–494` likewise proceeds for a changed head set when no committed record exists. Engine's live resolver rejects the second head at `migration_resolution.h:47–69`.

**Invariant and reproduction.** Contract §7.2 requires an unambiguous path. Define unrelated `Left`, `Right` and `EmptyAmbiguous` concepts. Publish a separate identity transition adding a distinct optional field to each of `Left` and `Right`. In one ordinary transaction, create `EmptyAmbiguous`'s first record with `caption="first record"`, then make its concept extend both migrated concepts. The empty proof sees no record in the committed source. In both providers the commit advanced the version, published both links and left the endpoint idle. Installed Shared then refused to read the committed record with `NotAcceptable(migration_conflict)`. Reference returned the first record's caption, but refused a subsequent creation under the same committed graph with `NotAcceptable(migration_conflict)`. Shared refused the subsequent creation too.

**Impact.** The same transaction can durably create a record and make that record unreadable through Shared's current view. Reference and Shared disagree about reading the resulting state, and a change in operation order can turn an earlier valid creation into an unusable concept.

**Required correction and closure.** Check prospective path uniqueness before ordinary publication, including the empty-concept allowance. Apply the same rule to new receiving concepts so their creation cannot bypass the check. Exercise two separately guarded parents and both creation orders in Engine and Python providers. Assert that the ambiguous transaction refuses without advancing the version or persisting either edge or the pending record. Preserve the one-head empty control. This is a bounded admission check that uses the existing unique-head invariant.

### [P2-5] Shared refuses an empty detachment that Reference commits

**Location.** `gyldan-engine/include/gyldan/engine/migration_publication.h:390–403` identifies changed participation and permits it to pass the committed-record check when empty. It then runs `proves_compatible_additions` whenever the old concept was protected. `migration_metadata.h:975–989` rejects the changed `extends` list. Reference skips that old-path descriptor check after an empty participation change at `_migration_publication.py:486–498`.

**Invariant and reproduction.** CORE-81 allows removing an inheritance entry, and the remediation preserves ordinary changes for empty concepts without older records to convert. Define a standalone empty concept, then commit an ordinary edge to `Left` after its identity Migration is published. With the concept still empty and with no descendants, remove the sole `extends` entry in the next ordinary transaction. Reference committed, advanced its version and removed the edge. Installed Shared returned `SchemaChanged(schema_changed)`, left the version unchanged and retained the edge. Both were idle afterward. The probe used a root, so no overlay fallback or descendant record could make the detachment unsafe.

**Impact.** The same valid empty-branch workflow succeeds in Reference and fails on the installed provider. An application using Reference qualification cannot rely on being able to undo even an unused inheritance edge in Shared.

**Required correction and closure.** Apply the same participation rule in both guards. For a globally empty departing branch, preserve ordinary schema and fallback checks and the necessary authority holds. Require compatible extension of an unchanged existing migration path only where that path still governs the concept. Exercise the empty attach/detach sequence in both providers. Verify the version advances, the edge stays absent after reopen, and detachment with committed affected records still refuses atomically. This is a bounded correction to the guard predicate.

## 2. Invariant analysis

The prospective check closes the original older-record counterexample even when an intermediate class changes migration participation without changing a descendant's flattened properties. The positive tests preserve unrelated edits and empty concepts with one reachable head. In the cases where ordinary admission relies on emptiness, the Engine retains the receiving units' authorities for the final recheck.

Engine validates the stored source and target history before determining the remaining path. If the owner appears in the edge's ancestry, it uses the exact pinned source to determine whether the record existed. If the owner is a newer overlay below that ancestry, the receiving step checks that its birth view already contained the target. Reference resolves the exact source and checks the overlay's birth ancestry before taking the corresponding born-later path. The root and late-overlay first-record controls remained idle and survived the Engine replay and provider reopen checks. These positive proofs concern a uniquely determined historical path. They cannot establish uniqueness for the graph accepted in P2-4.

## 3. Risks and next action

Keep Phase 3 open on `main` for alpha. Correct prospective path uniqueness and align the empty-detachment predicate, then rerun the specific provider counterexamples and existing guarded-publication controls on the revised tuple.
