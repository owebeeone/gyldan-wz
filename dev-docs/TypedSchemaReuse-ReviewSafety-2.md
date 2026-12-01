# Typed schema reuse — Safety-axis re-review

**Review object** · Proposal and scratch evidence at `5fb487a25f6d13a2e8b196b52627bded95aba80e`  
**Baseline** · First review at `3022c38dbe654b14422c4363652f48b68f3d75bf`  
**Date** · 2026-12-01  
**Axis** · Independent, read-only safety review.

**Verdict: GO** for the design B proposal targeting `main`, GyldanDB alpha. No open safety findings.

## Prior-finding closure table

| ID | Disposition | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P3-1 | Describe alternative A’s one-entry limit and input-dependent byte size. | I passed a single property with a 10,000-character identifier through `probe.witness`. The resulting key retained the complete original string, exactly as the revised proposal describes. | Closed |

## Changed-range analysis

The revision corrects alternative A’s retention claim, two rounded figures and the qualification instructions. It adds an untimed scratch diagnostic and review records. Design B’s admission, publication and fallback rules and both timing probes are unchanged.

## 0. Evidence base

`git rev-parse HEAD HEAD^` confirmed the reviewed tuple at entry and exit. The worktree was clean. I read the remediation plan and reran `check_paths.py` with the native extension matching the recorded SHA-256. All four provider/arm combinations returned 7 before assignment, 8 inside the transaction and 7 after rollback. Only the Shared Py candidate populated the memo. On each warm point and scan pass, conversion, hierarchy and property-fact call counts fell from 1,000, 5,000 and 6,000 to zero. `summarize.py` also reproduced the corrected figures.

## Problem, requirement provenance, and scope

The operator authorized a performance proposal, feasibility evidence and independent review. The changed files stay within that scope. The diagnostic exercises the existing reference provider through its ordinary fallback.

## 2. Invariant analysis

The corrected qualification requires a populated slot only for eligible Shared Py reads. Both providers run the same typed assignment and rollback, preserving a meaningful comparison of transaction visibility. The diagnostic uses temporary catalogs and process-local instrumentation.

## 3. Risks and next action

The rollback trace covers a scalar assignment. Staged schema edits, migration, eviction and overlapping supported operations remain cases for integrated qualification before a release performance claim.
