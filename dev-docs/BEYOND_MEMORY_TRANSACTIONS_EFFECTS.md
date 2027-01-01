# Journal-backed effective replay

Target main, next alpha (proposed RC3), no backport. Base 20fced0.
Scope is recovery of many distinct writes. Journal encoding remains 5.

The original [wide control](BEYOND_MEMORY_TRANSACTIONS_CATCHUP.md) used
792043520 sampled private reader bytes while rebuilding 131072 properties.
The receiver, validation and publication held overlapping copies.

## Ownership and bounds

Native pinnable files back the effective plan. The initial scan still
checks the entire transaction. Save offsets and lengths for
effective records, indexed in encounter order. The plan pairs these with
the existing creation order and operation numbers. Each application copies
a cursor with an initially empty byte window, shares the file pin and
index, then decodes one selected document at a time. As clarified by the owner, direct lookup assumes the
validated range remains immutable under the existing authority. The
original frame and range verification still runs during admission.
Only the opt-in diagnostic index compares per-record CRCs. Production
does not detect out-of-contract same-length replacement during direct
lookup. Short reads and I/O errors abort before publication.
The cache reads at most 64 KiB or one larger document per refill.
During replacement, old and new windows can coexist. Non-pinnable files
continue to use owning documents.

Ordinary replay and merge validation borrow spans over receiver deltas.
After validation, move those vectors into physical application, including
map activation and placement checks. The source vectors are no longer used.

The location table, effective slot set, operation metadata, receiver
values, prospective model, segment state and publications can still grow.
Large numbers of blocked sources can retain multiple pins. This change
bounds decoded payload retention in the plan. It does not bound total
memory for the transaction. Future work includes paging indexes and
receiver state and bounding the live writer.

## Checks

Journal tests cover reader destruction and a replacement with a valid
frame checksum. Engine tests cover dropped writes, reordered creations,
an injected read failure, candidate abort and retry. Shared tests cross
window boundaries and include a larger-than-window record. Repeat the
wide and overwrite controls and verify version, final data and second
restart before recording memory comparisons.

## Windows Release evidence

The reviewed code is fdf1882. A test-only follow-up names the commit
document before borrowing its encoded bytes. The first native test build
rejected a borrow from a temporary. No production code changed.
See the [review verdict](BEYOND_MEMORY_TRANSACTIONS_EFFECTS-Verdict.md).

Run the [baseline](../gyldan-shared-py/tools/transaction_baseline.py) with
the installed Shared Python binding and `--rebuild-wide --timeout 900`.
Both builds advanced the same wide fixture from version 2 to 3, displaced
20 derived files and verified all 1024 rows of 128 properties on two
fresh opens. Values are sampled private committed bytes per worker.

| Build | Writer | Reader | Rebuild seconds | Second open seconds |
| --- | ---: | ---: | ---: | ---: |
| [Before](BEYOND_MEMORY_TRANSACTIONS_CATCHUP.md) | 647335936 | 792043520 | 65.37 | 0.075 |
| Journal-backed | 647802880 | 513146880 | 78.83 | 0.078 |

The observed reader peak fell about 35%. Build activity overlapped some
runs. Treat elapsed times as observations only. An extra read and decode
for effective records may affect throughput. No writer reduction claimed.

### Reader-only cap

Use this supervisor from gyldan-shared-py/tools on Windows. The common
limit field in the report is null because only the two readers use a job
limit. This caps private commit, excluding file-backed resident pages and
system cache. It does not cap total RSS.

```python
import transaction_baseline as t

worker = t.worker

def per_phase(mode, folder, case, rows, columns, cap, timeout):
    limit = 512 * 1024**2 if mode == "read" else None
    return worker(mode, folder, case, rows, columns, limit, timeout)

t.worker = per_phase
t.run("wide", 1024, 128, "committed", timeout=900, rebuild=True)
```

The previous build raised MemoryError on the first open under this cap.
Both new readers passed. First reader sampled private memory was 512991232
bytes. The uncapped writer reached 657960960 bytes.

The 16384-write single-property control also passed with the 96 MiB
worker cap for both `--catch-up` and `--rebuild-wide`. Sampled private
reader bytes were 23326720 and 23576576 respectively.

### Regression checks

Windows Journal passed 81 checks. Engine merge and replay passed.
The four Shared Python groups passed 97, 44, 56 and 193 tests with 13
skips total after the build finished. An earlier run overlapped fixture
replacement and encountered Windows file-sharing errors.
Ubuntu WSL passed the new indexed replay test, including failed reads,
retry, operation order and values spanning multiple windows.
Windows Shared passed native replay, replay planning, Engine recovery,
native open, native faults and source rules on the final build.
