# Gyldan Phase 3 guarded publication — Code-axis re-review

**Review object:** First Phase 3 remediation on `main` for GyldanDB alpha at workspace root `2633cf647b5c4d0a495a4fa4bd167c5afd134d11`, with `dev-docs/MIGRATION_PUBLICATION-RemPlan.md` and the Phase 3 first remediation qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** Original Code review at `b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc`. Reviewed the changed members' first-parent diffs and the corrected worktree at this tuple.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `2633cf647b5c4d0a495a4fa4bd167c5afd134d11` |
| Core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| Engine | `b4cd10a687884d54083c5b727cd722f121366125` |
| Shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| Core Py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| Test Py | `855cc7d860575db7197df61a6a8c2148527985a0` |
| Python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| Shared Py | `3b2297953e2f71164a433febd5ea44e43a13efcd` |

**Date:** 2026-11-25

**Axis:** Code with Surface. Independent, adversarial and read-only. The other axis runs in parallel and nothing here relies on its current report. Filed verbatim by the lane owner.

**Verdict: NO-GO** — both original P2 findings and the P3 finding are closed. One new P2 blocks. It is a bounded admission defect within the existing guard, with no new architectural root cause. I pre-commit to GO on a revision that resolves Code P2-3 as specified.

---

## 0. Evidence base

- `gwz status`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, and `gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD` returned the same clean `main` tuple at entry and exit. The lock blob was `abe717b03ee050465864d8538605b3a1d04a595b`.
- Read the remediation plan, its qualification ledger at `IMPLEMENTATION_STATUS.md:933–1083`, the revised public Python usage, the authoring examples, and contract §7.2. Traced Engine `database.h:1985–2177`, `migration_publication.h:340–411`, `migration_metadata.h:975–1003`, `migration_resolution.h:47–70,228–272,280–380`, and `transaction.h:626–678`. Compared the Reference guard in `_migration_publication.py:458–537` and the Shared Python cache selector in `native/core_provider.h:418–440,1124–1208`.
- Ran the existing Engine Release database executable. It exited 0. Its cases cover an ordinary overlay keeping its pinned ancestor base and a protected overlay refusing incompatible fallback.
- Ran the exact installed Shared Python selection below. **2 passed, 8 deselected in 85.28s.** Independently matched the installed extension SHA-256 `a8eec88e1195461144989426513536a68d375eb2d91c5013f893e75ce2c419b5` and replay fixture SHA-256 `98eb898f948f35a630b606d039cedf01738a0ffbd82e2fb26e4d4e9d7a73201d` against the filed evidence. This review did no build, installation, copy, or source mutation.

```bash
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-remediation-settled"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests" -k "ordinary_overlay_schema_commit or read_only_live_migration_refusal"
```

- Ran the filed focused Reference command. **106 passed in 32.13s.** Ran the documented fresh Reference smoke command, which executes the Python blocks from the checked-in authoring example. It reported 125 seconds at setup and after rollback at change 3, then 2 minutes and 5 seconds on the live record at change 4. The fixed record retained 125 seconds.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
reference_tests=gyldan-test-py/tests/test_reference_migration_publication.py
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short "$reference_tests" \
  gyldan-test-py/tests/test_live_migration.py gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-python/tests/test_migration_publication.py gyldan-python/tests/test_live_migration_objects.py
sed -n '990,1035p' dev-docs/IMPLEMENTATION_STATUS.md | bash
```

## Problem, requirement provenance, and scope

The operator authorized caller-owned guarded schema publication with record-local migration, exact transition definitions, and ordinary overlay ownership. The original Code evidence identified two regressions at boundaries changed by this gate. An ordinary overlay commit could fail on unrelated parent activity, and cache reuse could bypass a read-only live conversion refusal. The corrected code separates the ordinary schema probe from the certificate's strict pin checks, and separates transient reads from live permission modes. Those changes fit the authorized Engine, provider, facade, and documentation boundaries. No new lower-layer prerequisite or earlier-alpha compatibility work is needed.

Code P2-3 concerns the already supported ordinary `extends` write and the new direct-tail admission over an already published transition. CORE-80–84 establishes the ordinary schema route. Contract §7.2 preserves existing bindings and their interpretation through a proven direct tail. The defect can be closed at the admission boundary by checking effective migration participation before and after the edit. It needs no ancestry-changing migration feature, no changes to persisted metadata, and no work in deferred COW merge, bulk conversion, or cross-record callbacks.

## Prior-finding closure

| Finding | Disposition | Verified closure |
| --- | --- | --- |
| Code P2-1 | **Closed** | `direct_probe` can classify the edit without requiring a current ancestor generation. An ordinary edit that leaves protected bindings alone exits without migration reservations. The Engine and installed Shared test reran the original counterexample and verified the committed child values and unchanged captured parent base after the independent parent commit. The Engine and Reference suites also retained the incompatible protected-overlay fallback refusal. |
| Code P2-2 | **Closed** | Shared Py keys readings by transient, writable live, read-only live, and callback live modes. The installed test verified both committed and fixed converted cache entries against a same-version live read-only request. Cached and uncached live requests refused without a transaction or receipt. The same test verified ordinary current cache reuse and callback refusal. |
| Code P3-1 | **Closed** | The public usage includes the repeatable vocabulary installation transaction and links to examples marked available in the Phase 3 candidate. The smoke run used those checked-in examples to install, assess, stage, roll back, reassess, and commit on a fresh Reference database. The live alias and fixed view had the documented values. |

## 1. Findings

### [P2-3] Ordinary schema admission misses an existing concept that gains migration ancestry

**Location.** `gyldan-engine/include/gyldan/engine/migration_publication.h:350–383` captures before and after graphs but selects protected existing concepts using `derives_from(graphs.before, ...)` alone. The Reference guard also tests heads only in the source at `gyldan-test-py/src/gyldan_testing/_migration_publication.py:458–482`. The Engine resolver instead chooses the head from the effective current graph at `migration_resolution.h:292–305` and requires compatibility with the saved target at `372–374`.

**Invariant and reproduction.** An ordinary schema edit that reaches an existing Migration must preserve existing record interpretation or be refused atomically. On the root, define two unrelated concepts `A` and `B` and commit a `B` record. Publish an ordinary guarded identity transition on `A` that adds a valid optional field. After publication, use CORE-81's ordinary `extends` write to make existing `B` extend `A`. Use distinct field names and an acyclic ancestry so ordinary schema checks pass. The guard inspects `A`, whose own effective definition is unchanged, and skips `B` because `B` did not derive from `A` in the before graph. The direct edit therefore has no migration guard refusal. Once committed, reading the existing `B` record selects `A`'s Migration. The record existed at the edge's source and has no applied receipt. The saved target still describes `B` with its old parent list, so `compatible_tail` refuses with `schema_changed`. These are source-traced steps. The authorized commands covered the filed counterexamples and did not execute this new sequence.

**Impact.** A durable ordinary edit can make an existing record unreadable through its current handle. Earlier fixed views preserve the record. The reverse ordinary inheritance edit also encounters the guard because `B` now derives from a head and changing its parent list fails compatibility. Explicit proposals preserve ancestry, so they provide no repair path for that edit.

**Required correction.** Classify existing concepts against head reachability in both graphs, including inherited heads in receiving overlays. Refuse newly acquired or changed migration participation unless an existing supported route proves the resulting record epoch valid. Keep the lightweight path for unrelated ordinary edits and new concepts with no conflicting path. This is a localized correction to the existing direct-tail guard.

**Closure test.** On Engine and a Python provider, publish `A`'s optional-field migration with an existing populated `B` outside its ancestry. Attempt to attach `B` to `A` through the ordinary API. Assert commit refuses without advancing the version or persisting the `extends` edge, and the existing `B` record remains readable from live, fixed, and reopened views. Keep the original ordinary-overlay and compatible-tail controls passing.

## 2. Invariant analysis

The ordinary overlay regression closes because the probe does not require a current migration pin unless the protected graph or fallback can change. The recheck still runs under held authority when the graph proof needs it. The incompatible fallback witness continues to refuse and preserve the earlier version. The remaining defect occurs earlier, where the guard decides which existing concepts count as protected.

The cache boundary now distinguishes operations that share the same public `QueryView` but have different conversion rights. The installed witness preserved same-mode reuse and demonstrated the expected refusal on the same endpoint and version with and without cached input.

The first-day workflow now uses the feature's normal public entry points. The author can install the vocabulary, opt in to trusted Python, assess before opening a writer, use the report's token in the active caller transaction, and explicitly roll back or commit. The executable example confirmed both outcomes.

## 3. Risks and next action

Correct the before-and-after migration participation check on `main` for alpha and return the focused Code P2-3 closure evidence for review. Keep the gate open until that counterexample and the existing guarded-publication controls pass on the corrected tuple.
