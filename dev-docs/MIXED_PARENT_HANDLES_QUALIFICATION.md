# Mixed parent handles qualification

**Ready to land on `main` for GyldanDB alpha.** Release slot unassigned.

Both [Code](MIXED_PARENT_HANDLES_AGGREGATE-ReviewCode-3.md) and
[State](MIXED_PARENT_HANDLES_AGGREGATE-ReviewState-3.md) approved the
production source at workspace `00a55db89f020713c28bc7feed46817fe7e68a1a`.
The evidence update includes the native regression fixture’s final sealer
setup. The Raspberry Pi candidate has the same production source and
uses the same Shared Python test suite.

| Qualification | Result |
| --- | --- |
| Raspberry Pi Shared Python Release on external XFS | 339 passed, 8 skipped, 0 failures. Four pytest processes used one installed wheel set and separate fixture directories. |
| Windows installed Shared Python Release | 336 passed, 11 skipped, 0 failures. |
| Windows Shared native Release | 62 passed, including the held-seal rollback regression. |
| Windows Memory and Engine Release | 95 passed. |
| Native Core Debug | 63 passed. |
| Core Python and object facade | 225 passed. |
| Reference provider | 360 passed, 1 skipped. |

Multiple-parent birth rejects a cyclic effective concept schema, including
all-copy-on-write ancestry, before allocating or recording the child.
All four link-mode combinations passed the journal-byte and owner-listing
checks. The single-parent control passed.

Earlier Pi runs reproduced a `busy` refusal after an oversized write was
rejected. The corrected provider admits the next writer when only a
validated uncommitted suffix remains. Real committed catch-up and torn
suffix recovery still require seal-job exclusion. The final Pi run passed
the original bytes regression and every other selected runnable test.

The first-attachment race remains [open and deferred](DETACHED_DEFINITION_ATTACHMENT_RACE.md)
at the operator’s direction.

[Pi Release qualification summary](../.gwz/mixed-parent-rpi-qualification/runs/20261205-072908-dh_99a8m/summary.json)
