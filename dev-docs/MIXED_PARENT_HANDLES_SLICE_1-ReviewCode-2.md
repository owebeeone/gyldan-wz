# Mixed-parent handles Slice 1 — Code-axis re-verdict

**Verdict: GO.** P2-1 and P3-1 are closed. Open findings at P0, P1, P2 and P3 are all zero.

**Review date** 5 December 2026  
**Target** `main`, GyldanDB alpha. No numbered release or backport was assigned.  
**Review object** Workspace `8721527ac0bc337b4e99852c1f4336e32dd2a294`, following the first Code review at `66765a0f379828dae3a0e89333aa969291806626`. Independent, read-only review of the remediation range.

## Prior-finding closure table

| ID | Disposition | Verification of the original counterexample | Status |
| --- | --- | --- | --- |
| P2-1 | Correct the tutorial’s source-selection guidance. | The tutorial now identifies Phase 5 as using `retain_existing` and links to an executable check of both installed Python layers. I inspected the original Phase 5 sources again. Core Py `e74f51ef` and Python `837818a1` each select retention on omission. On those packages the new example raises `RuntimeError` before checking or staging the migration. On the reviewed tuple both policy checks select `REQUIRE_REPAIR`. | Closed |
| P3-1 | Assess the stored overlay record before opening any descendant through the public API. | The fixture saves identities and versions during setup, closes that session, and opens a separate read-only session for each of the three proposal forms. Each session obtains only the root endpoint before preparation and report collection. The first descendant iterator is in a fourth session after all three reports. Every report must identify the saved live child’s exact blocking record. | Closed |

## Changed-range analysis

Docs `324ea6d` → `f3f2ca1` changes the migration reference and tutorial. Shared Py `71c58fd` → `682b102` changes one integration test. The workspace adds the prior Code review and remediation plan and captures the two member revisions. The remediation changes no runtime API, provider implementation, storage format or publication path. I found no new defect in that range.

## 0. Evidence base

| Component | Reviewed revision |
| --- | --- |
| Workspace | `8721527ac0bc337b4e99852c1f4336e32dd2a294` |
| Core | `d1810ce94e693347486be10cec2fac48720500cd` |
| Core Py | `81f1cf032e8c536dca23a45d221c77d837c4dc70` |
| Python | `1ecd1d820b6e501ea6ebee5236407cf880221ac2` |
| Test Py | `172657990d4b3e72908b2b19ab221be2c42be8a7` |
| Shared Py | `682b10220aef417cfdad4806809addedba52f093` |
| Docs | `f3f2ca17f10a10d5124003b6ccdfc60a6a5c21b5` |

At entry and exit, `gwz --target '@all' forall -- git rev-parse HEAD` confirmed the tuple and `gwz status --porcelain` returned empty output. I read the remediation plan, inspected the three repository diffs, and traced both original counterexamples through the revised files. The lane owner reported 23 passing Shared tests on the revised tuple and successful runnable tutorials on Reference and Shared. I performed source inspection and did not execute builds or tests.

## Problem, requirement provenance, and scope

The operator-approved Slice 1 requires strict approval when either Python proposal form omits its policy. Explicit deprecated retention preserves its existing meaning. The workspace alpha policy covers the corresponding API documentation and tests. P2-1 concerned a concrete source-selection error that could lead a caller to authorize publication with a failing stored value. P3-1 concerned whether the parity fixture actually exercised the cold participant described by the design. The corrections stay with the responsible documentation and test components. The existing provider assessment path supports both corrections without an infrastructure prerequisite.

## 1. Invariant analysis

- **Source selection.** The tutorial at `docs/tutorials/schema-migrations.md:8–15` now directs readers to use one coordinated checkout for both Python layers and their provider. The reference at `docs/reference/migrations.md:8–19` explains how to obtain strict behavior on the older Phase 5 packages. Its check at lines 94–105 examines the normalized mapping and a separately constructed typed proposal, so either stale layer triggers the refusal. The guide selects suitable builds by observed behavior without requiring a release number.
- **Cold assessment.** At `tests/test_migration_preflight_integration.py:138–155`, setup saves the expected live and frozen identities and versions. At lines 158–185, the omitted mapping, explicit strict mapping and omitted typed proposal are assessed separately. The callback checks publisher idleness and collects rows without traversing children. Each form must produce one blocker with the expected live handle, version, record, property, `REPAIR_REQUIRED` outcome and `validator_failed` reason. The unique blocker also excludes the frozen sibling. The facade cases require `token is None`.
- **Parity and retained state.** Lines 187 onward require one common proposal digest and check the three saved versions and record values in a subsequent session. The tutorial still demonstrates that explicit retention yields an eligible report for the unchanged invalid overlay value. The first review’s traces of policy serialization, reconstruction and invalid reassignment continue to apply to the identical runtime revisions.

## 2. Residual risk and next action

This gate covers the existing single-parent topology. Secondary-parent assessment belongs to the later topology slices. The Code axis is ready for the lane owner’s verdict merge at the reviewed tuple.
