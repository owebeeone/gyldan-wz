# Mapping windows — STATE-AXIS REVIEW 2

**Review object:** `66172268589090d07c786011107e9660d6756b07`, main, alpha.

**Baseline:** `894d6468`, revised lock `ced8f4a62c2f8680a790d2c6ef3112c2e560e8ec`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review.

**Verdict: GO**

## Prior-finding closure

| Finding | Verification |
|---|---|
| P2-1 | Closed. Both origin operations use the pinned handle during concurrent reattachment. |

## Changed-range analysis

Mapped `20869bd..ffbd4be` changes checkpoint I/O and regression coverage. No new architectural root.

## 0. Evidence base

Verified tuple twice. Inspected lock diff, remediation plan, `segment_files.h:1487–1529` and `failure_test.cpp:408–447`. Reported 107 passes, independently unrun.

## Problem, requirement provenance, and scope

MAP-5 requires safe concurrent attachment. Local pinning avoids serializing disk I/O.

## 2. Invariant analysis

Coordinated remapping cannot replace the pinned handle. Publication and sealing retain their ordering.

## 3. Risks and next action

Accept this checkpoint. Production streaming remains unqualified.
