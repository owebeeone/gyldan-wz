# Map insertion order design review 3 — Consistency and Surface

**NO-GO.** Two P2 findings block acceptance. The transformed merge planner can move a later converter’s append ahead of an earlier converter’s replacement. The activation record format also omits repeat identity for a placement that the draft allows an activation row to own.

**Reviewed draft** `MAP_INSERTION_ORDER_DESIGN.md` at `2310d97f8ee02eb3bde2bb66d746413b6f498d4f`, targeting `main` for the next GyldanDB alpha. Independent, peer-blind design review on 30 November 2026, Australia/Sydney.

## Prior-finding closure

I retraced the original Consistency findings and the cases assigned in the second remediation plan. Closure applies to the design text. The proposed implementation cases remain unrun.

| Prior finding | Retrace and disposition |
| --- | --- |
| Consistency P2-1 — Existing keyed data exposed as a map | **Closed.** A direct list-to-map publication initializes sparse positions in numeric order, including inherited keys and keys owned by live overlays. The publisher records the activation without writing child slots. The raw incarnation survives a lower-layer value update and changes after a committed deletion and later insertion. Bootstrap initializes populated built-in maps in change one. Cases 3 and 7 cover snapshots and replay. |
| Consistency P2-2 — Exported provisional rank can be reused by its source | **Closed.** A selected merge of a detached child’s `x` allocates in the receiver’s namespace. The child can materialize and delete `x`, then allocate the same numeric rank for `y` without matching the receiver-owned token. The receiving-only `p` then `c` case likewise promotes `c` above the receiver’s high-water. Cases 6 and 11 exercise repeats and replay for those stable-binding paths. |
| Consistency P2-3 — Migration freshness and receipts omit order | **Closed for the original cases.** Ordered observations cover cursor attachment, same-base admission and final seal. Admission substitutes the publisher’s pending old-epoch delta at its actual position in the assessed views. The final seal preserves that old-input comparison while allowing a validated target edit at the same raw address. Final receipts use the committed traversal, including a terminal move. P2-7 concerns a separate gap in the encoding of repeat provenance when activation supplies the placement. |
| Consistency P2-4 — Mandatory tests require the excluded decorator work | **Closed.** Explicit definitions exercise the existing generated-object path for scalar and reference-valued maps. Case 1 makes decorator parity conditional on the separate patch. |
| Consistency P2-5 — Independent sibling activations reject a valid join | **Closed.** Applicability is local to each scope and ordered parent projections supply placements for surviving keys. A common root is deduplicated only for a compatible capture. A lower-parent-only key can receive its own scope’s placement, and a joined append starts above every contributing placement. Case 9 exercises an existing shared descendant, a fresh COW join and tombstone masking. |
| Consistency P3-1 — Imported per-hop no-op rule is value-only | **Closed.** Draft line 106 gives the amended rule for both §7.3 and its incorporated plan. Value, presence and placement participate in the admitted effect comparison. An equivalent single-group repeat elides. |
| Remediation case 8 — Parent later attaches the child’s map definition | **Closed.** The child’s winning attachment and shape provenance remain stable. Its activation supplies `1, 2`, and the child-authored move of `0` supplies the tail. A later descendant visits the child projection in the same order. Fixed and COW captures use their pinned topology and roots, including after reopen and replay. |
| Remediation case 11 — A fresh transformed replacement reverses its order | **Closed for one group.** `a, b, c` and `c, b, a` have different group digests, so all three members receive new placement, including `b`. An equivalent selected or full repeat can retain the compatible sequence. P2-6 extends the attack to multiple approved steps contributing to one map. |

## Changed-range analysis

Relative to `c664e9d2f043a74b733e046cd537f651f5aa8f87`, the material changes establish schema-occurrence provenance and ordered parent projections at draft lines 46–62, add admission and final-seal comparisons at lines 76–82, and replace per-entry promotion with group-based promotion at lines 96–106. Lines 116–118 update activation encoding and replay. Cases 8–11 supply the focused closure scenarios. I also compared the initial draft at `620f3d59144bd7a1f35304f8c180d94d039ac28a`.

P2-6 is a new architectural defect in the composition of the ordered groups introduced in this revision. P2-7 is a serialization omission in the existing stable-promotion and receipt obligations. [Reviewed draft](</C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-3-c17rj67i/MAP_INSERTION_ORDER_DESIGN.md>).

## 0. Evidence base

All eleven pinned heads matched at the beginning and end. I read the Python README and collection requirements before reading the design and source, then inspected the committed drafts, prior Consistency reports, remediation plans and pinned source. The counterexamples below are source and design traces. I ran no tests or builds and wrote no files.

| Repository | Verified HEAD |
| --- | --- |
| Workspace | `0c559592fd3766bb25723f9ee91f994bf9ed547e` |
| gyldan-core | `a1ca59422f574e72182125ec5956d0b02300c73f` |
| gyldan-core-py | `3284868dbdfd0dca5100ca4bb36b9359e6240c9a` |
| gyldan-engine | `b25756cb5d991eaa3f3a186bf40036721caa4b0c` |
| gyldan-python | `357b759a8c03c2c11cc7baee5f2ce0e106a5a2f7` |
| gyldan-shared-py | `5b50b23ed06afb554d2849aeac3285865887ced3` |
| gyldan-test-py | `c96e420b793ff8ef8b03f2cc0eeaf8819a4439f1` |
| gyldan-shared | `e6a41aaedf018641202a3017feb35b0dba7c753a` |
| gyldan-journal | `0246714c7103c3e3aaf59915e49e802a935f2af2` |
| gyldan-store | `8feaba2c21ff45c1cc0172b23dd47711f1226af0` |
| Design checkpoint | `2310d97f8ee02eb3bde2bb66d746413b6f498d4f` |

## Problem, necessity and authorized scope

The requested outcome is persisted Python insertion order, with positional stability on update and movement to the end on removal and reinsertion, including an equal-value reinsertion. The operator accepts deterministic composition for independently edited layers and requires design acceptance before implementation. The recorded scratch probes agree with the source. Python’s flush compares staged values by key, Engine elides a restored value, and native key enumeration sorts the surviving slots. Iteration changes and journal reconstruction both lack the discarded move. An ordinary store property is handle-local and neither inherits nor merges under CORE-112. [Python flush](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:782), [Engine preparation](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:626), [Engine key enumeration](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/model_view.h:376), [CORE-112](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:645).

Versioned slot effects, captured ordered reads and provider parity are supported by the existing Core, Engine and Python boundaries. Shared must consume the new application and model epochs. JRN-18 already hands the application encoding version back to its caller, and Shared already defines refusal for an unknown application encoding and replay of committed records. The pinned explicit-schema route establishes independence from the decorator work. The workspace policy governs the alpha format boundary. [Native map declaration](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_native_contract_edges.py:25), [Reference map declarations](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/conftest.py:21), [JRN-18](/E:/projects/limbo/gyldan-wz/gyldan-journal/dev-docs/REQUIREMENTS.md:114), [SHR-73](/E:/projects/limbo/gyldan-wz/gyldan-shared/dev-docs/REQUIREMENTS.md:632), [Shared replay](/E:/projects/limbo/gyldan-wz/gyldan-shared/dev-docs/REQUIREMENTS.md:439), [Workspace release policy](/E:/projects/limbo/gyldan-wz/AGENTS.md:3).

## 1. Findings

### [P2-6] Reuse across ordered groups can move a later append ahead of its own prefix

Draft lines 96–102 validate the retained prefix separately within each ordered group. The receiving allocator orders new allocations by group, but a reuse decision checks only the tokens of the current group. One approved merge hop can run several stored transitions, with a later transition writing a compatible map carried through from the earlier one. This is a single receiving publication over one conversion path. [Migration contract §7.3](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:1045), [Engine mapped selection and transition chain](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_merge.h:204), [Conversion carry-through](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:635).

Use a COW child on the old schema and a receiver with two approved receiving transitions. Select the complete old input so both steps’ outputs are authorized, and materialize the receiver before the test to isolate the import path. Transition A assigns `a, b, c` to the target map. Transition B carries that map forward and appends `d`. The first import publishes `a, b, c, d`. A second valid detached invocation makes A assign `c, b, a` with the same typed values. B still appends `d` to the detached map. A’s group digest changes, and all its members allocate above the previous high-water. B still has the one-entry `insert d` group with the same recipe and can retain its earlier token. The committed order becomes `d, c, b, a`, although the admitted detached result was `c, b, a, d`. Another equivalent execution can elide and leave the wrong order in place. The draft permits fresh valid output variation, and the baseline validates each step’s declared inputs and outputs. [Draft placement rules](</C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-3-c17rj67i/MAP_INSERTION_ORDER_DESIGN.md:96>), [Engine output authorization](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:953).

Require retention and allocation to satisfy the final admitted order constraints across surviving groups in the same collection. Preserve the placements of unselected keys. Extend case 11 with this two-edge receiving-only path. Check `a, b, c, d`, then `c, b, a, d`, then unchanged ranks and change number on a repeat after reopen and forced replay.

### [P2-7] Activation-owned repeat identity has no durable encoding

Draft line 102 allows a promoted member’s repeat recipe to reside in the simultaneous activation effect. Lines 56 and 116 define each activation row by typed key, raw incarnation and placement, and line 118 makes replay consume those rows. The set record has an optional recipe field. The activation row has no such field and the draft imposes no required link to a set record containing the recipe. Line 84 also uses final repeat provenance when computing the receipt’s patch rows. [Draft activation encoding](</C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-3-c17rj67i/MAP_INSERTION_ORDER_DESIGN.md:116>), [Migration receipt contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:195).

Stage an approved transition that changes the effective map definition. In that same attempt, materialize a converter-authored replacement, then commit with the activation effect as the specified owner of its resolved position and recipe. The existing contract permits migration work in the staged publication, and Engine provides materialization in the active transaction. The live plan can supply the recipe to receipt finalization. The specified activation bytes reproduce the position on forced replay but omit the recipe. Consequently the rebuilt view cannot recover the same repeat identity or reconstruct that patch row’s receipt preimage from the specified records. [Schema publication contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:980), [Engine materialization](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:2802), [Engine receipt finalization](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1425).

Encode optional repeat provenance in the activation row and validate it during application, or require a unique durable set-record owner with an explicit binding to the active placement. Add a simultaneous activation and conversion case. Compare the effective recipe, receipt preimage bytes and placement across live state, warm reopen and forced replay. Verify equivalent admission reuses the resulting position where the same recipe applies.

## 2. Invariant analysis

The ordinary replacement algorithm retains the longest feasible prefix, removes absent keys and appends the suffix in intended order. An explicit reinsertion forces a placement effect even for the terminal key. The draft amends CORE-55, CORE-64, CORE-78, CORE-100–103, ENG-25, ENG-28, ENG-90–95, PY-83–84 and TPY-15–16 where typed-value-only rules previously controlled the result. The per-hop amendment covers the old value-only sentence. CORE-54 and raw migration keys keep their canonical traversal, and the added ordered evidence uses the existing ReadEvidence address. [Core value and key rules](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:508), [Engine ordinary commit](/E:/projects/limbo/gyldan-wz/gyldan-engine/dev-docs/REQUIREMENTS.md:101), [Reference collection rules](/E:/projects/limbo/gyldan-wz/gyldan-test-py/dev-docs/REQUIREMENTS.md:84), [Migration digest contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:274), [Per-hop comparison](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:811).

### Surface

The existing flow starts with a transaction and an explicit map property, then uses `ObjectHandle.create` or mapping assignment. A map created as `b, a, c` keeps that order when `a` is updated, and becomes `b, c, a` when `a` is removed and restored. Fixed views keep the older order. A provider snapshot after a buffered edit reaches the provider retains that pending order through rollback, while `current(obj)` reads committed state. A fresh Test Py session exercises logical reopen and Shared exercises file-backed reopen. The proposed `reading` selector defaults to canonical order and participates in cache identity. [Python README](/E:/projects/limbo/gyldan-wz/gyldan-python/README.md:8), [Python collection and committed-view contracts](/E:/projects/limbo/gyldan-wz/gyldan-python/dev-docs/REQUIREMENTS.md:575), [Core Py reading and snapshot API](/E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/OBJECT_LAYER_API.md:14).

`KeyMap` accepts raw lookup keys and yields `QueryKey` on iteration. Tagged keys or a `KeyMap` constructed from pairs can preserve `True`, `1` and `1.0` as distinct entries, in the supplied sequence. Zero normalization and NaN refusal remain covered. The surface uses existing Python operations and has no CLI addition. [KeyMap implementation](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/keys.py:8), [PY-99](/E:/projects/limbo/gyldan-wz/gyldan-python/dev-docs/REQUIREMENTS.md:587).

## 3. Risks and next action

Implementation remains gated at this checkpoint. The second and final remediation has been reviewed. The lane owner should record this verdict and the new cross-group architectural defect for the operator’s disposition.