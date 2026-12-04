# Mixed parent handles slice 2 remediation

Both review axes returned NO-GO at workspace `19e2b4ec5a501ad07aa40a815a36c79478f37460`. The target is `main` for GyldanDB alpha. The candidate remains on the integration branch through review and qualification.

| Findings | Correction and verification |
| --- | --- |
| Code P2-1 | Distinguish occurrence changes when advancing tracked queries. An exact capture that moves a write’s first admitting occurrence must return the same result and delta as fresh evaluation. |
| Code P2-2 | Prevent temporary access to borrowed capture graph storage. Check other borrowed Version accessors and add a lifetime test or compile-time assertion. |
| Code P2-3 and State P2-3 | Use a consistent provider reason when a publication would introduce a cycle through composed live ancestry. Preserve separate coverage for a cycle inside a single proposed schema. |
| Code P2-4 and State P2-4 | Include both binding representations, both identities and the relevant path in birth conflict diagnostics. |
| Code P2-5 | Construct a Reference Version from the captured DAG in one memoized traversal. Measure actual expansions and direct link visits through the public capture operation. |
| Code P2-6 and State P2-5 | Align Shared requirements for ordered direct parents, recorded link modes, owner-only creation and listing, and the current implementation gate. |
| State P2-1 | Check effective schema acyclicity before recording a child with multiple direct parents. Exercise all-COW composition, verify no creation record or registry entry, and keep acyclic and single-parent controls. The operator confirmed the multiple-parent scope. |
| State P2-2 | Keep retained pre-birth history reads within their reconstructed cutoff. Verify the older state cannot reopen the real birth and that ordinary child open still returns it. |

The first-attachment race remains [open and deferred](DETACHED_DEFINITION_ATTACHMENT_RACE.md).
