# Map schema-link continuity — Code-AXIS REVIEW

**Review object** — `dev-docs/MAP_INSERTION_ORDER_BINDING_CONTINUITY.md`, draft targeting `main` for the next GyldanDB alpha. Workspace 03b111b6d60addc10adca1f34655e2391d15a514, Engine 70870032150daf0bccb22aa41ffe26023a024f34.  
**Date** — 2026-11-30  
**Axis** — Independent, adversarial, read-only review of interfaces, call paths, storage encoding, and provider parity.

**Verdict: NO-GO** — One P2 blocks. The original State P2-6 replay failure is addressed. The correction introduces a failure in an existing explicit-version historical read.

## 0. Evidence base

| Repository | Baseline | Reviewed HEAD |
| --- | --- | --- |
| Workspace | `6b790590891ee6ab4cd569247288b5f1c29d3a42` | 03b111b6d60addc10adca1f34655e2391d15a514 |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `34abdb8a0ee6bf80e8114a113c7fd6a3f45726b3` | 70870032150daf0bccb22aa41ffe26023a024f34 |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `2437275209fef0d7db402974ecf5e8b085acdfe4` | `d9af718d360670ee9a226c8be629450db9387db7` |
| gyldan-shared-py | `9660dfc83bc53bd9da90f9dac88ea03b18b8dd7a` | `5e217d56831702c2656d2a69784f9f5e3fa7e60e` |

I verified repository heads and name-only deltas on entry and exit using `git rev-parse` and `git diff --name-only`. The tracked trees and member worktrees were clean. The frozen Workspace root listed only the seven member directories as untracked. I read the committed sources with `git show`, `git diff`, `rg`, and PowerShell. This verdict rests on source traces. Builds, tests, and catalog opens were reserved for lane qualification.

I checked the correction draft against the base design’s representation, activation, recovery, and acceptance clauses, the revised design’s placement-pair rules, ENG-40, TPY-15–17, and the existing Core fixed-view interface. I retraced original State P2-6 from the live workspace’s historical report. [Correction draft](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/dev-docs/MAP_INSERTION_ORDER_BINDING_CONTINUITY.md:1>) · [Base design](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/dev-docs/MAP_INSERTION_ORDER_DESIGN.md:42>) · [Revised design](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/dev-docs/MAP_INSERTION_ORDER_REVISED_DESIGN.md:37>) · [Historical State P2-6](</E:/projects/limbo/gyldan-wz/dev-docs/MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewState-3.md:44>)

## Problem, requirement provenance, and scope

The operator requires Python insertion order through save and reload, deterministic composition across independent live layers, and continuity when a built-in schema link moves without changing its reference. The original failure arose because the Set published a newly local raw slot while replay treated its local run as a new binding occurrence and demanded an owner activation. The narrower correction derives binding identity from the receiver’s preceding capture in pending reads, live publication, and replay. Loosening the missing-activation predicate alone would leave the placement resolver with a different binding proof, and the attached map could lose its existing activation.

The implementation and regression changes are within Engine, Test Py, and Shared Py tests. The existing Core and Python APIs, Shared journal machinery, and storage history are dependencies. The new lookup uses the existing retained-root traversal on captured layers and consults no catalog or journal. The authorized continuity change also needs to preserve explicit fixed-overlay reads. Its failure to do so is P2-1. [Engine requirements](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/dev-docs/REQUIREMENTS.md:233>) · [Provider root history contract](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/dev-docs/PROVIDER_CAPABILITIES.md:125>) · [Reference requirements](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-test-py/dev-docs/REQUIREMENTS.md:84>)

## 1. Findings

### [P2-1] Retained binding lookup reports damage on an admitted explicit overlay version

Native `binding_predecessor` assumes the ancestor coordinate recorded by a takeover is at or below the ancestor coordinate selected by the reader. A live overlay normally satisfies that assumption. Existing `at(Version)` implementations also admit an overlay view assembled from independently selected retained changes. The native historical constructor validates topology and requires each named checkpoint to exist. The reference provider likewise admits the equivalent overlay vector. The selected ancestor can therefore legitimately predate the one recorded by the later overlay publication. [Native lookup and refusal](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/model_view.h:692>) · [Native version construction](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/database.h:275>) · [Reference version construction](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-test-py/src/gyldan_testing/storage.py:754>)

1. In root `R`, attach map definition `P` to `X.items` and populate an `X` record with `z` then `a`. Save this root version as `R_old`.
2. In separate root commits, detach `X.properties["items"]` and reattach the same `P`. The new attachment starts another binding occurrence and activates the surviving raw entries. Call this root version `R_new`.
3. Create overlay `O` from `R_new`. Move its inherited `X.properties["items"]` link to the end without changing the reference. Its local slot now continues the `R_new` occurrence.
4. Read ordered `X.items` at `O.at(Version((O_takeover, R_old)))`. The record, definition and raw entries all exist in this projection. `R_old` supplies the same definition and raw incarnations but a different binding occurrence. Native lookup reaches the takeover predecessor and raises `Damaged(inconsistent, "binding continuation ancestor")` because `R_new` exceeds the selected `R_old`. Test Py instead follows the immutable `R_new` predecessor held by the local slot and resolves its activation for the surviving incarnations. The native ordered read fails on an admitted view without damaged storage. [Native caller of the predecessor](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/model_view.h:754>) · [Reference retained lookup](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-test-py/src/gyldan_testing/map_order.py:350>)

**Required correction and closure test.** Handle an explicitly selected older ancestor as a valid read boundary and apply a shared rule for whether takeover evidence outside that boundary remains applicable. Preserve the selected version’s raw values and occurrence checks, the normal historical fallback for live ancestry, and refusal of genuinely missing required publication evidence. Add native and reference coverage for the four-step sequence, assert matching values and order at the explicit version, and check the ordinary takeover version as a control. Target `main` for the next alpha.

## 2. Invariant analysis

| Prior finding | Recheck | Status |
| --- | --- | --- |
| State P2-6 | A same-reference inherited `properties` move leaves the dependent proof on the preceding receiver’s binding source in both pending projection and the numbered write. Replay’s prospective proof therefore agrees with its base and does not demand an activation for the original counterexample. | Closed by source trace |
| Genuine missing owner activation | A real list-to-map change still changes the binding. Replay still requires the owner header before `Apply::apply`. The unchanged Engine fixture strips that header from a valid conversion, covers both raw list slots and dormant authored placement, and checks that the earlier list version survives refusal. | Guard and fixtures preserved |

[Replay predicate and call to apply](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/database.h:4751>) · [Stripped-header fixture](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/tests/database_test.cpp:2507>)

- Native live commit uses the logical transaction base, selected and full merge use the destination capture, and replay uses the recorded receiving base. The slot codec carries continuation separately from value, incarnation, and authored placement. `SlotState` caches the same field, and the final slot write remains in the existing touched-slot list. Journal decisions, wire records, public operations, and canonical key enumeration keep their existing representations. [Native commit](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/database.h:1380>) · [Merge](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/database.h:4048>) · [Slot codec](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/model_layout.h:429>) · [Cache population](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/model_view.h:1100>)
- Both providers recognize `properties` and `extends` on concept instances, use the canonical winning route for the proof, and carry the same local run across repeated same-value moves. A committed tombstone or different reference breaks continuation. Tests trace the `properties` route through ordinary and nested moves, ancestor rebinding, and committed detach and reattach. Native fixtures include warm reopen and forced overlay replay. [Native proof](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/include/gyldan/engine/model_view.h:560>) · [Reference proof](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-test-py/src/gyldan_testing/map_order.py:221>) · [Native fixture](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-shared-py/tests/test_map_order_review.py:29>) · [Reference fixture](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-test-py/tests/test_reference_map_order.py:59>)

**Changed-range check.** The substantive delta is the Workspace draft, Engine requirements and five implementation headers, four Test Py implementation files, and one regression file in each Python provider suite. The refreshed Engine commit directly succeeds 1be6ab68b2cf477b7e5463e0b8c6f1616bd31c71. Its only incremental change is the forwarding `CountingStorage::View::previous()` in `tests/transaction_test.cpp`, which preserves the wrapper and its counting state across predecessor traversal. The original replay fixtures and all other reviewed heads were unchanged by the refresh. [Counting adapter](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-54qyh843/gyldan-engine/tests/transaction_test.cpp:422>)

## 3. Risks and next action

Resolve P2-1 and rerun the explicit-version counterexample on both providers. Keep the existing forced-replay and omitted-owner-activation controls in the focused qualification.