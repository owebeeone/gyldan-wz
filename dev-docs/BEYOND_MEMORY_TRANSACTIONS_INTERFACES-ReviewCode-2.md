# BEYOND_MEMORY_TRANSACTIONS_INTERFACES — CODE-AXIS REVIEW 2

**Review object:** `bec230ecc7d7b774f1cac56bb227d2ba535aed7e`, lock `880116eec0067dcb950321a1c2a489d81916a773`, main, next alpha, proposed RC3, no backport.
**Baseline:** Root `23624ed`, Engine `0ee08dc..3e3609a`, Core unchanged at `96e0f01`.
**Date:** 2027-01-02
**Axis:** Independent, adversarial, read-only Code re-review.

**Verdict: GO** — All prior findings closed.

| Finding | Closure |
|---|---|
| P2-1 | Materialization preserves revision. Two ordinary operations advance it twice. |
| P2-2 | Metadata staging exceptions and terminal I/O results have distinct contracts and tests. |
| P3-1 | Weak reference expires before effects cursor advances. |

## Changed range

Engine contract comments, focused fixtures and interface documentation. No signature changes or new architectural dependencies.

## 0. Evidence base

Verified tuple twice. Inspected RemPlan, Git diffs, `transaction.h:458–464` and publication fixture. Windows and WSL passes reported separately.

## Problem, requirement provenance, and scope

The corrections align parallel implementation contracts with existing transaction semantics and CORE-143/149.

## 2. Invariant analysis

All injected failures prevent publication. Confirmed durability permits ordered publication and installation. Cursor ownership survives source destruction.

## 3. Risks and next action

Accept the interface freeze and pause. Production behavior remains unqualified.
