# Delegated fixed leases — STATE-AXIS REVIEW

**Review object:** `BEYOND_MEMORY_TRANSACTIONS_DELEGATED.md` and candidates at `fc3c0cddbfbdd838aeff4724030ce12fb6394f61`, `main`, next alpha, no backport.

**Baseline:** `aa00ca6`, lock `3ce6e5b9f00322783e90bf007b8fa3a83ea4e028`, Shared `059df49..56ad6b1`, Object Table `1fb4f93..62a37fa`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only state review. Parallel review excluded. Filed verbatim by lane owner.

**Verdict: NO-GO** — one P2. I pre-commit to GO upon verified closure.

## 0. Evidence base

Verified tuple twice and clean workspace. Reviewed member diffs, Store leases, GenerationStore authority and Object Table references. No runtime reruns.

## Problem, requirement provenance, and scope

Measured registration growth justifies testing provider delegation. The isolated candidate must preserve lease invalidation while reducing allocation retention.

## 1. Findings

### [P2-1] Moved lease dereferences an empty epoch

`table_store.h:300–307` dereferences `epoch_` without checking ownership. Move a delegated byte or typed write lease, abandon its transaction, then invoke the source lease. Its variant retains the token alternative while the moved shared pointer is empty. Validation can crash instead of rejecting stale access. Reject absent epochs before dereference. Test both lease families after move and abandonment.

## 2. Invariant analysis

Fixed-reference provenance survives coordinate moves. Ordinary expired leases reject access.

## 3. Risks and next action

Correct lease validation before accepting this checkpoint.
