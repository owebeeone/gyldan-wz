# Catch-up and checkpoint recovery

Target main, next alpha (proposed RC3), no backport. Base cf72927.
No journal format change.

Native catch-up now validates the represented transaction and suffix from
borrowed journal ranges. The second pass starts after synchronization.
It validates each change again before sending effective records to Engine.
The represented transaction exemption expires after that transaction.
Logical validation during checkpoint repair uses the same range reader,
including when limited to the suffix after a proven seed. Generic receivers
still receive owning transactions. Existing protected-tail, dependency,
fault classification and partial-prefix rules continue to apply.

## Replay plan ownership

Following clarification of the caller contract, this supersedes the
[previous review](BEYOND_MEMORY_TRANSACTIONS_STREAM-Verdict.md) disposition
of Code P2-1. The original counterexample invoked an observer after moving
from the object. No production caller does so. The scheduler moves change
into entry.next and uses the destination. The Engine contract permits only
destruction or assignment on the source. Keep the successful transfer test.
Remove the additional shared allocation and runtime checks specific to
ReplayEffects. ValidatedChange retains its established behavior.

## Qualification

On Windows with the installed binding run
`python tools/transaction_baseline.py --catch-up --rewrites 5120 --windows-process-mib 96`.
A disposable catalog saves its closed working files, commits a 320 MiB
overwrite sequence, then restores the previous working files while leaving
the journal intact. Two fresh readers must see one version advance and
one final value. The previous rebuild-only binary raised MemoryError on
the first open. This models a stale working set, without injecting a crash.

This checkpoint still retains effective values, decisions and model state.
It does not cover history queries, arbitrary working set sizes, structural
publication scans, outcome lookup, or conversion of a single huge change.

## Results on the reviewed tree

Windows Release, Python 3.13.5, rebuilt with direct plan ownership.
The overwrite tests cap worker private committed memory at 96 MiB.
All advanced from version 2 to 3, verified the last value and reopened
again in a new process. Measurements are sampled private bytes.

| Path | 64 KiB writes | Writer | Reader | First open (s) |
| --- | ---: | ---: | ---: | ---: |
| Catch-up | 5120 | 21725184 | 22609920 | 7.83 |
| Catch-up | 16384 | 22495232 | 23404544 | 23.78 |
| Full rebuild | 16384 | 22777856 | 23670784 | 23.73 |

For the full rebuild use `--rebuild-wide` in place of `--catch-up`.
These are synthetic overwrites. They do not measure total system memory.

The uncapped `--rebuild-wide --timeout 900` control also verified
1,024 records of 128 properties after displacing 20 files. It committed
once, opened in 65.37 seconds and opened again in 0.08 seconds. Writer
private memory reached 647335936 bytes and reader private memory reached
792043520 bytes. The effective set and model remain material. Small
commit, rollback and precommit crash controls passed.

The installed Windows Shared Python tests plus baseline tools passed
97, 44, 56 and 193 tests in four disjoint groups, 390 total with 13 skips.
Windows Journal passed 81 checks. Engine replay passed on Windows and
Ubuntu WSL. Shared recovery and Engine recovery passed on Ubuntu WSL.
See the [review decision](BEYOND_MEMORY_TRANSACTIONS_CATCHUP-Verdict.md).
Windows Shared passed recovery, heap space, Engine recovery, native open,
native fault and source rules on the final rebuild.
