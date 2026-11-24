# MIGRATION_CONTRACT redesign — Consistency re-verdict

**Review object:** `dev-docs/MIGRATION_CONTRACT.md` at `c9891770c4eb2284e9520910bdb822a1530f062b`  
**Baseline:** `baf427c8cc61bbf3b325e2c42c6578e4b0bff8af`  
**Target:** `main` for alpha  
**Date:** 25 November 2026  
**Axis:** Consistency and public API Surface. Independent, focused, read-only re-review.

**Verdict: GO.** P2-11 and P3-4 are closed in the Phase 0 contract. Zero new findings. Provider implementation and qualification remain pending.

## Prior-finding closure table

| ID | Disposition claimed | Verified on the corrected revision | Status |
| --- | --- | --- | --- |
| P2-11 | Compile and validate the final target slot projection in both preflight and attachment. Mask excluded collisions with ordinary receiving-layer tombstones or refuse the batch. | Retraced the D1→D2 `parts` map. The assignment supplies `fresh`, and the receiving-layer tombstone hides the old `legacy` entry under D2. The validated and effective key sets each contain only `fresh`. The compatible field keeps ordinary inheritance. An unrelated removed field remains raw-readable when its name has no target binding. The same rule handles scalar and map names dropped at B and rebound at C. The mask enters the receipt's writes digest. Transient reads simulate it, and earlier fixed readers retain A. `MIGRATION_CONTRACT.md:923–941, 1063`. | Closed in contract |
| P3-4 | Distinguish omitted runner from explicit `None` through the existing facade operation. | Walked the public lifecycle. On an idle endpoint `configure_runner(handle)` selects the built-in runner, and `configure_runner(handle, None)` clears it. A subsequent live read requiring Python refuses with `migration_runner_unavailable`. Existing captures retain their runner, and configuring the endpoint again restores the configured state. `MIGRATION_CONTRACT.md:524–528, 663–664, 683–697` and `MIGRATION_IMPLEMENTATION_PLAN.md:329–342`. | Closed in contract |

## Changed-range analysis

The amendment defines the missing link between detached results and the effective named slots after attachment. It adds a shared projection check, an ordinary tombstone effect for legacy collisions, atomic refusal for an unrepresentable or unauthorized patch, and explicit qualification cases. The change preserves capture ownership, the stale cursor check, and ordinary inheritance for compatible untouched values.

The replay amendment confines publisher-only recovery to the publishing handle and its actual causal dependencies. Embedded descendant evidence is checked from the publishing journal. Selected descendant use requires the bound historical coordinates, and merge replay checks real source dependencies through its ordinary coordinates. This preserves exact source validation where source history is used. See `MIGRATION_CONTRACT.md:964–983, 1069` and `MIGRATION_IMPLEMENTATION_PLAN.md:794–810`.

## 0. Evidence base

I read `AGENTS.md`, `AGENTS_GWZ.md`, the focused Git diff and `MIGRATION_CONTRACT-Redesign-RemPlan.md:10–18`. I inspected the amended passages and gates from committed objects using `git show`, `nl` and `sed`. The slot model uses the same record/name/key identity documented in the preceding review at `gyldan-core/include/gyldan/core/definition.h:8–12`, `gyldan-engine/include/gyldan/engine/model_layout.h:173–186` and `gyldan-engine/include/gyldan/engine/model_view.h:248–290`.

An in-memory `PYTHONDONTWRITEBYTECODE=1 python -` probe reproduced the extra `legacy` key before the mask and verified the corrected map, the chained scalar and map cases, untouched compatible inheritance and noncolliding raw reads. This was a model of the specified projection. Actual provider behavior is a separate implementation proof.

`git rev-parse HEAD`, `gwz status` and `gwz forall -- git rev-parse HEAD` confirmed clean `main`, the exact reviewed root and all 31 prior member revisions at the start and end.

## Problem, requirement provenance, and scope

The operator authorized stable-ID schema evolution, detached preflight, transaction-owned migration and guarded publication, ordinary overlay and COW semantics, and exact per-hop merge validation. P2-11 showed a divergence between trial and materialized reads through ordinary storage name resolution. P3-4 showed a missing public operation for ending an idle endpoint's runner configuration. The corrections apply directly to those cases.

The existing ordinary removal journal record carries the required slot coordinate. The Engine can stage that effect with the conversion receipt under the approved single-receiver transaction. The provider already has a runner-clear operation in the proposed interface. The facade spelling exposes that operation within the authorized Python work. The amendments preserve the member boundary in `MIGRATION_IMPLEMENTATION_PLAN.md:84–107` and the `main` alpha compatibility policy.

## 2. Invariant analysis

- The rebound-map and chained reintroduction traces have matching detached and effective values and complete key sets. An excluded value that cannot be masked causes refusal before any patch or receipt attaches.
- A target edit made after a cursor capture remains protected by §7.1. The new projection rule applies to the captured candidate and preserves the final attachment check.
- Owner-only replay can validate embedded descendant evidence locally. Replay that actually consumes a historical descendant or merge source requires the precise causal coordinates. Committed conversion restoration uses journaled effects and receipts.

## 3. Risks and next action

After both axes approve the exact revision, freeze the Phase 0 contract and begin read-only preflight. The projection and owner replay gates still require actual provider evidence across staged reads, rollback, query and lens evaluation, reopen and journal replay.
