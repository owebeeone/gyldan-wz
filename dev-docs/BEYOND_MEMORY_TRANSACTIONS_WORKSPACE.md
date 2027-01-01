# Phase 1 integrated scratch and document screening

Target `main`, next alpha, no backport. Shared test-only checkpoint under
[phase 1](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md) extending the
[isolated primitives](BEYOND_MEMORY_TRANSACTIONS_SCRATCH.md). Current journal
and catalog paths remain unchanged.

TransactionWorkspace takes one configured pool and a volume ledger shared
by every participant on that volume. Each generation reserves its full
logical file capacity, charged until the last snapshot dies. Each snapshot
also holds a cache charge. The aggregate includes both sides of a merge
and its output. Physical disk availability and allocation rounding are
separate requirements. Bounded runs can be compacted into a fresh file
by merging with an empty run. Retire the old generation only when all
readers have released it. Failed writes leave private space charged.

One writer calls stage with a synchronous producer. The put callback
cannot escape that invocation. Values are borrowed from the caller.
Install one private root only on success. Reject recursive mutation and
remember sink failures even if the producer suppresses them. A reader
gets a move-only snapshot and borrows one window at a time. The caller
must serialize writer access and snapshot acquisition. Two-way merge uses
ordered cursors with a fixed stack per level and copies the newer value on
equal keys. Page packing uses the same bound as the single-run index.
Traits give provisional charge sizes. Worker admission includes scratch
windows and a stack allowance. Further measurements must include allocator
and platform overhead before choosing supported limits.

The document preflight checks Core's structural CBOR constraints over
borrowed windows. Only the reader knows the window budget. It must limit
each return to the lesser of that allowance and the requested remainder.
After refusal abandon this cursor. The upstream reader must validate the
frame and the downstream consumer must still check schema and semantics.
No decoded tree allocation or journal admission is authorized by this pass.

From gyldan-shared using the Release [setup](BEYOND_MEMORY_TRANSACTIONS_CONTROLS.md)

```powershell
cmake --build --preset release --target shared_transaction_workspace_test shared_transaction_preflight_test shared_transaction_scratch_test shared_transaction_budget_test shared_transaction_index_test
ctest --test-dir build/release-Windows -R 'shared.transaction_|^SourceRules$' --output-on-failure
```

All five cases and source rules passed. The registry test installed and
removed 64 synthetic addresses in distinct 32 GiB windows twice, using real
Files reservations for leaves. The second pass allocated no new leaves.
This exercises bookkeeping without mapping 64 database segments. Other
cases cover retained generation charges, suppressed quota failure, merge
replacement, failed compaction, data beyond a page, exact Core comparison
on split and truncated documents, item limits, reader faults and a 16 MiB
document generated through a 257-byte buffer.

This checkpoint does not qualify the production memory envelope. Remaining
work includes whole-process and volume integration, semantic decoding and
validation bounds, namespace crash handling, long-running retention costs,
cross-platform stress and real catalog recovery.
