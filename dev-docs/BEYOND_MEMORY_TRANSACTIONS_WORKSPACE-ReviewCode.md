# BEYOND_MEMORY_TRANSACTIONS_WORKSPACE — CODE-AXIS REVIEW

**Review object:** Phase-one candidate at `0dc851bb83d708407a9977b5909a81282e73e28e`, `main`, next alpha, no backport.

**Baseline:** `2c15f0f`, lock `24b682529d0c4b776bb61f42652c62744d56b722`, Shared `3c7c246..09f5285`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only code review. No reliance on parallel findings. Filed verbatim by lane owner.

**Verdict: NO-GO** — One P2. I pre-commit to GO on resolution of P2-1 as specified.

## 0. Evidence base

Verified tuple at both endpoints. Inspected Shared diff, workspace documentation, scratch ownership and Core preflight through Git.

## Problem, requirement provenance, and scope

Approved phase-one integration requires bounded staging and aggregate reservations. Shared test candidates address these requirements without production changes.

## 1. Findings

### [P2-1] Lookup can release file charges prematurely

`transaction_workspace.h` 115–138 and `transaction_scratch.h` 58–88. Destroy the writer, then move the last snapshot into a callback-local variable during the first chunk of a multiwindow lookup. Its destruction refunds generation charges while the local range still owns and reads the file. Another workspace can exceed aggregate capacity. Pin `owner_` locally throughout lookup. Test that replacement admission fails until traversal returns.

## 2. Invariant analysis

Merge publishes completed roots only. Suppressed sink failures prevent installation. Structural screening follows Core refusal ordering.

## 3. Risks and next action

Correct lookup ownership and repeat the reservation regression.
