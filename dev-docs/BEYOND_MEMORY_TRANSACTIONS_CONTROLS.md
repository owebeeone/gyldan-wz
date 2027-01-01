# Phase 0 rollover and recovery controls

Target `main`, next alpha, no backport. Scope is the first measurement
package under [phase 0](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md).
The user requested implementation, tests and review through qualification.
This checkpoint covers Shared native instrumentation and Shared Python
controls only. Other members remain reference inputs. No active format,
allocation policy or public transaction semantics change.

## Reproduction

Windows x64, MSVC 14.33, CMake 3.31.6, Ninja, Release, NTFS temporary
directory. Workspace baseline `2636865`. The local wheels used the pinned
sources with the optional native retry hooks under development. Default
traits have no probe. Install local Core Python, Python, Test Python,
Validator and Shared Python together with pytest and psutil 7.2.2 in
Python 3.13.5. Use the workspace as GYLDAN_DEPENDENCY_ROOT and set
GYLDAN_SHARED_PY_BUILD_TESTS=OFF for the wheel. From gyldan-shared run

```powershell
cmake --preset release -G Ninja
cmake --build --preset release --target shared_native_store_test
ctest --test-dir build/release-Windows -R native_store -V
```

From gyldan-shared-py with the installed interpreter run

```powershell
python -m pytest tests/test_transaction_recovery.py -q
python -B tools/transaction_baseline.py --check-windows-cap
python -B tools/transaction_baseline.py --windows-process-mib 1536
```

## Observations

The native test passed. A fresh smallest-segment unit per row of the table
received scalar puts of 48,000 characters plus the ordinal. All cases
verified final values and exactly one durability hook. Counts include
successful prefix invocations on replacement writers and their key and
value bytes. They exclude failed invocations and storage headers.
Maps count mapping calls through verification, including remaps.

| Keys | Puts | Restore passes | Repeated puts | Repeated bytes | Maps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Distinct | 20 | 19 | 190 | 9,121,610 | 251 |
| Distinct | 40 | 39 | 780 | 37,447,110 | 901 |
| Distinct | 80 | 79 | 3,160 | 151,710,110 | 3,401 |
| One | 20 | 19 | 190 | 9,121,565 | 233 |
| One | 40 | 39 | 780 | 37,446,675 | 863 |
| One | 80 | 79 | 3,160 | 151,707,695 | 3,323 |

The test's reservation type allocated one lifetime address-table leaf in
this run. No mapping durability calls occurred in this isolated writer
test. It uses a counting hook and does not exercise journal sync or sealing.
The repeated work equals N(N−1)/2 here. Zero rollover prefix repeats is a
candidate gate. No requirement to reproduce inefficiency forever.

All four small map tests passed locally and on RC2. After abrupt child exit
either side of commit, recovery without the derived working set followed
by reopen preserved change, values, placement and historical state.

An 80 MiB allocation succeeded uncapped and failed with MemoryError at
64 MiB. Windows Job Objects limit committed process memory after interpreter
startup. File-backed RSS and cache require independent accounting. The
1,536 MiB control is illustrative. Both local and RC2 passed all five
expected outcomes under that limit. Local wide commit refused after 25.54 s
with zero visible records at change 2. Sampled writer maxima were 916,451,328
resident bytes, 864,612,352 private bytes and 185 handles. Local 64-create
commit took 12.7 ms. These are single samples under concurrent build load.

## Remaining phase 0 gates

Measure pinned and dirty ranges, actual allocated disk peaks and writer
contention. Establish repeatable latency and disk thresholds before ranking
candidates. The current process cap and materializing oracle cannot establish
the beyond-RAM guarantee. Full frame fault injection, constrained builds,
conversion and release qualification remain later plan gates.
