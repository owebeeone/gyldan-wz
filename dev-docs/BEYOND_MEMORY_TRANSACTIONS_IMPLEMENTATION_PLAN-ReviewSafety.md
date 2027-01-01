# Beyond-memory transactions implementation plan — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md`, proposed plan at gyldan-wz `30564a6ed79c906c43b739ba83a0199e63e8c917`, `main`, next alpha, no backport.

**Baseline:** Lock blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`. Accepted design `fe2237d57b0a50d1361987dfd2d4d67926742f0c` and design plan `a49b51385b861cba80daee460269a02f02aaa58d`.

**Date:** 2027-01-01

**Axis:** Failure recovery, bounded resources, sequencing and activation. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — one P3 finding.

---

## 0. Evidence base

Verified root and lock hashes before and after review with `git rev-parse`. Read the complete implementation plan, both controlling verdicts and the accepted design’s failure, admission and qualification clauses using `git show`.

## Problem, requirement provenance, and scope

The operator requires phased delivery of one atomic transaction exceeding RAM, including bounded recovery. RC2’s aggregate decision overflow exposes one constraint. Increasing decoder limits leaves pending charges and retained state. Separate commits violate atomicity. The phased storage, replay, publication and conversion work follows the accepted design. Phase 0 tests feasibility before production changes. Only the plan is under review.

## 1. Findings

### [P3-1] Fresh-catalog repetitions obscure the repeat-import regression

Lines 207–208 specify two fresh-catalog runs. An importer that mishandles existing identities after reopen can pass both. Line 6 incorporates the design’s mandatory reopen-and-repeat experiment, preserving the requirement but leaving contradictory execution guidance. Specify that each fresh fixture is imported, closed, reopened and imported again into that same catalog. Check repeat semantics and version history against the oracle.

## 2. Invariant analysis

Candidate isolation protects existing catalogs. Admission precedes physical integration. Stale read retention and unknown-outcome resolution precede activation. Interrupted conversion preserves source history. Journal-only recovery requires a complete change exactly once after space restoration. The production switch requires compatible readers, writers and conversion together.

## 3. Risks and next action

Clarify the repeat-import fixture sequence. Following dual approval and verified workspace publication, begin phase 0. Runtime feasibility remains unproven.
