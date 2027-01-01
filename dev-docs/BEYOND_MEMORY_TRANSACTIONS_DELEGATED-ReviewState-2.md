# Delegated leases — STATE-AXIS REVIEW 2

**Review object:** `9842cc7f2f946b5eea22b93f093c799d64ec813d`, `main`, next alpha, no backport.

**Baseline:** `fc3c0cd`, lock `95e564eaa946dfff14ed899b9c966d356604d957`, Shared `cfd12a9`, Object Table `653bb4d`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only. Parallel review excluded.

**Verdict: GO** — both P2-1 findings closed.

## Prior-finding closure

| Finding | Verification |
|---|---|
| State and Code P2-1 | Missing epochs now reject before authority access. Both moved destinations work initially. Both sources reject immediately. All four reject after abandonment. |

## Changed-range analysis

Common validation preserves provider checks. No new architectural root.

## 0. Evidence base

Verified tuple twice and clean workspace. Inspected remediation, both diffs and reported regression results.

## Problem, requirement provenance, and scope

The localized guard preserves required lease invalidation without expanding delegation.

## 2. Invariant analysis

Moved leases cannot dereference absent epochs.

## 3. Risks and next action

Accept this checkpoint. Production qualification remains open.
