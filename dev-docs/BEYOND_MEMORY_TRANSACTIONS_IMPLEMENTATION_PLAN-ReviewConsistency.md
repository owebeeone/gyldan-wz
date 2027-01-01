# BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md`, proposed at `30564a6ed79c906c43b739ba83a0199e63e8c917`, 2027-01-01. Target `main`, next alpha, no backport.

**Baseline:** All member SHAs pinned by lock blob `1a012fb9f4458b5aeafb128d427c69ad2900a4d8`.

**Date:** 2027-01-01

**Axis:** Consistency with accepted design, contracts and qualification requirements. Independent, adversarial, read-only. The parallel review contributes no evidence here. Filed verbatim by the lane owner.

**Verdict: GO** — One nonblocking P3 finding.

---

## 0. Evidence base

Root and lock `git rev-parse` and GWZ member HEAD checks matched at both endpoints. Read implementation plan lines 1–225 and both controlling verdicts via `git show`. Verified the design blob matches `fe2237d`. Checked Journal, Core, Engine and Shared test registrations and Shared Python’s `tests/test_journal_upgrade.py` via member `git grep`.

## Problem, requirement provenance, and scope

The user requests phased implementation planning, testing and independent review before publication and implementation. RC2’s decision overflow motivates the regression case. Raising decoder allowances leaves input-sized staging and replay, while visible batches violate atomicity. The proposed storage, journal, recovery and binding work follows demonstrated ownership. Only the plan is editable here. No unsupported infrastructure prerequisite emerged.

## 1. Findings

### [P3-1] Fresh catalogs obscure the repeat-import test

Lines 207–208 specify two fresh-catalog runs. Design line 402 and accepted design plan line 152 require reopening and repeating the import. Two successful independent imports can miss duplicate handling or partial writes against existing records. The qualification owner should explicitly import, close, reopen and repeat against the same catalog. Compare the repeat outcome, version count and values with expected importer semantics. Keep fresh-catalog repetitions separate. The controlling experiments remain incorporated by line 6.

## 2. Invariant analysis

Admission precedes parallel development. Integration joins physical application, live semantics and replay before activation. Conversion, source preservation, restart qualification and documentation precede release. Permanent mapping charges and smaller recovery budgets remain explicit.

## 3. Risks and next action

Clarify the repeat-import fixture before publication. Runtime feasibility remains for the authorized phase-zero measurements.
