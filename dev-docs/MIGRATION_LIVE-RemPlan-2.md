# Phase 2 live conversion second remediation

Target `main` for GyldanDB alpha. Both reviewers closed their original
findings and returned NO-GO on workspace
`ef932e88a2f011b75a9f2f4f7bdd8cbb96cdab87` with lock blob
`9aa5ce4919e97ffc890e35f51d3106826fc0453c`. The new findings concern
receiving binding selection, target capture projection, and ordinary
keyed-store normalization within the accepted transaction and journal design.

| Finding | Correction | Closure evidence |
| --- | --- | --- |
| State P0-2 | Resolve a late receiver through the nearest saved binding in its actual ancestry. Prove the intervening layers' birth coordinates and pin the binding's exact historic suffix for old inputs. Use the same schema selection for created and converted receipts and check the causal source in replay. | Native parent-only derived class and old reference after a parent edit. Check record identity, old and current title, exact callback Version, overlay-only owner and receipt, reopen and forced child replay without a runner. Cover an inherited applied prefix followed by a second committed edge. |
| State P2-2 | Use the ordinary tagged text key for Reference registration and lookup of the handle-local receipt. | The existing keyed-store API resolves converted and created receipts while staged and after commit and reopen. Rollback and descendant-local lookup prove absence. |
| Code P2-8 | Resolve untouched target-reference slots and keys using the exact target physical capture for the selected epoch. Keep the old causal source and each detached write's producing step. Cache completed prefixes separately from resolved target projections. | Native fresh and already accepted dependency cases observe the captured current inherited title and keyed values, yield the expected predicate result, and attach the intended value. Verify tombstone masking, fixed source and an earlier target in a chain. |

Repeat provider lifecycle, capture and replay qualification after settling
the amended tuple. Fresh reviewers must rerun the three new counterexamples
on their respective axes. Guarded publication follows Phase 2 acceptance.

[Code review](MIGRATION_LIVE-ReviewCode-2.md) · [State review](MIGRATION_LIVE-ReviewState-2.md)
