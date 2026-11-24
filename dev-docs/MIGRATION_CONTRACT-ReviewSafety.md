# MIGRATION_CONTRACT — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/MIGRATION_CONTRACT.md`, Phase 0 freeze candidate dated 25 November 2026, at root commit `31841b8efc2e05fa0a1faa44e41df4225c1b3389`. Target `main`, alpha.  
**Date:** 25 November 2026  
**Axis:** Adversarial, read-only review of degraded paths, transaction isolation, publication, recovery, and overlay and COW provenance. Independent of the parallel Consistency review.

**Verdict: NO-GO** — two P1 and five P2 findings block the freeze.

---

## 0. Evidence base

The root and all GWZ member HEADs matched at the beginning and end. `gwz status` reported `On branch main` and no changes. Used native Git Bash from the workspace root to run `git rev-parse HEAD`, `gwz forall -- git rev-parse HEAD`, `gwz status`, `git show`, `git grep`, and targeted text searches. The counterexamples below are source and contract traces. No files were changed, and no builds or tests were run.

| Repository | Pinned revision |
| --- | --- |
| Root | `31841b8efc2e05fa0a1faa44e41df4225c1b3389` |
| `gyldan-core` | `0d134391ac8f62cebfa414265cf1f09c63831c2e` |
| `gyldan-engine` | `848acfb7922505f194eddffc9ed56b5a354e2db1` |
| `gyldan-core-py` | `1d21acef1d4d5713197ffbfd575958b35e799e3a` |
| `gyldan-python` | `fff5637ae41d1a43f64ffd57c247e41bfbc0fb83` |
| `gyldan-test-py` | `06661aa44af913e5b0596c88d04aa60ac47ed324` |
| `gyldan-memory` | `494eef36e6817aaf2e094ccb2b64d3b7cb2654e0` |
| `gyldan-shared` | `6a54f4e454c1e0b3c655d4093420aea85a85ea8e` |
| `gyldan-shared-py` | `2bbba89b6c8b73c5f2d10012fdc3e4598e1c0f85` |
| `gyldan` | `572a862a408fecc6d9dc3f708e0c76089a5c5eef` |

Reviewed root `AGENTS.md`, `AGENTS_GWZ.md`, the review-loop skill and reviewer template, the committed contract, the controlling implementation plan, and `dev-docs/IMPLEMENTATION_STATUS.md`. Member evidence is cited by path and line below. Relevant maintained requirements include CORE-4, CORE-23, CORE-26, CORE-28, CORE-131–135, CORE-140–143, CORE-146, ENG-40, ENG-51–52, ENG-56–57, PY-30–35, PY-101, and PY-102.

## Problem, requirement provenance, and scope

The user authorized application schema migration within an existing concept, with stable concept and record identities and preserved committed history. The approved behavior requires exact before and after definitions, the actual Python source and converter class in a separate Migration record, detached read-only preparation and assessment, staging in the caller’s transaction, and atomic publication. A migrated read stages the conversion, existing live references follow it, commit saves it, rollback discards it, and fixed historical views retain their captured values. Overlay and COW handling must preserve effective view provenance. Every merge hop validates against its receiving parent and refuses incompatible changes atomically.

The pinned source exposes the relevant seams. Engine ordinary transaction preparation validates writes under the prospective schema and filters final operations for durability. Engine child creation, close, and merge already acquire unit writers. Shared maps a busy unit-writer lock to `WriterBusy`. Graph tracking can reuse a result without evaluating it if its dependency test finds no matching changes. Engine COW captures use the creation ancestry. These observations support localized work in the authorized assembly layers and account for the concrete counterexamples below. Real runtime bridge, cross-process reservation, and replay qualification remain implementation gates.

The authorized implementation members are the nine listed above. Phase 0 review concerns workspace documents and uses the members as evidence. Validator, Query, Journal, Catalog, Files, mapped storage, Generations, Store, other lower dependencies, and client applications remain reference-only. The observed gaps can be corrected through the existing capture, transaction, graph, runner, and replay seams. No lower-library change has been established as necessary. Earlier alpha compatibility, concept or type changes, and durable multi-handle cutover stay outside this implementation.

## 1. Findings

### [P1-1] A captured cursor can overwrite a later accepted edit in its own transaction

**Location and invariant.** Contract §§6 and 7.1, lines 599–605 and 617–649. A cursor keeps its captured schema, membership, and values. Its later iteration cannot replace a newer accepted target write in the owning transaction. CORE-131 fixes the cursor’s view. The plan at lines 612–618 requires the same capture to govern matching and projection while writes accumulate.

**Counterexample.** Begin transaction T and capture a cursor that has yet to evaluate record R. R needs the field-split conversion. Before advancing the cursor, assign `R.remaining_seconds = 17`. The setter first converts R, then stages the new valid value. The cursor still sees the capture before that setter and evaluates R with `remaining_seconds = 5`. Section 7.1 requires it to attach the complete evaluated patch and marker. The stated preconditions only cover a changed idle capture or an ended owner. Both are absent here. Attaching the cursor’s patch can overwrite `17`. Taking `17` from the latest pending view can instead alter the captured predicate result. Target validation accepts both values.

**Correction and closure.** Define separate rules for captured evaluation and live attachment. Reusing an attachment requires matching transaction, record, path, and provenance, with newer target writes preserved. Define the named refusal for a candidate that cannot attach without replacing newer work or changing the captured result. Add a G5 case that captures the cursor, converts and edits R through a live reference, then advances it. Assert the captured predicate result or explicit refusal, a single materialization, and committed value `17`. Repeat the trace through rollback.

### [P1-2] Lazy publication can make a permanently closed overlay unreadable

**Location and invariant.** Contract §§3.2, 6, and 7.2, lines 160–174, 607–611 and 668–712. CORE-23 preserves reads after close. CORE-26 keeps a live overlay inheriting from its parent. Engine `database.h` lines 126–138, 696–707, and 1200–1203 still capture live ancestry on reads. The closed flag forbids writing at lines 1244–1249.

**Counterexample.** An overlay overrides `duration_seconds` with `125`, then closes. The parent’s preflight trials the split against that closed overlay and succeeds. The contract permits a guarded parent commit that publishes the target schema but stages no child values. The closed overlay’s new capture sees the split schema. Its locally derived `2` and `5` cannot come from a parent marker, and the closed overlay can never open a writer. Section 6 consequently makes its current record reads fail with `migration_requires_write`. A fixed earlier view remains accessible, but closing the overlay has made its live record unreadable after an ancestor commit.

The same need for explicit read-only resolution applies to retained views after a commit I/O failure. CORE-143 preserves reads of pending or captured state even for properties the caller has not previously accessed. An unknown-outcome transaction can retain a staged target schema with an unread, lazily converted record. The retained endpoint cannot start a writer. Contract lines 590 and 617–634 leave that read dependent on an unspecified transient context.

**Correction and closure.** Specify how a permanently nonwritable retained view resolves a required conversion without a writer. For a closed overlay, publication may instead refuse if the new schema would require conversion the overlay cannot supply. Preserve the chosen refusal for a storage session opened in read-only mode. Qualify a closed overlay with a distinct local converter input through publication and reopen. Also inject an unknown outcome after staging the schema, leave one record unmaterialized, and verify that the retained endpoint resolves its captured logical view without opening a writer or asserting the commit outcome.

### [P2-1] The guard validates the committed base without an explicit check of caller-pending source changes

**Location and invariant.** Contract §§3.2, 5, 6, and 7.2, lines 152–158, 558–561, 582 and 697–704. Plan lines 521–526 require pending and subsequent old-input edits that change the sealed binding to invalidate the assessment. The Engine already permits pending value writes before preparation. Ordinary final preparation checks legality under the final schema, which does not establish that values were derived from assessed inputs. `gyldan-engine/include/gyldan/engine/transaction.h` lines 374–386 and 514–559.

**Counterexample.** Assess a converter that reads a retained `duration_seconds` field and derives an added `remaining_seconds`. The committed input is `125`. Open the publishing transaction at that exact base and assign `duration_seconds = 61` under the old schema. Stage the change with the original assessment. All committed Versions, topology and prepared graph still match. The plan’s required publication guard would reject this altered old input. The draft’s generic seal of committed source bindings and its final target validation permit a batch with valid `duration_seconds = 61` and derived `remaining_seconds = 5` from the stale input.

**Correction and closure.** Require a comparison of the caller’s pending logical delta to the assessed source dependencies at staging and final preparation, including touched slots, key sets and relevant record creation or existence. Define the distinction between an old-epoch source edit and an ordinary legal target edit after staging. Add cases for an old-input mutation before staging, a subsequent change that invalidates the seal, and permitted unrelated or target-epoch writes.

### [P2-2] Detached assessment leaves a supported writer path reachable from converter code

**Location and invariant.** Contract §§1, 5, 6, and G2, lines 53–58, 502–509, 522–529, 592–597 and 755. The user authorized an assessment with no writer or database mutation. PY-102 forbids converter lifecycle ownership. Engine `database.h` lines 1237–1259 checks the endpoint’s session, closure and active transaction. That route has no inherent relationship to a detached proxy.

**Counterexample.** A Python converter imports a loaded host module containing an independently opened handle to the same database. During assessment it starts a transaction through that handle, writes a value, commits, then returns a valid detached target. The proxy is detached and the supplied endpoint lifecycle guard is satisfied. Neither governs writes through the independent endpoint. A variant uses an already active handle and mutates its pending state without making any lifecycle call.

**Correction and closure.** Set the supported Gyldan API boundary during migration callbacks. In assessment, deny reentrant database lifecycle and mutation through supported handles reached by the invoking runner, including a second endpoint and an already active transaction. Define the equivalent protection for caller-owned live and bulk transactions. Keep this boundary distinct from a Python sandbox or enforcement of external side effects. Extend G2 with a real Python converter that attempts both escape routes and verify that versions, values, journal, markers and existing pending work remain unchanged.

### [P2-3] A lazy schema commit can leave a tracked lens reporting an empty delta

**Location and invariant.** Contract §§7.1 and 8, lines 617–651 and G4/G5 at 757–758. The contract routes lens evaluation through converted values but specifies no migration invalidation for existing lens tracking. The controlling plan at lines 634–640 and 894 requires deltas to equal a fresh evaluation. In `gyldan-core/include/gyldan/core/graph.h` lines 253–292 and 882–905, `advance` reuses results whenever the existing dependency test sees no relevant physical slot or creation.

**Counterexample.** Track a lens that projects an existing instance field. Publish a transition that preserves the field identity and declared type but changes its meaning and converted value. Leave record values lazy. The commit changes schema records and inserts migration metadata but does not touch the application slot. The existing tracker can advance its Version and report no delta. A fresh lens evaluation uses the migration-aware reader and reports the converted projection.

**Correction and closure.** Make migration or schema transitions invalidate relevant lens tracking dependencies. Allow conservative whole-selection refresh for the first implementation. Add a gate that advances a previously tracked lens over a metadata-only publication, with no record conversion staged yet, and compares its delta and result to a fresh capture. Include an inherited transition on an overlay.

### [P2-4] Explicit COW adoption has no committed ancestry rule

**Location and invariant.** Contract §§3.2 and 7.2, lines 152–174, 681–688 and 714–723. The plan at lines 574–576 and 750–764 calls for separate, assessed, single-destination adoption. CORE-135 anchors COW ancestry to creation. Engine currently uses `creation_base` for live COW captures, as shown in `database.h` lines 126–138. The draft does not specify which data ancestry adoption uses or how an adopted transition becomes visible under the retained ancestry.

**Counterexample.** Create a COW child while its parent’s Run has title `"original"` and duration `125`. Edit the parent title to `"changed"`, then publish the split. The new parent Migration record and schema definitions are outside the child’s creation ancestry. A child commit that stores ordinary references to those records under the existing captured ancestry can fail target visibility validation. Changing the child’s whole ancestry so those references resolve can instead expose the unrelated title update. The document provides no criterion to distinguish these outcomes and no rule for reconstructing the adopted view on replay.

**Correction and closure.** Define whether adoption advances schema visibility alone or also takes an explicitly assessed data ancestry change. Specify the recorded transition authority, source Version, destination view, and recovery representation. Where the route cannot establish those facts, require named atomic refusal. Qualify a child with a local duration override and a parent with an unrelated post-birth edit. Verify the stated ancestry behavior after adoption and replay, an unchanged pre-adoption fixed view, and no write to the parent.

### [P2-5] The provider guard omits the instance identity of the database that was assessed

**Location and invariant.** Contract §§4, 5, and 7.2, lines 391–414, 553–560 and 675–704. CORE-28 distinguishes runtime database instances even if an external copy retains the stored UUIDs. Process-owned pins and matching Versions do not by themselves identify the database in which a provider call is staging.

**Counterexample.** Copy a Shared database and open both directories in one process. Make different changes in each copy, with the same handle UUIDs, change counts, schema and topology. One copy has a valid split input and the other has an invalid one. Use the provider entry point on the invalid copy with the prepared change and genuine assessment object from the valid copy. The receiving transaction can match every listed logical identity and Version. The token owns pinned evidence from the other database. The Python facade checks its publishing endpoint, but the provider-level contract does not require the same runtime database binding.

**Correction and closure.** Bind prepared change, assessment, and staging transaction to the exact runtime database identity and assessed publishing handle, and validate that pairing before acquiring extra reservations or attaching anything. Keep the persisted assessment digest as provenance. Direct provider conformance should assess one of two open copies with identical persisted IDs and Version pairs, reject its token against the other, and verify the receiving transaction is unchanged.

## 2. Invariant analysis

- **Writer admission.** The existing route is credible. Engine child creation takes the parent writer, close takes the affected writer, and merge takes both authorities in UUID order. Shared reports busy unit-writer acquisition. Contract §7.2 correctly requires nonblocking admission when the caller already holds a destination writer, re-enumeration under reservations, and disabled publication where authority is unproved. Real cross-process qualification is G6. `gyldan-engine/include/gyldan/engine/database.h` lines 885–903, 1970–1998, 2060–2084 and 2181–2209. `gyldan-shared/include/gyldan/shared/authority.h` lines 250–267.
- **Durable metadata and conversion outcomes.** Contract §§3, 6, and 7 require a single publication of the schema and Migration metadata, co-staging of converted values and local marker, and replay validation without rerunning persisted Python. Existing attempt/outcome semantics supply the uncertainty path. No new durable multi-handle protocol is necessary. Findings P1-2 and P2-4 concern how recovered or retained views resolve inputs and schema.
- **Merge direction and selected authority.** The incorporated per-hop rules require the exact receiving parent, an approved source-to-target path, and explicit authorization for mapped writes. They refuse unknown or divergent paths before publication and preserve any separately committed earlier hop. The existing ordinary selective merge expansion identified in the plan is a reason to qualify the migration-specific selected-write guard. It does not establish a need to rewrite ordinary merges.
- **Validator retention.** Contract lines 531–536 preserve untouched invalid values, remove retention on explicit assignment, and keep required/default checks in migration validation. This is consistent with the approved tightening policy and ENG-56–57. The equal-invalid Python setter case belongs in implementation qualification.
- **Execution identity.** Exact source, class and runtime/dependency identity guard transition interpretation. The draft correctly requires fresh validation of new runner results and avoids a determinism guarantee. P2-2 concerns supported database access during execution. General containment of arbitrary Python and external effects was outside the authorized design.

## 3. Risks and next action

Recorded crash/replay and cross-process tests are implementation gates, and the contract remains explicit that they are pending. No review evidence establishes the need for changes to lower storage libraries, distributed cutover machinery, or a Python sandbox.

Remediate the seven findings in one Phase 0 revision and re-review their original counterexamples on the corrected committed tuple before freezing the contract for `main` alpha.