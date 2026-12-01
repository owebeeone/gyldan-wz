# Typed schema reuse — Consistency-axis re-review

**Verdict: GO for the design and feasibility evidence.** All three prior findings closed. No new P0–P3 findings.

**Review object** `dev-docs/TYPED_SCHEMA_REUSE_PROPOSAL.md` and its scratch evidence at `5fb487a25f6d13a2e8b196b52627bded95aba80e`.  
**Prior revision** `3022c38dbe654b14422c4363652f48b68f3d75bf`.  
**Date and axis** 2026-12-01. Independent, read-only Consistency re-review.

## Prior-finding closure table

| ID | Disposition | Verification on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Assign each provider an attainable warmup precondition. | Public typed reads and assignment returned 7 before the transaction, 8 during it and 7 after rollback on both providers in both arms. Only the Shared Py candidate populated the optimization slot. | Closed |
| P3-1 | Correct the design B point row. | Recalculation from both JSONL files reproduced all four displayed rows. The disputed median and upper endpoint round to 50.28 ms and 41.27%. | Closed |
| P3-2 | Distinguish entry count from retained bytes in alternative A. | `probe.py` lines 54–55 retain the full concept name alongside its alias and the full property name. Proposal line 77 now describes both cases accurately. | Closed |

## Changed-range analysis

The revision corrects the proposal, adds an untimed diagnostic and records the first review and remediation plan. The timing probes, raw measurements and product sources are unchanged.

## 0. Evidence base

`check_paths.py` and `summarize.py` both exited successfully. `git rev-parse HEAD` matched the review object before and after inspection. The checkout was clean at both checks.

## Problem, requirement provenance, and scope

The operator requested a proposal, feasibility probe and independent design review targeting `main`, alpha. The revised fallback procedure exercises the existing reference provider. It requires no reference-provider changes.

## 2. Invariant analysis

Each baseline 1,000-row point or scan pass made 1,000 descriptor conversions, 5,000 hierarchy evaluations and 6,000 property-facts evaluations. Each warmed design B pass made zero calls to those functions and returned the expected ordered values.

## 3. Risks and next action

The measured 40.50% point and 43.91% scan reductions apply to the two-field Windows Release fixture. Production performance remains an integrated qualification result to establish after implementation.
