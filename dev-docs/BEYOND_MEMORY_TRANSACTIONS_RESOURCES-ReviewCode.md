# BEYOND_MEMORY_TRANSACTIONS_RESOURCES — CODE-AXIS REVIEW

**Review object:** Phase 0, `251451c288f1aabccdab45efff0f3e7522279b38`, `main`, next alpha, no backport.

**Baseline:** `0e627c0`, lock `8d484239e61260aa31b3a6e2d4890cb44a737181`. Mapped `aee6f4f`, Shared `2276294`, Shared Python `42cb579`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only code review. No reliance on parallel findings. Filed verbatim by lane owner.

**Verdict: GO** — Two P3 findings.

## 0. Evidence base

Verified tuple before and after. Inspected all three member diffs and `RESOURCES.md` through Git. No runtime execution authorized.

## Problem, requirement provenance, and scope

Approved phase-zero characterization requires physical resource and contention evidence. Existing retry counts cannot establish mapping or disk peaks. Instrumentation stays within authorized members.

## 1. Findings

### [P3-1] Probe ignores deadline

`transaction_baseline.py` 195–200, 260 drops `--timeout`. A blocked cap probe waits 300 seconds despite `--timeout 2`. Forward the argument and verify both probe workers receive it.

### [P3-2] Acquisition includes rollback

`test_transaction_recovery.py` 84–85 measures through rollback. Slow rollback inflates reported acquisition. Capture elapsed time immediately after begin and verify delayed rollback leaves acquisition unchanged.

## 2. Invariant analysis

Optional allocation hooks preserve default behavior. Mapping ownership and sampled disk limitations match documentation.

## 3. Risks and next action

Correct both measurements before candidate comparisons.
