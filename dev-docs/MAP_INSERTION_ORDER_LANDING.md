# DRAFT — Land ordered lists and maps for the next GyldanDB alpha

The target is `main`. The change exposes lists and maps through the Python concept decorator and delivers the previously agreed map insertion-order semantics across publication and recovery. This package builds on the reviewed map design and the separately accepted parent-rebind prototype. The historical NO-GO reports remain the record of the earlier candidates.

The operator requires a tested upgrade path from previously shipped journals. This review qualifies the map-order changes for the current format. The format-changing landing requires the separately reviewed journal-upgrade path and its user documentation. [Journal upgrade plan](JOURNAL_FORMAT_UPGRADE_PLAN.md)

## Publication and replay

An update retains the current position of a surviving map entry. A committed remove and reinsert gives the entry a new incarnation and position. List traversal stays positional, and independent insertions across layers compose by the established placement-token rule. A list-to-map activation seeds its order from the visible list positions. The existing best-effort rule remains scoped to repeated intermediate shape changes in a single transaction.

The writer is responsible for preserving the established positions of entries whose raw incarnation survives a lower schema change while their receiving map keeps the same binding and interpretation. It uses the exact pinned before and prospective after captures. When lower authority would otherwise lose or replace a surviving position, the writer records that exact position and its optional recipe atomically with the schema publication. This refines the base design's unchanged-binding rule. An unchanged sequence can be recorded again when preserving its position requires it. A header that supersedes an earlier header carries the complete applicable population. Actual inserts, moves and deletions follow the ordinary placement and visibility rules.

The committed journal is authoritative. Parent-only replay applies the recorded positions using the existing structural, coordinate and identity checks. The writer enforces the carry requirement before publication. Preserve the existing genuine owner-activation checks. Check the final journal body against the recovery budget before a carry-bearing commit becomes durable. Reads use only headers whose recorded prerequisites fit the selected capture, including when lookup needs to recover an older eligible header.

Use the existing publication and topology rules for direct transactions, supported schema-bearing merges and admitted migration publications. Live overlays inherit a continuing scope's preserved order, including later-born descendants. The reference provider follows its existing ordered-parent projections and preserves independent sibling placements. Fixed and COW captures retain their chosen ancestry.

## Qualification

- Re-run the decorator coverage for lists and maps and the existing map order, merge, migration and replay gates.
- Re-run the original same-reference-link replay failure, historical mixed capture, missing genuine owner activation and invalid placement controls.
- Reproduce and close the in-place list-to-map conversion with later-born descendants, joined reference scopes, the same-commit value copy and rebind, and the late key that gained a parent position before a later rebind.
- Check exact surviving positions, value-only updates, removed and reinserted keys, the selected older capture, and warm and forced native replay.
- Confine the candidate to the map/list work and its required contracts. Preserve the separate Gearu and restore work.

[Base map design](MAP_INSERTION_ORDER_DESIGN.md) · [Continuity findings](MAP_SCHEMA_LINK_CONTINUITY-ReviewVerdict.md) · [Accepted bounded prototype](MAP_REBIND_POSITION_PROTOTYPE-ReviewVerdict.md)
