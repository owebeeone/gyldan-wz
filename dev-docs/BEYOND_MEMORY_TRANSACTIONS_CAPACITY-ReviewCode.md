# BEYOND_MEMORY_TRANSACTIONS_CAPACITY — CODE-AXIS REVIEW

**Review object:** `bf89fd7df6dca1e8654870d1c3c19cb8db1c0885`, `main`, next alpha, no backport.

**Baseline:** Workspace `2a74190`, lock `3cd2c44b805bcf8a47efa1f52d512416c996081e`, Shared `773931b..1a5f442`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only code review. Filed verbatim by lane owner.

**Verdict: GO** — One P3 finding.

## 0. Evidence base

Verified tuple at both endpoints. Inspected capacity documentation, complete Shared diff, Engine `storage.h` and Mapped segment preparation through Git.

## Problem, requirement provenance, and scope

Measured quadratic rollover retries justify evaluating advance preparation. The isolated test uses existing storage and changes no production path.

## 1. Findings

### [P3-1] Missing intern identities compare equal

`transaction_capacity_test.cpp` 190–191 compares optional lookups. If both published readers lose `"stable"`, equality succeeds despite the claimed identity verification. Require both results present and equal to the corresponding writer-issued ID. Test omitted or missing publication.

## 2. Invariant analysis

Only the shadow creates segments synchronously. Candidate comparison precedes boundary counting. Divergence preserves the original checkpoint and retained views.

## 3. Risks and next action

Strengthen intern verification before expanding the experiment.
