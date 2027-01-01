# Bounded physical evidence for one attempt

Target `main`, next alpha, no backport. Isolated phase 4 investigation of
SHR-99 alongside [range replay](BEYOND_MEMORY_TRANSACTIONS_RANGES.md).
The production outcome reader retains committed documents and an outcome
map. A point query needs at most one matching committed attempt, even if
the journal contains a long unrelated history.

Use a quiescent source under an existing catalog observation. Require the
expected physical file and common header. Scan the entire captured journal
with pending limits and checkpoint checks, retaining only the last status
and a possible physical commit start for the requested ID. Reject a second
commit for that ID. Treat conflicting later evidence, absence, unfinished
attempts and torn scans as unknown. Require trusted checkpoints, a clean
scan and final explicit abort without a commit to conclude noncommit.
Propagate damage and quota failures.

For an unambiguous commit, repeat the scan and stream only matching records
and terminal bytes at that physical start into private validators. Check
physical identity, length and checksum after each scan. Consumers may
observe data before the final check and must discard private state on
failure. No journal write, transaction retry, recovery or scratch index.
Memory still includes the bounded active set, frame and consumer state.
This experiment assumes immutable input, without support for concurrent
journal growth.

The test uses generic numbered and lifecycle payloads as markers. It checks
selection and exclusion only. Production integration still requires Core
envelope, owner, version and change validation, catalog authority, guard
precedence and live capture semantics. No format or production path change.

Windows Release CTest with `-R '^SourceRules$|shared.transaction_|shared.outcome$'`
passed 17 tests. Ubuntu WSL Release passed `shared.transaction_evidence`.
The first copy control reused the same directory and stem. Use an independent
folder, copy the journal bytes, and prove matching checksum and distinct
physical identity before expecting refusal. Also cover wrong owner, changing
checkpoint bytes during a callback, protected frame damage, untrusted
checkpoints, interleaved IDs, duplicate commit, abort then commit, abort then
unfinished reuse, commit then unfinished or aborted reuse and local pending
limits. These controls do not qualify the full SHR-99 path.
