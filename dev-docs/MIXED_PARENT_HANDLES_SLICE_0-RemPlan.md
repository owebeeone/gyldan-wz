# Mixed parent handles slice 0 remediation

Both reviews refused the first candidate at workspace `784f67a9450b10af3969e3cbc29ddd6b4fd3b36f`. Four findings converged independently. The target is `main` for GyldanDB alpha.

| Code | State | Disposition and closure |
| --- | --- | --- |
| P2-1 | P2-1 | Deferred at the operator’s direction on 5 December 2026. See the [open issue](DETACHED_DEFINITION_ATTACHMENT_RACE.md) for the interleaving, impact and closure test. |
| P2-2 | | Certify effective schema deltas. An ineffective equal scalar assignment cannot shadow newly published ancestry, including in a transaction with a real data write. Keep the existing same-value ownership-move control. |
| P2-3 | P2-2 | Compare each old binding to its own proposed binding before exempting an existing conflict. Reopen a historical mismatch, verify an unrelated edit and compatible repair, and refuse a new incompatible pair without changing committed state. |
| P2-4 | P2-3 | Preserve competing definition evidence when prospective derived-schema resolution finds a collision. Assert the complete receiver and ancestry path, concept, property, both identities and representations, and unchanged versions. |
| P2-5 | | Return the structural conflict diagnostic when the same transaction also violates the headed protected-tail rule. Exercise a headed replacement and a protected-tail-only control. |
| P2-6 | P2-4 | Detect projected inheritance cycles on the active path and return a provider error. Qualify unchanged committed views after refusal, and a legal diamond. |

The native and reference drafters are applying the same findings to the integration lane. The focused re-reviews will judge the corrected single-parent tuple.
