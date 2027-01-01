# Phase 1 workspace — STATE-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_WORKSPACE.md` and candidates at `0dc851bb83d708407a9977b5909a81282e73e28e`, `main`, next alpha, no backport.

**Baseline:** Root `2c15f0f`, lock `24b682529d0c4b776bb61f42652c62744d56b722`, Shared `3c7c246..09f52850550713389743883e33ab296d604c8146`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only state review. Parallel review excluded. Filed verbatim by lane owner.

**Verdict: NO-GO** — one P2. I pre-commit to GO upon verified closure.

## 0. Evidence base

Verified tuple twice and clean workspace. Reviewed Shared diff, scratch ownership and Core preflight. No runtime reruns.

## Problem, requirement provenance, and scope

Approved phase 1 requires aggregate reservations across retained scratch generations. Shared test-only integration is authorized. No infrastructure expansion required.

## 1. Findings

### [P2-1] Lookup can refund a live file’s reservation

`transaction_workspace.h:128–138` retains a scratch range without retaining its generation. Destroy the writer, then move the last snapshot into a callback-local object on the first chunk of a multi-window lookup. Its destruction refunds volume and file charges while subsequent chunks still read that file. Another workspace can consume the same quota. Hold a local generation reference throughout lookup. Regression-test second-chunk admission refusal and refund after return.

## 2. Invariant analysis

Merge installs only completed roots. Suppressed sink failures prevent publication. Structural preflight preserves Core refusal ordering.

## 3. Risks and next action

Correct lookup ownership and rerun retained-generation tests before acceptance.
