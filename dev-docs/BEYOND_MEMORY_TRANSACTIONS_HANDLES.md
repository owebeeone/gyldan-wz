# Closing inactive segment handles during private rebuild

Target `main`, next alpha, no backport. Extend the isolated
[private cache](BEYOND_MEMORY_TRANSACTIONS_CACHE.md). This is a provider
facility under test. No change to the selected transaction path or format.

Mapped's ordinary unmap releases a mapping and its allocation bitmap.
The cold slot still owns the file. Across three overlapping private units
that left a handle per known segment. The new explicit `detach_private`
requires a quiescent segment, a private rebuild directory, rebuilding
access and unpublished state. Reject ordinary access, current replay,
frozen repair and prepared activation. Keep all existing slot identity
and extent metadata. No permanent address table credit is returned.

A cold checkpoint temporarily reopens a verified file to read or propose
its origin. Hold the attachment lock only to take an existing file pin.
Verify the physical identity, common header, segment coordinates, tier,
capacity and layout on a fresh handle. Never propose an origin on a sealed
target. Refresh of seals uses a temporary read pin when detached. Private
seal jobs recheck the header on their own file. Frozen images still need
attached source handles. A later view follows ordinary admission.

## Evidence

Windows and Ubuntu WSL Release CTest in Mapped excluding Consumer passed
109 cases each. The tests keep a detached segment closed across checkpoint
and sealing, then check its remapped used end and body checksum. A byte-for-byte
copy substituted at the original name must stop the checkpoint before
the proposal write or visibility hook. A current owner cannot detach files.

Run `shared_transaction_cache_test.exe double` then `handles` on Windows
Release. Use the CACHE caps (64 MiB private, 96 MiB mapped), sampling
native worker handle count and peak pagefile and working set counters
every 5 ms. Results are single runs under concurrent build and I/O load.

| Mode | Seconds | Peak private bytes | Peak working set bytes | Sampled peak handles |
| --- | ---: | ---: | ---: | ---: |
| Keep files | 182.61 | 9,375,744 | 76,193,792 | 189 |
| Release files | 131.58 | 9,170,944 | 76,038,144 | 99 |

Both 2,048-row runs produced one hook, 37 segments, 264,192 operations,
23,702,824 journal bytes, 96,665,600 peak mapped bytes, 177,712 evictions
and 17 read retries. The release mode checks the absence of a retained
file in each explicitly detached slot. No timing improvement is inferred.

Ubuntu WSL Release passed the three delegated, windows and cache cases.
Running `handles` under the mapping cap took 92.06 seconds and matched
the Windows hook, segment, operation, journal, mapped byte, eviction and
read retry counts. No WSL process cap or peak handle figure is claimed.

This checkpoint covers cold handle release only. Activation, ordinary
opens, metadata growth, contention and mapping churn still require
qualification. No production streaming or phase exit.
