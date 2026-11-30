# Map insertion order design review verdict

**Status — NO-GO after round 3.** Consistency and Surface and Safety independently returned NO-GO on the same frozen design. The target was `main` for the next GyldanDB alpha.

Reviewed checkpoint `2310d97f8ee02eb3bde2bb66d746413b6f498d4f`. The filed [design](MAP_INSERTION_ORDER_DESIGN.md) has SHA-256 `b80a544edc529d06b7b9bd01b0538a8e156c9b693522f3c4aad4ad47f3ab9d6f`. Both reports are filed verbatim.

| Axis | Verdict | Findings |
| --- | --- | --- |
| [Consistency and Surface](MAP_INSERTION_ORDER-ReviewConsistency-3.md) | NO-GO | P2-6 and P2-7 |
| [Safety](MAP_INSERTION_ORDER-ReviewSafety-3.md) | NO-GO | P2-4 |

## Open blockers

| Finding | Counterexample | What a revised design must demonstrate |
| --- | --- | --- |
| Consistency P2-6 | One migration step writes `a, b, c` and a second appends `d`. If a later valid run reverses the first group, reusing `d`'s old position can publish `d, c, b, a` instead of the admitted `c, b, a, d`. | Respect the final order across groups in the same map while preserving unselected keys. Verify the two-step sequence and a repeat after reopen and forced replay. |
| Consistency P2-7 | When one publication activates the map and applies converter output, its activation record can restore placement on replay while losing the metadata that identifies a repeat and contributes to the migration receipt. | Give the metadata an explicit durable owner. Check placement, repeat identity and receipt input across live reads, reopen and forced replay. |
| Safety P2-4 | A transaction temporarily switches a map property to list, updates the value at an existing integer key, and restores the map shape before commit. A previously imported key can lose the placement assigned by the merge even though the committed schema stays the same. | Carry the existing placement and repeat metadata through the update. Check the new value and stable order on commit, an older fixed view, reopen and forced replay. |

The reviewers found distinct blockers. Their reports record closure of the earlier examples at design level, including activation of inherited overlay entries, migration freshness and order receipts, and receiving placement for a single ordered group. The proposed behavior has no implementation test results.

Both remediation rounds are complete. The design gate remains closed, and implementation of persisted map insertion order did not start. A further design direction requires an operator decision. Python `@concept` list and map declarations and the alpha release are outside this verdict.

## Operator decision for a revised design

For Consistency P2-7, encode optional repeat provenance directly in the journaled activation row when that row owns the effective position. Replay must restore the provenance with the position. Qualification must compare placement, repeat identity, and receipt inputs across live state, reopen, and forced replay, then check that an equivalent repeat reuses the position.

The reviewed package already calls for advancing the application record-encoding and model-storage formats. The optional activation field belongs to that application record-encoding change. The journal frame and container formats use their existing layouts.

### Safety P2-4 scope decision

Map traversal order is best effort for a property switched back and forth between list and map within one transaction. The revised design need not define an exact order for that sequence or preserve a key's previous position through it. If the transaction commits, existing guarantees for valid committed state and recovery still apply. This exception applies to the intermediate shape sequence. Ordinary edits under a stable map binding and committed list-to-map conversions retain their ordering requirements.

This scope decision supersedes the exact-order correction requested for Safety P2-4 in a revised design. It does not change the reviewers' original verdict or establish a passing verdict for a revised package.
