# BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN.md`, draft at `a49b51385b861cba80daee460269a02f02aaa58d`, 2027-01-01. Target `main`, next alpha, no backport.  
**Baseline:** All member SHAs in `gwz.conf/gwz.lock.yml` blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`.  
**Date:** 2027-01-01  
**Axis:** Consistency with controlling contracts and internal evidence requirements. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — No findings.

---

## 0. Evidence base

`git rev-parse` and `gwz --target '@all' forall -- git rev-parse HEAD` confirmed the tuple before and after review. Read the draft lines 1–192 and release policy via `git show`. Checked bulk-write history and upgrade acceptance sections. Inspected member sources using `git show` and `git grep`, including Core `record_codec.h` 27–53 and `records.taut.py` 37, Journal `DESIGN.md` 139 and 347–366, `types.h` 158–183, and Shared `native_store_test.cpp` 783–817.

## Problem, requirement provenance, and scope

The user requests a design plan for one atomic Shared transaction exceeding RAM with bounded writing and recovery despite crashes or disk exhaustion. The reported RC2 import yields 17,001 × 6 × 5 = 510,030 minimum decision items, exceeding Core’s 500,000 default. Splitting commits sacrifices atomicity. Raising that limit leaves Journal’s pending charges and Engine’s operation vector (`transaction.h` 84) intact. Only the draft is authorized for change. The plan proposes no infrastructure prerequisite or binding API change.

## 2. Invariant analysis

Journal’s 64 MiB payload, 2 GiB pending allowance and 64-byte record charge concern separate boundaries. Shared checks admission (`journal_adapter.h` 224) and retains decoded records (`native_replay.h` 107–122). The scale experiment addresses both phases. The failure matrix distinguishes uncertain durability from failed publication. Conversion requirements preserve shipped journal history and agree with release policy. No existing clause is superseded.

## 3. Risks and next action

The RC2 observations were not independently rerun. Proceed to design comparison using the proposed constrained recovery and failure experiments.
