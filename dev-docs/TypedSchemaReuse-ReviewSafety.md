# Typed schema reuse — Safety-axis review

**Review object** · `dev-docs/TYPED_SCHEMA_REUSE_PROPOSAL.md` and `dev-docs/typed-schema-reuse/*` at `3022c38dbe654b14422c4363652f48b68f3d75bf`  
**Baseline** · Workspace `6e3f577918221867bc737cc1203179a56c04ccf0`  
**Date** · 2026-12-01  
**Axis** · Independent, adversarial, read-only safety review.

**Verdict: GO** for design B on `main`, targeting alpha. One P3 concerns the documented alternative.

## 0. Evidence base

`git rev-parse HEAD HEAD^` confirmed the tuple at entry and exit. The worktree was clean. I inspected both probes and traced the pinned Shared Py decoder (`core_provider.py`, lines 92–120 and 439–481), native payload construction (`native/core_provider.h`, lines 167–188 and 395–420), Core Py descriptors, and typed class resolution (`objects.py`, lines 143–171 and 456–515). `python -B dev-docs/typed-schema-reuse/summarize.py` reproduced median paired elapsed-time reductions of 40.50% for point reads and 43.91% for scans.

## Problem, requirement provenance, and scope

The operator requested a proposal, feasibility probe and independent review. The existing class table repeats hierarchy analysis before lookup. Facade-only reuse saved 20.01% and 22.59% on the fixture, supporting investigation of repeated provider conversion. The six-file change stays within documentation and scratch evidence. Product repositories are reference-only for this decision.

## 1. Findings

### [P3-1] Alternative A overstates its retention bound

Proposal lines 66–77 describe a bounded key. Its owner, the facade, caps field and layer counts but accepts arbitrarily long names. One eligible property with a long valid identifier suffices to retain a correspondingly large string (`probe.py`, lines 48–55). Describe the bound as one entry per class space with size dependent on input. Verify that wording against the single-property case. Design B separately caps name length.

## 2. Invariant analysis

Design B compares the complete eligible native capture and version before sharing a graph. Each row retains its own metadata. A reader holds one complete entry locally through comparison and use, so eviction cannot substitute another graph’s class. Staged and migration-aware captures take ordinary conversion. Reference readings preserve graph union, and providers lacking the private capability retain ordinary resolution. Current bindings and dirty-work checks remain downstream of class lookup.

## 3. Risks and next action

Qualify the integrated eligibility and provenance checks against the stated correctness matrix and performance gate. The recorded speedup covers committed scalar reads on the Windows fixture.
