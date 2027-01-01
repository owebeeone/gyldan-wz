# Private mapping cache and first-read pressure

Target `main`, next alpha, no backport. Follow-up to the
[mapping window](BEYOND_MEMORY_TRANSACTIONS_WINDOWS.md) measurement.
This exercises an isolated fixed-schema candidate. No shipped format,
public transaction selection or compatibility policy changes.

## Question and controls

Can we double the row count at the same 64 MiB Windows private commit
limit and 96 MiB allowance for all test unit file mappings? Count roots,
simultaneous shadow, writer, old and replay units, including transient
attachments. Each segment is 4 MiB. Neither cap measures total system
memory. Keep one commit hook. Compare used extents and read every value,
rank and write stamp in both the newly published and rebuilt units.

The initial recent-mapping experiment refused creation of zero-based
row 1327. A cold start before the whole create helped the writer but
recovery still failed there. Creating one instance updates multiple
indexes. Use the same ModelLayout::create with a test writer that can
reclaim between complete get, put and intern calls. Only owned arguments
survive a boundary. Check space before fresh-row insertion and rank
lookup too. The fixed schema lets us cache 128 field identifiers per
pass. Private units use the existing rebuild directory under exclusive
namespace ownership to avoid scanning the directory on each remap.

The checked provider records use on segment view resolution. Walk only
the live mapping charges when selecting victims. Hold segment one in
each unit to cover registered payloads. Reclaim to six other recent
mappings above 48 MiB before tree operations, or nine above 64 MiB
at smaller field boundaries. These are experimental thresholds, with
a separate hard cap on all admissions. A mutation cannot restart after
a partial write.

Zero-based row 1535 on first read of the rebuilt unit exceeded the cap
on Windows and Ubuntu in WSL. Clearing mappings before individual field
lookups still failed on the instance lookup in the Windows test. For the
private read-only check, unwind a refused lookup, release inactive
mappings and retry that single lookup once. Each result is owned.
Force both exact admission on retry and a persistent one-byte shortfall.
The latter must propagate after exactly two invocations.

GCC 13 Release diagnosed possible uninitialized use of the optional
run start in Engine's slot encoding. Default-construct the empty optional
and explicitly emplace only when both value and change are present.
Preserve prior equal-run handling and the wire representation. Windows
Release Engine transaction, replay and model-view tests passed.

## Results

Run Shared Release CTest with `-R 'shared.transaction_|SourceRules'`
on Windows (15 passed). Under Ubuntu WSL, GCC 13.3 Release, run
`-R 'shared.transaction_(windows|delegated|cache)$'` (3 passed).
Mapped CTest excluding Consumer passed 107 cases on each platform
at the [prior checkpoint](BEYOND_MEMORY_TRANSACTIONS_WINDOWS-Verdict.md).

Run `shared_transaction_cache_test` with `cache` then `double` on
Windows using the same Job process limit and 5 ms peak counter sampling
as the prior experiment. Run `double` under WSL with the mapping limit
only. Each case has one hook. Every mapping charge is released at teardown.

| Windows rows | Seconds | Peak private bytes | Peak working set bytes | Max mapped bytes | Evictions | Read retries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,024 | 29.58 | 9,052,160 | 97,964,032 | 88,276,992 | 30,562 | 0 |
| 2,048 | 111.25 | 9,318,400 | 76,132,352 | 96,665,600 | 177,712 | 17 |

WSL completed 2,048 rows in 60.01 seconds. Both systems reported
264,192 operations, 37 segments, 23,702,824 journal bytes and identical
mapping peak, evictions and retries. These are individual trials under
concurrent build load. No comparative throughput claim.

**Scaling gate remains closed.** File-backed residency is separate from
private commit. Reattachment cost increased sharply, and open handles
and segment metadata still grow. A larger traversal may exceed even a
cold allowance. No proof for a full catalog, concurrent access, an input
larger than physical memory, journal-only process restart or upgrade.
Revisit the tree access pattern and mapped lifetime before activation.
