# Mixed parent handles implementation architecture — Safety-axis review

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` at gyldan-wz `c691e7350075c4eef1e7d432b6d3411562674f3c`, blob `95a1a9297badd38fe9d428d8776fa455f08f651f`. Draft implementation architecture, first review round, dated 4 December 2026.
**Baseline:** The controlling design is `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` blob `a04fedb5eed6371116ab69665412ce701df222cb`, at the same commit. Member repositories, all read with `git -C <member> show <sha>:<path>` and `git -C <member> grep -n <pattern> <sha>`:
- gyldan-core `f2305478…`
- gyldan-engine `53901d62…`
- gyldan-core-py `8cdaf7d8…`
- gyldan-python `777b2dc0…`
- gyldan-test-py `45e2b148…`
- gyldan-shared `29ecf672…`
- gyldan-shared-py `8987b889…`
- gyldan-catalog `006c256a…`
- gyldan-journal `6ba51a0a…`
- gyldan-mapped `39be3d15…`
- gyldan-memory `13085fcf…`
- gyldan-radix-map `5c0fd3a6…`
- gyldan-bplus-tree `06cf68fc…`
- gyldan-docs `38cba30e…`
- gyldan-files HEAD `65e76a04…`, consulted only for lock semantics.

I checked the full tuple at the start and again at the end of the review, and it was identical both times.
**Date:** 4 December 2026
**Axis:** Safety: what the text permits to go wrong, covering durable state, crash and replay, locking and races, landing order, and fail-closed direction. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — 0 P0, 0 P1, 3 P2, 4 P3. I pre-commit to GO on a revision that resolves P2-1, P2-2 and P2-3 as specified.

## 0. Evidence base

- **Implementation doc.** Read in full at the reviewed commit (280 lines).
- **Design.** Read in full (1005 lines), with emphasis on:
  - the winner rule (L161–199)
  - legacy merge evidence (L293–328)
  - strict approval and publication (L384–473)
  - the structural check and child creation (L475–558)
  - durable publication and recovery (L727–819)
- **Engine sources.**
  - `model_layout.h` L142–149, L572–611, L621–632 and L755–785: the slot cell encoding, `run_start` and the tombstone tag.
  - `model_view.h` L372–436: `ResolvedSlot` and `resolve_slot`.
  - `transaction.h` L940–980: commit slot writes pass `prepared.change`.
  - `unit_metadata.h` L1–130: persisted `UnitDescriptor`, which has no merge-source field, and `UnitMetadataVersion`.
  - `migration.h` L504–545: `check_structural_fallback`.
  - `database.h`:
    - L2346–2400: `capture_migration_views`, which discovers descendants only through the owner child registry
    - L2496–2590: the ordinary-edit gate and `reserve_publication_units`
    - L3140–3175: migration publication reservation
    - L4459–4515: `required_dependencies`, which under `adoption_only` excludes merge sources
  - `read_index.h` and `read_index_derived.h`: per-unit index and derived-set keying.
- **Shared sources.**
  - `authority.h` L18–340: `unit()`, `units_ordered()`, and the non-waiting `LockBusy → WriterBusy` path.
  - `native_factory.h` L440–480: the writer lease is taken at `begin()`. Also L520–535 and L686–730: child creation takes a lease on the child unit only.
  - `native_open.h` L395–430 and L1050–1085: the open plan adds `header.source` merge coordinates as dependencies and takes dependency writer leases.
  - `native_replay_plan.h` L1–68 and L320–365.
  - `unit_files.h` L15–45: `is_previous_journal_encoding` hardcodes records 1 and 2.
- **Shared-py.** `native/journal_upgrade.cpp` L111–124: `SourceEncoding {v1, v2, current = 3}` with a `static_assert` against Core's `record_encoding_version`.
- **Core.**
  - `schema/records.taut.py` L18–27: `Child`, `Begin` and `Merge` fields.
  - `record_codec.h` L22: `record_encoding_version = first().next().next()`, which is 3.
- **Catalog.** `catalog.h` L314–330 (`unsupported_parent_count`), `header.h` L248–253 and `inventory.h` L445–455.
- **Files.** REQUIREMENTS FILES-30, -33 and -38: locks are handle-owned and never wait, and a second handle is refused even within one process.
- **Workspace contracts.**
  - `DEPENDENCY_CONTRACTS.md` L125, maintenance exclusion: sorted writer locks, then non-waiting seal and maintenance leases.
  - `JOURNAL_FORMAT_UPGRADE_DESIGN.md` L1–80.
  - `AGENTS.md`, release compatibility policy.

## Problem, requirement provenance, and scope

- **Requested outcome.** The operator asked for an implementation architecture for the accepted mixed-parent design, including a ruling on whether a new member repository is needed, and then for this review. The decision at stake is whether implementation slices can begin from this repository mapping and landing sequence.
- **Authority.** The design is accepted and controlling. The AGENTS.md alpha policy says to land APIs, callers, derived formats, tests and docs together without shims. Every shipped journal format needs a tested conversion in the separate tool, and normal open of a recognized older format must report that an upgrade is required. Open design decisions are deferred and not reported: capture wire encoding, selector and fault spelling, and audit shape.
- **Necessity of the plan's prerequisites.**
  - It introduces no new infrastructure dependency. It reuses Authority leases, radix-map or B+ tree, and the upgrade tool.
  - I examined the existing supported routes for each reuse claim: the lease semantics, `run_start`, the replay dependency planning, the migration discovery walk, and the upgrade version dispatch.
  - The "no new member repository" verdict is a scope reduction, not an expansion, and it is supported. I found no safety invariant that loses a single enforcing owner because of it (see §2).
- **Scope discipline.** All findings below concern the implementation doc's own claims, mappings and landing order. None asks for changes to the design. Out-of-scope items were not examined: the workbench design, `gwz.conf`, and the design's correctness.

## 1. Findings

### [P2-1] The read path relies on `run_start` as "the writing change", but it records the start of a run of equal values and is absent for tombstones

- **Location.** Implementation doc §3, bullet 2: "The existing `layer_slot(...).run_start` already supplies the writing change." This flows into §2's test `frontier(pub(b))[a.handle] >= a.change`.
- **Violated invariant.** Design L163–168: "select the newest eligible local write to that slot … Keep its actual source handle and change number, including for a tombstone."
- **Evidence.**
  - Engine `model_layout.h` L582–589: when a commit writes a value equal to the prior stored value, `run = prior.run_start`. The cell therefore keeps the earliest change of the run, not the latest write.
  - `model_layout.h` L580: change metadata is encoded only under `if (value && (placement || change))`. A tombstone (`value == nullopt`) is encoded as tag 0, and L779–783 decode it as `Slot{true, true, nullopt}`, which rejects any trailing bytes. A tombstone therefore cannot carry a change number at all.
  - `transaction.h` L977: ordinary commits do pass `prepared.change`, so the run behaviour applies to normal writes.
- **Reproduction 1, same-value rewrite.** Use the design's shared-root shape:
  1. `R@2` writes `x=1`.
  2. `C@3` captures `R@2` and writes `x=2`.
  3. `R@5` writes `x=1` again, and its Begin does not observe `C`.
  4. `D` has an overlay link to `R` first and a COW link to `C@3` second.
  - Under the design, `R`'s latest eligible write is `R@5`. `R@5` and `C@3` are unordered, so the first link wins and `D` reads `x=1`.
  - Under the plan, `run_start` reports `R@2`. `frontier(C@3)[R] = 2 ≥ 2`, so `C@3` causally dominates and `D` reads `x=2`.
- **Reproduction 2, tombstones.** The design's effective-history fixture (L853–858) has `C@3` tombstone `y` after capturing `R@2`, while `R@5` writes `y`. The plan has no change number for the `C@3` tombstone, so the causal test is undefined. Any default chosen for it, such as treating it as before-first or as unordered, can flip which value wins.
- **Impact.** Point lookup, keyed enumeration, queries and history can silently return a value different from the one the recorded captures imply. Nothing reports a fault.
- **Remedy.** In §3, state that each slot cell (values and tombstones) must record the change of its latest local write. This is a new derived slot-cell field, allowed under the alpha derived-format policy, with a bumped derived format. Alternatively, derive the latest writing change from per-publication touch metadata with a stated cost. Remove the claim that `run_start` already supplies it.
- **Closure test.** Add both reproductions to the Core fixture corpus: the same-value rewrite at `R@5`, and the `C@3` tombstone against `R@5`. Run them for point lookup, keyed enumeration, query and `property_history`, with both link orders, on Memory and on Shared after journal-only replay.

### [P2-2] The atomic landing set omits the record-encoding bump and the recognized-old refusal, whose owner (gyldan-shared) is missing from the map

- **Location.**
  - Landing sequence, final paragraph: "slices 1–3 and 5's conversion step must reach `main` as one workspace commit set".
  - Slice 5 lists only core, shared-py, docs and gyldan.
  - The capability table places the upgrade row in gyldan-shared-py only.
  - §7 never states the record-encoding version change.
- **Violated invariants.**
  - AGENTS.md: normal open of a recognized older format reports that an upgrade is required and points to the tool.
  - The same policy requires every shipped format to have a tested conversion path.
  - `JOURNAL_FORMAT_UPGRADE_DESIGN.md` L7: recognized older formats, unrecognized formats and damage must have distinct outcomes.
- **Evidence.**
  - Core `record_codec.h` L22 sets `record_encoding_version` to 3.
  - Shared `unit_files.h` L20–24 hardcodes `is_previous_journal_encoding` to records 1 and 2. L37–43 returns `journal_upgrade_required` only for those two and `unsupported_format` for anything else.
  - Shared-py `journal_upgrade.cpp` L111–124 hardcodes `SourceEncoding {v1, v2, current = 3}`.
  - The schema change in slices 1–2 (Core `Child`, `Begin` and `Merge`; `records.taut.py` L18–27) needs a records-4 identity.
- **Interleaving A.** The set lands with the schema change, but Core's version stays at 3.
  - A records-3 journal from the shipped writer then passes `verify_journal_header` as current.
  - The new decoder reads old `Child`, `Begin` and `Merge` bodies.
  - If decoding fails, the user sees damage instead of "upgrade required".
  - If decoding succeeds on the field-numbered taut schema, old merges arrive without the no-source-evidence marker and are treated as full evidence. Converted views then change results silently, the outcome the design's legacy rule exists to prevent.
  - The tool also cannot tell old journals from new ones.
- **Interleaving B.** The set lands with Core bumped to 4 and the shared-py conversion step added, as the doc lists, but without the gyldan-shared change. Shared then reports `unsupported_format` for every records-3 catalog instead of `journal_upgrade_required`, which violates the policy.
- **Impact.** The landing order can leave `main` either misreading shipped journals or refusing them with the wrong diagnosis. This is the landing hazard named in the stakes.
- **Remedy.**
  - In §7 and the landing paragraph, name all of the following explicitly:
    - the bump of Core `record_encoding_version` to 4
    - adding records 3 to Shared `is_previous_journal_encoding` (`unit_files.h`), so it returns `journal_upgrade_required`
    - adding `SourceEncoding::v3` and its reader to the tool
    - updating the conversion-matrix rows in `JOURNAL_FORMAT_UPGRADE_DESIGN.md`
  - Add gyldan-shared to slice 5 and to the upgrade row of the owner map.
  - Make the recognized-old refusal part of the same atomic workspace commit set as the schema change.
- **Closure test.**
  - A records-3 fixture from the shipped writer is refused at normal open with `journal_upgrade_required`, and its files are left unchanged.
  - The tool converts it to records 4.
  - A records-4 journal opens normally.
  - The legacy-merge fixture (design L969–977) gives identical results after conversion.
  - A build in which Core is bumped but Shared is not fails a test.

### [P2-3] The landing order allows secondary live links on `main` before migration and structural discovery can see them

- **Location.**
  - Landing sequence: slices 1–3, which enable multi-link births including secondary overlay links, land as one set.
  - The committed-definition scan (capability row "Committed-definition scan, structural binding check, strict assessment") and the publication fence belong to slice 4.
  - The text adds that "the migration policy default in slice 4 apart from its live-view scan" can land independently. That implies the live-view scan follows later.
  - Slice 0 is "Independent of topology".
- **Violated invariant.** Design L509–511 and L396–412: the structural check is "a publication invariant for ordinary direct schema commits, explicit migrations, schema-changing merges and child creation". Discovery must include "receivers owned elsewhere" through secondary links.
- **Evidence.** Engine `database.h` L2378–2395: `capture_migration_views` finds descendants only by walking `UnitMetadata::children_metadata(parent.storage)`, the owner registry, and requires `birth->parent == parent.handle`. Under owner-only listing (design L712–718), a child `C` owned by `P` with a secondary live link to `A` is not in `A`'s registry. Both the ordinary-edit guard (L2546, L2573–2577) and migration publication (L3161) reserve and check only what this walk returns.
- **Reproduction.** On a `main` that has slices 1–3 but not slice 4:
  1. Create `C` with owner `P` and a live secondary link to `A`. `C` defines text `sample` in its own schema, which is a schema commit on `C` whose check walks `C`'s ancestry.
  2. `A` then makes an ordinary schema commit that adds numeric `sample`. Neither the slice-0 guard nor migration publication on `A` discovers `C`.
  3. The commit publishes durably, and `C`'s live fallback returns a numeric value under a text binding. This is the design's "observed single-parent gap", reintroduced through secondary links.
  4. Replay does not recheck it (design L779–788).
  - The strict-approval example (`A`, `P`, `C`; design L463–473) passes approval in the same way.
- **Impact.** `main` can commit structural conflicts and invalid migrations into durable journals. Nothing prevents a release being cut after the format set and before slice 4.
- **Remedy.** State that the committed-definition scan over secondary and transitive live links, and its consumption by the ordinary-edit guard, migration publication and the publication fence, belong in the same atomic set as the first commit that can create a secondary live link. Alternatively, state that creating secondary live links stays refused until slice 4 lands. Either way, record that no release may be cut between the two.
- **Closure test.** Before any secondary-link birth is accepted on `main`, run the design's structural qualification with a secondary live receiver owned elsewhere (design L914–921) and the strict-approval `A`, `P`, `C` example (L895–900) through Shared with two sessions. Both must refuse.

### [P3-1] The birth-admission cost is described as "briefly serializes against commits", but the leases refuse immediately for the whole transaction

- **Location.** §6, Birth admission: "Cost: a birth briefly serializes against commits on its live ancestors. Measure this in phase 3." Also the risks bullet on contention.
- **Evidence.**
  - Shared `native_factory.h` L440–478: a writer lease is acquired at `begin()` and held until the writer ends, not just at commit.
  - `authority.h` L248–262: `LockBusy` becomes `core::WriterBusy` immediately. FILES-33 says a lock never waits. FILES-30 and FILES-38 say the lock is handle-owned, so the same session's own open transaction on an ancestor also refuses.
  - Today's creation takes a lease on the child unit (`native_factory.h` L702) plus the owner's writer, not leases on grandparents.
- **Consequence.**
  - Every birth fails with `WriterBusy` while any overlay-only ancestor has an open write transaction in any process. This includes plain single-parent overlay births under a busy root, which succeed today.
  - `WriterBusy` names no unit, so a caller creating a child of an idle `P` cannot tell that `R` is the cause.
  - Phase 3 is asked to measure latency for a path that actually refuses.
- **Remedy.**
  - State the refusal semantics and the retry guidance.
  - Name the regression for single-parent births and either accept it explicitly or narrow the fence.
  - Specify that the owner lease taken for admission is the same proof handed to the owner's creation writer. A second `Authority::unit` call on the owner from the same session would self-refuse.
  - Add a diagnostic that names the busy unit.
- **Closure test.**
  1. Process 1 holds an open transaction on `R`.
  2. Process 2 creates an overlay child of `P`, which overlays `R`.
  3. Assert the documented outcome and diagnostic.
  4. Repeat with process 1's transaction in the same session.

### [P3-2] The frontier storage key names a "database-local unit ordinal" that does not exist

- **Location.** §2: "Use the existing radix-map over a database-local unit ordinal, or a B+ tree keyed by UUID."
- **Evidence.**
  - Engine unit metadata is persisted in the unit's own storage. `unit_metadata.h` L1–3 says "Every UUID/name field uses the unit's intern indexes."
  - The only ordinal is `ChildOrdinal`, a creation position local to each owner (L19–41).
  - No durable database-wide unit ordinal exists.
- **Consequence.** An implementer following the first option may assign ordinals per process and persist them in shared segments. Another process or a reopen would then map frontier entries to the wrong handles, and the winner rule would fail silently.
- **Remedy.** Require the frontier key to be durable within the storage that holds it: the UUID, or the publishing unit's own intern IDs. Bump `UnitMetadataVersion`.
- **Closure test.** Commit a frontier in process 1, reopen in process 2 from segments without replay, and check that winner results match a journal-only rebuild.

### [P3-3] The lazy-frontier fallback claims identical semantics, but persisted metadata lacks merge-source captures

- **Location.** Risks, "Frontier cost": "the fallback is lazy computation with a per-session memo. That keeps the same semantics at a higher read cost."
- **Evidence.** `UnitDescriptor` (`unit_metadata.h` L59–67) persists `base` (the Begin capture) but no merge source capture. Under Shared's `adoption_only` policy, Engine's `required_dependencies` explicitly treats merge source coordinates as "provenance, not physical data inputs" (`database.h` L4471–4476). Shared adds them back only in its open planner (`native_open.h` L406–415).
- **Consequence.** A lazy frontier computed from derived metadata alone silently omits merge-source evidence. The design's selected-merge example (L275–291) would then read `x = 1` instead of `x = 3`.
- **Remedy.** State that the fallback needs merge-source captures persisted in derived metadata, or read from journals, and that it uses the source-inclusive dependency set.
- **Closure test.** Run the merge-source-ordering qualification with the lazy fallback forced on, after cold reopen from segments.

### [P3-4] The no-source-evidence marker has no write-authority or decoder invariants

- **Location.** §7: "It sets the no-source-evidence marker on every converted `Merge`, so Core's `Merge` record needs that field." §2, first bullet.
- **Evidence.** The design says "The marker belongs to the converted record" (L324). The implementation doc does not say:
  - that runtime merge writers (Engine, test-py, any core-py record API) must never set it
  - what an absent field means in records-4 bodies
  - whether Engine or test-py replay checks it
- **Consequence.** One runtime path that sets the marker silently withholds causal evidence from a current-format merge, and no check detects it. A converter path that omits it changes converted results.
- **Remedy.** Specify:
  - only the upgrade tool sets the marker
  - Engine and the reference merge writers always write it false, and no public API exposes it
  - absent means false in records 4
  - the converter sets it on every merge from records 1–3
- **Closure test.**
  - Inspect a runtime-written merge and confirm the marker is false.
  - Confirm every converted merge from a records-3 fixture has it true.
  - Confirm the corpus case where a runtime merge marked by a defect would change the result is caught by a test.

## 2. Invariant analysis

The following attacks failed, and they are part of the result:

- **Frontier definition.** The pointwise maximum over the previous local frontier, the Begin occurrences plus their frontiers, and both merge captures equals the design's transitive observation closure. Local order is total per handle and causal pasts are downward-closed, so per-handle maxima are exact. Converted merges contributing only the destination base is consistent with design L293–312.
- **Frontier during replay and deferred initialization.** Shared's open planner adds `header.source` coordinates and the Begin base coordinates to replay dependencies (`native_open.h` L406–415 and L1060–1070) and replays required prefixes causally. Frontier inputs are therefore available when a publication is replayed. A child's frontier is needed only when the child itself initializes, so adoption-only replay of the owner needs none. The remaining hazard is the lazy fallback (P3-3).
- **Crash during frontier write.** Unit metadata is written in the same publishing writer as the descriptor (`write_preserving_children`), so the frontier is atomic with the publication and rebuilt from journals when segments are rebuilt. No partial-frontier state is reachable that segment publication does not already guard.
- **Deadlock under birth admission.**
  - Unit writer locks never wait (FILES-33), so the lease sets cannot form an AB-BA deadlock with ordinary writers, migration reservation (`reserve_migration_units` while holding the publisher) or open-time dependency leases.
  - The maintenance exclusion order (DEPENDENCY_CONTRACTS L125) holds, because births take no seal or maintenance leases.
  - A crash while leases are held releases them (FILES-34).
  - A forked session is refused (`authority.h` L258–260).
  - The cost is refusal, not deadlock (P3-1).
- **Birth vs. migration publication.** A birth that could join the affected set has an overlay-only path to the publisher, whose writer lease is held for the publisher's whole transaction, so the two are mutually exclusive. A COW-then-overlay path does not propagate, so it needs no lease. The birth check's reachable set equals the leased set.
- **Structural check reuse.** `check_structural_fallback` (`migration.h` L504–545) compares against `found->target->graph` and stops after the first COW ancestor (`break` after evaluating it), which matches design L517–523. The doc correctly lists the three required changes: new call site, every live link, every binding.
- **Read path per-handle reduction.** Keeping only a handle's latest eligible write at its maximum admitted bound equals the design's "retain that source's latest eligible write" (L169–170). With the frontier, the single-parent fast path can prove maximality without slot reads by checking each later layer's frontier. Only the change-number source is defective (P2-1).
- **Derived schema facts.** `DerivedStore` is keyed by the ordered per-layer `(handle, generation, epoch)` list. With the precedence list including repeated handles, equal keys imply equal winner-rule inputs for schema slots. I found no soundness gap.
- **No new member repository.** Each safety invariant has one enforcing owner, with Core fixtures cross-checked by Engine and test-py:
  - winner rule: Engine
  - durable topology and adoption: Shared plus the owner journal
  - lease composition: Shared
  - conversion: the shared-py tool
  - recognized-old refusal: Shared, missing from the map and covered by P2-2

  No invariant is split without an end-to-end enforcer.
- **Catalog.** `catalog.h` L322 and `inventory.h` L445 also reject more than one parent (`unsupported_parent_count`), which the owner map does not list. These fail closed at creation and are caught by any slice-2 test. Not a safety defect.

## 3. Risks and next action

- **Required revision.**
  - P2-1: specify a real last-writing change, including for tombstones.
  - P2-2: complete the atomic format set with the version bump and the gyldan-shared refusal.
  - P2-3: bind secondary-link discovery and the publication fence to the first commit that can create secondary live links.
- **P3 items.** These are text fixes worth taking in the same revision.
- **Residual risk after revision.**
  - Birth refusal under busy ancestors may prove operationally unacceptable once measured. That would reopen the "no new lock kind" choice; a shared and exclusive schema fence is available in Files (FILES-39).
  - The per-field decisions on embedded flat captures, already listed as a risk, must be made before slice 1 lands.
- **Target.** `main`, GyldanDB alpha. No release slot is assigned.
