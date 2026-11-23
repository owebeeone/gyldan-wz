# Sparse segments amendment: triage of round 1

Lane owner, 2026-11-23. Inputs:
[SparseSegments-ReviewConsistency.md](SparseSegments-ReviewConsistency.md)
(C) and [SparseSegments-ReviewSafety.md](SparseSegments-ReviewSafety.md) (S).
Both verdicts are NO-GO with no P0 or P1. Each reviewer pre-commits to GO on a
revision that resolves its P2 findings as specified.

Status: **settled 2026-11-23.** The user decided S-P2-1, S-P2-2 and S-P3-4 and
accepted the rest as proposed.

## Merged verdict

- Consistency: 2 P2, 11 P3. Safety: 4 P2, 5 P3.
- **Blind convergence:**
  - Both reviewers found the caller inventory incomplete
    (`frozen_replay.h:563/580/633`, `physical_recovery.h:303`). C filed it as
    P3-2; S noted it in its scope section without a safety consequence.
  - Both found the rule for leaving a scope before `make_read_only` or
    `unmap` inconsistent with the thread rule. C filed it as P3-7; S recorded
    it as a residual for `unmap`.
  - Both found the handler's stated limits missing where the text promises
    containment. C filed the requirement text (C-P2-1); S filed the restore
    path (S-P2-4) and the tmpfs map-count bound (S-P3-5).

## Dispositions

Judged against the stakes statement and the operator's stance: no new
mechanisms or tests beyond what the outcome needs.

| ID | Finding | Disposition | Reason |
|---|---|---|---|
| C-P2-1 | FILES-74 and MAP-12 promise containment that rules 4–5 disclaim | **fix** | Text only: state the limits (replacement or read of the page fails → the process ends). |
| C-P2-2 | A failed commit can skip restore on destroy or release (GEN-64, `~Commit`, `~Writer`) | **fix** | Leads to wrong reads of published data. Text: a failed commit stays abandonable, and destroying it or releasing the writer restores through the noexcept `abandon_publication` path. Amend GEN-64. |
| S-P2-1 | The scope is per-thread, but a transaction may move between threads | **fix**, option (a) (operator, 2026-11-23) | One thread per write transaction while its scope is open; a write call from another thread is refused by name. Option (b) would put the scope-open system calls on every write call. Recorded as D9. |
| S-P2-2 | Re-installing the handler evicts SIGBUS handlers installed later | **fix** by documenting (operator, 2026-11-23) | FILES-74 states the exception and the loss of diagnostics; gyldan-python documents it. No re-entry mechanism. |
| S-P2-3 | Refault guard uses the record, so a tmpfs refault loops once the record is full | **fix** | A hang holding the writer lock. Text: a separate last-replaced-page slot, as the probe had. Not a new mechanism. |
| S-P2-4 | A failed restore call can leave a hole under live readers | **fix** | Text: a failed restore call ends the process (the same limit as rule 5); abandonment stays noexcept. |
| C-P3-1 | "To update" list mislocates one item and misses three | **fix** | Text. |
| C-P3-2 | Caller inventory incomplete; installed segments copy full capacity | **fix** list; **accept and record** the full-capacity install copy as a D4 cost | No new copying logic now. |
| C-P3-3 | `StoreScope` has no close | **fix** | Text: name close and check-after-close. |
| C-P3-4 | Proposed errors don't fit `IoError`; "the one case" claim is false | **fix** | Text: drop the false sentence, name the `IoFault` values and how the codes map to `std::error_code`. |
| C-P3-5 | MAP-40 is called unchanged but made conditional | **fix** | Text: amend MAP-40 by cross-reference. |
| C-P3-6 | FILES-43's "not fully allocated" qualifier contradicts CoW evidence | **fix** | Text: drop the qualifier. |
| C-P3-7 | Two rules for leaving a scope before `make_read_only` | **fix** | Text: `make_read_only` and `unmap` refuse while the mapping is in any scope. The scope closes before `prepare_publication`, so publish is unaffected. |
| C-P3-8 | An armed but untriggered `fail_page` is never removed | **fix** | Text: restore also removes armed overlays. |
| C-P3-9 | The D8 test needs an in-memory capability nothing grants | **fix** | Narrow the test to the native route selection with the fallback codes; no new memory capability. |
| C-P3-10 | PY-68 and SHR-102 cited for what they don't say | **fix** | Text: correct the citations; state that D3, D6 and the rule 5 limit are exceptions in gyldan-python's documentation. |
| C-P3-11 | D7 omits the generations interface's `noexcept` store | **fix** | Text: add it to D7's amended items. |
| S-P3-1 | `/EHa` is not propagated to consumers | **fix** | Text: pass `/EHa` through `INTERFACE` compile options; destructors count as noexcept frames. |
| S-P3-2 | Injection also makes reads of the page fatal | **fix** | Text: injection targets only pages with no published bytes and no concurrent reader. |
| S-P3-3 | Chaining to `SIG_IGN` loops | **fix** | One sentence: chaining to `SIG_IGN` or `SIG_DFL` restores the default action. |
| S-P3-4 | The POSIX handler on macOS contains only injections | **reject** (operator, 2026-11-23) | One handler on every POSIX system, no platform special case. On macOS it is harmless: a write to a read-only mapping is declined by the registry check (rule 3 updates the registry before `mprotect`) whatever `si_code` says, and a misread fault is declined by rule 4's short `pread`. Keeping it keeps FILES-76 on macOS. The macOS V6 measurement stays. |
| S-P3-5 | The "far below the limit" bound fails at 1 GiB on tmpfs | **accept and record** | Holds at today's 4 MiB. Added to what D4/D5 must settle before the size rises. |

## Next step

On the operator's answers for S-P2-1, S-P2-2 and S-P3-4: write
`SparseSegments-RemPlan.md`, make one patch (revision 4), and send it to the
same two reviewers for re-verdicts.
