# GyldanDB map insertion order — Final State-axis re-verdict

**Verdict NO-GO.** The prior State findings close on their original sequences. A new P2 regression makes replay reject a valid committed overlay schema-link move.  
**Workspace checkpoint** `6b790590891ee6ab4cd569247288b5f1c29d3a42`  
**Engine checkpoint** `34abdb8a0ee6bf80e8114a113c7fd6a3f45726b3`  
**Date** 2026-11-30  
**Axis** Independent, read-only review of durable state and replay.

## Prior-finding closure table

| Finding | Verified against the final source | Status |
| --- | --- | --- |
| State P2-1 | Direct Set and native selected and full merge carry the proven inherited fallback when taking ownership of a changed value. They retain the incarnation, position, and absent recipe. The direct equal-value operation and equivalent repeat merge can elide. | Closed |
| State P2-2 | Both providers reserve the live frontier for an existing detached definition changing to map, even before the overlay attachment becomes visible. The attached empty-list case still reserves. Unrelated scalar changes do not trigger the new rule. The refreshed native guard restores the existing migration-aware refusal path for the prospective overlay collision. | Closed |
| State P2-3 | Replay still refuses a different key claiming a live baseline token before storage application. An agreeing same-key copy remains admissible. | Closed |
| State P2-4 | The final publisher Set still seeds the shared rank reservation before descendant activation, even when shadowed in that descendant. | Closed |
| State P2-5 | The original raw-only Set in a stable map now fails before installation. The final refresh also requires the recorded owner header for the schema-only list-to-map counterexample, including dormant authored pairs. That check introduces P2-6 on a valid order-only schema-link move. | Closed on the original counterexamples |

## Changed-range analysis

I verified all eight heads, 94 scoped path assertions, and the manifest's changed paths at entry and exit for the final frozen checkout. I also checked the full range from workspace `425d5fe665e511425482f1742a7cd22fb2d03997`. The final refresh only changes Engine replay validation, the order of the migration-aware guard, associated requirements, and synthetic replay fixtures. The complete remediation also changes fallback adoption, live frontier selection, and provider fixtures. It adds no public operation, durable field, or wire epoch.

## Evidence base

I used `git diff`, `git show`, and `rg` on the frozen checkout. I read the second remediation plan, prior State report, accepted design, and the Engine and provider fixtures. I ran no builds, tests, or catalog opens. Closure judgments and the new counterexample are source traces. Test execution is lane-owned. [Second remediation plan](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/dev-docs/MAP_INSERTION_ORDER_IMPLEMENTATION-RemPlan-2.md)

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `6b790590891ee6ab4cd569247288b5f1c29d3a42` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `34abdb8a0ee6bf80e8114a113c7fd6a3f45726b3` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `2437275209fef0d7db402974ecf5e8b085acdfe4` |
| gyldan-shared-py | `9660dfc83bc53bd9da90f9dac88ea03b18b8dd7a` |

## Problem, requirement provenance, and scope

The operator requires insertion order across commits and replay, preservation on compatible updates, and deterministic layered and migration behavior. The baseline could elide a same-value move, leaving no durable evidence for replay. Keyed slot and activation effects extend the existing atomic publication boundary and avoid a second reconciliation path for inherited or selected values. The accepted design at `9c94dbcb39be4d9240486077b00da5cbc420171c` limits best-effort order to an explicit same-attempt shape roundtrip. The new counterexample uses an ordinary map operation and stable application bindings. It needs no release work, application ontology change, decorator change, or additional infrastructure to resolve. [Base design and acceptance cases](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/dev-docs/MAP_INSERTION_ORDER_DESIGN.md:112) · [Accepted design verdict](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/dev-docs/MAP_INSERTION_ORDER_REVISED-ReviewVerdict.md:3)

## Blocking finding

### State P2-6 — Replay demands an activation that live commit omits for an inherited schema-link move

**New local producer/replay predicate mismatch.** Live preparation excludes schema effects from activation when their final typed value equals the committed visible value. Replay checks any effective write to the listed built-in schema fields and compares full binding proofs. An order-only move can create a local owner for an inherited link while keeping the same typed value. The proof uses the supplying handle and uninterrupted local value-run coordinate, so replay sees a changed proof where live preparation skipped the activation scan. [Live guard](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:2426) · [Binding proof](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/model_view.h:389) · [Replay requirement](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:4751)

**Reachable sequence.** In a no-head root R, let concept X attach map definition P under `properties["items"]` and populate an instance of X. Create live overlay O with no local attachment for that key. In O, call `move_map_entry` on X's built-in `properties` map for `"items"` with the same reference to P. The key is visible and the fresh placement makes the Set effective. Its typed value is unchanged, so live preparation publishes the Set without an activation for the populated application map. Replay sees the recorded schema Set. The prospective owner of the binding proof changes from R to O, and `has_activation_input` is true because the application map already has entries. Replay demands an O-owned header and raises inconsistent state before application. Warm state can have a valid order while forced replay refuses its journal. [Move entry point](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:3178) · [Effective placement decision](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/transaction.h:749) · [Binding comparison](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/model_view.h:579)

**Required correction and closure.** Make live planning and replay agree on whether the same-value schema move continues the effective binding. Preserve the accepted order-only link behavior and retain refusal of a genuinely omitted owner activation. Add a native fixture that commits the inherited link move with a populated dependent map, confirms the built-in order change and the dependent map's preserved placement, then forces journal replay and compares both captures. Keep a same-layer move and a genuine list-to-map transition as controls. [Acceptance case 3](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/dev-docs/MAP_INSERTION_ORDER_DESIGN.md:139)

## Invariant analysis

- `inherited_map_fallback` requires the exact effective raw-incarnation token with absent recipe before it adds authored metadata. Direct Set and merge use the same proof, and merge compares the effective value and placement before planning a write. The provider fixtures cover direct, selected, and full adoption, fixed history, and native warm and forced replay. [Fallback proof](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/model_view.h:771) · [Native fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-shared-py/tests/test_map_order_review.py:28)
- The attached and detached held-writer sequences now encounter the publisher's existing reservation and frontier recheck. The trigger is an existing definition changed to map. The ordinary topology walk still stops at a COW boundary, fixed captures keep their prior ancestry, and a closed live scope can still inherit. The migration-aware guard runs before the prospective binding probe in the final refresh, preserving its refusal path. [Native guard](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:2440) · [Reference frontier](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-test-py/src/gyldan_testing/map_order.py:430)
- Replay constructs the prospective view with recorded activations, so lookup cannot synthesize a missing row. Stable list writes skip position resolution. Owner headers are checked against exact binding, keys, and incarnations, while descendant evidence retains structural and coordinate validation without a new descendant-journal dependency. Both the placement and header checks run before application and preserve the previous root on refusal. The synthetic fixtures cover the original missing pair, the duplicate claim, and schema-only omission with raw and dormant authored metadata. P2-6 is a failure to distinguish one legitimate absent header. [Replay validation](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:4719) · [Engine fixtures](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/tests/database_test.cpp:2459)

## Next action

Keep the implementation unaccepted at the final bounded gate. Resolve P2-6 before any acceptance verdict.