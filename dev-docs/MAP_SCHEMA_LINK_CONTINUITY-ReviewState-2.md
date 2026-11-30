# Map schema-link continuity — State re-verdict, remediation round 1

**Review object:** Map schema-link continuity remediation at workspace a58577d619907003e9b037efd2ac8ab9bf72e0ae and Engine 460df226f9fc007d6c952593c3c0d57ba5d804e9. DRAFT for review, 2026-11-30.

**Axis:** Durable state, placement provenance, and recovery. Independent, adversarial, read-only.

**Verdict: NO-GO.** State P2-7 closes for the original direct-parent sequence and remains open when a middle overlay has taken ownership of the value while preserving the original raw incarnation. The same committed rebind still makes the leaf map unreadable in both providers.

## 0. Evidence base

I verified all eight HEADs and manifest name-only deltas at entry and exit with `git rev-parse`, `git diff --name-only`, and `git status` with optional locks disabled. The member worktrees were clean. The root showed the seven nested member directories. I inspected the changed source and fixtures with `git show`, `git diff`, and `rg`. `git diff --check` passed for the three changed member repositories.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `a58577d619907003e9b037efd2ac8ab9bf72e0ae` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `460df226f9fc007d6c952593c3c0d57ba5d804e9` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `a96f02bde096051e417f95ba0ff9a577d81abce3` |
| gyldan-shared-py | `bd55611b96b3f4aea3bd0b798761d0f2df4536bf` |

The range from the preceding freeze changes Engine `model_view.h`, Test Py `map_order.py` and its reference tests, Shared Py’s regression tests, and the workspace draft and review records. I reviewed native capture selection, retained root reconstruction and placement at `model_view.h:695–868`, list value updates at `transaction.h:308–350`, activation and replay at `database.h:1298–1313, 4751–4797`, and reference placement at `map_order.py:120–156, 329–434`. I inspected the exact native and reference regressions and the stable-map and owner-activation refusal fixtures. The lane owner ran 11 scratch cases against the exact native artifact and verified the explicit-version case on the reference provider. My judgments, including the remaining middle-overlay counterexample, are source traces. [Controlling draft](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/dev-docs/MAP_INSERTION_ORDER_BINDING_CONTINUITY.md) · [Merged remediation plan](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/dev-docs/MAP_SCHEMA_LINK_CONTINUITY-RemPlan.md)

## Problem, requirement provenance, and scope

The operator requires persistent insertion order and deterministic composition across live layers. The accepted design preserves the binding occurrence for an order-only move of an inherited schema link. The earlier review found that a late list entry could lose its effective position after a lower rebind even though its receiving map and raw incarnation survived. The remediation uses the original non-map publication as evidence and bounds historical lookups by the selected capture. Both are within the authorized Engine and reference-provider scope. The existing storage history and recorded base vectors support that approach. The remediation adds no wire field, additional publication step, or provider prerequisite. The remaining counterexample uses ordinary committed edits through supported overlays. [Base placement and scope rules](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/dev-docs/MAP_INSERTION_ORDER_DESIGN.md:46) · [Remediation dispositions](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/dev-docs/MAP_SCHEMA_LINK_CONTINUITY-RemPlan.md)

## 1. Findings

### [P2-7] The history proof rejects a surviving raw incarnation copied by a middle overlay

The new proof requires the layer supplying the winning raw slot to equal `incarnation.origin`. An ordinary value update of an inherited list key makes the value local while preserving its incumbent raw placement and origin. The new check therefore excludes a valid uninterrupted incarnation before inspecting the history that could prove it. [Engine list update](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-engine/include/gyldan/engine/transaction.h:330) · [Engine origin check](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-engine/include/gyldan/engine/model_view.h:810) · [Reference update](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-test-py/src/gyldan_testing/map_order.py:124) · [Reference origin check](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-test-py/src/gyldan_testing/map_order.py:382)

1. Start with root R and two nested live overlays M and O. R and M see list definition P. O sets P’s shape to map, activating its existing sparse entries, then moves its inherited `properties["items"]` link with the same reference.
2. R inserts a late list key `k`. M changes only its value while M still sees the list. The winning raw slot now comes from M and has origin R and no authored pair. O orders the winning value using the raw incarnation. Pin O here.
3. M commits a rebind to a different compatible map definition P2. O keeps P, its own map interpretation and its existing activation. Nothing changes `k`’s winning value or incarnation.

O’s activation and takeover predecessor both predate `k`. M’s activation is for P2, and R still sees a list. O reaches the historical raw fallback, which refuses because M supplies the slot while R originated the token. Native traversal raises `missing map placement`, and the reference provider raises `inconsistent_state`. The pinned O view stays readable. M’s owner-scope activation checks can accept the journal, yielding the same unusable live O map after warm reopen or replay. [Native activation planning](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-engine/include/gyldan/engine/database.h:1298) · [Native fallback](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-engine/include/gyldan/engine/model_view.h:842) · [Reference fallback](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-test-py/src/gyldan_testing/map_order.py:405)

For `main`, next GyldanDB alpha, trace the winning supplier’s uninterrupted copy through its exact captured ancestry to the original non-map incarnation. Require the same address and token at each handoff and preserve the selected-version bounds. Keep current activation and authored placement precedence. Extend the existing late-entry regressions in both providers with M’s value-only update and rebind. Assert the same placement in the pinned and live views and after native warm reopen and forced replay. Retain the committed remove-and-reinsert control and stripped-header refusals.

## 2. Prior-finding closure and invariant analysis

| Prior finding or control | Retrace at this tuple | Disposition |
| --- | --- | --- |
| State P2-7, original direct-parent sequence | The new history walk starts at the raw supplier, which also originated the token in this fixture. It walks across updates before and after rebinding, finds the non-map publication and accepts the uninterrupted token. A committed remove and reinsert creates a new incarnation. The reference fixture asserts token identity. The native fixture checks traversal, warm reopen, forced rebuild, and fixed state across reinsertion. | Original sequence closes. P2-7 remains open on the middle-overlay copy. |
| Code P2-1, selected-ancestry boundary | Native and reference code now compare each recorded coordinate with the chosen view. A takeover requiring newer ancestry supplies no placement evidence. A topology mismatch or a missing in-range native root still causes refusal. The native and reference fixtures select a valid older ancestor and expect its original order. | The boundary holds on the sequence relevant to this State review. |
| State P2-5, malformed stable map and stripped owner activations | The historical fallback requires a lower supplier with a different map interpretation. The malformed stable-map placement therefore still fails. The schema-only replay path checks for a required owner header before applying either a raw or a dormant-authored list-to-map publication. | Refusal paths intact by source trace. |
| State P2-6, original order-only move | The receiving-capture binding proof still survives the move. A direct recorded activation has precedence over both history paths. | Prior closure stands. |

[Direct-parent native fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-shared-py/tests/test_map_order_review.py:82) · [Reference placement and reinsert assertions](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-test-py/tests/test_reference_map_order.py:140) · [Selected-ancestry code](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-engine/include/gyldan/engine/model_view.h:695) · [Native refusal fixtures](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-s8_50jfh/gyldan-engine/tests/database_test.cpp:2459)

The changed graph reads retained roots during placement resolution and leaves the publication and installation sequence intact. Fixed and COW captures bound those reads through their pinned roots. Registrations sharing the same native change still resolve to the numbered model publication. P2-7 occurs after a valid install, when the reader cannot recover a previously valid position for a surviving incarnation.

## 3. Next action

Keep this tuple unaccepted. Close P2-7 across the supplier-to-origin handoff and qualify the three-layer case on both providers before requesting another State re-verdict.