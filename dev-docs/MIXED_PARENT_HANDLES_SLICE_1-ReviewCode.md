# Mixed-parent handles Slice 1 — Code-axis review

**Verdict: NO-GO.** One P2 and one P3. The two Python entry points implement the requested default. The public tutorial directs readers to a qualified package set that makes the opposite publication decision. I pre-commit to GO on a revision that resolves P2-1 as specified, subject to inspection of the changed range.

**Date** 5 December 2026  
**Target** `main`, GyldanDB alpha. No backport or numbered release was assigned.  
**Axis** Public API, call paths, compatibility, fixtures and documentation. Independent, peer-blind, read-only inspection.

## 0. Evidence base

| Repository | Baseline | Reviewed |
| --- | --- | --- |
| Workspace | `f9a2ad113d69b60ab242e137f8ab9e1561f8fa85` | `66765a0f379828dae3a0e89333aa969291806626` |
| Core | `f2305478717f8b80f56d044b4c008fffe1cda5cc` | `d1810ce94e693347486be10cec2fac48720500cd` |
| Core Py | `8cdaf7d8b91072db6669c52f324e1dd74172fbaf` | `81f1cf032e8c536dca23a45d221c77d837c4dc70` |
| Python | `777b2dc065629bf35355bea0a6c5d92370eb2221` | `1ecd1d820b6e501ea6ebee5236407cf880221ac2` |
| Test Py | `45e2b1489fe632aa4da58b79869718f162b0166a` | `172657990d4b3e72908b2b19ab221be2c42be8a7` |
| Shared Py | `8987b8896de26cddc2164c44b89704229290ad5d` | `71c58fd26c4dd45780cc0f80822367a8e772ffbe` |
| Docs | `38cba30e4c4fe1537c2864efc2fa307e8cd31376` | `324ea6d0135dfd2fd70e517e1aef164fd17fca40` |

`gwz --target '@all' forall -- git rev-parse HEAD` confirmed the tuple at entry and exit. `gwz status --porcelain` returned empty output both times. I read the changed migration reference and tutorial before reading the implementation or plan. I inspected the per-member diffs, traced the providers and looked up the source at the revisions named by the public guide’s qualification link. The controlling documents were `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md`, Slice 1 at line 586, and `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md`, lines 384–393 and 893–904, at the workspace baseline. I did not execute tests or change files.

## Problem, requirement provenance, and scope

The operator accepted the implementation plan and authorized coordinated implementation. Slice 1 changes the publication decision for a newly authored Python proposal that omits `validator_policy`. At baseline the typed constructor and mapping normalizer each independently supplied `retain_existing`. An invalid, untouched overlay value could therefore yield an eligible report when its caller specified no exception. The requested decision is a blocking `validator_failed` finding, with legacy retention available by explicit selection. The workspace alpha policy calls for updating the APIs, affected callers, tests and documentation together.

Changing the two defaults addresses both entry points. Existing providers already implement both policy values, carry the selected value in assessment identity, and reconstruct persisted transitions using the recorded policy. Core Py and Python own the runtime edits. Core requirements, the workspace migration contract, member requirements and the documentation site describe the interface. Test Py’s native-parity fixtures depend on an exact proposal digest. Shared Py owns the installed native adapter exercise that can distinguish a transitive live overlay from its frozen sibling after reopening. The test-only changes in that member are justified by the requested cross-entry-point gate. No storage-format, release-bundle, topology or ordinary-schema-edit change is needed for this outcome.

## 1. Findings

### [P2-1] The guide’s qualified source revisions authorize a migration that the guide says will block

`gyldan-docs/docs/tutorials/schema-migrations.md:8–13` sends readers to the migration API reference for the qualified source revisions. `docs/reference/migrations.md:8–12` links “Qualified workspace and evidence” to `dev-docs/IMPLEMENTATION_STATUS.md`. Its opening lines 9–14 identify `948bacc` and qualification on the same locked members. I inspected that workspace lock and both source files at its pinned revisions. Core Py `e74f51ef` defaults `MigrationProposal.validator_policy` to `RETAIN_EXISTING`. Python `837818a1` normalizes a missing key to `"retain_existing"`.

Follow that installation route, seed the tutorial’s root estimate of `4` and overlay estimate of `-2`, then run tutorial lines 184–187. The omitted-policy report is eligible on the indicated versions. The assertion fails. An application following the reference’s normal stage-if-eligible sequence could publish the very tightening it expected the documented default to refuse. The docs component owns the association between a safety-relevant default and the coordinated versions that implement it.

**Correction.** Identify the coordinated workspace revision or component revisions that implement this default in the public reference and make the tutorial’s installation guidance resolve there. Label the existing Phase 5 qualification with the behavior it actually covers if the link is retained. A local correction to those pages suffices.

**Closure test.** Follow the corrected source-selection directions. Check the typed default and run the tutorial’s validator section with those packages. Omission must yield `eligible == False` and `token is None`; explicit `retain_existing` must yield an eligible report for the same unchanged overlay value.

### [P3-1] The reopened-overlay parity test opens every descendant before assessment

`gyldan-shared-py/tests/test_migration_preflight_integration.py:154–161` calls `backend.iterator()` and `intermediate.iterator()` before preparing the first proposal. `src/gyldan_shared/core_provider.py:640–651` recursively builds the entire result before returning its iterator. Engine `include/gyldan/engine/database.h:2933–2948` calls `ensure_unlocked` on each child. For an unknown child, lines 466–495 open its storage and load the unit. Even the first `next(...)` has therefore opened the transitive live child. All three assessments exercise already-open descendants.

The separate unopened-overlay case at integration-test lines 459–504 checks participant membership, eligibility under explicit retention and file preservation. It does not collect the invalid record’s row. A regression that enrolls an unopened child but skips its effective record could pass that case and the new parity case. This is a bounded gap in the evidence for the design’s cold-reopen example. I found no corresponding runtime omission in the current descendant capture.

**Correction and closure test.** Use the UUIDs and versions saved during seeding as the expected identities. Prepare and collect the strict blocking row immediately after reopening with only the publisher open. Move child iteration and post-assessment value checks after report collection. Give each proposal shape a fresh session if claiming cold assessment separately for each. Assert the single blocking row names the saved live child, version, record and property, and that the frozen sibling contributes no blocking row.

## 2. Invariant analysis

- **Public surface.** On the candidate, the reference option table names both string values, states the omitted default, identifies retention as deprecated, and explains the rules for new assignments and required conversions. The tutorial shows omission, the explicit opt-in, the returned token and a rejected reassignment. The existing transaction API supplies commit and rollback. The first-day walkthrough breaks at source selection as detailed in P2-1.
- **Typed and mapping parity.** Core Py `src/gyldan_core/migrations.py:38–43,92` retains the public enum and changes the typed default. Python `src/gyldan/migrations.py:1012–1014,1061–1080` passes a typed proposal through and converts a mapping policy with `ValidatorRetention`, retaining `NotAcceptable("invalid_migration")` for an unrecognized value. The native input bridge reads the policy at index seven and recognizes the original two wire strings. The new Shared fixture compares the normalized proposal digests and checks the exact blocking handle, version, record, property, outcome and reason.
- **Existing metadata and explicit retention.** Reference `_migration_publication.py:376` writes the selected policy. `_migration_metadata.py:490–502` reads the stored field and passes it explicitly to the constructor. Shared Py `_migration.py:74–87` supplies and reconstructs the explicit wire value. Engine `migration_metadata.h:921,1158` reads and writes the stored field. The new constructor default therefore does not reinterpret older committed retain transitions.
- **Publication and validation.** Reference `migrations.py:1178–1187` and Engine `migration.h:1235–1276` distinguish an unchanged stored value from an explicit assignment or failed conversion. The facade at `gyldan/migrations.py:1110–1137` issues a staging token only for an eligible assessment. The native publication integration test checks strict refusal, the legacy nonblocking row, a successful explicit-retain publication, fixed reads and a rejected invalid write. Reference preflight separately checks reassignment of the same invalid value.
- **Fixture scope.** Test Py `tests/test_migration_preflight.py:178–248,314–323` now selects the original policy explicitly when comparing historical canonical evidence and hashes against the native fixture. This preserves the meaning of those comparisons. The Shared test adds a transitive live participant and a COW control using supported single-parent operations. Secondary-parent coverage belongs to the later topology slices.

## 3. Risks and next action

Runtime conclusions here are from source inspection. The independently pinned `gyldan` distribution still targets the earlier member set, so its legacy guide belongs to its own release line. The current documentation site can identify the new alpha revisions without changing that distribution.

**Next action.** Correct the public source-selection guidance for P2-1 and return the revised tuple for focused review. P3-1 can be closed in the same revision by moving the descendant lookups after assessment.
