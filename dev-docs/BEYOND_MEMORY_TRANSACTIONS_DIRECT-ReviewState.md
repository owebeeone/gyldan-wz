# Encoding 5 decision decoding — STATE-AXIS REVIEW

**Review object:** `2d7d17b2f5e56f6588989d8293b7929dc8ac9195`, main, next alpha.

**Baseline:** `6b0ad68`, Core `42a9590..c697440`, Shared `a6d6563..02a2da4`, Shared Python `7fa3455..98c7962`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: GO** — one P3.

## 0. Evidence base

Verified tuple twice and clean workspace. Read DIRECT.md, member diffs, Core `record_codec.h:71–258,746–850` and Shared adapter admission. Results reviewed as reported.

## Problem, requirement provenance, and scope

The user authorized immediate RC2 relief. Direct decoding removes the demonstrated decision-count barrier while preserving encoding and other budgets.

## 1. Findings

### [P3-1] Commit refusal regression coverage lost

Shared `journal_adapter_test.cpp:345–360` removes the oversized commit refusal check. Oversized record rejection cannot detect a bypass in `make_durable`. Add a commit exceeding the creation-item budget and assert unchanged journal length, healthy retry and successful subsequent commit.

## 2. Invariant analysis

Structural validation precedes vector allocation. Canonical re-encoding, owned metadata and retained budget checks remain aligned.

## 3. Risks and next action

Accept with coverage follow-up. Upgrade readers before wider writes.
