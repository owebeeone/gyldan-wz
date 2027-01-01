# Streaming journal range experiment

Target `main`, next alpha, no backport. Isolated phase 4 checkpoint from
workspace `b733d60`, Journal `6ba51a0`, Shared `6f20f58`. See the
[phase gates](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md).
Julian's failure involved a decision array too large for one decoded document.
The existing discard scanner validates pending charges and drops records.
The ordinary reader retains an entire transaction.

## Evaluation boundary

An optional internal sink in Journal's existing scanner takes borrowed
validated record frames after charging and eligible terminal frames after
checking chunk counts. The default instantiation omits the sink. Borrowed
record iteration shares the materializing reader's length handling.
No installed writer, default limit, catalog encoding or public reader changes.
The isolated test writes private generic payloads through JournalWriter in
a disposable directory. They are never opened as a Shared database.

One pinned quiescent file owns a private namespace. The caller guarantees
immutable bytes and any previously proven start checkpoint. The scanner
indexes frames by attempt start and chunk ordinal, with a separate ordered
commit directory. Aborts and unfinished work have no commit entry. Replays
verify physical identity, extent, frame sequence number, CRC, payload checksum,
attempt, offsets and chunk order before passing borrowed bytes to private
consumers. Checksums detect accidental changes under the immutability contract.
A terminal callback alone gives no publication authority. Checksum sweeps
add four sequential passes to the indexing and replay passes. No repair.
A historical end must match a scanned commit exactly. Later damage stays
untouched. The directory lives in anonymous scratch, including dead pages.

The isolated writer and scanner both select the proposed signed 63-bit
pending charge ceiling on this 64-bit build. Existing frame limits and
64 bytes per record remain. The ordinary 2 GiB pending default is unchanged.
The decision packer uses at most 4 KiB of bitmap plus fixed state. Each
range describes consecutive ordinals. The validator checks totals, phases,
spare bits and coverage. Logical visits remain provisional. This is a
structural decision test with a private 16-byte counts body.

## Windows Release results

From each member use CMake release preset with Ninja. Build Journal
`journal_tests` and run CTest excluding Consumer (79 passed). In Shared build
`shared_transaction_decisions_test` and `shared_transaction_ranges_test`,
then run `ctest --test-dir build/release-Windows -R 'shared.transaction_|^SourceRules$'`.
Eight candidates and source rules passed after correcting unbraced branches.
A throwing-only test callback initially failed MSVC warning-as-error.
Counters and a data-dependent fault now test the sink and failure latch.

The default fixture checked 132,096 synthetic operations, five decision ranges
and 16,512 bitmap bytes. A small differential oracle compared payloads and
terminals for full and resumed scans with interleaving, abort, ID reuse and
a zero-record commit. It checked the exact two-attempt and 139-byte pending
boundary, one below each, changed valid-CRC data, protected damage and
historical selection through an earlier commit.

The scale fixture sends 1,024 bytes per input record through a 64 KiB writer
buffer, closes the writer, rebuilds scratch from the journal and streams the
values and decisions in order. All four runs saw exactly one commit. Byte
counts below include sampled Windows process high-water counters and logical
file lengths. The process limit bounds committed private memory. File cache,
actual volume allocation and mapped headroom need separate qualification.

| Factor | Input | Journal | Scratch | Peak pagefile | Peak working set |
|---:|---:|---:|---:|---:|---:|
| 1 | 67108864 | 67445344 | 1545584 | 3051520 | 7286784 |
| 4 | 268435456 | 269779680 | 7878752 | 3047424 | 7290880 |
| 16 | 1073741824 | 1079117080 | 37214528 | 3035136 | 7278592 |
| 34 | 2281701376 | 2293123272 | 84217744 | 3039232 | 7290880 |

Reproduce from the workspace in a fresh Windows shell with the pinned
Python environment, psutil and the baseline Windows process cap helper.

```powershell
$env:PYTHONPATH="$PWD\gyldan-shared-py\tools"; @'
from windows_process_cap import process_cap
import os,subprocess,psutil,time
with process_cap(os.getpid(),64*1024**2):
    for arg in ("1","4","16","34"):
        proc=subprocess.Popen(['gyldan-shared/build/release-Windows/tests/shared_transaction_ranges_test.exe',arg])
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

## Open work

This experiment has one writer and bounded small records. It does not
qualify concurrent active-state admission, maximum frames, orphan treatment,
causal scheduling, extension within capture, semantic validation of model,
creation or activation records, stale reads, conversion or crash recovery.
The scale run exceeded the job budget and 2 GiB, not physical RAM. No
production activation or phase exit follows from these results.
