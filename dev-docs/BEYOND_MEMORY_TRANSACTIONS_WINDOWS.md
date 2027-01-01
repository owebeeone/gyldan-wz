# Evicting mappings across a private publication

Target `main`, next alpha, no backport. Extend the
[delegated lease experiment](BEYOND_MEMORY_TRANSACTIONS_DELEGATED.md).
The production transaction path and wire format remain unchanged. The
underlying Mapped fix applies to all spaces using explicit safe detach.

## Cold publication

On Windows Release the new MappedDisk cold publication case first failed
with “Attempt to access invalid address.” Publication tried to protect
an already detached mapping. Serialize the protection decision with
cold attachment, protect any resident mapping, and keep the frozen
extent read-only across reattachment, including inside the pre-visibility
hook. Restore the pending used end while the seal is queued. Release the
allocation bitmap on detach and reconstruct on demand. Check protection,
exact end before and after visibility, sealing while detached and checksum
on remap. The caller still owns quiescence.

## Private measurement

Only the single-threaded disposable fresh workload enables trimming.
All registered table payloads must fall in the pinned first segment.
Stop on a violation. No borrowed fixed write or raw reader crosses a
trim point. Prepare one segment at a time, detach after each block of 32
complete rows or creation checks, and release compared extents as consumed.
Charge each private unit mapping before attachment including control files
and simultaneous live, shadow and replay units. Refuse a one-byte shortfall,
retry at exact capacity and require zero charge after teardown.

Use Release CTest in Mapped excluding Consumer and in Shared with
`-R 'shared.transaction_|SourceRules'`. Run
`shared_transaction_windows_test.exe` with `batch` and `wide` under a
64 MiB Windows Job process commit cap plus a separate 96 MiB mapping
allowance. Sample worker peak pagefile and working set every 5 ms. Each
case uses 1,024 × 128 fields, a single hook and 11,780,704 journal bytes.

| Mode | Segments | Peak private bytes | Peak working set bytes | Peak mapped bytes | Evictions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Row batch | 19 | 9,252,864 | 49,037,312 | 79,888,384 | 2,810 |
| Individual inserts | 22 | 9,515,008 | 60,555,264 | 84,082,688 | 2,868 |

All 106 selected Mapped checks and 14 Shared checks passed. File-backed
residency fell substantially. The high rate of reattachment and scanning
all known segments per trim make this a measurement only. A larger working
set between safe points can still exceed the map allowance. File handles,
extent metadata, permanent address leaves, and activation remain separate
charges. No concurrency, beyond-RAM, general-model or restart qualification
is implied. Keep activation blocked.
