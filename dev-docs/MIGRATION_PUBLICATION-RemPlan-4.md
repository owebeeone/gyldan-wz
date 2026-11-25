# Phase 3 Reference writer reservation correction

Target `main` for GyldanDB alpha. The operator authorized this focused
correction and a new review after the final Phase 3 NO-GO. The exact prior
review object was `11690500672823d94a5ff9a856df832978d34acf`.

| Finding | Disposition | Closure |
| --- | --- | --- |
| Code P2-6 in the [final Code review](MIGRATION_PUBLICATION-ReviewCode-4.md#p2-6-reference-reserves-a-frozen-ancestor-for-an-ordinary-overlay-detachment) | Keep the full captured topology as evidence. Select writer reservations from the live ancestor frontier through the first copy-on-write unit and the existing receiving participants. | Under a root with a published Migration, detach an empty concept in a live overlay below a COW child while an unrelated outer-root attempt stays open. Both attempts commit independently. The detached overlay retains its birth ancestry, and a genuinely live parent writer still causes contention. Verify the exact repro against installed Shared and preserve fixed and reopened views. |

The Reference reservation helper is shared by ordinary schema admission
and guarded staging. A focused guarded-staging control uses the same frozen
ancestry, commits the local Migration while the root writer is active and
verifies the root sees its own data change after its independent commit.
The existing staging tests verify real writer contention and assessment
topology mismatches. Evidence and exact commands are recorded in
[the implementation status](IMPLEMENTATION_STATUS.md).

Only Reference production and its tests change. Shared and Engine serve as
unchanged parity controls. The contract, provider interfaces, transaction
ownership, journal formats and alpha compatibility policy are unchanged.
