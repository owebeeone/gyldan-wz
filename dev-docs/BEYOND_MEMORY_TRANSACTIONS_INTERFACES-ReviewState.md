# Transaction interfaces — STATE-AXIS REVIEW

**Review object:** `23624edb220b4621fe6ff8ca0a86422f675dc12a`, main, next alpha, proposed RC3.

**Baseline:** `e990b1a`, Core `055f474..96e0f01`, Engine `03090ea..0ee08dc`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: NO-GO** — one P2. I pre-commit to GO upon verified closure.

## 0. Evidence base

Verified tuple twice and clean workspace. Read INTERFACES.md, both diffs, approved design, implementation plan, Engine `transaction.h:455–470` and `transaction_test.cpp:337–374`. Focused passes reported.

## Problem, requirement provenance, and scope

The requested interface freeze enables independent implementation. Existing transaction semantics govern revision identity. No production changes are necessary.

## 1. Findings

### [P2-1] Revision contract changes logical identity

Engine `transaction_workspace.h:37–42` counts accepted calls. Existing Engine counts ordinary operations and excludes materialization. A successful three-operation migration materialization must preserve revision zero. A subsequent ordinary two-operation call advances it to two. Independent implementations following the proposed contract can invalidate captured views incorrectly.

Specify existing revision semantics and test both transitions alongside physical operation counts.

## 2. Invariant analysis

Generation ownership, partial-stage poisoning, opaque capture boundaries and confirmed-durability publication are otherwise coherent. Unknown outcomes prohibit rollback.

## 3. Risks and next action

Correct the revision contract before freezing interfaces. Pause implementation.
