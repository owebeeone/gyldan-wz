# Phase 0 resources — STATE-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_RESOURCES.md` and package at `251451c288f1aabccdab45efff0f3e7522279b38`, `main`, next alpha, no backport.

**Baseline:** `0e627c0`, lock `8d484239e61260aa31b3a6e2d4890cb44a737181`, Mapped `f5ef253..aee6f4f`, Shared `a087959..2276294`, Shared Python `a687fb3..42cb579`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only state review. Parallel review excluded. Filed verbatim by lane owner.

**Verdict: GO** — two P3 findings.

## 0. Evidence base

Verified tuple twice. Reviewed all scoped diffs, resource disclosures and tests. Workspace clean. No runtime reruns.

## Problem, requirement provenance, and scope

Approved phase 0 requires reproducible resource and contention controls. Scoped probes address observed rollover amplification without changing production allocation semantics.

## 1. Findings

### [P3-1] Probe ignores configured deadline

`transaction_baseline.py:195–200,260` ignores `--timeout` during cap checks. A blocked probe waits 300 seconds despite `--timeout 2`. Forward the setting and test a blocked probe.

### [P3-2] Acquisition timing includes rollback

`test_transaction_recovery.py:84–85` measures through rollback. Delayed rollback inflates reported acquisition latency. Capture elapsed time before rollback and verify with delayed cleanup.

## 2. Invariant analysis

Worker deadlines cover startup and output drain. Allocation counters reject span overflow. Sampling limitations are disclosed.

## 3. Risks and next action

Correct both measurements before candidate comparisons.
