# Private model restart — STATE-AXIS REVIEW

**Review object:** `a0e87a7595157cb70f5c55a480d5684db85ee06a`, main, next alpha.

**Baseline:** `c8b6864`, Shared `19a248c..ab866f6`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: GO** — no findings.

## 0. Evidence base

Verified tuple twice and clean workspace. Read RESTART.md, Shared diff, `transaction_restart_test.cpp:1–133`, `transaction_fresh.h:159–258,318–366` and Python isolation checks. Results reviewed as reported.

## Problem, requirement provenance, and scope

The approved restart investigation requires journal-only model recovery across publication boundaries. Extending the private crash harness supplies this evidence without production changes.

## 2. Invariant analysis

Both exits precede mapped publication. Precommit requires unfinished evidence and zero replay callbacks. Postcommit requires trusted durable end, exact decisions, ranks and terminal identity. Independent recovery processes reconstruct allocation, compare extents, activate and verify ready values. Digest checks detect journal mutation after scratch refusal and recovery.

## 3. Risks and next action

Accept fixed-schema restart. Keep general catalog recovery and power-loss behavior unqualified.
