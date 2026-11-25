# Gyldan Phase 3 guarded publication — State-axis review

**Review object:** GyldanDB Phase 3 guarded publication on `main` for alpha, at workspace root `b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc`. The controlling documents are `dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md`, `dev-docs/MIGRATION_CONTRACT.md`, and the Phase 3 candidate in `dev-docs/IMPLEMENTATION_STATUS.md` at that revision.

**Baseline:** First-parent diffs and candidate sources were read from the clean, pinned workspace. The start and end checks returned this same tuple.

| Target | Candidate | First parent |
| --- | --- | --- |
| Workspace root | `b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc` | `05adf7a7aefbc99d640cc71bc25df0705384e867` |
| gyldan-core | `e09de235f12b74ef8bad918e31ca3069399d362d` | `70db1d9112ba946407091efee45b54d0d541de14` |
| gyldan-engine | `5ef79b59637290026a34447aa916db372f1a390d` | `e9662e116cfe47731e795547075e822ddc8de66f` |
| gyldan-shared | `e065e2882596a7a0919d9339f5c8a595b5d050e4` | `40ce48db4dcf23e6c058b2d4c2a8bf3b35f23d1f` |
| gyldan-core-py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` | `ed7800d0dced0cc1051f81c10f5515515a17c506` |
| gyldan-test-py | `0c34cb0a224f7ffceef2bcff3e93beb8ddb7ee31` | `45c6371035b3d7ad6c86c621d7c1029b78189534` |
| gyldan-python | `5697eb1f8e80679bf6188d6dd1f7b37c105218d8` | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` |
| gyldan-shared-py | `9cd21abd8579dd33eac52bef479585bf1908d16c` | `e89221e1d3e64a7cb1eeb2224e9b02358b2e9256` |

The lock blob is `2e500292bd84dbd572fcc56bad743647ede70d2d`.

**Date:** 2026-11-25  
**Axis:** Durable transitions, rollback, replay, writer authority, and read-capture boundaries. Independent, adversarial, read-only. The other axis runs in parallel. This report relies on independent evidence and is filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P2 findings block qualified guarded publication. I pre-commit to GO on a revision that resolves P2-1, P2-2, and P2-3 as specified.

---

## 0. Evidence base

- Read the workspace instructions, review-loop skill, implementation plan sections on guarded publication, effective reads and recovery, contract §§1, 6 and 7, and implementation status lines 709–893. Checked Core Py PYC-37–39 and PYC-48–49, and Python PY-79, PY-88, PY-98 and PY-30–36.
- Traced Engine `database.h` lines 750–889, 944–1010, 1062–1247, 1290–1310, 1374–1447, 1929–2159, 2204–2249, 2564–2593, 2682–2744 and 3630–3817. Cross-checked `migration.h` lines 513–708 and 1766–1845, `migration_publication.h` lines 8–28 and 143–373, `migration_metadata.h` lines 813–956 and 1023–1178, `migration_resolution.h` lines 14–125 and 228–380, and `transaction.h` lines 402–483 and 626–712.
- Traced Shared `authority.h` lines 209–303, `native_factory.h` lines 465–480, `native_open.h` lines 487–543, and the missing-child fixture in `native_fault_test.cpp` lines 486–513. Reviewed the Reference guard and staging in `_migration_publication.py` lines 140–269 and 385–545. Traced the Shared Python cache through `native/core_provider.h` lines 418–429 and 1103–1198, `src/gyldan_shared/core_provider.py` lines 407–445, and `native/model_bridge.h` lines 187–229.
- Ran the following Git Bash commands at entry and exit. Both runs reported `main`, no tracked workspace changes, and the exact tuple above.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git show --format=%P --stat HEAD
```

- Ran the installed Windows checks below. The field split passed in 118.29 seconds, overlay recovery passed in 235.40 seconds, and the guard selector passed two tests with five deselected in 172.76 seconds. The Engine Release database executable exited 0.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw "$stage")"
export PYTHONDONTWRITEBYTECODE=1
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
publication_tests=gyldan-shared-py/tests/test_migration_publication_integration.py
"$native_python" -m pytest -q --showlocals --tb=short -p no:cacheprovider "$publication_tests::test_public_field_split_is_atomic_across_aliases_rollback_and_replay"
"$native_python" -m pytest -q --showlocals --tb=short -p no:cacheprovider "$publication_tests::test_publication_overlay_keeps_the_accepted_external_value_across_replay"
"$native_python" -m pytest -q --showlocals --tb=short -p no:cacheprovider "$publication_tests" -k "across_processes or cross_process_descendant or reserves_the_live_ancestor"
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe
sha256sum "$stage"/shared_py_fixture.exe "$stage"/gyldan_shared/*.pyd .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll
```

- The extension SHA-256 `69a585972b7278b7fe52bd2e218cfb34167c28b557d19059b4aedbcc94f42caa` and the fixture SHA-256 `2edb4a9b7a44de5b6413844875ac07c2f22e14c65273989b397dbbfab4bac004` matched the status ledger. Installed `core_provider.py`, `migrations.py`, and `interfaces.py` matched their candidate copies by SHA-256. The counterexamples below are source-traced. The assigned installed test set does not exercise them.

## Problem, requirement provenance, and scope

The operator authorized a guarded schema transition in an existing concept on `main` for alpha. Read-only preparation and assessment establish exact authority. The caller's transaction then publishes the schema and the stored Migration as one durable change. Each receiving view needs a coherent applicable path. Live conversion belongs to the active transaction, keeps existing identities and history, and recovers its accepted patch and receipt together.

The existing Engine journal transaction and Shared unit-writer authority support this assembly. The two-process checks demonstrated exclusion of competing descendant and ancestor operations and release after the publishing attempt ended. The candidate stays inside Core, Engine, Shared, Core Py, Test Py, Python and Shared Py, with the status ledger in the root. Memory, catalog, journal, mapped storage and validator components remain reference-only for this gate. The findings can be addressed at the receiving-path check, Shared Python cache boundary and ordinary direct-schema guard. P2-3 identifies a prerequisite the candidate imposes on an established ordinary operation without a causal need.

The operator's acceptance of record-local conversion governs this review. The counterexamples require no reads of other application records from a converter. Bulk, COW local migration qualification, per-hop merge and final Pi qualification remain assigned to later gates.

## 1. Findings

### [P2-1] Parent publication can leave an affected overlay on a shadowing local Migration head

`gyldan-engine/include/gyldan/engine/migration.h:615–708` and `1766–1828` certify prospective graphs and trial values. `migration_publication.h:146–195` and `258–271` check the assessed and staged graphs. None of these checks proves the staged Migration head will be reachable from each affected overlay's effective head. `migration_metadata.h:1131–1177` writes the head on the publisher alone. Under ordinary overlay resolution, an existing local head shadows that parent write. The live reader starts from the effective head at `migration_resolution.h:292–309` and returns without conversion when the path terminates at an already applied receipt at lines 347–352.

A source-traced sequence uses two ordinary Phase 3 publications. Start with an inherited record at `duration_seconds=125`. On the overlay, publish an independent identity step adding an optional note to the same concept and commit the overlay's receipt for the inherited record. On the parent, prepare and stage the record-local seconds split. The note field remains compatible in the overlay, and the prospective split bindings are the same as those visible in the parent, so the structural fallback check has no conflict to report. The scanner can trial the split on the overlay using its local note epoch as the assessed source. After the parent's commit, the overlay inherits the split schema while its own head still selects the note step. The existing note receipt proves that shorter local path complete. The overlay can expose the new binding with an absent value where the assessed split yields `2`, without running or recording the parent transition. Reopening preserves the same graph and head mismatch.

Contract §7.2 requires ambiguous parent and child paths to be refused and ordinary overlay inheritance to expose a coherent effective transition. Require each affected overlay to resolve the exact prospective transition from its effective head under the publication reservations. A bounded correction can refuse a shadowing divergent head with `migration_conflict` until an approved exact path exists. The closure test should commit the overlay's note migration and materialization, attempt the parent's split, and prove that refusal leaves the two Versions, heads, receipts and fixed views intact across reopen. Cover Shared and Reference and retain the existing parent publication test with a normally inheriting overlay.

### [P2-2] A committed-only cache token bypasses the live read-only conversion refusal

`gyldan-shared-py/native/core_provider.h:418–429` keys a reading by Version, attempt, logical revision and `may_attach`. At lines 1109–1135, both a committed-only read and a visible read on a live read-only connection use `may_attach=false`. The cache is consulted before the provider resolves the read. `gyldan-shared-py/src/gyldan_shared/core_provider.py:407–425` accepts a cached reading from the same database, record and property without an independent mode check. Engine distinguishes the two behaviors: the committed-only capture is detached, while visible read-only access reaches the live admission check and maps `read_only` to `migration_requires_write`. See `gyldan-engine/include/gyldan/engine/database.h:1393–1429` and `2204–2213`.

Publish the field split and leave one record unmaterialized. Reopen read-only and configure a trusted runner. Use `backend.reading(record, "whole_minutes", committed=True)` to obtain a transient converted value. A fresh visible call to `reading(record, "whole_minutes")` must refuse with `migration_requires_write`. Pass the committed observation as `cached` to that visible call. Both idle captures have the same Version, absent transaction UUID, initial revision and false `may_attach`. The native cache match returns early and the Python wrapper returns the transient converted result. It makes the same live request succeed solely because the caller supplied an observation from another mode.

Contract §§1 and 6 assign different semantics to transient and live read-only access. Key the native cache on a selector that distinguishes visible live admission, including read-only refusal, from committed-only and fixed transient observations. Alternatively, have the provider establish cache eligibility before reuse. Extend the installed overlay cache test with this read-only case. Assert both cached and uncached visible reads refuse, committed-only and fixed reads still succeed without opening a writer, and writable-current caching still works.

### [P2-3] Ordinary schema commits require readable journals for unrelated retained children

`gyldan-engine/include/gyldan/engine/database.h:2130–2147` invokes the full migration capture for every pending concept or property definition change before establishing whether an affected Migration head exists. The capture inspects every registered immediate child, including a COW child that keeps its creation view, at lines 2021–2048. The Shared assessment route inspects and verifies the child's journal, mapping refusal to `migration_scan_incomplete` at `gyldan-shared/include/gyldan/shared/native_open.h:487–543`. The failure rolls back the ordinary publisher transaction through `database.h:1207–1213`.

Use a database with no migrations and an existing COW child. Open only the parent, then displace the unadmitted child's journal as in the existing Shared fault fixture at `gyldan-shared/tests/native_fault_test.cpp:486–513`. The parent's own journal and ordinary writable admission remain healthy. Open a parent transaction and define a new empty concept. Its pending creation unconditionally enters this migration guard. Child inspection fails before the guard can return for an empty migration set, although the COW child's graph is fixed and the new concept cannot affect any prior binding. This turns a missing unrelated child journal into a blocker for a previously supported parent commit.

Contract §7.2 preserves ordinary definition and creation of empty concepts and requires authority over relevant views for the compatible-tail check. Derive the relevant live set from the proposed definition effects before demanding descendant storage. Preserve fail-closed behavior when a transaction actually needs proof from an affected overlay. Add a Shared fixture with an unadmitted COW child journal displaced, proving the parent can commit a new empty concept, and retain stale-token and contention refusal when a live receiving overlay genuinely participates.

## 2. Invariant analysis

- **Attempt ownership and rollback.** In the installed field split, held objects and aliases exposed the converted fields inside the caller's exact attempt. An independent observer saw the old state before commit. Explicit rollback removed the staged head, Migration and receipt and restored the old shape on a held object. A read-triggered attempt after publication also rolled back without advancing the published Version. The overlay test separately showed that a held object and alias refreshed from 7 to 8 after implicit rollback when the external input changed. The pre-transition fixed views retained the old value and definition.
- **Whole publication and conversion recovery.** The field split captured the exact source and target Versions, source text, class, source digest and stable concept and record identities. Healthy reopen and forced owner journal rebuild recovered the same schema snapshots, Migration, accepted values and receipt. They omitted both the rolled-back materialization and the runtime-rejected publication. The overlay's independently committed converted value and receipt survived healthy read-only reopen and forced child replay despite the later parent assignment of 99. The untouched title inherited normally. The fixture's invocation count showed no additional live invocation during reopen or replay.
- **Durable boundary and failure classifications.** Stage attaches one ordinary journal batch. Engine final preparation verifies the staged target and finalizes receipts before producing effective operations. The commit path applies those operations through the ordinary writer and makes the logical commit durable before installing the numbered publication. Journal outcomes use the existing attempt ID and differentiate refusal, confirmed durability and unknown durability. The code remains on the existing repair, retained-view and writer-release routes. The authorized runs exercised rollback, ordinary reopen, forced replay and final runtime rejection. They supplied no migration-specific injected loss between journal durability and working-store publication.
- **Topology and causal evidence.** The installed subprocess cases passed for descendant creation, closure and writes, and for an overlay publisher with a competing ancestor writer. Shared reservations use sorted, nonblocking unit authority and unwind acquired leases on exit. Staging compares Versions, topology, closure and physical generations after reservations. Replay checks the publisher's old and new snapshots against the before and prospective after views. Encoded descendant assessment bindings do not add a replay dependency by their presence alone. A selected conversion resolves its required receiving-source history. P2-1 concerns the earlier decision about whether the affected receiver can reach that transition at all.
- **Cache boundary.** The writable-current regression passed. The bridge withholds a cache token when an idle read opens its own implicit attempt and keeps the reported capture unchanged. That prevents a rolled-back implicit value from being selected after the attempt ends. P2-2 identifies the remaining committed-only versus visible read-only collision.

## 3. Risks and next action

The one `journal_missing` preview occurrence in the status ledger was not reproduced in the installed guard run. Its mechanism remains unverified. P2-3 uses a separate, deliberate missing-child state with an established fixture and a source-traced commit path.

Hold Phase 3 on `main` for alpha and return one bounded remediation covering P2-1 through P2-3 with the focused closure tests. Re-run the installed rollback, reopen, replay and authority checks on the corrected settled tuple.
