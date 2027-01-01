# BEYOND_MEMORY_TRANSACTIONS_DESIGN — CONSISTENCY-AXIS REVIEW 2

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_DESIGN.md`, proposed at `fe2237d57b0a50d1361987dfd2d4d67926742f0c`, 2027-01-01. Target `main`, next alpha, no backport.

**Baseline:** All member SHAs pinned by `gwz.conf/gwz.lock.yml` blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`.

**Date:** 2027-01-01

**Axis:** Focused consistency re-review. Independent, adversarial, read-only. The parallel review contributes no evidence here. Filed verbatim by the lane owner.

**Verdict: GO** — All three original P2 findings closed. No new blocking findings.

---

## Prior-finding closure

| Finding | Disposition | Counterexample retraced |
| --- | --- | --- |
| P2-1 | Closed, lines 178–190 | Commit followed by abort or unfinished reuse gives unknown. Duplicate commits refuse with `journal_invalid`. Missing evidence remains unknown. |
| P2-2 | Closed, lines 148–157, 275 | Losing protected child change two leaves historical change one usable. Direct selection or extension requiring two refuses. Damage within one always refuses. |
| P2-3 | Closed, lines 265–298, 318–320 | Definite commit append failure retains uncached pending reads across fresh recovery and allocation. Writable locks release, stale writes refuse, and proven staging failure restores the start view. |

## Changed-range analysis

The added regression rows at 407–410 exercise the corrections. Read-only opening now follows SHR-56. Permanent mapping leaves remain charged across eviction and reuse. The 8,192 × 64 KiB allowance equals 512 MiB per table. MAP-19 supplies the lifetime requirement alongside MAP-18 registration. No new architectural root emerged.

## 0. Evidence base

Root and lock `git rev-parse` results and GWZ member HEAD checks matched at both endpoints. Read the remediation plan and complete design diff from `e4b3951`. Rechecked Shared `outcome.h` 91–121, `native_replay_plan.h` 333–351 and 459–470, Journal `reader.h` 265–284, CORE-143/149, SHR-56/99/100 and MAP-17–19.

## Problem, requirement provenance, and scope

The user requires atomic beyond-RAM writing and recovery. RC2’s 510,030 decision items exceeded 500,000. Raising limits leaves input-sized staging and replay. Separate commits violate atomicity. These documentary corrections preserve existing contracts without introducing infrastructure prerequisites or authorizing implementation.

## 2. Invariant analysis

Historical validation remains bounded by captured evidence. Stale read ownership survives recovery without retaining writer authority. Scratch never becomes durable authority.

## 3. Risks and next action

Proceed to measurement and failure qualification. Include abort followed by unfinished UUID reuse to confirm the latest Journal observation governs noncommit evidence. No runtime qualification was performed.
