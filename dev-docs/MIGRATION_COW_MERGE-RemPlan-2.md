# Phase 5 prospective schema and map removal correction

Target `main` for GyldanDB alpha. The [Code](MIGRATION_COW_MERGE-ReviewCode-2.md)
and [State](MIGRATION_COW_MERGE-ReviewState-2.md) re-reviews closed every
initial finding and returned NO-GO on
`a8f8f02e5c69d7fbc284b758c7aed59a602ffc35`, lock Git blob
`138ea5938c5fec09d9efd47f79ad506df5fa36e8`. Each reviewer found one
additional bounded merge defect. The operator confirmed that both are
supported cases and authorized their correction.

| Finding | Disposition | Closure |
| --- | --- | --- |
| Code P2-6 | Determine the record's receiving concept and inherited subject in the prospective merge schema. Resolve the exact approved path from the receiving parent's committed authority. | Merge a new derived concept and its already-current record in one change. Preserve both IDs and the child, use the existing parent head, and verify a receiving created receipt after reopen and replay. Refuse an old record when the receiver has no approved exact binding for its class. |
| State P2-5 | Treat an admissible selected tombstone for the last key as input to the approved conversion. Require every effective key and any applicable scalar. An invented key does not cover an empty input. | Verify named and full merges of the last-key deletion, exact receiving output and receipt, and their recovery. Verify atomic refusal when an effective key is omitted or only an invented key is selected. |

The correction uses the ordinary receiving validation and journal group.
The child provides the selected changes and captured data. The receiving
parent supplies existing migration authority. Public entry points and
storage formats are unchanged.
