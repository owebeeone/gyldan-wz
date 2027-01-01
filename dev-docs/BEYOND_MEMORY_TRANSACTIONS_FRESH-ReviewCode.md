# BEYOND_MEMORY_TRANSACTIONS_FRESH — CODE-AXIS REVIEW

**Review object:** `2f8bd3116e29eebed8b1cad497aff3124170c277`, `main`, next alpha, no backport.

**Baseline:** Workspace `88ad2d2`, lock `0bf436973f70bd3b4f3c9b71fe162a04b5f3ef32`, Shared `02c5d78..059df49`, Object Table `bfb89f2..1fb4f93`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only code review. Filed verbatim by lane owner.

**Verdict: GO** — No measurement-package findings. The bounded-memory gate remains failed.

## 0. Evidence base

Verified tuple at both endpoints. Inspected both member diffs, fixture documentation, Object Table allocation registration and address-index ownership through Git. No runtime execution authorized.

## Problem, requirement provenance, and scope

The approved implementation requires measuring mapped storage alongside streaming Journal behavior. Existing Journal-only controls cannot establish physical memory feasibility. The optional observer measures retained allocation metadata without changing default storage behavior.

## 2. Invariant analysis

Live and recovered units independently prepare capacity. Replay checks decisions, creation ranks and terminal counts. Physical comparisons precede the live journal commit. Object Table counters include retained nodes and vector capacities, consistent with documented exclusions.

## 3. Risks and next action

Keep activation blocked. Reassess allocation registry retention while preserving lease expiry, abandoned-reference rejection and checked diagnostics.
