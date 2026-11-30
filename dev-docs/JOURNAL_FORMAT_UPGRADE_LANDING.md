# DRAFT — Land map order and journal upgrades

Target `main` for GyldanDB Alpha 7. This checkpoint combines the map
and decorator fixes, the format upgrade, and the operator documentation.
It covers local commits. Alpha publication is a separate action.

## Operator requirements

- Expose ordered lists and maps through the concept decorator. Persist Python
  map insertion order through normal edits and recovery. Preserve a continuing
  overlay’s order when its winning entry survives a schema change. Use best
  effort for multiple list and map switches within a single transaction.
- Assign publication of necessary overlay positions to the writer. Treat the
  committed journal as authoritative and retain existing genuine owner
  activation and structural checks. The replay reader need not independently
  prove a well-formed carry or detect a well-formed omission.
- Keep a tested upgrade path from earlier shipped journals. Normal open
  diagnoses an older format and points to the separate upgrade command. The
  command stages and publishes the new catalog’s journals together, preserves
  the source, handles all databases by default, and retains named selection.
  Use a deterministic starting order for older map keys.
- Offer optional segment recovery for all upgraded handles and optional
  segment and tree node sizing with normal storage defaults. Default the
  decoder to 500,000 items and expose a limit override for conversion and
  recovery. A refusal identifies the limit and tells the operator how to retry.
- Keep the extra-large upgrade probes out of routine tests. The operator
  waived another standalone map review after the corrected map tests passed.

The compact activation proposal records the original size problem. For this
alpha, the operator chose a larger configurable decode budget and the normal
temporary storage layout. One older catalog with 7,000 keys reproduced the
original refusal and now upgrades with both cold and forced recovery. A
22,500-key end-to-end probe ran once on the earlier build and reached the
undersized temporary storage limit. The corrected stored-row path has a
focused scratch check using the larger row. [Capacity discussion](JOURNAL_UPGRADE_ACTIVATION_CAPACITY.md)

## Qualification to date

| Area | Observed evidence |
| --- | --- |
| Map placement, recovery and decorators | Previous corrected map candidate passed Engine 55, Shared Python 229 with 8 skips, and Python plus reference 470 with 1 skip. Exact native closure covered ordered list conversion, live tombstones, mixed historical views, and forced replay. The current combined package also changes the shared decoder budget and derived activation reader. |
| Journal upgrade and layout | Final staged Windows build passed 17 focused tests. Exercised journals-only and eager modes, real v1 source, multiple and mixed-format databases, refusal without source mutation, and persisted custom layout for main and child handles. Separate forced replay of the 7,000-key v1 fixture retained both historical list and current map data. |
| Codec | Core record tests passed 8 of 8 with the revised budget. The focused scratch stored-row probe admitted and read back all 22,500 positions at the higher limit. |
| Documentation | Strict Gyldan Docs build and its 16 tooling tests passed. |

The first locked combined candidate passed 48 focused native tests and 38
decorator and reference tests, with the opt-in stress case skipped. Both
reviews identified converter prerequisites to fix before committing.
[Remediation](JOURNAL_FORMAT_UPGRADE_LANDING-RemPlan.md)

[Map implementation](MAP_INSERTION_ORDER_LANDING.md) · [Map remediation](MAP_INSERTION_ORDER_LANDING-RemPlan.md) · [Upgrade design](JOURNAL_FORMAT_UPGRADE_DESIGN.md) · [Upgrade plan](JOURNAL_FORMAT_UPGRADE_PLAN.md) · [Operator guide](../gyldan-docs/docs/operations/journal-upgrades.md) · [CLI reference](../gyldan-shared-py/docs/cli-reference.md)
