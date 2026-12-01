# Bulk-write optimization plan — Consistency-AXIS REVIEW

**Review object:** DRAFT `dev-docs/BulkWriteOptimization-Plan.md` at `b8b96ae41bae52c57b00ecf87f051c62acbe99e2`, blob `c6923f5f869f275f9f7284922c7d239c90779cc0`. Fix target `main`, GyldanDB alpha.  
**Baseline:** GWZ lock blob `ec791e3fdc71fbaf8aeb71c3e9a5286fcec2f660`. Engine `102cbf696398a18cac8a94033fef758d04ee88bb`, Shared `6ff1d14613813fbbe343e5dd6574c6b565493458`, Shared Py `a52cb0b100e0ac05ea91a7f85c4fa56c183efad7`, Python `4440b18f0931f8fd9d305df41a63ea77191000d4`, Core `d8fe8089eb310d4759125515b5642659294b40f9`, Mapped `39be3d155f3758ea078d9e4f1976df09742f609a`, Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7`. Other members are pinned by the lock.  
**Date:** 2026-12-01.  
**Axis:** Consistency of the draft, governing contracts, evidence, and acceptance criteria. Independent, adversarial, read-only. The parallel axis did not inform this report.

**Verdict: NO-GO** — Two P2 findings block. One P3 finding affects the precision of the benchmark record. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

---

## 0. Evidence base

- Read the plan from `git show HEAD:dev-docs/BulkWriteOptimization-Plan.md`, lines 1–45, and read the lane `AGENTS_GWZ.md`, `AGENTS.md`, and `review-loop/SKILL.md`. The committed change adds only the plan. The lane has no `CurrentProgramCheckpoint.md`, `AgentProcessRules.md`, or `GwzProcessOptimization.md` at the skill's specified paths.
- `gwz status` and `git rev-parse` showed the expected clean lane, root, lock, and plan at both boundaries. The named members matched at entry. At exit, `git -C <member> rev-parse HEAD` matched all 32 committed lock entries. The historical probe lock at `6ad6ea4cb35e5c4da64326c5833530229adc14b5` pins the same write-relevant members.
- Read the writer-cache timing log, lines 1–43, the typed-staging benchmark and smoke logs, lines 1–15 and 1–6, and the packed-history timing and supplemental logs, lines 1–30 and 1–42. No benchmarks, builds, or tests were run during this review.
- Read Shared `include/gyldan/shared/native_store.h:230–243`, `:274–405`, `:446–473`, and `:496–558` for liveness, replay, intern logging, and commit retry. Read `unit_catalog.h:14–20`, `:60–163`, `native_open.h:1110–1129`, `:1170–1208`, `:1301–1311`, and the published recovery guide `docs/operations/recovery-and-backups.md:9–51`.
- Read Python `src/gyldan/objects.py:315–452`, `:1047–1109` and `dev-docs/REQUIREMENTS.md:544–554` for typed create and object identity. Read Shared Py `src/gyldan_shared/core_provider.py:513–522`, `:860–889`, and `native/core_provider.h:338–422`, `:1140–1155`, `:1403–1416`. Checked the Core Py builder and handle types, Core `cursor.h:37–55` and `handle.h:483–501`, and Engine `database.h:2617–2662`, `:2947–2963` for capture and transaction stamps.
- Read Engine `unit_metadata.h:75–139`, `:205–309`, `:324–365`, `:631–664`, `database.h:81–97`, `:166–212`, `:317–381`, `:567–585`, `:3428–3447`, `:4168–4195`, `:4778–4784`, `:4883–4906`, and `database_history.h:328–366`. Checked `dev-docs/REQUIREMENTS.md:778–794` and `READ_INDEX_PUBLICATIONS.md:12–57` for ordering, lazy hydration, and incomplete lists.

## Problem, requirement provenance, and scope

The operator requested a plan and peer-blind review for writer-local intern ID reuse, typed staging reuse, and packed per-commit history, then directed implementation after both reviewers give GO. The intended improvement is less repeated work for 1,000 typed inserts in one durable transaction, with the typed API, durable outcomes, and journal format preserved. The operator identified per-record first-update promotion as separate work.

The probes support each proposed optimization. Repeated intern logging fell from 20,005 to 10,007 operations, with 9,998 cache hits. Typed staging retained 1,000 native creates and 2,000 transaction-information calls while reducing schema, instance, and describe calls. Packing reduced 3,000 history puts to 17. Each figure belongs to its own control. The rollout requires no segment-capacity change or pre-admission policy.

The current deliverable is a root plan and recorded verdict. Implementation scope covers the Shared writer, Python and Shared Py's typed-create path, Engine's derived metadata, and existing recovery integration as necessary. Core, Core Py, and Mapped are reference dependencies for this plan. The pinned code provides localized routes for capture, replay, and reopen qualification. I found no need to introduce a public capability, journal change, or additional infrastructure prerequisite. The planned timing gate lacks authority as written in P2-1. The replay proof in P2-2 belongs to the Shared writer, which already enforces it. The typed log provenance gap in P3-1 affects attribution of the measured gain.

## 1. Findings

### [P2-1] The plan makes an unrequested combined timing run a qualification requirement

**Location.** Plan lines 17 and 43, particularly step 3 under “Implementation and acceptance.”

**Invariant and authority.** The qualification criteria must reflect the operator's authorization. The operator asked how Gyldan compares with LMDB and discussed durability settings. When a combined run was proposed to confirm the earlier planning estimate, the operator twice said “Don’t confirm.” The later instruction authorizes implementation after both plan reviewers report GO. It does not establish a new LMDB or combined timing gate.

**Reproduction and impact.** Apply step 3 literally to an integrated candidate that passes typed API, history, retry, reopen, and replay tests. Qualification still requires a Windows Release matched-control run and an LMDB comparison. An unavailable comparator or missing timing result could then block delivery even though the requested work and its correctness gates pass. The three separate probes already establish feasibility, and the plan labels the combined estimate as an estimate.

**Required correction and closure.** Remove the matched-control and LMDB timing run from required implementation qualification. Keep the independent measurements, estimate caveat, integrated functional checks, exact revisions, and settled implementation review. Closure is a read of every numbered acceptance step confirming that a candidate can qualify without a new combined timing result or LMDB artifact.

### [P2-2] The cache fallback conflicts with the writer's mandatory replay failure

**Location.** Plan line 21, final sentence. Shared `include/gyldan/shared/native_store.h:346–376`, `:380–404`, and `:471–472`.

**Invariant and authority.** Shared's writer must restore every logged intern identity exactly before allowing any further use of a replacement candidate. Logged writes may already contain IDs returned before replacement. Preserving the existing durable behavior requires abandoning a candidate that cannot reproduce those IDs.

**Reproduction and impact.** Intern key `K` as ID `X`, perform a put containing `X`, then trigger preparation of a later segment. If replay resolves `K` to `Y`, current `restore` reports `native retry changed intern identity`, drops the candidate, and closes the writer. The plan directs use of the ordinary checked path when an assignment can no longer be proved valid on the replacement. That path cannot repair the earlier references to `X`. Taking the fallback on a replay mismatch would require bypassing the existing failure boundary.

**Required correction and closure.** Limit checked lookup to cache misses or ineligible entries on a usable writer. Specify that failed replay, including an intern identity mismatch, abandons the replacement and preserves the original refusal. The implementation regression should first pass a same-ID capacity retry, then inject an identity mismatch with a prior put referring to the ID and verify that the writer closes without publishing or continuing through an ordinary intern.

### [P3-1] The typed evidence does not substantiate the shared capacity and retry statement

**Location.** Plan lines 9 and 14. Typed-staging `benchmark.log:8–15` and `smoke.log:1–6`.

**Invariant.** Each benchmark condition used to interpret an elapsed saving should be traceable to evidence for that arm.

**Reproduction and impact.** The typed logs establish the seven rounds, medians, per-operation counts, and smoke results. They contain neither segment capacity nor native retry counts. The writer-cache and packed-history logs establish their own 16 MiB and zero-retry conditions. A later reader cannot reproduce the statement that all three comparisons had equal capacity and zero retries. Retry differences would change how that reader attributes the typed elapsed saving.

**Required correction and closure.** Cite retained typed-arm configuration and retry evidence if available, or qualify the statement to the conditions documented for each probe. Closure is a line-by-line reconciliation of the reported capacity and retry status with the cited records. This does not require rerunning the experiment.

## 2. Invariant analysis

- **Measured effects.** The table rounds the writer result from 706.129 to 645.939 ms with an 8.2% paired saving, typed combined from 711.220 to 650.617 ms with an 8.532% paired saving, and packed history from 754.827 to 652.917 ms with a 13.64% paired saving. The roughly 27% compounded estimate follows from the individual paired savings and is identified as an estimate. The writer's 4 MiB supplemental result records one retry in each arm and 7,075 cache hits after restoration in the candidate.
- **Typed create.** `ObjectHandle.create` resolves schema, encodes properties in input order, calls one builder, gets the created UUID's canonical object, and registers it for rollback. Shared Py can use the existing Core view-capture path internally. An unstaged schema has a stable committed capture during ordinary writes. A staged schema can have the same committed version with different attempt and revision metadata. The plan requires provider proof, alias and callback invalidation, migration coverage, independent evaluation of the two optimizations, and fallback. A provider-private capability can preserve the Core Py builder's string return. If metadata capture is unavailable after a successful native create, the existing lookup of that UUID is the relevant fallback.
- **Per-commit history.** Engine already records ordered creation UUIDs and touched property selectors at a publication. Live history can use the in-memory lists. Reopened history hydrates from pinned generation metadata. Both the change-list API and item-history reader consume the selectors, as does read-index catch-up. Merge and replay reach the same metadata writer. The draft preserves the complete selectors and lazy reading and distinguishes incomplete states, including bootstrap. The oldest retained generation and later metadata-only publications at the same change give concrete cases for the incomplete-state tests.
- **Derived format and journal authority.** Existing Shared working-set detection classifies mapped headers. An Engine-private block tag does not itself trigger the existing incompatible-header rebuild. The plan calls for qualifying version handling and a documented route for existing catalogs, leaving room to use versioned decoding of existing metadata or connect a genuinely incompatible derived representation to Shared's recovery path. Neither requires changing the journal wire format. The newer probe's parity checks and the pre-probe binary's rebuild from the packed fixture's journals support logical journal independence. They do not establish how the future runtime will admit and recover an existing packed or row-wise working copy. The plan places that proof in implementation qualification.

## 3. Risks and next action

Production schema-proof granularity, packed-block limits near the largest existing selectors, and normal open/recovery from an existing working copy remain implementation risks. The draft identifies those areas for qualification.

Revise the plan to close P2-1 and P2-2, then return the settled revision for a focused re-verdict.
