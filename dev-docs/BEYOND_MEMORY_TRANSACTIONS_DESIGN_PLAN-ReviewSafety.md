# Beyond-memory transactions design plan — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN.md`, draft at gyldan-wz `a49b51385b861cba80daee460269a02f02aaa58d`, `main`, next alpha.  
**Baseline:** Lock blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`. References read with `git show` and `git grep` at gyldan-journal `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` and gyldan-shared `d6c8334f1d5cb89e8a2c1fa7f5fe59dc26690d1d`.  
**Date:** 2027-01-01  
**Axis:** Atomic visibility, recovery, resource failure and upgrade safety. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — zero findings. Acceptance covers the investigation plan only.

---

## 0. Evidence base

`git rev-parse` confirmed both root and lock hashes before and after review. The GWZ member enumeration command failed, so reference reads used the committed lock revisions directly. Reviewed the complete draft, journal upgrade conversion matrix, Journal design’s durability and tail rules, `reader.h` pending accounting, Shared design lines 505–561 and its adapter and replay headers.

## Problem, requirement provenance, and scope

The operator requests one atomic Shared transaction exceeding RAM with bounded writing and recovery. The RC2 import requires at least 510,030 items against 500,000 allowed. Raising that allowance leaves Journal’s pending charges and Shared’s retained replay vectors. Splitting commits loses batch atomicity. The plan therefore reasonably compares alternative representations and disk-backed processing. Only the draft is in scope. Referenced components remain unchanged. Conversion follows repository policy if encoding changes. No infrastructure replacement is required.

## 2. Invariant analysis

A failed sync followed by cleanup cannot establish noncommit under §5 and Journal’s failure rules. A durable commit followed by disk exhaustion remains recoverable without scratch. Sections 2–5 require preserved reader snapshots, ownership-aware cleanup, validation across interleaved attempts and corruption diagnosis. The compatibility section requires source-preserving conversion and recovery from converted journals.

## 3. Risks and next action

Actual memory bounds and crash behavior remain unproven. Proceed to the planned design comparison, including constrained replay after loss of all scratch and a second restart after restoring disk space.
