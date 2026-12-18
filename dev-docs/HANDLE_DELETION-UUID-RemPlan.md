# Main UUID deletion review remediation

Target `main` for a GyldanDB alpha. The scope is the deletion design, test strategy, and review. Production source and catalogs are reference-only.

Both reviewers reproduced the same backup failure in the [consistency report](HANDLE_DELETION-UUID-ReviewConsistency.md) and [safety report](HANDLE_DELETION-UUID-ReviewSafety.md). A Cowar directory walk can capture a second database whose unresolved purge was outside the validation of the selected database.

| Finding | Disposition | Design verification |
| --- | --- | --- |
| Consistency P2 and Safety P2-1 | Shared coordinates whole-catalog capture. It holds exclusive catalog membership and storage authority before discovering databases, validates all included databases, and holds the exclusion through publication. Ordinary captured mutations and retained seal jobs hold shared authority. The existing Cowar copy and archive format are sufficient under this exclusion. | Replay the two-database interrupted purge, concurrent database creation during discovery, and retained seal cases. Require refusal or an archive containing exactly the validated, stable catalog. Check the existing Cowar lock acquisition for self-contention. |
| Consistency P3 | Keep the recording-scoped diagnostic for a refusal before retirement as a follow-up. | Implementation can distinguish the refusal reason from a lease drain after restart. |
| Safety P3 | Add the expanded fault cuts to the design's implementation verification. Takeover uses normal writable recovery and checkpoint protection when the authorization lies beyond the protected end. A qualified backup refuses unresolved structural intents. | Replay Main and non-Main interrupted structural commits, a previous owner's absent attempt, a cold replay after deleting an archived secondary-parent relationship, and journal recovery after failed purge authorization stabilization. |

The Main UUID index, write-once flag, and live positive lookup rules carry forward.
