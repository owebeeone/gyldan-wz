# Gyldan Phase 3 guarded publication — Code-axis review

**Review object:** GyldanDB Phase 3 candidate on `main` for alpha at workspace root `b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc`, with the controlling migration contract and implementation plan and the qualification filed in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** First-parent diffs and clean worktree sources at the following revisions.

| Repository | Baseline | Reviewed |
| --- | --- | --- |
| Workspace | `05adf7a7aefbc99d640cc71bc25df0705384e867` | `b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc` |
| Core | `70db1d9112ba946407091efee45b54d0d541de14` | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| Engine | `e9662e116cfe47731e795547075e822ddc8de66f` | `5ef79b59637290026a34447aa916db372f1a390d` |
| Shared | `40ce48db4dcf23e6c058b2d4c2a8bf3b35f23d1f` | `e065e2882596a7a0919d9339f5c8a595b5d050e4` |
| Core Py | `ed7800d0dced0cc1051f81c10f5515515a17c506` | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| Test Py | `45c6371035b3d7ad6c86c621d7c1029b78189534` | `0c34cb0a224f7ffceef2bcff3e93beb8ddb7ee31` |
| Python | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` | `5697eb1f8e80679bf6188d6dd1f7b37c105218d8` |
| Shared Py | `e89221e1d3e64a7cb1eeb2224e9b02358b2e9256` | `9cd21abd8579dd33eac52bef479585bf1908d16c` |

**Date:** 2026-11-25

**Axis:** Code with Surface. Independent, adversarial, read-only. The other axis runs in parallel and nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P2 findings block, with one P3 documentation finding. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

---

## 0. Evidence base

- Ran `gwz status`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, and `gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared --target gyldan-core-py --target gyldan-test-py --target gyldan-python --target gyldan-shared-py forall -- git rev-parse HEAD` at entry and exit. Both checks reported clean `main`, the tuple above, and lock blob `2e500292bd84dbd572fcc56bad743647ede70d2d`.
- Read the public Python and Core Py requirements before the provider code, including PY-29, PY-30–36, PY-79, PY-98, PY-101–102 and PYC-42, PYC-46–51. Then read the plan's approved API, three authoring examples and held-object rules, contract §§5–7.2, and the status document's operator acceptance and Phase 3 qualification.
- Reviewed the public Core and Core Py additions, `gyldan-python/src/gyldan/migrations.py:1070–1173`, the facade flush and rollback paths in `objects.py:911–1035`, Engine `database.h:950–980,1136–1247,1924–2224,2679–2744,3630–3731`, and `migration_publication.h:8–373`. Cross-checked staged schema selection and prior lazy input against `model_view.h:181–238`, `transaction.h:390–460`, `migration_resolution.h:280–380`, and `migration_read.h:264–437`.
- Reviewed Shared authority acquisition and the verified migration inspector, the Shared Py bridge and cache path in `native/core_provider.h:333–425,666–695,783–798,1103–1198` and `src/gyldan_shared/core_provider.py:407–445`, and the corresponding Reference code in `_migration_publication.py:62–269,385–545` and `reading.py:58–98`. Read the authored Engine, Reference, facade, and Shared Python cases covering stage, direct tails, runtime, rollback, replay, and aliases.
- Ran the authorized Reference and facade source command below. **24 passed in 6.06s.** The two blocking sequences below are source-traced counterexamples. The command authorization did not include new probes, native reruns, or rebuilds.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py gyldan-python/tests/test_migration_publication.py
```

- Verified the installed Shared extension SHA-256 `69a585972b7278b7fe52bd2e218cfb34167c28b557d19059b4aedbcc94f42caa` and replay fixture SHA-256 `2edb4a9b7a44de5b6413844875ac07c2f22e14c65273989b397dbbfab4bac004` against the filed status.

## Problem, requirement provenance, and scope

The operator authorized a caller to assess a schema transition on committed views and then publish the definition and exact Python Migration record atomically through the caller's active attempt. An existing record must keep its identity and history through a record-local conversion. The committed overlay result follows ordinary slot ownership. The underlying problem is that ordinary definition edits and a detached assessment alone cannot certify that the exact graph, captured input, runtime, and affected receiving topology still agree at publication.

Engine's existing committed captures, transaction and replay paths and Shared's ordinary unit authority provide the needed mechanism. The candidate's sealed publication batch reuses these routes. A separate schema transaction or a writer held throughout assessment would defeat the explicitly authorized caller lifecycle. Core and Core Py own the stage contract, Engine owns the publication and read rules, Shared supplies reservations, Shared Py supplies the native bridge, Python owns the facade, and Test Py supplies the independent provider. The changed components are within that boundary. Memory, journal, storage, catalog, and validator components serve as reference dependencies. No new lower-layer prerequisite or earlier-alpha compatibility work is needed.

The same evidence shows where the implementation exceeded the necessary prerequisite. An ordinary overlay transaction without a Migration head can use its established pinned start view to commit a local schema edit after independent parent activity. P2-1 traces the new refusal to migration-specific admission before eligibility for that admission has been established. P2-2 concerns an optimization in the native bridge that can skip enforcement of a read mode. Both corrections fit the existing components and API. Cross-record callbacks are outside the accepted guarantee. Bulk conversion, COW local chain qualification, per-hop merge, and final Pi qualification remain subsequent work.

## 1. Findings

### [P2-1] Direct schema guarding aborts ordinary overlays before checking for a migration head

**Location.** `gyldan-engine/include/gyldan/engine/database.h:2130–2156` invokes `capture_migration_views(initial, &committed)` before checking whether an affected view has any Migration head. At `2051–2061`, that capture requires the transaction's pinned live ancestry generations to equal current storage. `Session::commit` at `1150–1163,1207–1213` rolls back the entire attempt when this precondition throws.

**Invariant and reproduction.** CORE-14 and CORE-15 preserve independent layer transactions and an overlay's pinned start view when its parent commits. Start with a database that has never installed migration vocabulary. Commit a concept on the root and create an overlay. In an explicit overlay transaction, add an optional field to that concept through the ordinary definition API, and optionally stage an unrelated local data write. Before committing the overlay, commit an unrelated ordinary data write on the root. The overlay has schema effects, so its commit enters the new guard. The root generation has advanced since the overlay's base capture. `capture_migration_views` throws `migration_capture_changed` before the no-Migration-head return, and both pending overlay changes roll back. For this sequence, the Reference guard returns before topology capture because the vocabulary is absent (`gyldan-test-py/src/gyldan_testing/_migration_publication.py:506–518`).

**Impact.** Engine-backed providers lose a previously supported ordinary overlay commit in a database that has never used migrations. The publisher's data commit succeeds while the unrelated local work must be re-entered. The Reference provider accepts the same workflow.

**Required correction.** Determine whether the delta impacts a Migration-protected binding before imposing the migration certificate's pin and reservation requirements. Include relevant overlay-local heads in that determination so that removing this unconditional admission preserves the existing structural fallback protection.

**Closure test.** Add an Engine and provider test for the sequence above. Assert both commits succeed, the child publication retains its ordinary captured ancestor base, and the local changes persist. Retain a test where a real migration-protected overlay binding makes an incompatible direct tail fail atomically.

### [P2-2] Shared reading cache conflates transient reads and reads that must refuse conversion

**Location.** `gyldan-shared-py/native/core_provider.h:418–427,1111–1136,1184–1198` keys cache reuse on the version, attempt and revision plus a `may_attach` Boolean. Both committed-only reads and visible reads on a read-only connection set the Boolean to false. `gyldan-shared-py/src/gyldan_shared/core_provider.py:407–425` forwards the cached token without checking which read mode produced it. A token match returns before the native read reaches `materialize()` and the admission check at `gyldan-engine/include/gyldan/engine/database.h:1412–1424,1734–1751`.

**Invariant and reproduction.** Contract §6 permits transient captured evaluation and requires an open read-only live handle to refuse a conversion with `migration_requires_write`. Publish the split, leave an old record unapplied, open the same database read-only, and configure that endpoint's runner. On the read-only Core Py handle, cache `reading(record, "whole_minutes", committed=True)`. This evaluates transiently and returns a reusable token with no attempt and `may_attach=false`. Call visible `reading(record, "whole_minutes", cached=cached)` on that same handle and version. The new token compares equal and the bridge returns the transient result. The same visible call without `cached` reaches admission and refuses. Reference checks `_read_record` before cache reuse at `reading.py:80–91`.

**Impact.** The public Core Py cache option changes whether the very same live read succeeds and exposes a transient converter result through an endpoint that must refuse it. A cache hit hides the difference from callers.

**Required correction.** Bind cache reuse to the effective read mode, including whether conversion can run transiently or must refuse. Validate that mode before returning a cached reading. Preserve ordinary cache reuse for equivalent reads at the same captured view.

**Closure test.** On an installed Shared read-only endpoint, obtain the transient reading for an unapplied record and reuse it as the cache argument to a visible read at the same version. Assert both cached and uncached visible reads raise `migration_requires_write`, the transient read still works, no attempt is opened, and an ordinary current reading still reuses its cache entry.

### [P3-1] The public authoring path still presents implemented staging as pending

**Location.** `dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:328–342,385–388,465–467` calls the examples illustrative or pending implementation. `gyldan-python/dev-docs/REQUIREMENTS.md:845–859` describes available staging, but its public usage block omits the vocabulary installation call shown in the plan.

**Invariant and reproduction.** A first-time application author should be able to follow the public setup, check and stage sequence and identify which steps are available. Starting at the package requirements gives the names for runner setup, preflight, and staging, but skips `install(handle)` and its transaction requirement. The linked workflow expects that setup and shows the installed stage API with a pending label. On a fresh database, the abbreviated path can fail because preflight needs the installed vocabulary.

**Required correction and closure.** Put the repeatable `install(handle)` transaction in the public migration usage block and mark the implemented examples available for this phase. Walk the published field-split example from a fresh database and confirm that the documentation alone gives the sequence through caller commit and rollback.

## 2. Invariant analysis

- **Caller ownership and token binding.** The facade rejects inactive attempts and checks the issued prepared/token association, endpoint and base before flushing. Engine then rechecks the actual attempt after runtime attestation, validates provider-issued assessment identity, checks topology and pending observations, and attaches one logical batch. Callback mutation guards cover the facade entry and native provider dispatch. The reviewed refusal tests exercise stale and wrong attempts and failure cleanup.
- **Atomic schema and record publication.** The metadata batch links the exact definitions and stores the Python source and class with the new head and bindings. The target schema exposed within the attempt derives from the admitted batch. Final graph checking and runtime attestation precede durable application. Replay validates transition and receipt structure and applies stored writes. The filed native qualification exercises reopened and replayed values and absence of rolled-back conversions. The installed artifacts match the hashes recorded with that qualification.
- **Ordinary overlay behavior.** The code for owned converted slots deliberately preserves a local write even when it equals the inherited value. The tested result and receipt survive reopen and replay with a later parent assignment, and the untouched field continues to inherit. The direct-tail check separately examines ancestor fallback where a nearer overlay binding hides the altered parent graph. P2-1 concerns when the direct-tail guard runs and P2-2 concerns read-mode enforcement at the cache boundary.
- **Ordered prior input.** Assessment reconstructs the previous lazy source with `ConversionCapture`. Path processing checks distinct steps and exact snapshot graphs, uses the previous detached slots as input, and retains the final patch plus ordered path. The Reference identity-publication test exercises a second publication with a prior Python transition still unapplied, including runtime reattestation and refusal after pending prior materialization. Engine metadata tests cover three committed edges and a compatible tail between exact graphs. The focused command did not independently qualify a three-edge native conversion.
- **Fixed and staged schema.** The staged target is separate from ordinary pending schema. Direct schema description selects it for existing concepts receiving the staged head. The existing fixed capture and separate endpoint remain on their respective committed views. Ordinary writes accepted after staging are checked against the sealed graph at commit. P2-2 identifies a route where an explicit cached reading crosses the intended mode boundary.

## Surface

I read the two package requirements cold, then followed the plan's first-use examples. Creation remains on the normal object handle. The migration module groups runner setup, prepare, check, and stage where a library caller would look. The stage signature names the transaction first and accepts exactly the eligible report's token. An ordinary transaction context commits on normal exit and rolls back on exceptional exit. Explicit `commit()` and `rollback()` use the same attempt lifecycle. Runner configuration can be cleared on an idle endpoint. Installed vocabulary is documented as repeatable and durable, and a committed schema reversal is another assessed transition. The proposal name defaults to `migration`, validator policy defaults to `retain_existing`, and report streaming defaults to no callback. The public setup gap is P3-1. The differing cached and uncached behavior of Core Py's visible read is P2-2.

## 3. Risks and next action

Remediate P2-1 and P2-2 together on `main` for alpha. Verify the specific blocking sequences on the revised tuple and rerun the established guarded-publication and provider regressions for this gate.
