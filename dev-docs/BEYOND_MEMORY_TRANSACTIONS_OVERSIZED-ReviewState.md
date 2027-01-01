# Oversized journal restart — STATE-AXIS REVIEW

**Review object:** `5da47db622fb35ed30f6dcaf58c25e41ce96bd3f`, main, next alpha.

**Baseline:** `b7217c8`, Shared `725f405..a2ecdeb`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: GO** — no findings.

## 0. Evidence base

Verified tuple twice and clean workspace. Read OVERSIZED.md, Shared diff, `transaction_ranges_crash.py`, `transaction_ranges_test.cpp:134–336` and pending-limit references. Scale results excluded.

## Problem, requirement provenance, and scope

The approved plan requires restart evidence beyond physical memory. Extending the private crash harness preserves production limits and formats. No external changes required.

## 2. Invariant analysis

Precommit requires surviving unfinished data and empty replay. Postcommit requires a trusted terminal checkpoint, ordered payloads, decisions and exactly one commit. Scratch refusal precedes two isolated verification processes. Digest checks detect journal mutation.

## 3. Risks and next action

Accept the harness. Evaluate scale results separately. Process exit establishes neither power-loss safety nor full model recovery.
