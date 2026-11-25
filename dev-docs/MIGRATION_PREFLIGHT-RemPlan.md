# Migration preflight review remediation

Target `main` for alpha. The Phase 1 implementation tuple rooted at
`e71f5d0f8f21898fc13f0cfacb76462b7742f205` received NO-GO from Code and
State. The frozen Phase 0 rules continue to govern this correction.

| Finding | Correction | Closure check |
| --- | --- | --- |
| State P1-1 | Capture previously unopened files through nonrepairing committed admission. Refuse unavailable or untrusted history without recovery. Apply the same mutation boundary to callback reads. | Assess a healthy unopened overlay and one requiring working-state recovery. Check writer admission, journal and derived files. Then verify ordinary writable recovery outside preflight. |
| Code P2-1, State P1-2 and P2-1 | Check Python callback state at Shared provider mutations and warm builder setters before the first state change. Preserve the native callback guard. | Call Shared begin, set, commit and rollback from a Reference callback and a custom resolver. Try changing existing scalar and keyed builder entries. Commit outside the callback and verify only prior legitimate work persists. |
| Code P2-2 and State P1-3 | Convert report decisions to bool inside the callback scope. | Have a decision object's truth conversion attempt to set and commit another active endpoint. Confirm refusal, cancellation row count and the outside transaction's prior edit. |
| Code P2-3 and State P2-3 | Enforce the idle publisher boundary in direct prepare/check and the facade. | Refuse both calls on the publisher with a pending writer. Interleave an independent parent commit and preserve an already pinned idle preparation. Check the independent read-only and fixed controls. |
| Code P2-4 and State P2-5 | Align observed-read rows and retained-COW scan treatment between providers. | Compare semantic rows and canonical digests with matched identities for copied scalar and keyed values, a rebound field, retained validator failure and retained COW. |
| Code P2-5 and State P2-4 | Validate every detached native assignment before it changes the candidate. Retain whole-target validation. | Perform an invalid write followed by a valid write, catch a failed assignment and read its target, and distinguish an independent converter exception after a caught assignment error. Match Reference behavior under both validator policies. |
| Code P2-6 | Attest the running dependency artifact or refuse certification when the resolver lacks evidence. | Preload a dependency, replace its file, and check that preparation cannot certify the cached module under the replacement's digest. Include a verified unchanged control. |
| Code P2-7 | Enforce declared input dependencies on copied Reference target fields. | Read an undeclared copied scalar and keyed binding. Both providers refuse; a newly assigned target value remains readable. |
| State P2-2 | Retain detached capture data across callbacks without delaying storage teardown. | Park a report, close its session while a separate overlay writer is pending, and immediately acquire that writer from another session. The abandoned edit stays absent and the parked assessment unwinds safely. |

Publish one correction tuple after targeted and regression runs. Continue to
live conversion once the Phase 1 gate accepts the corrected tuple.
