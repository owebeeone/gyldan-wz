# Encoding 5 decision decoding

Target `main`, next alpha. No backport. The request to relieve the RC2
transaction limit as soon as practical permits this independent production
change. The streaming candidate remains isolated.

## Contract

One canonical encoding 5 commit still describes one transaction. The writer
and reader both use Core's commit decoder. Previously each decision consumed
six tree items including its bignum tag. The direct reader now checks those
rows against the input, nesting, string and canonical ordering constraints
before allocating the typed vector. The array costs one general tree item
even with an explicit item budget. The new accounting applies to retained
document checks too. All other fields remain subject to tree limits.

No bytes, journal version or converter steps change. **Update every reader
and recovery tool before writing wider transactions.** RC2 readers with
default limits can reject new wide commits. The 16 MiB default record limit,
8 MiB string limit, 500,000 general tree items and pending replay limits
remain. Creations, activations, live operations, typed decisions and
re-encoding still cost memory. This does not qualify transactions beyond RAM.

## Evidence

* Core's wide test failed on the prior decoder. Windows and WSL Release
  passed 70 Core tests plus Shared adapter, outcome and preflight checks.
  Windows also passed Shared source rules. The adapter exercises 132,096
  decisions through append and replay and preserves oversized-value refusal.
* On Windows with rebuilt Shared Python, run
  `python tools/transaction_baseline.py --rebuild-wide --timeout 900`.
  The former RC2 failure now commits 1,024 rows of 128 strings in one
  version step (2 to 3). Displacing 20 derived files forced recovery.
  Two fresh readers verified all 131,072 values. Rebuild open took 86.14 s,
  second open 0.09 s. Sampled private peaks were 813 MiB writing and
  775 MiB recovering. No process cap in this run.
* Seven small trials per case with `--small-repeats 7` gave median
  commit times of 8.59 ms before and 8.13 ms after for creation, 2.56
  and 2.30 ms for hot updates. These controls check for a gross regression
  on this machine. They do not establish a speedup.
* A second synthetic shape using `run("wide", 17001, 6, "committed",
  timeout=900, rebuild=True)` in the same harness advanced one version.
  After displacing 26 files both fresh reads verified all 17,001 rows.
  Rebuild open took 119.85 s and second open 0.11 s. This uses synthetic
  strings and does not exercise the real archive or its importer.
