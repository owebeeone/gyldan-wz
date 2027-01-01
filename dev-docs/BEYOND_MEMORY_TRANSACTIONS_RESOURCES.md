# Phase 0 resource baseline and candidate gates

Target `main`, next alpha, no backport. Extends the reviewed
[controls](BEYOND_MEMORY_TRANSACTIONS_CONTROLS.md) with native allocation
and mapping instrumentation and tests in Mapped, Shared and Shared Python.
Use the same local Release environment and commands, with these additional
checks from gyldan-shared-py.

```powershell
python -B -m pytest tools/test_transaction_baseline.py tests/test_transaction_recovery.py -q -s
python -B tools/transaction_baseline.py --windows-process-mib 1536 --small-repeats 7
```

Eight tests passed. Both blocked child tests exercised the deadline in
State P3-1. A competing writer received writer_busy in 0.65 ms and acquired
after release in 5.92 ms in one run. The holder included 382 ms of elapsed
time with contender startup. This is a refusal path, not a queued wait.

| Workload | Median staging | Median commit | Median first read | Median sampled writer disk peak |
| --- | ---: | ---: | ---: | ---: |
| 64 creates | 3.44 ms | 8.28 ms | 11.80 ms | 4,284,416 B |
| 64 operations on one key | 1.88 ms | 2.50 ms | 1.08 ms | 4,276,224 B |

The local wide refusal reached 915,869,696 sampled RSS bytes, 860,606,464
private bytes, 187 handles and 91,619,328 sampled disk bytes. Reopen still
showed no rows. Disk uses file allocation sizes under the private fixture.
Sampling can miss short peaks, excludes filesystem metadata and cannot count
unlinked scratch. Explicit scratch accounting must augment it in phase 1.

The Release native store test passed with the following counts. Peak mapped
counts lifetime-held mapping lengths including duplicate mappings. Dirty span
sums each segment's first through last registered payload across retries. It
includes interior padding, excludes leading headers and is independent of OS
writeback. Allocated counts all registered payload bytes including retries.

| Keys | Puts and last segment | Peak mapped | Dirty span | Allocated |
| --- | ---: | ---: | ---: | ---: |
| Distinct | 20 | 2,752,512 | 972,240 | 10,158,950 |
| Distinct | 40 | 5,373,952 | 1,943,168 | 39,645,290 |
| Distinct | 80 | 10,616,832 | 3,884,208 | 156,572,610 |
| One | 20 | 2,752,512 | 965,736 | 10,128,221 |
| One | 40 | 5,373,952 | 1,929,256 | 39,498,581 |
| One | 80 | 10,616,832 | 3,856,296 | 155,966,501 |

For candidate comparisons on matching hosts, rerun both builds with at
least seven fresh samples per case. Use provisional engineering thresholds
of twice the control median staging plus commit time and twice the control
median allocated disk peak for small cases including scratch. This allows
one additional full pass and one private copy. Revisit on a repeatable
overrun before proceeding. Require zero repeated physical prefixes, a
fixed admitted memory bound and explicit per-volume peak accounting at
scale. These are evaluation thresholds, not user-specified service levels.
No claim of beyond-memory operation follows from the controls.
