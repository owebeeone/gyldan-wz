# Mixed parent handles slice 3 second remediation

Code and State re-reviews of `82a91042d75d8609d07852844fd63fd9301a11f6`
verified the metadata selector, birth diagnostics and equal-write fixes.
They found that handle-wide anchor constraints still changed history when
a direct occurrence could advance first, and did not represent a child’s
creation at local change zero. Target `main`, GyldanDB alpha.

| Finding | Correction and verification |
| --- | --- |
| Code P2-1 and State P2-2 | Schedule distinct occurrences under their own Begin and birth anchors. Share consumed source events and retain exact before/after captures. Require all three native/Reference sequences to agree, including direct-first masking and zero-change birth. |
| State P2-3 | Use the production temporal scheduler for the Memory traversal counts. Rebuild Memory and exercise the bounded diamond. |
| State P2-4 | Take transaction originals from the production causal winner. Verify writing the losing value publishes, while an equal inherited winner adds no local ownership or change. |
| Installed Native parity | Project each distinct captured occurrence’s real local history coordinate into graph records. Preserve precedence and deduplicate actual coordinates. Rebuild the installed provider and rerun the portable occurrence-advance case. |

The first-attachment race remains [open and deferred](DETACHED_DEFINITION_ATTACHMENT_RACE.md).
