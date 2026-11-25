# Phase 2 live conversion bounded cleanup

Target `main` for GyldanDB alpha. The two independent reviewers closed
the preceding findings and returned NO-GO on workspace
`ce5c7efd7183e25481dc2967e2b6aaf6c0dd5469` with lock blob
`2a5d8866ff58f16e0d625c29cd7360f980de673f`. They classified all three
new findings as bounded corrections using the accepted data, view, and
transaction design. The review loop permits this bounded cleanup after
the two remediation rounds.

| Finding | Correction | Closure evidence |
| --- | --- | --- |
| Code P2-9 | Resolve an earlier target reference at the invoking edge's exact target cutover, including an ordinary dependency's values and existence. Use the current receiving capture for a terminal target. | In a two-edge installed case, the earlier edge sees its earlier ordinary dependency and cannot see a record born later. The terminal edge sees the later data. The correct filter matches and stages 300. |
| Code P2-10 | Retain each successful detached proper prefix and its producing-step and read evidence in the accepting attempt's in-memory baseline. Check the exact path, immutable source, and observations on reuse. | A delayed cursor sees the accepted intermediate result after the host input changes, yields and stages 421, preserves the existing peer value 420, and invokes the producer once. Rollback removes the accepted batch and receipts. |
| State P2-3 | Inspect each inherited receipt's actual causal source reads at the exact receiving-layer cutover before accepting the ancestor's applied prefix. | An overlay with an earlier dependency override still converts to 70 after its parent commits 2. An unchanged source and a target-epoch-only dependency edit can inherit normally. Verify the local receipt and value after commit, reopen, and forced child replay. |

Repeat the relevant installed provider, rollback, and replay checks.
Logically accepted intermediate outputs remain private to the active
attempt. The existing per-unit journal still records only final writes
and the ordered receipt. A fresh Code and State pair checks the exact
settled candidate before guarded publication.

[Code review](MIGRATION_LIVE-ReviewCode-3.md) · [State review](MIGRATION_LIVE-ReviewState-3.md)
