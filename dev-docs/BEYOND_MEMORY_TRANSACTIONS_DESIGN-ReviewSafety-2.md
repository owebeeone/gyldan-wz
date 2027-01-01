# Streaming atomic transactions larger than RAM — SAFETY-AXIS REVIEW 2

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_DESIGN.md` at gyldan-wz `fe2237d57b0a50d1361987dfd2d4d67926742f0c`, proposed design for `main`, next alpha, no backport.

**Baseline:** Prior revision `e4b3951baa236f33db14e0441566404c194cbf17`. Unchanged lock blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`. Mapped `f5ef253`, Shared `d6c8334`.

**Date:** 2027-01-01

**Axis:** Focused safety re-verdict. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — one prior P3 closed. No new findings.

---

## Prior-finding closure

| Finding | Disposition | Verification |
|---|---|---|
| P3-1 | Closed | Lines 340–344 charge all 8,192 permanent 64 KiB leaves, owner nodes and top array once per table. Eviction releases no credit. The regression matrix exercises distinct-window reuse and same-process recovery under a fixed cap. |

## Changed-range analysis

Repeated mapping across 32 GiB windows can exhaust the address table without exceeding its newly reserved baseline. Fresh recovery in the same process inherits that allowance. New processes independently reserve it.

The revised historical dependency boundaries prevent unrelated tail damage from invalidating an intact required prefix. Direct selection retains full validation. Outcome lookup distinguishes contradictory reuse from proven noncommit. Stale read ownership survives writable lease release and fresh recovery, while proven staging failure invalidates tentative effects. No new architectural root or safety regression identified.

## 0. Evidence base

Verified root and lock hashes before and after review. Read the remediation plan and complete design diff using `git show` and `git diff`. Rechecked Mapped `address_table.h` lines 23–52, Shared `outcome.h`, SHR-56 and SHR-100.

## Problem, requirement provenance, and scope

The requested atomic beyond-RAM transaction must remain bounded through recovery. The RC2 decision overflow demonstrates why decoder enlargement alone is insufficient. MAP-18 establishes permanent metadata ownership. The conservative allowance is a design choice addressing that obligation. All corrections remain documentary and preserve existing component responsibilities.

## 2. Invariant analysis

Eviction cannot manufacture memory headroom. Uncertain outcomes cannot become false rollback. Recovery cannot revoke retained stale reads through candidate reuse.

## 3. Risks and next action

Proceed to measurement. The conservative 512 MiB leaf allowance may raise the minimum supported process budget and warrants explicit qualification on constrained hardware.
