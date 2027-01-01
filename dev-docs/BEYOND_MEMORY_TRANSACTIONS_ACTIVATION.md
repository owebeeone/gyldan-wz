# Activating a private rebuild with detached seals

Target `main` for the next alpha, no backport. Extend the
[handle checkpoint](BEYOND_MEMORY_TRANSACTIONS_HANDLES.md). Keep
ordinary transaction selection and the journal and root formats unchanged.

## Verification boundary

A private caller finishes pending seal jobs while holding the namespace
and writer lease. Preparation used to reacquire every detached file and
keep its mapping through activation. The new Mapped regression first
failed on that retained state. For a detached, already sealed segment
reopen the exact physical binding read-only, validate its header and
the exact seal, and check the used body CRC through a temporary mapping.
Drop both before moving on. Recompute the evidence on every preparation.
No address is installed by this verification. Subsequent access still
requires ordinary admission. Retained and unsealed mappings keep the
existing barriers. Readiness still requires a durable root.

In Mapped Release CTest excluding Consumer, all 110 tests passed on
Windows and Ubuntu WSL. The regression seals and detaches three members,
fails the root sync, changes a body byte before retry, requires refusal,
restores the byte and checks successful activation and seal integrity.
The detached slots remain closed across the handoff.

## Private Shared workload

Run `shared_transaction_cache_test activate` with the
[CACHE](BEYOND_MEMORY_TRANSACTIONS_CACHE.md) limits. After the byte
comparison with the journal-derived generation, finish every non-tail
seal, prepare, sync and activate that generation, then read the first
property and verify its value and last-write change number. This read
uses the ready context. It does not simulate a process restart.

Repeat with `compact` to change the 4 MiB layout to 1 MiB and keep the
same retention targets in bytes. Use 24 instead of 6 recent segments
before a tree operation and 36 instead of 9 at a row boundary when the
corresponding trim threshold is crossed. This is a different physical
layout. Shadow, application and recovery must agree within each run.
Never infer capacity from available RAM when replaying a captured layout.

Windows Release, 64 MiB per-process private Job cap, 96 MiB combined
mapping charge, 5 ms worker sampling. Single runs under shared build and
I/O load. The standard Windows measurement preceded addition of the optional
compact switch. The reduced activation control passed before and after it.

| MiB per segment | Seals | Seconds | Private bytes | Working set bytes | Peak mapped bytes | Sampled handles | Evictions | Read retries |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 36 | 133.84 | 9,519,104 | 76,234,752 | 96,665,600 | 98 | 177,712 | 17 |
| 1 | 146 | 72.43 | 11,776,000 | 100,401,152 | 99,811,328 | 170 | 2,605 | 2 |

Both layouts processed 2,048 rows, 264,192 operations, 23,702,824 journal
bytes and one hook. Both have a single unsealed tail. The smaller segments
reduced eviction count at the cost of additional file handles, more
metadata and higher measured working set. No production layout change
or comparative throughput claim.

Ubuntu WSL Release passed the three Shared delegated, windows and cache
controls. Standard and compact runs took 105.45 and 70.02 seconds respectively
under the mapping cap only. Segment, seal, hook, operation, journal,
peak mapping, eviction and retry counts matched Windows in each layout.

Keep the scaling gate closed. The measured private genesis workload uses
a fixed schema and a single writer. Ordinary open, concurrent readers,
resident segment metadata and complete catalog admission remain unqualified.
