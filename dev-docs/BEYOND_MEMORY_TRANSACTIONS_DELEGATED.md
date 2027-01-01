# Checked fixed leases in the mapped candidate

Target `main`, next alpha, no backport. This extends the isolated
[fresh scalar experiment](BEYOND_MEMORY_TRANSACTIONS_FRESH.md).
No change to the selected production configuration or journal format.

The unchecked table over a checked GenerationStore can opt in through
the test space. Keep copied-object registration. For fixed objects and
byte regions validate the original provider write token on each use,
with the table's epoch check first. Retain the origin on runtime references,
including both surviving coordinates after a move. Rebind creations from
a stored holder against the active transaction. The fixture obeys the
adapter's no-independent-rewind and table lifetime rules.

The moved-from stale coordinate initially escaped after physical reuse.
The regression failed with `expected invalid reference` until both copies
retained their origin. The fixture also checks abandoned byte writes,
typed holder reload and assignment, publication, and rejection of stale
writes in a later transaction. Windows Release passed all 137 Object Table
checks selected with Generations and 13 Shared checks including source rules.

Run `shared_transaction_delegated_test.exe` with `batch` and then `wide`
under a 512 MiB Windows Job process commit limit. Sample the worker's
peak pagefile and working set counters every 5 ms. Each mode creates
1,024 rows of 128 properties and rebuilds twice, using the same oracle
as the original experiment. Both wrote 11,780,704 journal bytes with
one commit hook. The observed table retained three access entries
(216 bytes) and 3,392 address index bytes.

| Mode | Segments | Peak private bytes | Peak working set bytes |
| --- | ---: | ---: | ---: |
| Row batch | 19 | 12,386,304 | 245,071,872 |
| Individual inserts | 22 | 13,426,688 | 281,157,632 |

This removes a measured fixed-allocation retention cost. File mappings,
copied entries, segment metadata, and external consumers still require
bounds. The process commit cap excludes file-backed residency. No
beyond-RAM, crash, compatibility or production qualification follows.
