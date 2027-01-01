# BEYOND_MEMORY_TRANSACTIONS_DIRECT — CODE-AXIS REVIEW

**Review object:** `2d7d17b2f5e56f6588989d8293b7929dc8ac9195`, lock `40d8d1b88b11b5613c059521709ab6d4d1dbded6`, main, next alpha, no backport.
**Baseline:** Root `6b0ad68`, Core `42a9590..c697440`, Shared `a6d6563..02a2da4`, Shared Python `7fa3455..98c7962`.
**Date:** 2027-01-02
**Axis:** Independent, adversarial, read-only Code review. No reliance on parallel findings. Filed verbatim by lane owner.

**Verdict: GO** — One P3.

## 0. Evidence base

Verified tuple twice. Inspected DIRECT.md, all member diffs, Core preflight and document ownership, Shared adapter and native replay through Git. No runtime execution.

## Problem, requirement provenance, and scope

The user authorized practical RC2 relief. Direct decision decoding removes unnecessary tree charges while preserving encoding 5. Shared tests and Python guidance align.

## 1. Findings

### [P3-1] Commit refusal coverage lost

`journal_adapter_test.cpp:345` removes the oversized commit refusal assertion. Removing `make_durable`’s replayability check could now escape detection. Add an over-budget creation table and assert rejection before append followed by successful retry.

## 2. Invariant analysis

Canonical row validation, depth, string limits, pinned backing and full re-encoding remain aligned.

## 3. Risks and next action

Update readers before wider writes.
