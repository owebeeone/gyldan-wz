# Revised map insertion order design verdict

**Status — accepted at `9c94dbcb39be4d9240486077b00da5cbc420171c` after Consistency and Surface and Safety both reported GO. This accepts the design only.** Target `main` for the next GyldanDB alpha.

[Revised design](MAP_INSERTION_ORDER_REVISED_DESIGN.md) SHA-256 `8f254bbbdd9c8b4745213d5e8dffa08bc426cfb7ce5b5521bd2828224822f60c`. The immutable [base design](MAP_INSERTION_ORDER_DESIGN.md) is at `2310d97f8ee02eb3bde2bb66d746413b6f498d4f` with SHA-256 `b80a544edc529d06b7b9bd01b0538a8e156c9b693522f3c4aad4ad47f3ab9d6f`. The revised design supersedes only its listed clauses.

| Round | Consistency and Surface | Safety | Disposition |
| --- | --- | --- | --- |
| First revised checkpoint `fe6e4f51094950e02086e7ade23aae83128f87f3` | [NO-GO, P2-8](MAP_INSERTION_ORDER_REVISED-ReviewConsistency.md) | [NO-GO, P2-5](MAP_INSERTION_ORDER_REVISED-ReviewSafety.md) | Earlier cases closed at design level. [Bounded remediation](MAP_INSERTION_ORDER_REVISED-RemPlan.md) required. |
| Corrected checkpoint `9c94dbcb39be4d9240486077b00da5cbc420171c` | [GO](MAP_INSERTION_ORDER_REVISED-ReviewConsistency-2.md) | [GO](MAP_INSERTION_ORDER_REVISED-ReviewSafety-2.md) | Both axes rechecked their counterexamples and reported no remaining blocker. |

- Collection-wide allocation now covers the selected order across successive migration steps, including a later step whose existing placement would put it ahead of newly allocated positions.
- A journaled activation row owns both position and optional migration repeat metadata when it supplies the position. Committed receipt inputs and replay use the same pair.
- A single transaction's intermediate list/map roundtrip has best-effort order under the [operator decision](MAP_INSERTION_ORDER-ReviewVerdict.md#safety-p2-4-scope-decision). Stable map order, including an overlay with its own binding, and valid committed state and recovery remain required.
- A merge with an ineffective selection leaves a privately evaluated receiver conversion detached. An effective keyed update preserves authored placement and optional repeat provenance as long as it retains the raw incarnation, including updates under a committed list binding.

The first temporary checkout became unavailable. The identical Git objects were recovered and verified with `git fsck` in a persistent checkpoint, and both reviewers verified the exact tuple and document digest there at entry and exit. Both reports are filed verbatim. [Frozen design copy](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md)

Implementation and provider qualification are separate from this acceptance. Native and reference provider tests, warm reopen, and forced replay were untested at the design gate. The earlier [historical NO-GO](MAP_INSERTION_ORDER-ReviewVerdict.md) remains the record of its own checkpoint.
