# Mixed parent handles implementation architecture — Consistency-axis review

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` at gyldan-wz `c691e7350075c4eef1e7d432b6d3411562674f3c`, blob `95a1a9297badd38fe9d428d8776fa455f08f651f`. Draft implementation architecture, first review round. Controlling design: `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md`, blob `a04fedb5eed6371116ab69665412ce701df222cb`, accepted at `89c18b2` with P3 text corrections at `64f6ac7`.
**Baseline:** gyldan-core `f2305478`, gyldan-engine `53901d62`, gyldan-core-py `8cdaf7d8`, gyldan-python `777b2dc0`, gyldan-test-py `45e2b148`, gyldan-shared `29ecf672`, gyldan-shared-py `8987b889`, gyldan-catalog `006c256a`, gyldan-journal `6ba51a0a`, gyldan-mapped `39be3d15`, gyldan-memory `13085fcf`, gyldan-radix-map `5c0fd3a6`, gyldan-bplus-tree `06cf68fc`, gyldan-docs `38cba30e`. I read the sources with `git show <sha>:<path>` and `git -C <member> grep -n <pattern> <sha>`. I checked the tuple at the start and again at the end, and it had not changed.
**Date:** 4 December 2026
**Axis:** Consistency of the document against the accepted design, the dependency contracts, the workspace release policy, and the code seams it cites. The review is independent, adversarial and read-only. The other axis runs in parallel, and nothing here depends on it. The lane owner files this report verbatim.

**Verdict: NO-GO.** 0 P0, 0 P1, 3 P2, 5 P3. Every blocking finding has a bounded text-only fix. I pre-commit to GO on a revision that resolves P2-1, P2-2 and P2-3 as specified.

## 0. Evidence base

- **Object and design.** I read both in full. The object has 280 lines and the design has 1005.
- **Contracts.**
  - `dev-docs/DEPENDENCY_CONTRACTS.md`: rows 16–32, 106, 126 and S-05, lines 414–430.
  - `dev-docs/JOURNAL_FORMAT_UPGRADE_DESIGN.md`: the conversion matrix and tool acceptance criteria, lines 13–50.
- **Engine.**
  - `database.h`: 228–273 for `capture_unlocked`, `capture` and `historical`; 2340–2400 for `capture_migration_views` and its registry-based descendant walk; 2525–2569 for the ordinary-edit gate.
  - `migration.h`: 71 for `copy_compatible`; 505–550 for `check_structural_fallback`.
  - `model_view.h`: 365–440 (`ResolvedSlot`, `resolve_slot`) and 1623 (`layer_slot`).
  - `model_layout.h`: 140–150, 572–632 and 760–780 (`encode_slot` and the slot metadata decode).
  - `transaction.h`: 950–985.
- **Core.**
  - `schema/records.taut.py` lines 17–41.
  - `identities.h`: the `Version` class.
- **Catalog.**
  - `catalog.h`: 319–327 and 407–433.
  - `header.h`: 248–253.
  - `inventory.h`: 25–26, 158–170, 445–454 and 486–503.
- **Shared.**
  - `authority.h`: 275–315, covering `Authority::unit` and `units_ordered`.
  - `native_factory.h`: 440–475, where the writer lease is taken at `begin()`, and 244.
  - Other single-parent checks: `discovery.h:183`, `native_open.h:1414` and `native_replay_plan.h:209`.
- **Mapped.** `segment_files.h:365` and `types.h:281` use exact, order-preserving parent comparison.
- **Python side.**
  - shared-py: `pyproject.toml` scripts (`gyldan-shared`, `gyldan-journal-upgrade`) and `native/journal_upgrade.cpp` 95–125.
  - gyldan-python: `migrations.py:1062`.
  - core-py: `src/gyldan_core/migrations.py:90`.
- **Requirement IDs located.** SHR-64 and SHR-101 (Shared requirements 524 and 551), PYC-34 and PYC-40 (core-py requirements 170 and 188), Engine requirements 592–599, and Catalog requirements 161, 499 and 590.

## Problem, requirement provenance, and scope

- **Requested outcome.** The operator asked for an implementation architecture for the accepted design, and asked whether a new member repository is needed or whether every capability already has a natural home.
- **Authority.** The authorities are the accepted design, AGENTS.md (alpha policy: land APIs, callers, derived formats, tests and docs together; give every shipped journal format a tested upgrade path; never leave `main` writing a format the tool cannot convert), and the dependency contracts.
- **The "no new member repository" verdict holds.** Every capability maps to an existing owner without a dependency inversion:
  - Query sits below Core (contract row 17), so a capture library below Core would need its own coordinates.
  - Engine has no filesystem dependency.
  - Catalog reads only header UUID lists.
  - Journal frames opaque payloads.
- **Necessity.** No proposed prerequisite adds infrastructure. The causal frontier is new derived Engine metadata, which the alpha policy allows.
- **Scope.** The object proposes no out-of-scope component changes. The defects are in how it states seams, landing order and ownership, not in what it authorizes.

## 1. Findings

### [P2-1] The atomic landing set leaves `main` able to create secondary live links before the secondary-link publication checks and mixed-provenance migration on read exist

- **Location.** Landing sequence table and the paragraph after it (object lines 248–261). Capability-map rows 61 and 63.
- **Violated invariant.** The design (lines 509–511) makes the structural binding check a publication invariant for ordinary schema commits, explicit migrations, schema-changing merges and child creation, covering secondary and transitive live receivers (lines 396–412 and 477–488). Replay never re-checks a committed publication (lines 779–788). A conflict committed without the check therefore persists in the journal.
- **The defect.**
  - The object makes slices 1–3 plus slice 5's conversion step the minimum atomic set, chosen only by journal convertibility.
  - That set ships multi-link creation (slice 3) and owner-only listing (slice 1).
  - The committed-definition scan and publication fence are in slice 4, which is outside that set. The text says slice 4's policy default can land independently "apart from its live-view scan", but never places the live-view scan.
  - "Migration on read across mixed provenance" (row 63) appears in no slice at all.
- **Reproduction against current code.**
  - Today's descendant discovery walks only the owner registry: `children_metadata(parent.storage)` in `capture_migration_views`, `database.h` 2380–2390.
  - Land the atomic set. Create `C` owned by `P` with a secondary overlay link to `A`. This is the design's Example at lines 463–473 and its single-parent-gap shape at lines 548–556.
  - Commit `A`'s schema change. `C` is not in `A`'s registry, so neither slice 0's guard nor the existing migration guard finds `C`. The incompatible binding commits.
  - A later `C` read returns numeric data through a text declaration, and replay preserves it.
- **Secondary inconsistency.** The object says separate landings each leave `main` green. That is not true of slice 1: it changes `core::Version`, which Engine uses at about 29 sites across 8 headers, but slice 1 lists no Engine.
- **Impact.** Following the sequence as written commits exactly the live-binding conflicts the design exists to prevent, and they persist in journals on `main`.
- **Remedy.** Define the atomic set by safety as well as convertibility. Multi-link creation must not reach `main` without:
  - the committed-definition scan with the structural check over secondary and transitive live receivers;
  - the publication fence;
  - mixed-provenance migration on read, assigned to a named slice.

  Say explicitly that slices 1–3 are review gates on a branch, not separate green landings on `main`.
- **Closure test.** The revised table places every capability-map row in a slice. The atomic set includes the live-view scan, the fence and migration on read. The design's secondary-receiver structural fixture (lines 914–921, the "secondary live receiver owned elsewhere" case) appears in the gate of the first slice that can create a multi-link child.

### [P2-2] The cited `run_start` seam does not supply the writing change the winner rule needs

- **Location.** §3, object lines 152–153: "The existing `layer_slot(...).run_start` already supplies the writing change." The same assumption feeds §2's test.
- **Violated invariant.** The design (lines 165–168) says to "select the newest eligible local write … Keep its actual source handle and change number, including for a tombstone".
- **Evidence.**
  - `encode_slot` (`model_layout.h` 578–619) writes slot metadata only when `value && (placement || change)`.
  - The decoder raises `Damaged(invalid_value, "slot metadata on non-value cell")` (`model_layout.h` around 770). A tombstone cell therefore never carries `run_start`.
  - When the prior local value equals the new value, `run = prior.run_start` (lines 582–586). The field is the start of an equal-value run used for binding provenance (`ResolvedSlot::binding_source`, `model_view.h` 374–380). It is not the latest writing change.
- **Reproduction.** Use the design's effective-history fixture (lines 853–858):
  1. `C@3` writes a tombstone for `y` after capturing `R@2`.
  2. `layer_slot` at `C@3` returns no `run_start`.
  3. The frontier test in §2 has no `a.change` for the tombstone. It cannot establish that `C@3` follows `R@2`, so the receiver cannot mask `y` as the design requires.

  A second case applies wherever an equal-value write is applied as an effective write, for example a keyed re-placement. `R@2` writes `x=1`, `C@3` captures `R@2` and writes `x=5`, and `R@7` rewrites `x=1`. `run_start` reports `R@2`, so `C@3` appears causally later than `R`'s write and wins, even where the design would break an unordered `R@7` and `C@3` tie by link precedence.
- **Impact.** An implementer who trusts the seam produces wrong winners and wrong tombstone masking in lookup, queries and history.
- **Remedy.** State that the read plan needs the last writing change per slot, including tombstones. That means either a new slot-metadata field (a derived-segment format change the alpha policy allows) or a per-slot lookup through the existing `read_index` history source. State that `run_start` stays binding provenance only.
- **Closure test.** The revised §3 names the source of the writing change for tombstones and equal-value rewrites. The Core fixture corpus includes a tombstone overwrite (`C@3` over `R@2`) and an equal-value rewrite tie case.

### [P2-3] The `require_repair` default is assigned only to gyldan-python, but core-py's public `MigrationProposal` still defaults to `retain_existing`

- **Location.** Capability-map row 68 and slice 4 (object line 254), which list gyldan-python's `migrations.py` and do not list core-py.
- **Violated invariant.** The design (lines 386–392) says "Default new migration proposals to `validator_policy="require_repair"`". The strict-approval qualification (lines 895–898) requires that an omitted policy and explicit `require_repair` report the same blocking `C` record.
- **Evidence.**
  - `gyldan-core-py/src/gyldan_core/migrations.py:90` has `validator_policy: ValidatorRetention = ValidatorRetention.RETAIN_EXISTING`.
  - `gyldan-python/src/gyldan/migrations.py:1062` holds a separate default.
- **Reproduction.**
  1. Implement as mapped.
  2. Through the provider-neutral core-py API, build `MigrationProposal` without a policy for the A/P/C example. It still uses `retain_existing`.
  3. `C`'s stored `quality = -1` is retained under the legacy rule, and approval can pass where the design requires refusal.
- **Impact.** The two Python layers disagree (a parity defect), and the strict-approval contract is violated at the provider API.
- **Remedy.**
  - Add gyldan-core-py (the `MigrationProposal` default plus conformance) to row 68 and to slice 4.
  - Add gyldan-test-py if it relies on the core-py default.
  - Add the Core requirement and public docs text for the default.
- **Closure test.** Row 68 and slice 4 list core-py. Slice 4's gate includes the omitted-policy A/P/C case run through both the core-py provider route and gyldan-python.

### [P3-1] The capability map omits contract and requirement documents that the design and workspace rules require to change

- **Location.** The requirements row (line 51 lists Core only), the docs row (line 71), slice 0 (which lists no docs), and §7.
- **Missing items.**
  - **Workspace contract.** DEPENDENCY_CONTRACTS S-05 (lines 422–425) says "inheriting multiple handles is deferred; first-build readers refuse such input". Row 126 says the same, and row 106 describes the token as an "ancestry vector". The object's headline claim depends on these contracts but never schedules their amendment.
  - **Shared requirements.** SHR-64 and SHR-101 (design lines 107–110).
  - **core-py requirements.** PYC-34 and PYC-40 in its REQUIREMENTS, plus `CATALOG_AND_HISTORY_API.md` (design lines 103–106).
  - **Engine and Catalog first-build constraints.** Engine REQUIREMENTS 592–599 and Catalog REQUIREMENTS 161, 499 and 590 (design lines 112–113).
  - **Conversion matrix.** The matrix in `JOURNAL_FORMAT_UPGRADE_DESIGN.md`, and the converter's reported reconstruction policy naming the converted-merge rule (design lines 808–811; acceptance in the upgrade design at lines 47–50). §7 mentions only "user documentation".
  - **Slice 0 docs.** Slice 0 changes ordinary-edit behaviour, which now refuses with `migration_conflict`, but schedules no Core requirement or gyldan-docs migrations-reference update.
- **Violated invariant.** The AGENTS.md alpha policy says to update APIs, callers, tests and documentation together. The upgrade design says every format-changing release ships the tested matrix and the policy report.
- **Impact.** Landed code contradicts settled contracts and requirement IDs. The upgrade release misses a required report item.
- **Remedy.** Add rows, or extend the existing rows, for each document above. Add the reconstruction-policy report line to §7. Add Core requirements and docs to slice 0.
- **Closure test.** Every requirement ID and contract section the design names maps to a row and a slice.

### [P3-2] The Catalog and Shared parent-count and order-normalizing checks are not mapped

- **Location.** Rows 64 and 66.
- **Evidence.**
  - Row 64 replaces only `header.h`'s `invalid_parent_order` (lines 248–253).
  - Not mapped in Catalog: the `unsupported_parent_count` refusals at `catalog.h:322` and `inventory.h:445`; `noncanonical_parent_order` at `inventory.h:453`; and the `detail::normalized(...)` comparisons, which sort parent lists before comparing, at `catalog.h:418` and 433 and `inventory.h:165`, 486 and 496.
  - Not mapped in Shared: the single-parent checks at `discovery.h:183` and `native_factory.h:244`.
- **Violated invariant.** The design (line 749) says to "preserve semantic link order in header and inventory checks". Order is now precedence.
- **Impact.** If the normalized comparisons are left in place, files of one unit whose parent lists differ only in order are reported as agreeing. That hides an ancestry disagreement that now changes read precedence.
- **Remedy.** Name these sites and require order-preserving equality.
- **Closure test.** A catalog fixture where two files of one unit list the same parents in different order is reported as conflicted.

### [P3-3] Two claims in the frontier and birth-admission mechanics do not hold against current code

- **"Existing … database-local unit ordinal" (line 133).** No such ordinal exists. Engine and Shared have only per-owner child ordinals (`ChildOrdinalCodec`). In Shared, a runtime-assigned ordinal stored in persisted per-unit derived segments would be read differently by another process. Required fix: specify a stable key, either UUID-keyed or a persisted ordinal, or drop the option.
- **"A birth briefly serializes against commits" (lines 219–220).** The Shared unit-writer lease is taken at writer `begin()` (`native_factory.h` 440–460) and is non-waiting: `acquire` throws `WriterBusy`. Birth admission therefore fails, rather than waits, whenever any overlay ancestor has an open writable transaction in any process. That includes single-parent overlay births up to the root. The phase-3 measurement aims at the wrong quantity. Required fix: restate the cost as conflicting with whole writable transactions, and choose wait or fail as an explicit behaviour.
- **Closure test.** The revised text names the key and states the lease scope and the contention outcome.

### [P3-4] The extraction criterion names a consumer that would not require extraction

- **Location.** Lines 37–43.
- **The defect.** The criterion says to extract to a new repository "if a second production C++ consumer appears", and names Shared replay planning as a candidate. Shared already depends on Engine (contract row 32), so it can include Engine's `capture/` header group directly.
- **Impact.** The trigger is unreliable and could prompt an unnecessary new repository.
- **Remedy.** Make the criterion "a production consumer that must not depend on Engine".
- **Closure test.** The criterion names no consumer that already depends on Engine.

### [P3-5] The status paragraph contradicts the body and the design's state

- **Location.** Lines 3–8 against line 93.
- **The defect.**
  - The status says the pass "does not settle the open questions". §1 says "The open decision on equality and round trip is settled here." The design lists that decision as open (lines 1002–1003).
  - The status also says it was written "while its final consistency and safety reviews run" and is aligned with `89c18b2`. The design was already accepted, the `64f6ac7` corrections were applied, and the body reflects them.
- **Impact.** A reader cannot tell whether graph equality and round trip are decided. The doc claims to settle a decision the controlling design leaves open, without that authority.
- **Remedy.** Recast §1's encoding and equality as a proposal subject to the open decision. Update the status to say the design was accepted at `89c18b2` and amended at `64f6ac7`.
- **Closure test.** No sentence claims to settle a design open decision, and the status matches the design header.

## 2. Invariant analysis

These attacks failed and are part of the result:

- **Repository ownership.** No capability inverts a contract. The capture and causal code sits in Engine and depends on Core. Catalog reads only parent UUID lists. Journal is untouched. Memory is assembly only. Mapped compares parents exactly and in order (`segment_files.h:365`, `types.h:281`), so "Mapped: no change" holds.
- **Causal frontier.** It matches the design's rule:
  - local order, recorded `Begin` occurrences plus their transitive frontiers, and both merge captures;
  - converted merges contribute the destination base only;
  - masked-branch witnesses count;
  - absence from a frozen capture contributes nothing.

  Including the previous local frontier makes each frontier downward-closed per handle, so a single maximum per handle represents it. "Derived, not journal format" agrees with the alpha policy, because it is rebuilt deterministically from recorded captures. The 61-entry bound is R plus 60 handles. The only defect is the input seam in P2-2.
- **Child-creation structural check.** `check_structural_fallback` (`migration.h` 505–550) returns early for a COW child. It compares against `found->target->graph`, the ancestor's whole effective schema including COW-inherited definitions, and breaks after checking an ancestor whose own link is COW. That matches the design's birth binding set (lines 517–523). The noted differences hold: a new call site, all bindings rather than `changed_names`, and no grandfathering clause. §6's lease set ("overlay-only paths through each live direct link") states the full overlay-only closure correctly. §5's "each of the prospective child's live links" should use the same wording, but this is not a separate defect.
- **Other seams confirmed.**
  - `copy_compatible` at `migration.h:71`.
  - The ordinary-edit gate at `database.h` 2545–2569 returns early when there are no heads and no map schema.
  - `capture_unlocked` runs under the `metadata` lock.
  - The `Child`, `Begin`, `Merge`, `MapActivation.before` and `BindingSource.supplied_by` fields exist as described.
  - `Authority::unit` and `units_ordered` exist and take leases in sorted order.
  - The `gyldan-shared` and `gyldan-journal-upgrade` entry points exist.
  - The fixtures file `builtins.v1.json` exists.
- **Legacy merge.** The marker field is in §7 and slice 5 (Core). The upgrade step keeps both captures ("rewrites `Begin` and `Merge` captures as linear graphs"). §6 builds replay dependencies from every recorded occurrence, which still includes a converted merge's source capture. This is consistent with design lines 772–775, though stating it explicitly would help.
- **Slice 0 independence.** It holds for topology and journal format: it uses existing registry discovery for single-parent chains. Its only gap is documentation, covered in P3-1.
- **Owner-only listing, the CORE-21 refusal and explicit merge destinations** are all mapped (rows 51, 53 and 59, and slice 1).

## 3. Risks and next action

- **Residual risks.** Frontier storage cost and contention from birth admission remain open measurement items, and P3-3 sharpens the second. The read-version token and Python `Version` lockstep is correctly flagged.
- **Next action.** Revise the object to:
  - define the atomic landing set by safety as well as convertibility (P2-1);
  - replace the `run_start` seam claim with a real source for the last writing change (P2-2);
  - add core-py to the policy-default row and slice (P2-3);
  - apply the P3 text corrections.

  Then re-review on this axis. The revision needs no design change.
