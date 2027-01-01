# Phase 1 scratch primitives — STATE-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_SCRATCH.md` and isolated candidates at `cd71e2897152e2575773af8c56475fceaab0c738`, `main`, next alpha, no backport.

**Baseline:** Root `16514ab`, lock `c834ef2445df65e85c002af0cd2210728b5dd028`, Shared `2276294..3c7c2468d8a21a4c54ff36512376bedca6c767e3`, Files `2133dd1`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only state review. Parallel review excluded. Filed verbatim by the lane owner.

**Verdict: GO** — zero findings within the isolated checkpoint.

## 0. Evidence base

Verified tuple twice and clean workspace. Inspected Shared CMake changes, all three candidate headers and tests, Files temporary-file implementation and API. No runtime reruns.

## Problem, requirement provenance, and scope

The approved phase 1 requires bounded staging and admission. Existing Files callbacks support unnamed retained storage. Candidate-only changes avoid infrastructure expansion and preserve production semantics.

## 2. Invariant analysis

Link-count verification precedes payload writes. Immutable ranges retain storage independently. Partial append poisons the writer without advancing its readable frontier. Quota refusal during page replacement preserves the previous root. Splits preserve minimum occupancy, and the depth bound exceeds representable file capacity. Locked admission and move-only charges preserve recovery capacity through contention and unwinding.

## 3. Risks and next action

Proceed to integrated reservation, reclamation and fault testing. Temporary unlink provides no namespace durability barrier. Crash cleanup and process-wide accounting remain unqualified.
