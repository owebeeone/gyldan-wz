# Slice 0 second remediation

The Code re-review reported P2-7 for inaccurate provenance when an untouched overlay sorts before the overlay that declares the competing field. State accepted its prior in-scope findings. Both axes left the first-attachment race open at the operator’s direction.

| Finding | Disposition | Closure |
| --- | --- | --- |
| Code P2-7 | Skip an ambiguous intermediate binding when attributing the ultimate conflict. Keep the path and continue to refuse an invalid prospective graph. | Verify both handle UUID orders, text on the receiver side, numeric on the correct ancestor side, and all three committed versions unchanged. |
| Code and State P3-1 | Track repeated concept declaration traversal as nonblocking. | Retain the legal diamond control. |

The target is main for GyldanDB alpha. [Open first-attachment race](DETACHED_DEFINITION_ATTACHMENT_RACE.md)
