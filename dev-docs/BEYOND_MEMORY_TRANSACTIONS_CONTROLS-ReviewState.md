# Phase 0 rollover and recovery controls — STATE-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_CONTROLS.md` and measurement package at `33a7d6c55178f85959c5bf9e602d479b7e0e61ad`, `main`, next alpha, no backport.

**Baseline:** Root `2636865`, lock `3a2bd33d8f100f5d5118ac8cde0fd544d9e15001`, Shared `d6c8334..a0879596e22f01acf938192d486f314a59e9f275`, Shared Python `fff308f..a687fb3cd3c4deff20395111665733677b69dc5b`.

**Date:** 2027-01-02

**Axis:** State, crash recovery and measurement integrity. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — one P3 finding.

---

## 0. Evidence base

Verified all four hashes before and after inspection. `gwz status` reported clean. Reviewed measurement disclosures, native diffs, complete Python controls and existing upgrade-test displacement conventions. No runtime tests rerun.

## Problem, requirement provenance, and scope

The approved implementation plan requires measuring rollover amplification and validating capped workers and crash controls. The reported 3,160 repeated puts for 80 inputs justify investigating prefix replay. Shared instrumentation and Shared Python controls stay within phase 0. No production format change is required.

## 1. Findings

### [P3-1] Baseline supervisor waits indefinitely

`transaction_baseline.py` lines 95–117 lack deadlines. A worker stalled during recovery leaves the polling supervisor running indefinitely without a failed result. Add a configurable deadline spanning startup and execution, terminate the worker on expiry and report failure. Verify with a deliberately blocked reader.

## 2. Invariant analysis

The start handshake precedes workload execution. Unexpected exit codes fail. Journal-only map recovery checks versions, placement, values and history twice. Optional native hooks preserve default behavior.

## 3. Risks and next action

Continue the remaining phase-zero measurements. Sampled peaks and the Windows commit limit cannot establish bounded resident memory.
