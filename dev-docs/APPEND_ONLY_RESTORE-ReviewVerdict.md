# Append-only restore design review verdict

**Status — NO-GO at `0120b5120ea45c4285864073122268247eec156e` after two
remediation rounds.** Target `main`, GyldanDB alpha. Both reviewers returned
NO-GO for the same sealed [design](APPEND_ONLY_RESTORE_DESIGN.md). The final
review leaves two P2 blockers and closes this review loop at its remediation
cap. Implementation did not start.

## Open blockers

| Finding | Counterexample | Design-level closure evidence required |
| --- | --- | --- |
| Consistency P2-6 | A COW child born on R3 restores as C3. An explicit `at(Version(C3/R2))` through its fixed C3 view satisfies the numerical bounds. Shared can read R2 while Reference refuses the version because it disagrees with the birth pin. The draft has no common rule. | Specify the common COW suffix check and public refusal. Demonstrate the disputed request and valid `C3/R3` request on both Python providers through Core handles and `ObjectHandle`, and on native Memory. Include fixed and active readers and the canonical integer open. |
| Safety P2-1 | Root creates X and then restores it away. After Shared working-set reopen, an overlay child's local UUID map and current ancestor membership can both miss X. The child can allocate a second X, while Reference's owner reservation refuses it. Reinstating X in the root exposes the collision. | Require ordinary allocation and replay to protect identities evidenced in the receiver's readable ancestry. Exercise real Shared adoption and duplicate replay, native heap admission and capture/replay, and Reference same-owner sessions. Verify a fresh UUID succeeds, and root restore brings back X with its original concept and creation order. |

The final Safety report classifies its finding as remaining scope of the
allocation guard, and the final Consistency report classifies its finding as a
public view-selection gap. Neither identifies a new architectural root cause
in round 3. The two-remediation limit is exhausted. A further design revision
requires a new operator disposition.

## Checkpoints and review artifacts

| Round | Sealed root commit | Consistency and Surface | Safety | Disposition |
| --- | --- | --- | --- | --- |
| 1 | `988fc1f709066a4ac6e4e6bf7ca69ee6b528815c` | [NO-GO](APPEND_ONLY_RESTORE-ReviewConsistency.md) | [NO-GO](APPEND_ONLY_RESTORE-ReviewSafety.md) | [Remediation plan](APPEND_ONLY_RESTORE-RemPlan.md) |
| 2 | `791303e77dc3b22b19c8531a7b58be858f54a89c` | [NO-GO](APPEND_ONLY_RESTORE-ReviewConsistency-2.md) | [NO-GO](APPEND_ONLY_RESTORE-ReviewSafety-2.md) | [Remediation plan 2](APPEND_ONLY_RESTORE-RemPlan-2.md) |
| 3 | `0120b5120ea45c4285864073122268247eec156e` | [NO-GO](APPEND_ONLY_RESTORE-ReviewConsistency-3.md) | [NO-GO](APPEND_ONLY_RESTORE-ReviewSafety-3.md) | Stopped at the remediation cap |

Round one converged independently on absent history snapshot transport and
Python fault reasons. Re-review closed those and the other initial
counterexamples at design level. Round two converged on preserving omission
of bootstrap history events while aligning root numbering. The final reports
verified the bootstrap correction, repeat-occurrence ordering, typed and raw
Shared bridge routing, the replay ancestry lower bound and the original
same-receiver UUID regression. They distinguish that last closure from the
open ancestor-chain case. Safety identified one architectural root cause in
round two, at the replay trust boundary. It closed that counterexample in
round three.

The three private refs under `refs/codex/review/append-only-restore/` retain
the reviewed bytes. The final design blob is
`085588f1c9daf4ec14161b853a9b38b10935bdd3` with SHA-256
`499c761e323495ce7ee4bfd6e1ce9b96df469be90bb4f47adba29d989c1fda2c`.
The root baseline is `0c559592fd3766bb25723f9ee91f994bf9ed547e`. All 31
member revisions match its committed GWZ lock and appear in the filed
reports. Each checkpoint uses a temporary Git index and contains a
design-only delta. The working branch and real index were left alone.
Concurrent map-order and release work, sibling reviews and the storage
study build log were outside review scope.

The two reviewers were peer-blind in each round. Revisions that changed the
public interface or replay trust boundary received fresh reviewers with the
original findings to retrace. Their reports are filed verbatim. All 85
relative source links and ranges in the final design resolve against the
settled member tuple, and its scoped Git diff passes whitespace checks.

## Qualification scope

The review used the public Core and Python surfaces, their implementations
and the actual harness entry points to trace the required behavior. Native
C++ heap Memory has separate Core and captured-journal paths. Reference
Python uses `MemoryStorage` and same-owner `MemoryCatalog` sessions.
Shared Python exercises its file-backed session, public wrappers and distinct
native dispatch paths. Shared-specific durable reopen and rebuild cases
remain provider-specific. The first alpha draft covers stable-model restores
on a single-parent chain, with distinct Reference-only rules for broader
parent graphs. This verdict is based on source inspection and design
traces. Runtime behavior and provider parity remain unverified.
