# BEYOND_MEMORY_TRANSACTIONS_DESIGN — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_DESIGN.md`, proposed at `e4b3951baa236f33db14e0441566404c194cbf17`, 2027-01-01. Target `main`, next alpha, no backport.

**Baseline:** All member SHAs in lock blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`, also verified at cited `0df2c17`.

**Date:** 2027-01-01

**Axis:** Contract and internal consistency. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P2 findings. I pre-commit to GO on a revision that resolves P2-1 through P2-3 as specified.

---

## 0. Evidence base

`git rev-parse` and GWZ member HEAD checks matched before and after review. Read design lines 1–376, accepted plan, upgrade policy and member sources via `git show` and `git grep`. Checked JRN-24/46/72, MAP-20, CORE-140–143, SHR-56/99/100 and the paths below.

## Problem, requirement provenance, and scope

The user requires one atomic beyond-RAM Shared transaction with bounded writing and recovery. RC2’s 510,030 decision items exceed 500,000. Raising that limit leaves pending charges and replay vectors. Splitting commits breaks atomicity. Only design changes are authorized. No infrastructure prerequisite emerged.

## 1. Findings

### [P2-1] Shared outcome lookup cannot use latest-match alone

Lines 163–166 conflate generic Journal lookup with Shared evidence. Commit A, reuse its UUID, then abort. Latest-match gives abort despite committed evidence. Preserve `shared/outcome.h` 91–121 under SHR-99. Test this sequence for unknown and duplicate commits for `journal_invalid`.

### [P2-2] Historical dependency cuts lack protection

Lines 145–166, 250–252 require damage checks without distinguishing dependency-only prefixes. A parent needs child change one. Loss of protected child change two must permit historical replay while direct child selection refuses. Specify per-source cuts before validation and extension within the captured span. Retain `native_replay_plan_test.cpp` 564–619, including required-prefix damage refusal.

### [P2-3] Definite commit I/O failure lacks stale ownership

Lines 239–243, 265–272 reserve stale handling for uncertainty. CORE-143 and SHR-100 also cover definite commit I/O failure. Preserve readable pending roots and base ownership while releasing writable locks. Inject a definite append failure, recover separately, then read previously uncached pending properties and reject stale writes.

## 2. Invariant analysis

Bitmap arithmetic, segment capacity, pending charge separation and conversion obligations hold.

## 3. Risks and next action

Revise these three transitions before measurement. No runtime results were required.
