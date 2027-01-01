# Catch-up and checkpoint recovery

Target main, next alpha (proposed RC3), no backport. Base cf72927.
No journal format change.

Native catch-up now validates the represented transaction and suffix from
borrowed journal ranges. The second pass starts after synchronization.
It validates each change again before sending effective records to Engine.
The represented transaction exemption expires after that transaction.
Logical validation during checkpoint repair uses the same range reader,
including when limited to the suffix after a proven seed. Generic receivers
still receive owning transactions. Existing protected-tail, dependency,
fault classification and partial-prefix rules continue to apply.

## Replay plan ownership

Following clarification of the caller contract, this supersedes the
[previous review](BEYOND_MEMORY_TRANSACTIONS_STREAM-Verdict.md) disposition
of Code P2-1. The original counterexample invoked an observer after moving
from the object. No production caller does so. The scheduler moves change
into entry.next and uses the destination. The Engine contract permits only
destruction or assignment on the source. Keep the successful transfer test.
Remove the additional shared allocation and runtime checks specific to
ReplayEffects. ValidatedChange retains its established behavior.

## Qualification

On Windows with the installed binding run
`python tools/transaction_baseline.py --catch-up --rewrites 5120 --windows-process-mib 96`.
A disposable catalog saves its closed working files, commits a 320 MiB
overwrite sequence, then restores the previous working files while leaving
the journal intact. Two fresh readers must see one version advance and
one final value. The previous rebuild-only binary raised MemoryError on
the first open. This models a stale working set, without injecting a crash.

This checkpoint still retains effective values, decisions and model state.
It does not cover history queries, arbitrary working set sizes, structural
publication scans, outcome lookup, or conversion of a single huge change.
