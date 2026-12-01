# Bulk-write optimization plan — Consistency-AXIS RE-REVIEW

**Review object:** DRAFT `dev-docs/BulkWriteOptimization-Plan.md` at `28ee8f6c5fa559c04bd2081688f5d75731d290e2`, blob `ea6ca15ca655b6d272619d1bdfd822725e539bd0`. Target `main`, GyldanDB alpha.  
**Baseline:** GWZ lock blob `ec791e3fdc71fbaf8aeb71c3e9a5286fcec2f660`. All 32 member heads match the unchanged lock from the original review.  
**Date:** 2026-12-01.  
**Axis:** Consistency. Focused, independent, read-only re-verdict by the reviewer who raised the original findings.

**Verdict: GO** — Both P2 findings and the P3 evidence finding are closed for the plan. No new blocking finding.

## 0. Evidence base

Read the committed revised plan, its diff from `b8b96ae41bae52c57b00ecf87f051c62acbe99e2`, and `dev-docs/BulkWriteOptimization-RemPlan.md`. Checked lane policy in `AGENTS.md` and `AGENTS_GWZ.md`. The root revision, plan blob, lock blob, clean `gwz status`, and all 32 lock-pinned member heads matched at both boundaries.

Re-traced Shared `native_store.h:346–376`, Python `objects.py:440–452` and `:1229–1238`, Engine `database.h:317–381` and `unit_metadata.h:280–289`, and Shared `unit_catalog.h:14–20`. Checked the typed harness at `typed_probe.py:227–259` and `:364–396`, its `benchmark.log:1–15`, the writer `timing.log:28–43`, and the packed-history `timing.log:10–28`. No builds, tests, or timings were run during this plan re-review.

## Problem, requirement provenance, and scope

The operator requested the writer-local intern ID cache, typed staging reuse, and packed per-commit history, with implementation authorized after both plan reviewers give GO. The scope preserves typed behavior, durable outcomes, current journals, and existing segment capacity. The independent probes establish feasibility for their respective changes. The operator's direction to leave the combined estimate unconfirmed is now reflected in the acceptance criteria.

The revised plan uses the existing Shared writer failure boundary, the existing UUID point-lookup path after a successful native create, and Engine's per-generation metadata reads. These routes keep the work within Shared, Python, Shared Py, Engine, and existing recovery integration as needed. The retained-history decoder is a choice for working sets that remain admitted under the existing open path. It adds no public format mode, journal conversion, or separate activation requirement.

## 1. Prior-finding closure

| Finding | Original counterexample re-traced on the revised plan | Disposition |
| --- | --- | --- |
| Consistency P2-1 | A correctly functioning integrated candidate can qualify when a new Windows timing result or LMDB comparator is unavailable. Lines 17 and 41–45 retain the estimate caveat and independent timing evidence. They require functional qualification, exact revisions, and settled Code and State review. | Closed |
| Consistency P2-2 | A put carries intern ID `X`, then replay resolves that key to `Y`. Lines 21–23 require the existing terminal failure path and restrict ordinary lookup to a usable writer. In `native_store.h:346–376`, the mismatch throws, drops the replacement candidate, and closes the writer. The plan requires both successful same-ID replay and a mismatch test with no publication. | Closed |
| Consistency P3-1 | Every timed typed arm uses the same worker, and `typed_probe.py:232` selects 16 MiB before beginning the timed transaction. Its returned metrics and benchmark log contain no native retry counts. Line 9 now reports that absence and attributes recorded zero retries to the two native logs. | Closed |

## 2. Changed-range analysis

- **Writer retry.** Shared retains its handled continuation when a candidate requests further segment preparation during replay. The revised terminal rule applies to a replay failure that escapes that continuation, including changed intern identity.
- **Typed staging.** Lines 27–29 distinguish failure to establish proof before mutation from failure to obtain optional wrapping metadata after a successful create. The latter finishes the returned UUID through the existing `get(created)` and rollback-registration path. The proposed regression tests canonical identity, one committed creation, and invalidation when rolled back.
- **Packed history.** Lines 33 and 37 require selecting a decoder for each admitted retained publication. Engine already walks generations and reads lazy history from each publication's own pinned storage. The old-build catalog, packed append, and second reopen test exercise both simultaneous representations. Rebuild from the same journals separately checks replay equivalence without assuming that an Engine-private marker triggers Shared's mapped-header admission logic.

## 3. Risks and next action

Provider proof granularity, maximum-selector framing, and mixed-generation recovery remain implementation verification work. Once the parallel plan reviewer also gives GO on this tuple, proceed with the three authorized optimizations and the recorded functional qualification.
