# MIXED_PARENT_HANDLES_SLICE_0 — Code-axis review

**Verdict — NO-GO.** Six P2 findings remain open. P0: 0. P1: 0. P2: 6. P3: 0. The guard catches the reported `A@2` / `C@1` example. Two other ordinary edits can still publish incompatible live bindings. An ineffective edit can also cause a valid commit to fail.

**Date and target.** 5 December 2026. Target branch `main`, GyldanDB alpha, with no assigned release level or backport.

## Evidence base

I reviewed the following committed revisions in `gyldan-mixed-parent-foundations`. At entry and exit, `gwz --target '@all' forall -- git rev-parse HEAD` returned the candidate revisions, and `gwz status --porcelain` returned no entries.

| Repository | Baseline | Reviewed revision |
| --- | --- | --- |
| Workspace | `5b97d7d` | `784f67a9450b10af3969e3cbc29ddd6b4fd3b36f` |
| Engine | `53901d6` | `92a16d6abf3021029085369cd34f9a51d1a2e989` |
| Core | `d1810ce` | `f5db1500cbf5231defa08ece45459b1ff20dd419` |
| Core Python | `81f1cf0` | `73098172c25866f7c014cdd2330eba875b1c0431` |
| Test Python | `1726579` | `7fff7b3f6cc8dfb9cea1e1c3d7efbe7d90bdbadb` |
| Shared Python | `682b102` | `885bf3ed7620310f8c5320e10dc085275d564ca0` |
| Docs | `f3f2ca1` | `09c2d94d3286b5f3aea31d47b85ff3905c90c0b0` |

I read `AGENTS_GWZ.md` and `AGENTS.md` first, then the review-loop skill and prompt template. I read the public schema documentation and CORE-152 before tracing the implementation. Evidence comes from `git diff`, `git show`, `git grep` and member-local `rg`. The counterexamples below are static call and state traces. I ran no builds or tests, made no writes and used no current-round findings from another reviewer.

## Problem, requirement provenance, and scope

The operator accepted the mixed-parent design and implementation architecture, then directed implementation. The design records a concrete failure at `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` lines 548–555. An overlay declared an unset text property, an ancestor subsequently declared a numeric property with the same name, and an ordinary parent write exposed a number through the overlay. Lines 475–511 and 534–545 define the comparison, diagnostic and publication boundary. The implementation document at lines 444–454 and 583–589 places ordinary single-parent schema commits in Slice 0. CORE-152 states the provider obligation at `gyldan-core/dev-docs/REQUIREMENTS.md` lines 617–625.

Engine and Test Python own publication certification. Core requirements, Core Python conformance and public schema docs are within the accepted repository mapping. The Core error overload and Shared Python translation have a demonstrated purpose: the existing reason-only translation could not carry the required path and binding descriptions. The separately built native fixture and reference test patch let placement and replay tests exercise actual pre-guard history. These changes use existing dependencies. The reviewed root diff captures the member revisions. None of the findings requires a new public API, journal format, registry, conversion step or change to the migration policy default.

## Findings

### P2-1 — A first attachment and a detached definition edit can both publish

**Location.** Engine `migration_publication.h` lines 482–508 and `database.h` lines 2590–2616. Test Python `_migration_publication.py` lines 583–617 and 687–705. The native commit proceeds from the guard to installation at `database.h` lines 1455–1519. The reference provider installs the envelope under a separate lock at `storage.py` lines 579–591 and 727–729.

**State sequence.** Root `A` owns a detached optional numeric definition `D` named `sample`, with no default, and a concept `X` without `sample`. `C` overlays `A`. Neither has a migration head. Start ordinary writers on both handles.

1. `A` stages `X.properties["sample"] = D`. Its structural probe sees both prospective views inheriting the same numeric `D`. There was no previous binding. It requests no structural reservation. A scalar attachment changes no map binding.
2. Pause `A` after its checks, before it installs its publication. On `C`, set `D.property_type` to string and commit. `D` is still detached everywhere in committed state. The representation change appears in no effective property comparison and requires no reservation on `A`.
3. Resume `A`. Both commits succeed. The same UUID now means numeric `X.sample` at `A` and string `X.sample` at `C`. An ordinary numeric write on an `A` record of `X` reaches `C` through the unset slot.

This uses distinct handle writers and individually valid schemas. The reservation decision treats agreement in the sampled graph as sufficient even when an active peer can change the interpretation of an existing definition before its first attachment becomes visible. The design requires the comparison to hold through publication.

**Correction and closure.** Coordinate attachment of an existing definition with effective changes to its binding metadata on live participants, or provide an equivalent atomic certification. Preserve the existing case in which a fresh ancestor definition can publish while an overlay transaction is open and that overlay subsequently certifies its own edit. Use a deterministic barrier between the ancestor’s final probe and installation, run the sequence on both providers, and verify that an incompatible pair cannot commit. The reference `_prepare_publication` seam provides such a barrier.

### P2-2 — The structural projection includes scalar assignments that commit drops

**Location.** Engine `migration_publication.h` lines 8–25 projects pending slots before `transaction.h` lines 819–850 decides their effect. Test Python `_migration_publication.py` lines 511–518 projects every `tx.edits` entry, while `storage.py` lines 648–679 filters ineffective assignments.

**State sequence.** Start with the detached numeric `D` above. On `C`, start a transaction and assign `D.property_type` its existing numeric value. On `A`, in one transaction, change `D` to string and attach it as `X.sample`. The first attachment agrees in `A`’s committed overlay scan and the scalar changes have no map dependency. After `A` commits, commit `C`.

The structural projection overlays the pending numeric assignment on the current string binding and raises `migration_conflict`. The actual transaction preparation drops that ordinary scalar assignment because its final value equals its captured original and it carries no ownership or placement change. With an unrelated application write in the same transaction, the false refusal also discards that write. CORE-11 and CORE-78 explicitly prescribe a successful return for the no-change case.

**Correction and closure.** Certify the schema effects that the attempt will publish. Keep effective placement and ownership changes, including a same-value attachment move. Exercise the sequence with just the equal scalar assignment and with an unrelated data write. Verify the respective return numbers, the ancestor’s string definition in fresh overlay reads, and the historical capture. Keep the existing effective-move refusal as a control. If a revised fence can legitimately refuse the parent in the concurrent sequence, also exercise classification of the effective delta directly.

### P2-3 — An earlier mismatch exempts a newly introduced incompatible binding

**Location.** Engine `migration_publication.h` lines 483–495 and Test Python `_migration_publication.py` lines 595–617. Both refusal conditions depend on the old pair being absent or mutually compatible.

**State sequence.** Open supported pre-guard history in which `A.X.sample` uses `D1` and `C.X.sample` uses locally attached `D2`. Both definitions are numeric, but their UUIDs differ. Leave the data slot empty. In an ordinary no-head transaction, `A` replaces `D1` with a new string definition `D3`. Both guards see that `D1` and `D2` were already incompatible and omit the refusal. Taking and rechecking reservations leaves this result unchanged. `A` can now write text that an overlay declaring numeric `sample` will inherit.

The new pair is `D3`/`D2`. This commit introduces both a new definition identity and a new wire-type disagreement. The design permits replay of the original history and applies its publication invariant to the new edit.

**Correction and closure.** For a prospectively incompatible pair, compare each binding with its own previous binding. Permit an unchanged historical mismatch on an unrelated edit and permit a repair to a compatible pair. Refuse a change that introduces a different incompatible binding. Seed the numeric/numeric mismatch through the existing legacy fixture, exercise all three ordinary operations and assert the two identities and representations on the refusal.

### P2-4 — Native derived-concept resolution drops the required diagnostic

**Location.** Engine `query.h` lines 237–248, `schema.h` lines 45–50 and 377–390, and `migration_publication.h` lines 392–404. The contextual error is only constructed later at lines 487–494.

**State sequence.** `A` defines `Base` and `Derived extends Base`, initially without `sample`. `C` defines local text `Derived.sample`. On `A`, add numeric `Base.sample`. The proposed `A` schema is individually valid. In the projected `C` graph, strict inherited-definition collection encounters the distinct local and inherited UUIDs while constructing `Derived`. It throws `Damage::inconsistent`. The guard converts that exception to a reason-only `migration_conflict` before reaching the comparison that identifies the receiver and ancestor. Shared Python consequently exposes only the generic reason. The reference provider’s nearest-definition comparison preserves the local and ancestor descriptors for this sequence.

CORE-152 expressly includes derived concepts and requires the receiver, path, concept, property and both bindings. A caller cannot locate this conflict from the native error.

**Correction and closure.** Preserve both bindings and the handle path when resolving a prospective inherited-definition conflict. Add this exact derived case to shared conformance and assert `migration_conflict`, both handle UUIDs, the derived concept UUID, property name, both definition UUIDs and representations, and unchanged versions on both providers.

### P2-5 — Native protected-tail checking can return a different reason for the same structural conflict

**Location.** Engine `database.h` lines 2563–2581 runs the protected-tail pass first. `migration_publication.h` lines 452–455 throws `schema_changed` before comparing live bindings. `migration_metadata.h` lines 975–985 rejects a replacement of a prior binding. Test Python `_migration_publication.py` lines 711–718 runs the ordinary structural check first during final validation.

**State sequence.** Give `X` a published migration head and an existing property `sample` using `D1`. Create `C` as a live overlay. In an ordinary transaction on `C`, replace its `X.properties["sample"]` attachment with a valid, independently created `D2` of the same name. The local schema is well formed. The ancestor retains `D1`. Native rejects the changed protected descriptor with `schema_changed` before the structural pass. The reference provider reports `migration_conflict` and identifies the pair.

The existing protected-tail invariant still requires refusal. CORE-152 additionally specifies the public reason and diagnostic for an introduced incompatible fallback. A caller presently gets different recovery information depending on the provider.

**Correction and closure.** Give a demonstrated structural conflict the specified reason and detail while preserving the protected-tail proof for the rest of the edit. Run the headed replacement through both providers. As a control, exercise an edit that violates only the older protected-tail rule and preserve its existing rejection.

### P2-6 — A projected concept cycle escapes as Python `RecursionError`

**Location.** Test Python `_migration_publication.py` lines 581–596 calls `_nearest_definitions` on the prospective graph. `_migration_schema.py` lines 354–360 recursively expands parents with no active-path check. The handlers at `_migration_publication.py` lines 688–691 and 713–722 handle provider exceptions. Existing `schema.py` lines 203–213 explicitly recognizes cycles.

**State sequence.** Create independent concepts `X` and `Y` at `A`. On `C`, commit `X extends Y`. On `A`, stage `Y extends X`. Each edit is acyclic in its own transaction view. Projecting the second edit into `C` produces `X → Y → X`. The newly invoked nearest-definition walk recurses until Python raises `RecursionError`, which escapes the provider. The native walk detects the back-edge at Engine `schema.h` lines 135–148 and refuses the inconsistent prospective graph.

The ordinary structural check owns this traversal and must report a deliberate provider refusal when it cannot establish the prospective bindings. A Python interpreter stack failure provides neither a stable provider reason nor the cause.

**Correction and closure.** Detect a repeated concept on the active inheritance path while collecting prospective definitions. Return the agreed provider refusal and verify that both versions and previously captured schemas survive. Include a legal diamond sharing a concept as a positive control.

## Invariant analysis

- **Public behavior.** CORE-152 and the schema guide identify the triggering operation, no-head behavior, identity comparison and COW cutoff. The ordinary commit entry points reach the new guard. The no-head test covers independent same-type definitions, direct and transitive overlays, an unset slot, retained versions and refusal before a new ancestor revision. The diagnostic failures above arise on different public inputs.
- **Compatibility predicate and COW.** Native `migration.h` lines 71–76 and reference `_migration_schema.py` lines 51–63 compare UUID, name, type, shape, collection metadata and target. Native stops on the outgoing COW edge at `migration_publication.h` lines 462–469. Reference does so at `_migration_publication.py` lines 574–580. A live child can still compare against its COW parent’s own effective definition.
- **Prior publication paths.** Native `database.h` lines 1438–1457 preserves the sealed migration path. Merge passes `false` at lines 4175–4179. Reference merge passes `ordinary_edit=False` and separately handles migration sealing. The older map frontier remains conditional on map binding changes. Data-only edits exit the structural path before graph comparison. The problematic extra projections arise when schema calls are present.
- **Historical fixtures.** The reference patch is scoped to a test context. The native history author is a separate executable with a fixture-directory check and a bounded operation vocabulary. It retains the placement frontier. The replay-budget case still asserts the specific storage-limit text and unchanged versions and placement rows. I found no public bypass added to the native extension.
- **Existing evidence limits.** The equal-value placement test checks a real ownership-affecting move. It does not cover the ordinary equal scalar in P2-2. The derived lookup tests and the new transitive handle test do not exercise the derived schema conflict in P2-4.

## Next action

Keep Slice 0 off `main`. Address P2-1 through P2-6 in one remediation candidate, exercise the listed cases against the reference and native provider paths, and re-review the resulting exact tuple. No finding requires expanding the release target or implementing secondary handle links.