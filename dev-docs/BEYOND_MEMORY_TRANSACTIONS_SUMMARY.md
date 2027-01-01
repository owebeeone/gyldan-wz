# Avoid staging records for physical journal inspections

Target `main`, next alpha, proposed RC3. No backport. After the
[writer checkpoint](BEYOND_MEMORY_TRANSACTIONS_FINAL_WRITES.md), ordinary
open of a ready catalog still exhausted a 96 MiB process allowance on a
128 MiB transaction. Three control and boundary inspections used a full
payload scan despite needing only transaction identity, presence of records,
commit body and end position.

The Journal summary visitor uses the same scan, including pending charges,
frame validation, protected end, saved positions and interleaved attempts.
Positive charge distinguishes even a zero-length record from a control.
Summaries own commit bytes and discard outcomes. Shared uses them only for
lifecycle inspection, assessment and the controls-only suffix check.
All paths needing application records still perform full logical validation.
The body and largest frame remain resident costs, as do active transaction
and lifecycle metadata. No encoding or default limits change.

## Windows Release evidence

Journal passed 79 checks including interleaving, empty records, ID reuse,
saved cuts and the smaller pending limit. The rebuilt Shared Python binding
passed 42 upgrade and transaction recovery checks.

Using `tools/transaction_baseline.py --windows-process-mib 96 --rewrites N`
on a disposable catalog with one hot property gave these sampled private
memory peaks. Each run committed once and a fresh process verified the final
value and one version increment.

| N | Input | Writer | Ordinary reopen |
| --- | --- | --- | --- |
| 2,048 | 128 MiB | 19.5 MiB | 18.2 MiB |
| 5,120 | 320 MiB | 19.6 MiB | 18.2 MiB |

With `--rebuild-wide --rewrites 2048 --windows-process-mib 300`, journal
reconstruction after displacing the two derived files still sampled 281 MiB.
A second open verified the same result. Full recovery and workloads with
many distinct keys remain open qualification gates.
