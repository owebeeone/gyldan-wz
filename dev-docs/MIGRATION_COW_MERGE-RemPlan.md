# Phase 5 direct-parent merge remediation

Target `main` for GyldanDB alpha. The independent [Code](MIGRATION_COW_MERGE-ReviewCode.md)
and [State](MIGRATION_COW_MERGE-ReviewState.md) reviews returned NO-GO on
`bb8ec212e6b9b6f47009acf1a1274452cbb04054` with lock Git blob
`568ca22b40e6a196b314e45de0a470ca8a417d84`. All findings were classified as
bounded. Both reviewers independently reproduced the in-place output
collision and the unselected creation leak in Reference.

| Finding | Disposition | Closure |
| --- | --- | --- |
| Code P2-1 and State P2-4 | A receiving script's declared output is the mapped write even when its ID is also a selected source input. Direct carry applies to compatible input-only fields. | Select the retained field and verify the computed value and additional output, the unchanged child, the receiving receipt, and a repeat no-op. Retain the compatible input-only control. |
| Code P2-2 and State P2-1 | Recompute selected creation reachability from surviving receiving writes and their definition and reference dependencies. | Merge only the old duration of a child-created record and verify the discarded reference and its child-created target stay absent through reopen. Select the reference in a positive control and verify the dependency and its values. |
| Code P2-3 | Pass a structurally compatible receiving schema tail to the existing direct-tail guard with already-held writer units. Keep exact authority and incompatible graph checks. | Merge the compatible property by selection and through merge-all. Verify the head stays exact, an incompatible schema change refuses, and a live overlay binding collision refuses atomically. |
| Code P2-4 | A complete keyed input includes an applicable scalar, including a stored scalar tombstone. Use the existing origin and definition rules. | Refuse a keyed-only selection of the mixed input, then select the scalar removal and key together and verify the intended result. |
| Code P2-5 | Let a successfully validated detached patch with zero authorized writes return an empty effect. | Select a complete input whose approved conditional converter emits no writes and verify the receiving change, value and receipt remain exactly the same. |
| State P2-2 | Retain named intents for managed records through physical absence until the detached source projection resolves their effective values. | Merge both visible target fields of a lazy child-only record, verify the same ID and receiving receipt through reopen and replay, and verify no child field or receipt was staged. A genuinely absent selection makes no change. |
| State P2-3 | Where the receiver recognizes the exact child authority prefix, interpret an owned legacy input in its immutable source and map it through the approved receiving suffix. Check the full declared input coverage before applying outputs. | Merge-all without first converting the child. Verify the receiving result and receipt through replay, the unchanged lazy child, and retained refusal controls for incomplete and incompatible selections. |

The correction stays within Engine, Reference and Shared Python tests. It reuses
the existing merge entry points, durable receiving group, exact Migration
records, and ordinary compatible-tail guard. Run the original counterexamples,
existing chain, merge and publication controls, and focused recovery cases
against one clean revised tuple. Each reviewer re-verifies the findings from
their original axis.
