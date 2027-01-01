# Live transaction retention for repeated writes

Target `main`, next alpha, proposed RC3. No backport.
[Phase 3](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md) calls for
eliminating retention of all accepted operations. Engine now uses the
immutable pending slot and store roots and each assignment's last ordinal.
Journal admission still sees every record. Before admission, reserve the
suffix for creation numbers and exceptional migration operations. After
acceptance, install the roots and increment the operation count even for
materialization, keeping logical revision separate. Migration seals use
one-based operation numbers strictly greater than their captured count.

Preparation visits final slots and stores in last-write order, keeping
equal local rewrites at the end when another effect wins. The initial
scalar optimization requires a first assignment that was never replaced.
Decision allocation is deferred until a nonempty change wins. Preparation
still needs memory per distinct assignment, per creation and per decision.
Old-epoch payloads, retained snapshots and individual input batches can grow.
Sorting final assignments introduces a time cost requiring qualification.

## Checks

* Windows Release passed nine Engine tests including transaction, merge,
  migration, database and replay. Ubuntu WSL Release passed transaction.
  Run `gyldan_engine_transaction_test large-rewrites` for 4,096 writes
  of over 64 KiB on one key plus a second key, captured view, refusal,
  retry, final ordering and every decision. The accepting stub discards
  payloads. Windows Job process limit 64 MiB, sampled private peak 19.1 MiB.
  WSL `ulimit -v 65536`, peak RSS 15,316 KiB.
* Windows Shared Python `tools/transaction_baseline.py --rewrites 2048
  --windows-process-mib 96` staged over 128 MiB. The pinned control
  raised MemoryError in set. The revised writer committed under the cap
  with 19.5 MiB sampled private memory. Both ordinary open and
  `--rebuild-wide` failed under the cap. Repeating with only the writer
  capped, displacing derived files and reopening twice verified one row,
  its full final value and one version increment. Sampled private peaks
  for those readers were 281.5 and 143.9 MiB. This is a writer checkpoint.
  Recovery and first read are still blocked.
