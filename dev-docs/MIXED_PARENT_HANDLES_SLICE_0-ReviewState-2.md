# Mixed-parent handles Slice 0 — State re-verdict, round 2

**GO for the operator-authorized remediation.** State findings P2-2, P2-3 and P2-4 are closed on the corrected tuple. In-scope counts are P0 0, P1 0, P2 0, P3 1. **P2-1 remains open** under the operator’s explicit deferral. An incompatible first attachment can still become durable.

**Target:** `main`, GyldanDB alpha.  
**Date:** 2026-12-05.  
**Axis:** Independent, peer-blind, read-only State review.

## Prior-finding closure table

| Finding | Corrected-tree retrace | Status |
|---|---|---|
| P2-1, detached first attachment | The ancestor’s first attachment and the overlay’s edit to a detached scalar definition can still pass independent probes. `dev-docs/DETACHED_DEFINITION_ATTACHMENT_RACE.md` records the state sequence, user-visible consequence and two-writer closure test. | Open, deferred by operator |
| P2-2, replacement of a historical conflict | Start with distinct numeric bindings `D1` and `D2`. An unrelated schema edit preserves both. Replacing `D1` with string `D3` now fails because the proposed ancestor binding differs from its own old binding. Rebinding to `D2` succeeds because the prospective pair is compatible. Engine `migration_publication.h` lines 518–531 and Test Python `_migration_publication.py` lines 605–617 implement both decisions. The shared assertions check unchanged versions and both old definitions after refusal. Shared Python `test_core_provider.py` line 331 displaces the derived working sets before reopening the historical fixture. | Closed |
| P2-3, missing derived-concept diagnostic | When `A` adds numeric `Base.sample` and `C` already declares text `Derived.sample`, Engine recovers both declarations after strict candidate resolution detects the collision. The comparison can now report `C -> A`, `Derived`, `sample` and both definition IDs and representations. The reference provider also enumerates the competing declarations. Core Python `layer_cases.py` line 90 checks the complete witness and both versions. | Closed |
| P2-4, composed concept cycle | `C` can commit `X extends Y` when `X` and `Y` share an ancestor. A subsequent `A` edit adding `Y extends X` revisits an active concept in the prospective receiver and produces `migration_conflict`. Traversal accepts the shared ancestor on the completed branch of the legal diamond. Test Python `_migration_schema.py` line 354 tracks the active path, and `_migration_publication.py` line 725 classifies the refusal. Core Python `layer_cases.py` line 111 checks both captured parent lists after refusal. | Closed |

## Changed range and authority

The operator authorized remediation of ordinary single-parent publication and specifically deferred the detached-definition race. The accepted implementation plan assigns this guard to Slice 0. The structural compatibility and no-head qualification sections of `MIXED_PARENT_HANDLES_DESIGN.md` govern the publication, diagnostic and history checks. The changed Engine, reference provider, conformance and native fixture tests address those requirements.

Engine now shares the effective-slot predicate between certification and transaction preparation. Test Python uses `map_order.effective_edits` for certification and commit. This preserves the distinction between an ineffective scalar assignment and an ownership-preserving attachment move. Structural conflict reporting precedes protected-tail refusal. The corrected range also retains the original Begin ancestry, existing reservation lifetime, and guard-before-durable-Commit ordering. The only new finding is a reference-provider traversal cost.

### P3-1. Repeated concept diamonds materialize duplicate declarations

Test Python `_migration_schema.py` line 354 yields a declaration once per inheritance path. `_migration_publication.py` line 585 materializes those results in a tuple, then sorts them for each live ancestor. With twelve successive two-branch diamonds ending in one declaration, the top concept materializes 4,096 copies of that declaration. The prior nearest-definition map retained one entry for its name. This increases peak memory during ordinary reference-provider certification. The legal-diamond correctness case passes.

A localized follow-up can track completed declaring concepts alongside the active path, retaining distinct declarations from different owners and detecting back edges. A repeated-diamond test can assert that one shared declaration is enumerated once while two independent declarations remain distinguishable. This is a nonblocking robustness finding.

## Evidence and next action

| Component | Previous revision | Corrected revision |
|---|---|---|
| Workspace | `784f67a` | `4e9f344d0205f154d51835b20dfd477951b78f91` |
| Engine | `92a16d6` | `4e192bd20ce12fc32db58c94189ddb92b22973a9` |
| Core | unchanged | `f5db1500cbf5231defa08ece45459b1ff20dd419` |
| Core Python | `7309817` | `d9dc4d18b1d484fd2bcccbc6248d73df8c6d6efc` |
| Test Python | `7fff7b3` | `6738e8088e7b1a69bf2488e24dcf409efc849a5d` |
| Shared Python | `885bf3e` | `5970c71bd1ef843d9f4d967d7e170404de1ccb8b` |
| Docs | unchanged | `09c2d94d3286b5f3aea31d47b85ff3905c90c0b0` |

`gwz --target '@all' forall -- git rev-parse HEAD` matched this tuple at entry and exit. `gwz status --porcelain` was empty at both checks. I inspected committed sources and tests with Git. I did not execute tests or write files.

The lane owner reported 39/39 targeted reference tests and 8/8 targeted native tests after rebuilding the extension, including the derived diagnostic and composed-cycle cases. Native historical-pair and map-replay results were pending at the last update. Record those results alongside the scoped verdict and retain P2-1 as an open alpha issue.