# Phase 3 Reference frozen-closure correction

Target `main` for GyldanDB alpha. The operator authorized a focused
correction at the frozen COW boundary and a new review. Code closed the
writer contention finding on the first corrected tuple. State reproduced a
related use of the frozen root's current closure flag on that tuple.

| Finding | Disposition | Closure |
| --- | --- | --- |
| State P2-6 in the [State re-review](MIGRATION_PUBLICATION-ReviewState-5.md#p2-6-closing-a-frozen-root-can-invalidate-an-otherwise-unchanged-reference-publication-seal) | Capture the applicable ancestor closure with the COW creation view. Build assessment and verification topology using that captured closure beyond the COW boundary and current closure for live participants. | Close the outer root after preparing or staging a local migration in an overlay below COW. Both actions complete with the same captured ancestry and the local Migration survives reopen. Verify a root already closed at COW creation stays closed in captured evidence, and continue to reject changes to live participants. |

The Reference provider records the closure alongside each COW birth capture.
The writer set, numbered changes, public interfaces and native provider code
continue to use the existing mechanisms. The installed Shared reproduction
from the State re-review remains the parity control.
