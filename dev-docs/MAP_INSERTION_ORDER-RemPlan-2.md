# Map insertion order design remediation 2

The revised design is NO-GO at checkpoint
`c664e9d2f043a74b733e046cd537f651f5aa8f87`. This is the second remediation
package. The acceptance gate remains a design-only review for `main`, next alpha.

The [second Consistency review](MAP_INSERTION_ORDER-ReviewConsistency-2.md) and
[second Safety review](MAP_INSERTION_ORDER-ReviewSafety-2.md) close several
first-round cases and identify the remaining blockers. Neither reviewer
classified a third new architectural root cause.

| Finding | Disposition | Closure case |
| --- | --- | --- |
| Safety P2-1 | Bind activation applicability to effective schema-occurrence provenance, with an explicit rule for preserved child-local activations and inheritance by later handles. | Attach a map binding in a child, move one key, and later attach the same definition in main. Main gets its initial order, the child keeps its order, and descendants, fixed views, reopen, and replay preserve the resolved scope. |
| Consistency P2-5 | Compose independent activation scopes using the normal ordered-parent visibility policy and a deterministic placement rule for surviving entries from either parent. | Join sibling overlays after separate activations, and test a shared descendant already present during activation. Include isolated entries from the lower-precedence branch, overlay and copy-on-write views, and a subsequent append. |
| Consistency P2-3 | Apply ordered evidence comparison during migration admission and at the final seal, in both providers. Retain existing old-input versus target-edit policy and canonical raw observations. | Preflight an order-dependent converter. A same-base pending reorder prevents staging stale evidence and preserves other caller work. The clean control admits. At seal, distinguish changed old input from a permitted target-epoch edit. |
| Safety P2-3 | Make promotion reuse order-aware for the whole admitted replacement, without restricting valid fresh converter outputs. Preserve repeat identity for equivalent selected and full results. | A valid converter returns a,b,c and then c,b,a across fresh invocations. Preserve each admitted sequence, and prove the repeated equivalent result elides after reopen and replay. Check partial selection and the existing token-collision cases. |
| Consistency P3-1 | Amend the incorporated per-hop merge rule in the migration plan to compare placement effects as well as values. | A same-value transformed move is effective once and the equivalent repeat is a no-op. |

Retain the previous closure cases for bootstrapped maps, list-to-map activation,
provisional token ownership, migration receipts, and explicit map definitions.
The work-item ontology and decorator changes remain outside this review.
