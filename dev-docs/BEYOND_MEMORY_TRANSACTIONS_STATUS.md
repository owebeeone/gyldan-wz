# Large transaction qualification status

Target `main`, next alpha. No backport. The [approved plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md)
and review decision were published at `916c067` before implementation.
The workspace and its dependencies through `20fced0` were pushed and
verified. **Streaming activation remains blocked.** The
current writer still emits encoding 5. A successful experiment is evidence
only for the named scope. Review verdicts sit alongside the measurements.

## What the tests establish

[Journal-backed effects](BEYOND_MEMORY_TRANSACTIONS_EFFECTS.md) reduced
the wide control's sampled private reader memory from 755 to 489 MiB.
Both readers passed a 512 MiB job limit with an uncapped writer.
The effective record index, receiver, model and writer still require
additional work for arbitrary transaction sizes.

The overwrite controls use one repeatedly overwritten property.
The [live writer](BEYOND_MEMORY_TRANSACTIONS_FINAL_WRITES.md) and
[ordinary reopen](BEYOND_MEMORY_TRANSACTIONS_SUMMARY.md) both passed
with 320 MiB of writes under a 96 MiB private process limit.
Before streamed rebuild, forced reconstruction used about 281 MiB for
128 MiB of overwrites. With [streamed replay](BEYOND_MEMORY_TRANSACTIONS_STREAM.md),
forced rebuild passed at 128, 320 and 1024 MiB under the same 96 MiB cap.
These writes all target one property. Effective changes and commit metadata
still scale with the transaction. See [catch-up](BEYOND_MEMORY_TRANSACTIONS_CATCHUP.md)
for the separate stale working set path and current ownership contract.

The writer passed 389 Shared Python tests with 13 skips in four groups.
After the physical inspection change, Windows passed 79 Journal checks,
Shared native open, structural process, source rules and 42 Python
recovery and upgrade cases. Both independent reviewers approved each
incremental change. See the [writer](BEYOND_MEMORY_TRANSACTIONS_FINAL_WRITES-Verdict.md),
[summary](BEYOND_MEMORY_TRANSACTIONS_SUMMARY-Verdict.md) and
[converter](BEYOND_MEMORY_TRANSACTIONS_SPOOL-Verdict.md) verdicts.

| Question | Evidence | Scope |
| --- | --- | --- |
| What failed on RC2? | [Baseline](BEYOND_MEMORY_TRANSACTIONS_BASELINE.md), [controls](BEYOND_MEMORY_TRANSACTIONS_CONTROLS.md), [resource thresholds](BEYOND_MEMORY_TRANSACTIONS_RESOURCES.md) | The synthetic 1,024-row import stages but fails at commit. Restart preserves the prior version. |
| Does the production path accept the RC2 example? | [Direct decision decoding](BEYOND_MEMORY_TRANSACTIONS_DIRECT.md) | Yes on the rebuilt binding, including two fresh reads after displacing derived files. Wider decisions bypass the generic tree. Document bytes, creations, activations and pending replay still have limits. Upgrade readers first. |
| Can a physical attempt outgrow RAM? | [34 GiB result](BEYOND_MEMORY_TRANSACTIONS_OVERSIZED_RESULTS.md) | Generic journal with a private ceiling. Two recoveries after each exit, one-byte scratch refusal first. No model in this run. |
| Does the failure shape work with a model? | [Fresh model](BEYOND_MEMORY_TRANSACTIONS_FRESH.md), [restart](BEYOND_MEMORY_TRANSACTIONS_RESTART.md) | 132,096 decisions. Fresh creations and 128 string properties only. Two independent replays after each exit on Windows and WSL. |
| Can a private rebuild activate with a smaller mapping allowance? | [Window lifetime](BEYOND_MEMORY_TRANSACTIONS_WINDOWS.md), [cache](BEYOND_MEMORY_TRANSACTIONS_CACHE.md), [handles](BEYOND_MEMORY_TRANSACTIONS_HANDLES.md), [activation](BEYOND_MEMORY_TRANSACTIONS_ACTIVATION.md) | Bounded mapping experiments. Changing segment layout affects churn. The layout stays fixed across recovery. |
| Can a fresh reader avoid mapping every segment at once? | [Windowed reader](BEYOND_MEMORY_TRANSACTIONS_READER.md) | A separate quiescent reader can. Ordinary catalog startup still uses eager admission. |

## Remaining phase gates

1. [Scratch storage](BEYOND_MEMORY_TRANSACTIONS_SCRATCH.md) and
   [workspace](BEYOND_MEMORY_TRANSACTIONS_WORKSPACE.md) exercise admission
   primitives. Integrate process-wide limits, input decode, per-volume peak
   use, simultaneous workers and lifetime accounting. The 64 MiB Windows
   process cap is a test setting. MAP-18 permanent table reservation alone
   can exceed it.
2. [Capacity](BEYOND_MEMORY_TRANSACTIONS_CAPACITY.md) and
   [delegated storage](BEYOND_MEMORY_TRANSACTIONS_DELEGATED.md) remove
   repeated prefixes and registry growth in the fixture. Mapped still
   retains per-segment slots and binding maps. Page the working-set metadata,
   qualify sealed repair and repeat the small-write comparisons on the integrated path.
3. [Store resolution](BEYOND_MEMORY_TRANSACTIONS_STORES.md) exercises one
   operation family. Engine has removed the ordinary operation vector.
   Page distinct assignments, creation ordinals and retained epoch data. Integrate
   all writes, baseline collections, references, merges, receipts, retained
   pending views, schema validation and poison semantics.
4. [Range replay](BEYOND_MEMORY_TRANSACTIONS_RANGES.md) and
   [attempt evidence](BEYOND_MEMORY_TRANSACTIONS_EVIDENCE.md) require
   the full Core grammar, live source authority, dependency scheduling,
   historical cuts, portable ceilings and end-to-end repair.
5. Integrate ordinary catalog ownership, uncertainty and stale views,
   paged history, indexes, observers, Python lifetimes and concurrency.
   A private ready read under an exclusive lease does not cover these.
6. The separate Shared Python converter in `native/journal_upgrade.cpp`
   recognizes encodings 1 through 4 and current 5. The
   [converter spool](BEYOND_MEMORY_TRANSACTIONS_SPOOL.md) replaces decoded
   histories with private file ranges. Bound single-change decoding, the
   replay model, scheduling and the range directory before switching formats.
   On Windows the installed phase-zero Python wheels passed 42 controls
   with `python -B -m pytest -p no:cacheprovider -q tests/test_journal_upgrade.py tests/test_transaction_recovery.py`.
   This covers existing behavior only. Require conversion, second restart,
   fault injection, real archive repeat-import, larger-than-RAM model tests
   and Raspberry Pi XFS qualification on the integrated build.


## Windows regression checks on the direct decoder

Both [reviewers approved](BEYOND_MEMORY_TRANSACTIONS_DIRECT-Verdict.md).
The test follow-up covers rejection before append and same-attempt retry.
The rebuilt Shared Python binding ran `tests` and
`tools/test_transaction_baseline.py` with the native fixture. The first
complete run had 387 passes, 13 skips and two failures. Installing the
declared CLI entry points in the temporary CMake environment cleared
the launcher failure on rerun. The live migration filtered-query identity
assertion at `tests/test_migration_live_binding.py:207` also failed with
the pre-change pinned wheel. The record UUID matched, but the query
returned a second Python wrapper. The [Engine correction](BEYOND_MEMORY_TRANSACTIONS_MIGRATION.md)
passed [both reviews](BEYOND_MEMORY_TRANSACTIONS_MIGRATION-Verdict.md)
and preserved the original tests. With the rebuilt fixture and binding,
four disjoint groups of tests (sorted filenames distributed round-robin,
baseline tests included in the first group) passed 96, 44, 56 and 193
cases respectively. Total 389 passed, 13 skipped, zero failures.

The final binary repeated the wide case after the Engine correction.
Version advanced from 2 to 3. With 20 derived files displaced, opening
took 64.30 s and a second open took 0.08 s. Both readers verified all
131,072 values. Sampled private memory reached 811 MiB on write and
775 MiB on recovery. This run had no process cap.
