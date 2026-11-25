# Gyldan Phase 3 guarded publication — State-axis final re-review

**Review object:** Bounded cleanup of Phase 3 guarded publication on `main` for GyldanDB alpha. The controlling evidence is `dev-docs/MIGRATION_CONTRACT.md`, `dev-docs/MIGRATION_PUBLICATION-RemPlan-3.md`, the prior State verdict, and the bounded-cleanup qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** Prior workspace root `316c5726526f97e3f504dc2cc4b9dd0408822bbf`. Entry and exit checks matched the following clean tuple.

| Target | Candidate |
| --- | --- |
| Workspace root | `11690500672823d94a5ff9a856df832978d34acf` |
| Lock blob | `4d5851fa210af4da381bdad06d87edd3216487a5` |
| gyldan-core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| gyldan-engine | `76b3785377bc330effe22f9b8791df99c7d3039a` |
| gyldan-shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| gyldan-core-py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| gyldan-test-py | `d9f25019e770b074ed71d0cf7d294611d9c082ac` |
| gyldan-python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| gyldan-shared-py | `94abedeb0c1c5c400ecda527ed8424810b4f78f3` |

**Date:** 2026-11-25  
**Axis:** Ordinary transaction atomicity, effective receiving graphs, receipt validity, and journal recovery. Independent, read-only and peer-blind for this round.

**Verdict: GO** — P2-5 is closed. State P2-1 through P2-4 remain closed. The cleanup preserves valid empty detachment and rejects edits that would invalidate committed records or pending receipts. No new blocking root was found.

---

## 0. Evidence base

I read the bounded-cleanup plan and status lines 1183–1275. I traced the ordinary guard and commit ordering through Engine `database.h:1136–1213`, `2025–2067` and `2141–2203`, the prospective checks in `migration_publication.h:338–445`, and created-receipt validation in `migration_metadata.h:1212–1226`. I checked the Reference guard in `_migration_publication.py:458–576` and the Engine, Reference and installed Shared witnesses.

`gwz status` reported `main` with no pending workspace changes at entry and exit. These commands confirmed the tuple above.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD
```

The independent Windows runs used the existing installation and temporary fixtures.

| Independent run | Result |
| --- | --- |
| Shared competing heads in existing empty and new concepts | 1 passed in 213.45 s |
| Shared empty detachment and receipt invalidation | 1 passed in 155.19 s |
| Shared field split, caller aliases, rollback and replay | 1 passed in 148.72 s |
| Reference live-overlay and retained-COW receiving cases | 2 passed, 38 deselected in 1.29 s |
| Engine Release database executable | Exit 0 |

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-cleanup-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
sha256sum "$stage"/shared_py_fixture.exe "$stage"/gyldan_shared/*.pyd
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests::test_ordinary_inheritance_refuses_competing_migrations_for_empty_and_new_concepts"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests::test_ordinary_detachment_preserves_empty_scope_and_refuses_to_invalidate_receipts"
"$native_python" -m pytest -q --tb=short --showlocals -p no:cacheprovider "$publication_tests::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe
```

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k checks_competing_heads
```

The native extension SHA-256 was `d2a28e51b22ef3b89638e0002f0889d0c7676368f1e49a71aca9ab8c5b7a2d5c`. The fixture SHA-256 was `2aead744a4f440f80427230cded3284ca6c0ae953e51028d3ac67cda36093124`. Both matched the cleanup ledger.

## Problem, requirement provenance, and scope

The operator required guarded publication of a schema and its exact Migration in the caller's transaction, stable record and concept IDs, and retained history. Contract §7.2 requires compatible ordinary schema changes to preserve the effective migration path. The preceding candidate could commit a first record and two reachable Migration heads, after which an ordinary current read refused before opening a writer. The cleanup checks that prospective path before publication and validates created receipts against the final schema. It uses the existing commit, reservation and replay boundaries and changes no lower-library or journal format.

The verified scope is Phase 3 record-local conversion on `main` for alpha. Cross-record callback reads retain the operator-documented unsupported status without an enforcement gate. The retained COW control verifies ordinary creation-view isolation. Bulk materialization, COW local migration qualification, per-hop merge and final platform qualification remain later gates.

## Prior-finding closure

| State finding | Disposition | Evidence |
| --- | --- | --- |
| P2-1. Parent cutover leaves an affected overlay on a shadowing local head | **Closed, retained** | The guarded receiving-head check is unchanged. The prior installed witness verified conflict before parent publication and preserved the overlay head, receipt and fixed views across reopen. |
| P2-2. A transient cache token bypasses live read-only refusal | **Closed, retained** | The native mode selector is unchanged. The prior installed witness proved transient-to-live reuse refused while legitimate equivalent reads still reused the cache. |
| P2-3. An ordinary schema commit requires an unrelated retained child's journal | **Closed, retained** | Ordinary receiver capture still excludes retained COW descendants. The prior Shared fault witness proved the parent could commit with the COW journal displaced. The current Reference selection verified that a retained COW birth view does not participate in a new parent schema change. |
| P2-4. Ordinary inheritance moves an older record into an unproved migration path | **Closed, retained** | The guard still compares committed and prospective head participation and refuses changes for existing records. The Engine database rerun includes the previously populated concept, fixed and replayed values, and the safe late-overlay birth control. |
| P2-5. An ordinary commit publishes a first record under competing heads | **Closed** | The installed witness rejected both creation orders, an already empty class, and newly defined classes with competing heads. The publisher Version, committed heads and receipts stayed intact. Proposed relationships, records, definitions and receipts were absent through healthy reopen and forced replay. Single-head first-record controls remained usable in both creation orders. The Engine and Reference reruns also verified a conflict visible only in a live overlay. |

## 2. Invariant analysis

- **Refusal precedes durable preparation.** Engine checks ordinary prospective paths and pending receipts before finalizing receipts or preparing effective operations. A failure takes the existing rollback and writer-release path before a numbered change can be installed. The installed competing-head witness verified the unchanged Version and the absence of refused changes after forced replay.
- **Valid empty detachment and receipt scope.** The installed detachment witness committed valid empty detachment and then created an ordinary record without a migration receipt. It refused detachment for a populated concept and for a pending created receipt, including the net-zero ancestry edit that first attached a receipt and then restored the original graph. The committed receipt remained exact, and discarded records and receipts stayed absent after reopen and forced replay.
- **Live receivers and fixed ancestry.** An ordinary proposal that joins locally migrated parents receives the prospective check in the live overlay. When a relevant ordinary proof requires reservations, admission rechecks the captured topology and generations under those reservations before commit. The Reference COW control allowed the parent change and preserved the child's Version, local heads and captured visibility.
- **Caller ownership and exact recovery.** The final installed field split again verified that held aliases exposed converted fields in the caller attempt, explicit and implicit rollback removed staged conversion state, and fixed old views retained their old values. Reopen and forced replay restored the exact schema snapshots, stored Python source and class, and committed patch and receipt. Rejected publications and rolled-back conversions were absent.

## 3. Risks and next action

The reviewed tuple's ledger still listed broader installed regression groups as pending. This State verdict covers the independently rerun closures and the rollback, reopen and replay checks above. Record the merged Phase 3 decision on the exact tuple once the other axis and remaining qualification are filed.
