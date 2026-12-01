# Typed schema reuse — Consistency-axis review

**Review object** `dev-docs/TYPED_SCHEMA_REUSE_PROPOSAL.md` and `dev-docs/typed-schema-reuse/*` at `3022c38dbe654b14422c4363652f48b68f3d75bf`.  
**Baseline** `6e3f577918221867bc737cc1203179a56c04ccf0`.  
**Date** 2026-12-01. Independent, peer-blind, read-only review.

**Verdict: NO-GO.** One P2 blocks acceptance. Two P3 findings are nonblocking. I pre-commit to GO once P2-1 closes.

## 0. Evidence base

The checkout was clean at entry and exit. Final `git rev-parse HEAD 'HEAD^'` matched the opening tuple. I read both probes, checked both JSONL files, reran `summarize.py`, and traced the proposal’s pinned `objects.py`, `generation.py`, `core_provider.py`, and Core Py descriptors using `git show`.

## Problem, requirement provenance, and scope

The operator authorized a proposal, feasibility probe and independent review for roughly 40% faster warm typed reads. The six changed files are design and scratch evidence. The localized facade alternative achieved 20.01% on points and 22.59% on scans. That supports investigating provider conversion as well. Product repositories remain reference inputs. The proposed implementation target is `main`, alpha.

## 1. Findings

### [P2-1] The correctness gate requires an unavailable hit

Proposal lines 24 and 81 require an optional provider capability and instruct testers to prime a hit on both providers. The ordinary reference provider cannot produce a design B hit. Warming it repeatedly still selects fallback. The qualification plan owns this conflict. Literal execution either stalls or requires an unauthorized reference-provider change. Specify hit priming on eligible Shared Py captures and ordinary warmup on fallback paths. Close by tracing one public transition on each provider with an attainable precondition and the same observable comparison.

### [P3-1] Two reported numbers disagree with the analysis

Line 7 reports 50.29 ms and 41.28%. The analysis produces 50.2847 ms and 41.2748283%. Correct the table to 50.28 ms and 41.27%, then compare its displayed precision against `summarize.py`.

### [P3-2] Alternative A bounds entry count but claims bounded retention

Lines 66–77 allow an arbitrarily long concept name alongside a short Python alias. The witness retains both strings even when class generation uses only the alias. Qualify the retention claim or specify length limits. Check the wording against that example.

## 2. Invariant analysis

The pinned call graph accounts for five hierarchy evaluations and six property-facts evaluations per baseline row. Design B’s paired medians reproduce at 40.50% and 43.91%. All recorded fetch deltas are zero.

## 3. Risks and next action

Design B’s median scan gain differs by arm order, 43.33% versus 45.23%. Both clear the proposed 35% floor on this fixture. Correct the provider-specific qualification preconditions and return the revised proposal for closure.
