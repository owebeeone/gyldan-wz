# Fresh scalar experiment and physical memory failure

Target `main`, next alpha, no backport. Workspace base `88ad2d2`, Shared
`02c5d78`, Object Table `bfb89f2`. This is a measurement and a **failed
bounded-memory gate** in the [implementation plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md).

## What ran

The fixed generator produces 1,024 fresh instances with 128 consecutive
text initializers, using Core Begin, Create and Set documents. This models
the shape of the synthetic ATB case. No schema catalog or Python import is
involved. The generator can rewind. An isolated shadow applies each operation
and sends it to Journal. The real pass regenerates the same operations,
preparing 4 MiB mapped segments from the shadow frontier. One 80-byte
private terminal follows five packed decision pages and eight creation pages.
The terminal carries the test attempt, owner, predecessor, change, operation
and range totals. A single hook compares the two physical states before
calling Journal commit. The fixture uses disposable independent units and a
separate generic journal. It supplies the logical handle and fixture shape
externally and does not establish physical catalog ownership.

After writer close, a new reader indexes the journal and uses two independent
fresh units to plan and apply recovery. Replay checks the expected opening,
the fixed initializer sequence, effective bits, creation IDs against actual
order, counts and terminal. The test compares all 131,072 property values,
creation ranks, last-write stamps, pinned old-view isolation on the first
instance, frontiers and segment payload extents. It keeps the live unit for
comparison. These are raw Engine ModelLayout reads in the same process.
There is no Shared history, observer or read-index path here.

## Evidence and diagnosis

Windows x64 Release, same tools as [ranges](BEYOND_MEMORY_TRANSACTIONS_RANGES.md).
A scalar trial under a 512 MiB Windows process commit limit failed with exit
3221225725 at 536,870,912 sampled private bytes. No successful publication
or recovery conclusion can be drawn from that run. The same work completed
at 1,536 MiB. The following runs include a writer-only optional observer.
Each produced an 11,780,704-byte journal and one commit. Each variant
reproduced its own physical layout. The two layouts differ. Batch choice
must be deterministic across restart and independent of available RAM.

| Metric | Individual inserts | One 128-field batch per instance |
|---|---:|---:|
| Segment count | 22 | 19 |
| Last table access records | 624,115 | 526,832 |
| Access bytes | 45,542,664 | 39,316,552 |
| Address index bytes | 249,748,784 | 208,417,832 |
| Process peak pagefile bytes | 1,042,653,184 | 878,579,712 |
| Process peak working set bytes | 1,266,450,432 | 1,083,154,432 |

The last successful Object Table registration reports per-table object
sizes and backing vector capacities including detached index nodes. It
excludes allocator overhead and fixed table fields. Several tables coexist.
The observed table alone retains more memory than all its mapped payloads.
`TableStore::record` creates an Access and populates the append-only
AddressIndex for every allocation, including fixed bytes on unchecked builds.
This lifetime extends through the table. It protects leases, initialization
and holder validation. Simply clearing the index would invalidate live
references. The typed batch uses the ordinary layout slot encoder with
`put_fresh` because the configured backend exposes FreshRow on storage
while the generic fresh-scalar helper expects the alias on its writer.

## Reproduction

Build Shared targets `shared_transaction_fresh_test`,
`shared_transaction_capacity_test`, `shared_transaction_ranges_test`
and `shared_transaction_stores_test`. All 12 candidate and source checks
passed with `ctest --test-dir build/release-Windows -R 'shared.transaction_|^SourceRules$'`.
The routine fresh test runs four rows in both modes. Object Table Release
passed 76 checks excluding consumers. On the pinned pre-candidate Python
build, 46 tests passed across test_journal_upgrade, test_transaction_recovery
and test_transaction_baseline. Core and the installed upgrade tool currently
use records 5 with source encodings 1–4 supported. The earlier design matrix
ending at 4 is historical. This checkpoint creates no new shipped format.

```powershell
$env:PYTHONPATH="$PWD\gyldan-shared-py\tools"; @'
from windows_process_cap import process_cap
import os,subprocess,psutil,time
with process_cap(os.getpid(),1536*1024**2):
    for arg in ("batch","wide"):
        proc=subprocess.Popen(['gyldan-shared/build/release-Windows/tests/shared_transaction_fresh_test.exe',arg])
        worker=psutil.Process(proc.pid)
        samples=[]
        while proc.poll() is None:
            try:
                mem=worker.memory_info()
                samples.append((mem.peak_pagefile,mem.peak_wset))
            except psutil.NoSuchProcess: break
            time.sleep(.005)
        print(arg,proc.wait(),[max(x) for x in zip(*samples)],flush=True)
        assert proc.returncode==0
'@ | & "$env:TEMP\gyldan-phase-pinned\Scripts\python.exe" -B -
```

## Decision

Keep activation blocked. Repeat at fixed input as the allocation registry
is revised. Require bounds through lease expiry and abort, provider
authority on every write, no resurrection of abandoned references and no
loss of checked diagnostics. Bound mappings and remaining tables separately.
The memory failure supersedes any inference that the low Journal-only
working set extends to a mapped Engine writer.
