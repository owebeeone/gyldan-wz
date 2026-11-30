# Persisted map insertion order implementation verdict

**Status — NO-GO at the final implementation checkpoint.** Code and Surface reported GO and State reported NO-GO with one replay blocker. Target `main` for the next GyldanDB alpha.

Reviewed workspace `6b790590891ee6ab4cd569247288b5f1c29d3a42` and Engine `34abdb8a0ee6bf80e8114a113c7fd6a3f45726b3`. [Exact eight-repository tuple](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof-tuple.json)

| Gate | Code and Surface | State |
| --- | --- | --- |
| Initial implementation | [NO-GO](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewCode.md) | [NO-GO](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewState.md) |
| First remediation | [GO](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewCode-2.md) | [NO-GO](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewState-2.md) |
| Final remediation | [GO](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewCode-3.md) | [NO-GO](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewState-3.md) |

The [accepted design](MAP_INSERTION_ORDER_REVISED-ReviewVerdict.md) retains ordinary insertion order, value-only updates in place, same-value reinsertion at the end, deterministic composition of independent layers, and a best-effort exception for intermediate list/map roundtrips in one transaction. Prior Code and State findings closed on their reported sequences. The final State finding affects a valid same-value move in a built-in schema map. [First remediation](MAP_INSERTION_ORDER_IMPLEMENTATION-RemPlan.md) · [Second remediation](MAP_INSERTION_ORDER_IMPLEMENTATION-RemPlan-2.md)

## Confirmed blocker

A live overlay can delete and reinsert an inherited property link with the same definition. The operation changes the placement of that link and makes the overlay its physical supplier. Live commit treats the unchanged link value as a continuation of the binding and omits a new activation. Replay compares the supplying layer as part of the binding proof and requires an activation that the valid transaction never wrote.

The independent probe used fresh scratch catalogs and the exact reviewed Windows extension, SHA-256 `e7ec97cfc27a2e88b68fabb58a0b3057b5f232e3dd6e2f064e744e6cf3c46251`. The overlay commit, live ordered read and warm reopen passed. After moving only the overlay's derived files aside, the rebuild refused the journal with `not_trusted`. A fresh control with the previous compiled candidate passed the same forced rebuild. [Scratch reproduction](/C:/Users/gianni/.codex/review-checkpoints/gyldan-baseline-source-eekup0xi/inherited_schema_link_replay_probe.py) · [Final State source trace](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewState-3.md)

Live planning and replay need one binding-continuity rule for the order-only move while still refusing an omitted activation after a genuine binding change. The review-loop's two remediation rounds are complete. The implementation remains unaccepted and local. Alpha 7 was not published.

## Qualification on the final candidate

| Suite | Result |
| --- | --- |
| Core Windows Release CTest | 61 passed |
| Engine Windows Release CTest | 55 passed, including malformed replay controls |
| Shared C++ Windows Release CTest | 62 passed |
| Core Python | 55 passed |
| Python and reference provider | 451 passed, 1 skipped |
| Shared Python on the exact reviewed Windows extension | 204 passed, 8 skipped |
| Independent focused native regression run | 14 passed |

A separate v1 scratch catalog was refused on both warm and rebuild paths before journal changes. The broad suites lack the specific valid inherited schema-link move in the blocker above. That independent replay reproduction remains decisive for acceptance.
