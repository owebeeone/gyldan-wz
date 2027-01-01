# BEYOND_MEMORY_TRANSACTIONS_STREAM — CODE-AXIS REVIEW

**Review object:** `5915db7fc7a046906c899676c93366d4dcecc583`, lock `8ee8ada1f5b36e064ca54c6df4bc191b1890dd5f`, main, next alpha, proposed RC3, no backport.
**Baseline:** Root `b6181de`, Journal `b2d6e4c..6394310`, Core `c697440..055f474`, Engine `e4c8fb4..7ba885f`, Shared `266c27b..aa6f6ef`.
**Date:** 2027-01-02
**Axis:** Independent, adversarial, read-only Code review. Filed verbatim by lane owner.

**Verdict: NO-GO** — One P2. I pre-commit to GO upon its specified closure.

## 0. Evidence base

Verified tuple twice. Inspected STREAM.md, four Git diffs, replay application and scheduling. No runtime execution.

## Problem, requirement provenance, and scope

Approved recovery work requires reducing retained superseded payloads while preserving validated application. All four components directly support that outcome.

## 1. Findings

### [P2-1] Moved replay plans reach application

Engine `replay.h:330–334` exposes unchecked `ReplayEffects` state. Move a lifecycle plan, then call `opening()` or `apply()` on its source. Empty-vector `front()` is undefined behavior, and preparation can precede failure. Guard all observers and application with `no_provider`. Extend `replay_test.cpp:880–885` to verify zero preparations and retained-plan usability.

## 2. Invariant analysis

CRC, ordinal, creation and final-write checks otherwise align.

## 3. Risks and next action

Correct ownership before acceptance.
