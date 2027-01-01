# Phase 1 scratch, index and admission primitives

Isolated Shared test candidates on `main`, next alpha, no backport.
The [plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md) authorizes
bounded disk-backed staging and worker admission. This checkpoint tests
the primitives individually. No production entry point or journal change.

- TransactionBudget configures one pool per traits specialization per linked
  image. Production integration must supply one shared pool, an inventory
  of distinct reservation types, allocator overhead and worst-case windows.
  A full recovery window remains reserved in addition to progress and cache.
  Recovery-only configurations can refuse all ordinary workers. The pool
  counts explicit charges. It cannot enforce RSS or intercept allocations.
- Scratch uses the existing Files temporary-file callback. It removes the
  owned name and checks for zero links before the first data write. Never
  reopen scratch by name. Immutable ranges pin the file. One writer appends
  in bounded windows and checks logical quota first. A failed write poisons
  the writer and keeps its partial suffix out of all readable ranges.
  The quota applies per file. The caller owns synchronization, the input
  buffer and the decision to retire the whole file.
- TransactionIndex stores canonical byte keys and values as separate ranges.
  The 488-byte copy-on-write pages hold 15 entries. Keys can cross windows.
  Every non-root page has at least eight entries. The depth cap of 24
  exceeds the height possible in a 64-bit file. Scan and update keep bounded
  stack frames. No page cache is needed for this direct-I/O experiment.
  Only completed root swaps become visible. Superseded pages and failed
  private writes consume quota until the backing file retires. This index
  assumes trusted private scratch and does not parse journal input.

From gyldan-shared after the [baseline setup](BEYOND_MEMORY_TRANSACTIONS_CONTROLS.md)
run

```powershell
cmake --build --preset release --target shared_transaction_budget_test shared_transaction_index_test shared_transaction_scratch_test
ctest --test-dir build/release-Windows -R 'shared.transaction_|^SourceRules$' --output-on-failure
```

All three native cases and source checks passed. Also ran the three
executables as children of a dedicated Python supervisor in a Windows Job
Object with a 64 MiB per-process commit limit. The scratch case wrote and
verified 128 MiB in 64 KiB windows on NTFS. The fault fixture injected a
partial append after two bytes. The index compared 2,048 seeded operations
against an ordered reference, including old views, oversize keys, binary
keys and a quota refusal. The admission case used synthetic reservations
and 12 contending threads. The job limit and the accounting model are
separate tests. No cap this small is claimed for Shared.

Remaining phase 1 work includes integrating reservations across files and
workers, pin and cache accounting, reclamation under retained versions,
fixed fan-in merge, real mapping stress, decoder bounds, lifecycle and fault
coverage. No candidate comparison or production activation is authorized
by passing these primitive tests alone.
