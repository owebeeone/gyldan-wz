# Journal restart above physical memory

Target `main`, next alpha, no backport. Independent phase 4 extension
of the [crash control](BEYOND_MEMORY_TRANSACTIONS_STORES.md) and
[range scanner](BEYOND_MEMORY_TRANSACTIONS_RANGES.md). This measures a
private Journal protocol. The candidate pending ceiling is shared by its
writer and reader. Production's two-GiB pending charge, document limits
and selected format stay unchanged.

## Procedure

Run Release CTest in Shared for `shared.transaction_ranges`,
`shared.transaction_ranges_crash` and SourceRules. These small controls
passed on Windows. For the optional scale run choose an isolated TEMP
on a volume with at least 72 GiB free. Run the same
`tests/candidate/transaction_ranges_crash.py` with the path to
`shared_transaction_ranges_test.exe` and `--34-gib`. Use a Windows
Job process limit inherited by all children of 64 MiB. Check the native
worker counters separately from the Python launcher.

The scale switch fixes both width and count at 34,816 records of one MiB.
That is 36,507,222,016 logical input bytes including operation ordinals,
excluding framing and decisions. The Windows host reports 33,567,862,784
bytes of physical memory. Input is generated incrementally. The record's
width exceeds the writer buffer threshold. The final partial decision
range can still be buffered before commit.

Run two independent cases. Require the intended exit code and boundary
marker. Copy only the named journal to a private directory, check the
digest, force a one-byte scratch quota failure, then verify twice in new
processes. Recheck the directory contents and digest after each operation.
Precommit requires the surviving unfinished data and no replay. Postcommit
requires exactly one commit and every record and decision in order.
Reject any other outcome. The process cap does not constrain filesystem
cache. This test cannot establish full Shared model recovery, power loss
safety, a production resource envelope or release readiness.

The long run and its disposition are recorded separately from this harness.
