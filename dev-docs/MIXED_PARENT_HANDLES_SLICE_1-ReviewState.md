# Mixed parent handles Slice 1 — State-axis review

**Verdict: GO.** P0 0, P1 0, P2 0, P3 1. Omitted and explicit strict proposals identify the same blocking record and captured version after cold reopen. The remaining coverage gap concerns an unreadable participant.

**Review object.** Settled Slice 1 migration-policy default, 2026-12-05. Target `main`, GyldanDB alpha. No backport assigned.

**Axis.** Independent, adversarial, read-only review of assessment, publication refusal, persisted policy and reopen. No current Code-axis report was consulted.

## 0. Evidence base

| Repository | Baseline | Reviewed revision |
| --- | --- | --- |
| Workspace | `f9a2ad1` | `8721527ac0bc337b4e99852c1f4336e32dd2a294` |
| Core | `f230547` | `d1810ce94e693347486be10cec2fac48720500cd` |
| Core Py | `8cdaf7d` | `81f1cf032e8c536dca23a45d221c77d837c4dc70` |
| Python | `777b2dc` | `1ecd1d820b6e501ea6ebee5236407cf880221ac2` |
| Test Py | `45e2b14` | `172657990d4b3e72908b2b19ab221be2c42be8a7` |
| Shared Py | `8987b88` | `682b10220aef417cfdad4806809addedba52f093` |
| Docs | `38cba30` | `f3f2ca17f10a10d5124003b6ccdfc60a6a5c21b5` |

At the beginning and end, `gwz --target "@all" forall -- git rev-parse HEAD` matched the table and `gwz status --porcelain` returned empty output. Reference-only Engine inspection used `53901d62a03238bb02251edd756f87abb7d5b1b9`. I inspected committed source, member diffs and test assertions. I ran no tests and made no writes.

The coordinator reported 23 Shared tests passing after remediation and successful documentation-example runs on Reference and Shared. The earlier reported runs covered 112 Core Py/facade tests and 19 Reference preflight tests. The behavioral conclusions below distinguish assertions present in the tree from those reported executions.

## Problem, requirement provenance, and scope

The operator accepted the design and implementation plan and authorized implementation. The Slice 1 landing row in `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` requires both Python entry points to select `require_repair` on omission and identify the same blocker. The design’s “Strict migration approval across live views” section preserves explicit `retain_existing` and requires successful conversions and valid new assignments under either policy.

At baseline, the typed constructor and mapping normalizer both selected retention when callers omitted the policy. Those are the two production decisions that needed changing. Shared already transmits the selected policy, both providers already enforce it, and committed transitions already store it explicitly. The requirements, contract, examples and qualification fixtures follow the workspace’s alpha compatibility rule. No journal conversion, provider API amendment, discovery rewrite or additional production prerequisite is needed for Slice 1. The accepted landing table assigns secondary-link discovery, mixed paths and the corresponding publication fences to later slices.

## 1. Findings

### [P3-1] The unreadable-participant fixture exercises only explicit retention

`gyldan-shared-py/tests/test_migration_preflight_integration.py:482` selects `retain_existing` for both halves of `test_preflight_does_not_recover_an_unopened_shared_overlay`. That selection is needed for its healthy-fixture eligibility assertion. The test then removes the overlay’s derived files and reuses the same proposal for the `migration_scan_incomplete` assertion at line 514. The strict-default fixture at line 127 supplies readable storage throughout. A regression that skipped an unavailable participant specifically on the strict path could therefore pass both fixtures.

The design’s strict-approval qualification calls for incomplete coverage under both policies. Current Engine capture checks participant storage before building the proposal in `database.h:3075`, so this is a test gap. To close it, attempt preparation against the same missing working set with omission and with explicit retention before reopening the child. Both attempts should raise `migration_scan_incomplete`, leave the publisher idle, preserve the journal bytes and create no derived files. Target `main`, GyldanDB alpha.

## 2. Invariant analysis

- **Cold reopen and exact blocker.** `gyldan-shared-py/tests/test_migration_preflight_integration.py:127` creates `A → P → C` through two live links and a COW sibling under `P`. The same logical record holds `4` on `A` and `-2` on both children. Setup records the child identities and versions, then closes the session. Each proposal form gets a fresh read-only session and opens only the publisher before assessment. The omitted mapping, explicit strict mapping and omitted typed proposal produce one proposal digest. Each report is complete and ineligible with exactly one blocker, identified by `C`’s UUID, saved version, record UUID, `estimate_hours`, `REPAIR_REQUIRED` and `validator_failed`. Both facade reports return `token is None`. A subsequent independent reopen verifies the publisher and both children still have their saved versions and values. The COW sibling’s identical invalid value makes an erroneously included frozen branch observable.
- **Previously published policy.** Shared encodes and decodes the policy explicitly in `gyldan-shared-py/src/gyldan_shared/_migration.py:78`. Engine writes it in `migration_metadata.h:1158`, reads the stored string at line 921 and supplies that policy to live conversion in `migration_read.h:354`. Reference likewise writes the policy in `_migration_publication.py:376` and passes the decoded value explicitly into `MigrationProposal` in `_migration_metadata.py:490`. An older committed `retain_existing` transition therefore reopens with its recorded policy. The Python constructor default is reached when authoring a new proposal.
- **Blocked, interrupted and cancelled assessments.** Engine eligibility requires completion and zero blockers in `migration.h:462`. A false report callback clears completion at `migration.h:1966`. The facade registers an assessment only after the provider returns it eligible, and checks token identity before flushing caller edits in `gyldan-python/src/gyldan/migrations.py:1131`. Native staging checks completion and eligibility before reserving publication units or attaching the batch in `database.h:3124`. The Shared publication fixture at line 312 attempts direct staging with the blocked assessment, observes the same active caller attempt and an absent migration head, then rolls back and verifies the original version. The fixture at line 376 also exercises rejection of a cancelled assessment. The Reference interruption fixture at `test_migration_preflight.py:1043` checks that a raised `KeyboardInterrupt` preserves an existing participant attempt and its pending work.
- **Explicit retention and evidence.** Engine grants retention only for a stored, unassigned value whose failure is `validator_failed` under explicit retention. It records the source read in `migration.h:1262`. Reference pins canonical read-set, per-binding scan and assessment digests for that policy in `test_migration_preflight.py:157`. Reassigning the same invalid value produces a blocking conversion failure in the test at line 550. The Shared publication fixture at line 312 commits explicit retention, reads the earlier fixed value, and rejects a new invalid assignment on the live overlay. The two-policy Reference/Shared fixture at `test_migration_preflight_integration.py:243` also checks that converter failures block while preserving committed values.

## 3. Risks and next action

The persisted-policy conclusion rests on the committed writer and reader paths. This review did not execute an older-binary-to-new-binary replay. Secondary-parent discovery and concurrent admission through mixed paths retain their later-slice qualification gates.

Record the State-axis GO for this tuple and carry P3-1 into qualification tracking.
