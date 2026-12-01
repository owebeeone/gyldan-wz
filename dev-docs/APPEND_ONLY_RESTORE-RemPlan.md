# Append-only restore design remediation plan

Round 1 target is `main`, GyldanDB alpha. The
[Consistency and Surface](APPEND_ONLY_RESTORE-ReviewConsistency.md) and
[Safety](APPEND_ONLY_RESTORE-ReviewSafety.md) reports both returned NO-GO on
`988fc1f709066a4ac6e4e6bf7ca69ee6b528815c`. They converged on absent history
transport and machine-readable Python fault parity.

Make one revision to [the design](APPEND_ONLY_RESTORE_DESIGN.md). The operator's
numbered, ancestry and visibility outcomes still control. The corrections specify
the design and its prospective conformance paths. They do not change code,
tests, public reference files or GWZ configuration.

| Finding | Disposition | Design-level closure test |
| --- | --- | --- |
| Consistency P2-1, Safety P2-3 | Correct together. Define native snapshot presence and absent property observations, an explicit absent row in Shared and a typed Python absent result for the existing penultimate-touch API. Define selected-layer ordering and ObjectHandle forwarding. | Trace creation, restore removal and restore reappearance. Native cursors return the absent snapshot, both Python coordinate lists retain the removing number, and both `previous` paths return the same typed absence. First touch gives no prior snapshot and a never-visible UUID still faults. Verify a typed null on a present record. |
| Consistency P2-2 | Align the reference root bootstrap with native numbering. Keep child coordinate zero and distinguish historical zero from numbered changes. | Start fresh root and child handles in all providers. Verify version and both `at` forms, bootstrap metadata, first write, restore eligibility and inspection, and physical and logical navigation, including the store-only restore at the root. |
| Consistency P2-3, Safety P2-4 | Correct together. Specify a common mapping and check order for the new operations and the touched history/absent-reference paths. Exercise from real catalog sessions and public wrappers. | Compare class and reason on fixed, closed, read-only, transaction-open, busy, stale, missing and alpha-scope refusals, including competing faults. Verify no checkpoint was added. On Shared, verify uncertain I/O translation and attempt fields. |
| Consistency P3-1 | Clarify the qualification matrix alongside the blocking changes. | Map common Python observations to named public methods, same-owner catalog fixtures, reference monitor and native Shared watch. Map native history and captured replay to separate C++ harnesses and explicitly scope the reference-only topology. |
| Safety P2-1 | Compare floor-compatible contiguous projections at both sides of the restore boundary. Use canonical suffixes at the receiver. | Trace `D1/O6/R3` where `D1` captured `O5/R3` and only `R2` differs. The descendant omits the false boundary and receiver history includes it. An actual restored local change appears in the descendant projection unless masked. Retrace seek with the same transition step. |
| Safety P2-2 | Separate confirmed journal outcome from readable storage installation. Keep existing repair and fencing. | Before-hook refusal, ambiguous hook and confirmed hook before installation give distinct outcome/inspection pairs. Repair exposes the numbered restore exactly once. Verify capture replay in heap Memory and atomic envelope visibility in reference Memory. |
| Safety P2-5 | Define the common single-parent topology and the reference-only boundary. Preserve ordered DAG reading and isolate the restoring branch in Reference history. Defer direct restore on a receiver whose reachable graph branches with a specific refusal. | Use `D,B,R,Q` with `B` restoring over `R`. Keep `Q` visible and the shared `R` coordinate coherent, preserve selected-layer history, and refuse direct restore on `D` without advancing its number. |

The corrections amend the shared public history interface and the reference
provider's public numbering. Under review-loop Step 5.5, replace both reviewers
for the revised checkpoint. Each replacement inherits the findings on its axis
and must re-trace the original counterexamples. The design-level gate is source
inspection and concrete transition traces. Runtime qualification belongs to
implementation.
