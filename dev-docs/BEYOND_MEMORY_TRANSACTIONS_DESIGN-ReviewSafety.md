# Streaming atomic transactions larger than RAM — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_DESIGN.md` at gyldan-wz `e4b3951baa236f33db14e0441566404c194cbf17`, proposed design for `main`, next alpha, no backport.

**Baseline:** Lock blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`. Pinned sources read using `git show` and `git grep` at Journal `6ba51a0`, Shared `d6c8334`, Engine `f4b50e2`, Core `42a9590` and Mapped `f5ef253`.

**Date:** 2027-01-01

**Axis:** Atomicity, resource exhaustion, recovery and upgrade safety. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — one P3 finding. Architectural evaluation may proceed.

---

## 0. Evidence base

`git rev-parse` confirmed both hashes before and after review. Read the complete design, accepted plan requirements, Journal API and JRN-72, Shared publication and recovery rules, Engine operation numbering, Core commit schema and Mapped capacity and address registration contracts.

## Problem, requirement provenance, and scope

The operator requires one atomic transaction beyond RAM and bounded recovery. RC2’s 510,030 decision items exceed the 500,000-item limit. A bitmap alone leaves creation arrays, replay vectors and pending admission limits. Splitting commits violates atomic visibility. Disk-backed indexing, bounded publication and conversion therefore address demonstrated constraints. Only the proposal is editable. Referenced implementations remain unchanged. Journal conversion follows repository policy.

## 1. Findings

### [P3-1] Mapping eviction leaves process-lifetime address metadata charged

Lines 229–233 and 279–290 budget mappings and pins without explicitly accounting for Mapped’s permanent address-table leaves (`address_table.h` lines 23–52, MAP-18). Repeatedly map and evict segments in distinct 32 GiB address windows. Each newly occupied window retains 64 KiB after eviction, reaching 512 MiB across the table on 64-bit builds. Windows charges committed leaves. An admission estimate based solely on active mappings can overstate remaining capacity. Include the worst-case charge in baseline or account for permanent growth on registration. Test repeated distinct-window placement under a fixed cap through recovery.

## 2. Invariant analysis

Partial staging poisons the attempt. Unknown sync outcomes require authoritative resolution. Resource refusal cannot authorize tail repair. Durable unpublished work survives scratch loss. Pinned generations preserve old views. Conversion preserves the source and distinguishes interrupted destinations.

## 3. Risks and next action

Proceed to controlled measurement, including address-table churn, constrained journal-only replay and repeated restarts after disk exhaustion. No implementation qualification is implied.
