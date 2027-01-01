# Streamed journal rebuild with effective records

Target main, next alpha (proposed RC3), no backport. Base b6181de.
No encoding change. See the [implementation plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md).

Journal scans to the commit and lends a replay range during the callback.
Enumeration checks frames and attempt identity, order and a rolling CRC against
the first pass. The CRC detects accidental changes. It provides no authenticity.
Core checks the entire grammar incrementally. Engine checks every operation,
including superseded writes, before offering application. Only effective
records and the opening survive alongside the header. NativeReplayPlan uses
this path for scheduled rebuild and sealed repair. Overlapping attempts can
reread intervening frames repeatedly.

## Windows Release evidence

Run the installed Shared Python fixture with
`python tools/transaction_baseline.py --rebuild-wide --rewrites N --windows-process-mib 96 --timeout 900`.
Each worker has a 96 MiB private commit cap. Values are 64 KiB each.
All three advanced version 2 to 3 once, displaced two derived files and
verified one final value on rebuild and second open.

| Writes | Input MiB | Sampled writer private bytes | Sampled reader private bytes |
| ---: | ---: | ---: | ---: |
| 2048 | 128 | 20414464 | 20176896 |
| 5120 | 320 | 20975616 | 20570112 |
| 16384 | 1024 | 21450752 | 21417984 |

Journal 81 and Core 70 checks passed. Engine replay parity and invalid
last-write tests passed. Shared native replay, plan, open and source rules
passed. The checksum test replaces a record with a validly framed alternative.

## Remaining scope

These measurements cover repeated writes to one slot. They exclude system
cache from the cap. Effective values, operation decisions, creation order,
dependencies, per-source lookahead and the replay model can still grow.
Pending limits still apply. Catch-up, untrusted checkpoint admission,
history reads and conversion require separate qualification. This does
not establish a general beyond-memory bound or release readiness.
