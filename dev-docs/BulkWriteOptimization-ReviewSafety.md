# Bulk-write optimization plan — Safety-AXIS REVIEW

**Review object:** `dev-docs/BulkWriteOptimization-Plan.md`, DRAFT dated for review on 2026-12-01, at workspace commit `b8b96ae41bae52c57b00ecf87f051c62acbe99e2`, plan blob `c6923f5f869f275f9f7284922c7d239c90779cc0`. Target branch `main`, GyldanDB alpha.

**Baseline:** `E:/projects/limbo/gyldan-fixed-view-impl`, lock blob `ec791e3fdc71fbaf8aeb71c3e9a5286fcec2f660`. The plan was read using `git show HEAD:`. Member sources were read in their clean, pinned checkouts.

| Member | Revision |
| --- | --- |
| Engine | `102cbf696398a18cac8a94033fef758d04ee88bb` |
| Shared | `6ff1d14613813fbbe343e5dd6574c6b565493458` |
| Shared Py | `a52cb0b100e0ac05ea91a7f85c4fa56c183efad7` |
| Python | `4440b18f0931f8fd9d305df41a63ea77191000d4` |
| Core | `d8fe8089eb310d4759125515b5642659294b40f9` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| Core Py | `cffa41030d0f0f8b4ba768d108f9213d091744c7` |

**Date:** 2026-12-01

**Axis:** Safety of degraded paths, typed staging, publication, history, and recovery. Independent, adversarial, read-only review. The other axis ran in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P2 findings block. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

---

## 0. Evidence base

- Read lane `AGENTS_GWZ.md`, `AGENTS.md` release compatibility and target rules, and `review-loop/SKILL.md`. Verified the root, lock, plan, and named member revisions at both boundaries using `git rev-parse` and `git -C <member> rev-parse HEAD`. `gwz status` reported clean checkouts at both boundaries. The final pass checked all 32 materialized member HEADs against the lock and found zero mismatches.
- Read Shared `native_store.h` lines 191–403 and 408–572 for writer lifetime, exact-ID replay, preparation retries, and commit failure. Read `unit_catalog.h` lines 113–163 and `native_open.h` lines 852–1003, 1039–1080, 1301–1329, 1380–1417, 1666–1696, and 1919–1938 for format admission, catch-up, frozen restart, rebuild, and Engine adoption. Read `tests/native_open_test.cpp` lines 381–405 and the recovery guide in `gyldan-docs/docs/operations/recovery-and-backups.md` lines 9–51 and 77–92.
- Read Engine `unit_metadata.h` lines 74–85, 112–153, 205–289, 302–365, 441–457, and 631–665 for descriptor versions, list writes, and lazy decoding. Read `database.h` lines 166–208, 326–423, 570–585, 2629–2663, 2947–2963, 3139–3212, 3429–3446, and 4883–4920. Checked Mapped `segment_files.h` lines 1156–1189 for the per-allocation payload limit.
- Read Python `objects.py` lines 131–171, 280–293, 315–378, and 383–452. Read Shared Py `src/gyldan_shared/core_provider.py` lines 247–275 and 856–889 and `native/core_provider.h` lines 394–423, 1140–1155, and 1403–1423. Read Core `handle.h` lines 69–92 and Core Py `dev-docs/OBJECT_LAYER_API.md` lines 17–59 and `dev-docs/REQUIREMENTS.md` lines 150–160.
- Inspected the writer cache `timing.log`, typed staging `benchmark.log` and `smoke.log`, and packed history `timing.log` and `supplemental-checks.log` at the scratch paths named in the review prompt. No tests, builds, or timings were run during this review. The failure sequences below were traced in the source against choices the draft leaves open.

## Problem, requirement provenance, and scope

The operator asked to remove repeated work from 1,000 typed inserts in one durable transaction through a writer-local intern-ID cache, typed staging reuse, and packed per-commit history. The scratch measurements isolate the repeated work. The writer probe eliminated 9,998 repeated intern resolutions. The typed probe reduced 1,000 schema and point-metadata calls to two each in the combined arm and still made 1,000 native creates. The packed probe reduced 3,000 history puts to 17. These results support the three local changes and a matched integrated comparison. They supply no prerequisite for a segment size increase, pre-admission work, or journal changes.

Shared owns candidate replay and failure. Python and Shared Py own typed staging and can use the existing UUID-returning create alongside ordinary point metadata when the optimized path lacks proof. Engine owns derived history interpretation, and Shared owns admission and the existing journal rebuild route. Core, Core Py, and Mapped supply reference contracts. The existing routes give bounded remedies for both findings. Local proof handling and either per-publication decoding or admission through the existing rebuild path can address them within the authorized scope. The operator's request to preserve typed behavior, history, and durability, together with the alpha policy for current journals, supplies the authority for these two blockers.

The scratch evidence leaves two specific questions open. It gives no recorded post-create proof miss on the production typed path, and the independent installed-build check ran from the packed fixture's journals to pre-probe derived storage. These limits matter at the boundaries identified in P2-2 and P2-1, respectively.

## 1. Findings

### [P2-1] The packed history transition has no required disposition for an admitted old working set

**Location and invariant.** `BulkWriteOptimization-Plan.md` lines 33–37 and 42 require block recognition and qualification of version handling and rebuild. They leave open how a previously valid, durable working set reaches a readable state on ordinary open. Engine owns decoding each admitted publication's history. Shared owns admission and journal rebuild. The operator requires preserved historical reads and durability. `AGENTS.md` allows alpha derived formats to change, and the recovery contract supplies an existing path from supported journals.

**Failure sequence and impact.** Create an old-format catalog with a non-bootstrap commit and retain its segments and journal. Upgrade to a candidate that changes only the Engine metadata representation and relies on rebuild for old history. The Mapped headers still pass inventory. With the journal at the represented tail, Shared can return `as_found` at `native_open.h` lines 995–1003. Engine adoption runs later, at lines 1930–1936. If the new descriptor decoder rejects the old descriptor, `load` fails during adoption after Shared has passed the repair branch. If the decoder accepts the old descriptor for hydration but only decodes packed list rows, open and even a subsequent packed commit can succeed before a historical read or read-index catch-up tries the retained old publication. Engine deliberately loads descriptors and defers list decoding at `database.h` lines 326–375, then dereferences those lists at lines 190–205 and 3429–3446. A valid current-format journal can therefore accompany an unopenable catalog or a late history failure. The probe's demonstrated rebuild into a pre-probe installed build establishes that its journal remains usable. The evidence does not exercise candidate open from old derived storage.

**Required correction and closure.** Make the admission invariant explicit. Every retained publication admitted for use must have a supported history representation, including old publications in a lineage that subsequently receives packed commits. If old derived representations are deliberately unsupported, Shared must classify the affected working set before Engine adoption or catch-up and route writable open through the existing journal rebuild, with an actionable read-only refusal where rebuild authority is required. That route must avoid retaining an incompatible frozen prefix. The plan can leave the representation design to implementation. Its closure test should start with a real old-build catalog containing ordered creations and keyed touches, open it with the candidate, append a commit, reopen, and verify both historical changes and indexed reads. Exercise the selected admission or rebuild policy, mixed publications wherever that policy admits them, and unchanged journal bytes through rebuild.

### [P2-2] Typed proof fallback has no boundary after a successful native create

**Location and invariant.** `BulkWriteOptimization-Plan.md` lines 25–29 allow the ordinary path when the provider lacks proof. They give that fallback no boundary once native mutation has succeeded. Python and Shared Py own the typed operation's single create, canonical wrapper, and rollback registration. The operator requires the same observable records and typed behavior. The existing builder contract also requires one instance and an atomic refusal (`gyldan-core-py/dev-docs/REQUIREMENTS.md` lines 150–160).

**Failure sequence and impact.** A typed create enters the fast path. Shared Py successfully runs native create and obtains UUID A. Engine has now staged A in the current transaction (`database.h` lines 3204–3212). The optional wrapping metadata is then unavailable, or its capture cannot certify A for direct wrapping. The current create bridge returns a UUID and reads metadata in a separate operation (`native/core_provider.h` lines 1140–1155 and 1403–1407). The usual typed path already has a valid continuation for this state, `self.get(created)` and one rollback registration (`objects.py` lines 440–452). With the draft's unqualified fallback, a new private bridge could decline after mutation and cause Python to run the ordinary builder from the start. On a normal repeatable concept that stages UUID B and can commit both records, although the caller made one create call. Treating this same proof miss as a builder refusal can leave A staged behind a failed call.

**Required correction and closure.** Specify two fallback points. Before mutation, a proof miss can take the full ordinary path. After successful mutation, a proof miss must preserve the returned UUID and finish through ordinary point lookup and wrapper registration for that UUID, exactly once. Genuine native or ordinary metadata errors keep their existing propagation and transaction handling. The closure test should force an optional capture miss after successful create, assert one native create and canonical identity, then check that commit records exactly one creation and that the rollback variant invalidates the returned wrapper. This can use the existing create and describe operations without a new public API.

## 2. Invariant analysis

- **Writer identity and candidate replacement.** `native_store.h` logs a resolved `InternId` in operation order and replays operations before permitting reuse. A changed ID throws, drops the candidate, and closes the writer. A later cache hit must pass `require_open()`. The plan's required exact owning key, first-operation log, unchanged replay verification, and close/abort retirement defeat the stale-ID sequence when combined with the existing terminal failure path. The ordinary lookup applies to a cache miss on a live candidate. The 4 MiB writer probe exercised a replacement and reported 7,075 cache hits after restore.
- **Typed resolution freshness.** A string concept is resolved from the visible view while ordinary schema selection generally comes from the starting committed view. Staged migration schema has a separate applicability rule. Consequently, an attempt ID alone cannot certify a previously resolved name or class. A same-attempt alias edit, or a mapping or collection callback during encoding, can invalidate a proof tied only to the initial check. The draft already requires provider proof, normal validation, an ordinary route, and focused checks for alias mutation, callbacks, migration-aware concepts, collections, and references. That rules out blanket reuse based on the attempt alone. The distinct fallback boundary after successful mutation remains P2-2.
- **Packed size, damage, and completeness.** The native allocator distinguishes an individually oversized allocation from exhaustion of the current tail. The plan preserves every accepted selector, allows a singleton encoding when framing would break that limit, and requires block boundary, count, and malformed-input checks. This defeats an interpretation that would narrow accepted selectors or require a segment-size increase. Validation before exposure must reconcile the full list with its descriptor, including framing, duplicate selectors, and intern resolution. Engine already distinguishes root bootstrap and the oldest retained publication from complete lists in `database.h` lines 190–205 and 372–375. The plan explicitly preserves incomplete states and lazy hydration. P2-1 concerns whether old state can reach those readers safely.
- **Journal authority.** The packed probe reported equal values and exact history through reopen, read-index catch-up, and reconstruction from unchanged journals, including a 4,600-byte UTF-8 key. Engine's ordinary and replay paths converge on `record_metadata`. These observations support an internal derived representation using the current journals. They leave wider selector, failure, and old-working-set cases for the implementation tests.

## 3. Risks and next action

The probes do not measure integrated cache/packing interaction, worst-case cache memory on transactions with distinct keys, or every supported selector near the native allocation limit. The draft assigns integrated measurement and focused tests to implementation. There is no independent blocker from those residual risks.

Revise the plan in one patch to close P2-1 and P2-2 and return the new settled tuple for focused Safety re-review. Both findings target `main` for GyldanDB alpha.
