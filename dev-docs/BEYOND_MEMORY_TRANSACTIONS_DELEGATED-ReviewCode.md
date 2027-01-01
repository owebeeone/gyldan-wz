# BEYOND_MEMORY_TRANSACTIONS_DELEGATED — CODE-AXIS REVIEW

**Review object:** `fc3c0cddbfbdd838aeff4724030ce12fb6394f61`, `main`, next alpha, no backport.

**Baseline:** `aa00ca6`, lock `3ce6e5b9f00322783e90bf007b8fa3a83ea4e028`, Shared `56ad6b1`, Object Table `62a37fa`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only code review. Filed verbatim by lane owner.

**Verdict: NO-GO** — One P2. I pre-commit to GO on resolution of P2-1 as specified.

## 0. Evidence base

Verified tuple at both endpoints. Inspected member diffs, Object Table references, Store API line 244 and lease implementations through Git.

## Problem, requirement provenance, and scope

Measured registry growth justifies delegated authority. The experiment must preserve lease validation while reducing retention.

## 1. Findings

### [P2-1] Moved lease dereferences an empty epoch

`table_store.h` 284–310. Move a delegated byte or typed write lease, then invoke the source lease. Implicit movement empties `epoch_` while the variant retains its token alternative. Validation dereferences null before rejecting access. Guard empty epochs with `InvalidReference`. Test both moved sources, destination usability and subsequent abandonment.

## 2. Invariant analysis

Runtime fixed-reference moves preserve creation origins. Default configuration remains unchanged.

## 3. Risks and next action

Correct lease movement handling before extending qualification.
