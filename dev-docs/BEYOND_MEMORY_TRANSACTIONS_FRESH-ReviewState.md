# Fresh scalar measurement — STATE-AXIS REVIEW

**Review object:** `BEYOND_MEMORY_TRANSACTIONS_FRESH.md` and fixture at `2f8bd3116e29eebed8b1cad497aff3124170c277`, `main`, next alpha, no backport.

**Baseline:** `88ad2d2`, lock `0bf436973f70bd3b4f3c9b71fe162a04b5f3ef32`, Shared `02c5d78..059df49`, Object Table `bfb89f2..1fb4f93`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only state review. Parallel review excluded. Filed verbatim by lane owner.

**Verdict: GO** — zero measurement-package findings. **Memory gate failed. Activation remains blocked.**

## 0. Evidence base

Verified tuple twice and clean workspace. Reviewed both member diffs, allocation registration, address-index storage and measurement disclosures. No runtime reruns.

## Problem, requirement provenance, and scope

The approved plan requires bounded physical application and recovery. The failed 512 MiB experiment and retained registry measurements justify localized instrumentation. Batching reduces measured consumption while retaining input-proportional state.

## 2. Invariant analysis

Physical comparison precedes journal commit. Recovery derives capacity independently and checks decision coverage, creation order, values, stamps and matching extents. The failed run supplies no publication evidence.

## 3. Risks and next action

Address registry growth while preserving lease and stale-reference protections. Repeat both layouts under fixed budgets before reconsidering activation.
