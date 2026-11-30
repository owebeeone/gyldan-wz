# GyldanDB map insertion order — State-axis re-verdict

**Verdict NO-GO.** Two prior P2 findings remain open on adjacent publication paths. One new P2 finding blocks malformed replay.  
**Implementation checkpoint** `425d5fe665e511425482f1742a7cd22fb2d03997`  
**Prior checkpoint** `eaea31d914723fbd46c6778ef70ab5ddcfbf51d8`  
**Date** 2026-11-30  
**Axis** Independent, read-only review of durable state, concurrency, and replay.

## Prior-finding closure table

| Finding | Disposition | Verified against the corrected source | Status |
| --- | --- | --- | --- |
| State P2-1 | Carry the valid inherited fallback across a value-only ownership change. | The original direct Set durably carries the exact fallback pair. Its equal-value control elides the write. Native merge still publishes an un-authored raw pair for the same ownership change. | **Open** |
| State P2-2 | Protect the frontier even when a map-binding change sees an initially empty collection. | The original attached-list case now acquires and rechecks live frontier authority. A concurrent overlay attachment can still make an initially unused definition relevant after the probe. | **Open** |
| State P2-3 | Check replay claims against the committed baseline before applying effects. | The original different-key reuse is checked against live baseline incarnations, authored pairs, and effective map pairs before storage writes. The checked-in fixture asserts the prior publication remains installed. | **Closed** |
| State P2-4 | Seed one allocation boundary with all final publisher ranks, including shadowed writes. | Both providers seed descendant activation allocation with the publisher's final slot ranks. The original shadowed write can no longer supply the first fresh activation rank. | **Closed** |

## Changed-range analysis

I verified all eight frozen HEADs and 91 scoped path assertions at entry and exit. I verified both the complete remediation range and the final manifest's last hop. That last hop changed only the formatting of two import declarations in Test Py tests. The full range changes Engine and reference-provider placement, activation, replay, conversion, and selector paths. It also centralizes the existing application journal epoch in Shared and updates the matching test fixtures. Core logical encoding, Journal framing, and model layout have no changes in this range. I found no scope expansion in the reviewed State changes.

## 0. Evidence base

I inspected the frozen Git objects with `git diff`, `git show`, and `rg`. I read the merged remediation plan, prior State report, accepted design, and focused provider and Engine replay fixtures. I ran no builds, tests, or catalogs. The lane owner reported the existing focused provider and synthetic replay fixtures passed. The remaining sequences below are independent source traces.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `425d5fe665e511425482f1742a7cd22fb2d03997` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `c731703e6231b18647c3d6de9610d9dfdc5d41b4` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `0608ff9380a30b50de2ae166f866542a9eb9014a` |
| gyldan-shared-py | `6e23afc0eb71bef922465b0817202c35a4bfd09d` |

## Problem, requirement provenance, and scope

The operator requires ordinary insertion order across saves and replay, position preservation on compatible updates, deterministic layered visibility, and exact placement for admitted migration effects. The baseline's value-only commit elision discarded evidence of a same-value move. A post-replay history scan cannot recover that evidence, and a whole-map sidecar would introduce a second reconciliation path for layered and selected values. Persisting placement with existing slot and activation effects addresses the problem within the existing commit boundary. The accepted design at `9c94dbcb39be4d9240486077b00da5cbc420171c` confines best-effort order to explicit intermediate shape roundtrips within one attempt. The sequences below use ordinary committed bindings and valid public operations, except the explicitly malformed replay fixture. The work needs no new release, application ontology, decorator, or infrastructure prerequisite. [Base design](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/dev-docs/MAP_INSERTION_ORDER_DESIGN.md:30) · [Accepted design verdict](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/dev-docs/MAP_INSERTION_ORDER_REVISED-ReviewVerdict.md:3)

## 1. Blocking findings

### State P2-1 — Native merge still drops the effective position when it adopts a late list entry

**Existing architectural root remains.** Native Set now recognizes a proven raw-incarnation fallback and writes that pair when adopting a lower-layer value. Native merge has a separate placement path. When the child's transfer equals the receiver's effective position, the merge copies the receiver's raw metadata unchanged. If the receiver was using a fallback, its raw metadata still has absent authored placement. [Set adoption](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/transaction.h:338) · [Merge placement](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/database.h:3939)

**Reachable sequence.** R has a list containing `items[0]`. Live overlay O changes its binding to map, then R inserts `items[1]` under its list binding. O sees `1` through the raw fallback. Create COW child C from O and change only the value at `items[1]` in C. The corrected Set carries the fallback as an authored pair. Merge C into O, selecting this key or the full change. The value differs, so the planner admits the write. The transferred pair equals O's current effective fallback, so the writer emits O's old un-authored metadata. After publication, O supplies the value under its own map binding. O's activation predates the entry and R still supplies no map row, so O's ordered traversal raises inconsistent state. Replaying that effective Set reproduces the same missing pair. [Ordinary merge admission](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/merge.h:300) · [Committed fallback resolution](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/model_view.h:613)

**Correction and closure.** Apply the proven fallback adoption rule at native merge's value-ownership boundary. Exercise selected and full merge with the exact inherited token and absent recipe. Assert unchanged order, the new value, stable fixed history, an equal repeat without publication, and identical warm and forced-replay results.

### State P2-2 — Concurrent attachment can invalidate the negative frontier probe

**Existing local concurrency root remains.** Both providers now consider empty collections under a currently applicable map-binding change. They still decide whether to reserve the frontier from bindings present in sampled committed captures. A definition currently unused by those bindings can become relevant through a concurrent overlay attachment. [Native binding probe](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/model_view.h:560) · [Native guard](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/database.h:2426) · [Reference guard](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-test-py/src/gyldan_testing/map_order.py:418)

**Reachable sequence.** Use a no-head root R and registered live overlay O. Keep definition P visible as an existing property record with shape list, detached from every concept. `X.items` has a different binding or is unbound. In O, begin a transaction that attaches P to `X.items` and stages list keys `8, 0` on an existing instance. While O holds its writer, R changes P to map and commits. The published overlay capture has no attachment to P, so R's probe finds no new map binding, skips reservation, and commits without activation. O can then commit using its captured old root. Its guard sees the newly attached P as a list and has no map activation to reserve. The resulting live overlay resolves P as a map, but both entries were authored as list slots with no placement row. Ordered traversal fails. Reversing the publication order after R's negative probe has the same defect. [Native probe captures its transaction base](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/database.h:2241) · [Reference transaction base](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-test-py/src/gyldan_testing/storage.py:563)

**Correction and closure.** Protect the potentially affected live frontier when publishing a definition that can expose a map through a concurrent attachment, or make the later attachment reject the crossed schema epoch. Use the held-writer sequence on both providers. Require exclusion, stale refusal, or a coherent `0, 8` activation. Check fixed and COW readers and verify any successful native publication after forced replay. Retain an unrelated scalar schema change as a control for unnecessary exclusion.

### State P2-5 — Replay can install a stable map entry with no effective position

**New local replay validation defect.** The correction compares recorded claims against existing baseline claims. It never requires the replayed candidate to have an effective position for an affected live map key. A Set with a valid incarnation and absent authored pair is a valid wire shape for a list or a covered activation. In a stable map with neither owner, the same record describes invalid model state. [Core placement decoder](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-core/include/gyldan/core/record_codec.h:367) · [Replay apply](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/transaction.h:799)

**Replay sequence.** Start with a committed stable, empty root map. Supply a canonical ordinary commit whose one effective Set adds its first key with a new positive root-origin raw incarnation, absent authored placement, and no activation. Value validation succeeds, there are no committed keys to check for collisions, and the Set installs. The first ordered read fails because the only supplying layer declares a map and has no applicable activation or authorized fallback.

**Correction and closure.** Validate effective placement of affected winners against the prospective replay state before installing the root, including activation-owned and authorized fallback cases. Add a synthetic commit with the missing position and assert the damage fault, prior version, and unchanged empty key set. Keep list Sets and legitimate owner-only activation replay as controls.

## 2. Invariant analysis

- The direct Set fix preserves a proven fallback across a value change. An equal-value write compares the prior effective pair and drops the call when that pair was already satisfied. The reference fixture verifies exact token and recipe, pending and fixed captures, and rejection of an unrelated malformed map slot. The native fixture exercises warm and forced replay for the direct update. [Reference fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-test-py/tests/test_reference_map_order.py:58) · [Native fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-shared-py/tests/test_map_order_review.py:28)
- For the original empty attached-list case, the schema probe looks at the descriptor before any values exist, acquires the overlay authority, then rechecks the pinned frontier. Fixed views retain their publication capture, and the traversal stops the ordinary live frontier at a COW boundary. Closing a live overlay withdraws its writer while its reads still use live parent ancestry. A closed live scope can still require activation for inherited visibility. [Native frontier capture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/database.h:2276) · [Reference capture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-test-py/src/gyldan_testing/state.py:130)
- The original replay collision now reaches `verify` with the competing key and is refused before any `Layout` writes. An agreeing same-key representation remains valid, including an authored pair equal to the prior effective pair. The checked-in fixture asserts that the previous version and value survive refusal. [Claims verification](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/transaction.h:839) · [Engine replay fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/tests/database_test.cpp:2459)
- The shadowed publisher Set now contributes its rank before scope allocation. Native keeps a separate sequence cursor for intentional reuse of an already assigned converter pair. Fresh ranks advance above the shared maximum, and replay applies the recorded ranks. The reference fixture checks strict rank separation and the native fixture checks the resulting root list and overlay order after rebuild. [Native rank seed](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-engine/include/gyldan/engine/database.h:1277) · [Reference fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-test-py/tests/test_reference_map_order.py:118) · [Native fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-dbb_5l9w/gyldan-shared-py/tests/test_map_order_review.py:121)

## 3. Next action

Remediate the remaining ownership, frontier, and replay gaps in one frozen patch. The State re-verdict should retrace all three blocking sequences and verify their focused regressions.