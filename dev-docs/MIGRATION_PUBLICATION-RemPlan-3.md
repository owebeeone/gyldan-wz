# Phase 3 guarded publication bounded cleanup

Target `main` for GyldanDB alpha. The [Code](MIGRATION_PUBLICATION-ReviewCode-3.md)
and [State](MIGRATION_PUBLICATION-ReviewState-3.md) re-reviews closed the prior
findings and returned NO-GO at `316c5726526f97e3f504dc2cc4b9dd0408822bbf`.
Both classified the new findings as bounded changes to ordinary schema
admission. The review loop permits this bounded cleanup after the two
remediation rounds.

| Findings | Correction | Closure evidence |
| --- | --- | --- |
| Code P2-4 and State P2-5 | Refuse a prospective concept that reaches competing Migration heads before ordinary publication. Apply the same check to existing empty and newly defined concepts. | With two independent guarded migrations, exercise creating a first record before and after the two ordinary inheritance writes, plus a concept defined in the same attempt. Refusal preserves the Version and discards the relationship writes and pending record. Verify healthy reopen and forced replay with the single-head controls still usable. |
| Code P2-5 | Align Engine and Reference for a change in participation when no older records are affected. Keep the topology and structural fallback proof. Verify that any pending created receipt still describes the record's final scope. Apply the ordinary compatible-tail proof to a protected path that continues to govern the same concept. | Attach and detach an empty concept on both providers. Verify the valid detachment persists and a new record can use the resulting ordinary schema. Refuse detachment with committed affected records or a pending receipt whose scope would be invalidated. |

Apply these corrections at the existing commit boundary. Rerun the relevant
provider, rollback, and replay checks and return the exact candidate to the
two reviewers before advancing the gate.
