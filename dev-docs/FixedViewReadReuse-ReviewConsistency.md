# Fixed-view typed read reuse — Consistency-AXIS REVIEW

**Review object:** `dev-docs/FixedViewReadReuse-Proposal.md`, DRAFT at `6083601c5dd7975db21bc1f28cc68a85eb136de1`  
**Baseline:** Root `c91d0c1e4b154ab6400c42fbd350fcb4606780f9`, lock blob `4526e03fbfdab81a60438ac67049f1ce3ab9485e`. Pinned sources read with `git show`: Python `5ee434b30c9946c109809b13dd773449c21fb2a7`, Shared Py `43b83528c210bd3f3b5d2256d94ac034d1219e03`, Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7`, Engine `102cbf696398a18cac8a94033fef758d04ee88bb`.  
**Date:** 2026-12-01  
**Axis:** Consistency against the pinned facade, provider and evidence. Independent, adversarial, read-only.

**Verdict: GO** — three P3 findings.

## 0. Evidence base

The docs checkout was clean and the root and four member HEADs matched at both boundaries. Read the proposal, probe sources and recorded results. `python -B dev-docs/fixed-view-read-reuse/summarize.py` reproduced the figures, extension hash, zero fetch delta and model-operation counts.

## Problem, requirement provenance, and scope

The operator requested a speed probe that preserves semantics and avoids following unused references. Warm reads repeat native token validation and transaction polls. Scoped reuse with ordinary fallback addresses those costs through the existing provider boundary. This review authorizes a design decision for `main`, GyldanDB alpha. The proposal and scratch evidence are the editable scope. Member code serves as the reference contract.

## 1. Findings

### [P3-1] Scan timing includes an extra poll omission

Proposal lines 15 and 28. `query.py:413–436` polls before opening a cursor. The scratch `_sync_transaction` hook suppresses that call alongside the post-success polls. The reported 3,003 removals accurately describe scratch behavior. Identify the pre-query omission as experimental and verify a production scan retains that poll.

### [P3-2] Reference qualification misses native traversal

Proposal lines 19 and 34 and `reference_laziness.py:32–60`. The probe counts bridge `reading` calls and retained wrappers. A native prewalk during admission could leave both counts unchanged. Trace target-instance lookups from admission onward and assert zero for scalar passes and one per explicitly accessed edge, allowing schema concept lookups.

### [P3-3] Provenance qualification can pass on token checks alone

Proposal lines 13 and 32 and `qualify.py:97–108`. The injected reading has a stale token. Add a matching-token counterfeit and a genuine same-selector reading from another session. Assert zero scoped hits for each and a hit for the genuine same-owner control.

## 2. Invariant analysis

`Query.__iter__` captures membership at iteration start and wraps rows through the class’s owner. The proposal preserves that path, including live field visibility. It also preserves class selection, schema acceptance and decoding in `objects.py:730–746`. Probe counts exclude retained session checks, and the production guard must preserve close and fork ordering.

## 3. Risks and next action

Carry the three corrections into implementation qualification. The speed figures apply to the warm Windows scratch fixture.
