# Staged stores and journal restart controls

Target `main`, next alpha, no backport. Base `4eeba9e`, Shared `2f6de1c`.
This isolated checkpoint exercises parts of phases 3 and 4 in the
[implementation plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md).
See the earlier [range experiment](BEYOND_MEMORY_TRANSACTIONS_RANGES.md).

## Two separate fixtures

The first compares non-reference SetStore calls against Engine. A prospective
workspace root stores Core encoded records in ordinal order and latest
ordinals by Engine's canonical store key. A pinned immutable baseline
provides the original. A producer synchronously supplies prebounded inputs
and may never keep the callback. Only a successful complete preflight
reaches the stage sink. It rereads one record at a time, then installs the
root on success. The sink must have reserved admission before staging.
Any sink exception is treated as possible partial staging. The active view
returns to baseline and subsequent mutations and end report the failure.
Earlier snapshots retain their old roots. Ordinary preflight rejection
leaves the accepted prefix. Scratch bytes from failed calls still consume
quota. Provisional effects are visited synchronously in ordinal order.

The differential fixture uses MemoryFolders for scratch and a heap Engine
baseline. It independently supplies 402 inputs to Engine and the candidate,
checks every decision and 201 final writes twice, including equal store
restoration, overwritten keys and multi-window reads. It also exercises
no change, invalid final input with a suppressed exception, freeze, abort,
simulated partial staging and a real JournalWriter append fault through
the Files memory backend. The failing call wrote its first record and
three bytes of the next frame. The reader classified the suffix as torn.

The second fixture is a disk Journal process test with private generic
16-byte records. It deliberately exits after staging or immediately after
commit returns. Each case copies only the journal to an empty directory,
requires scratch refusal at a one-byte quota, then verifies twice in new
processes. The harness checks exit codes and boundary markers and compares
the journal hash and directory contents after each read. A separate
streaming oracle checks the persisted input and packed bits. A partial
last decision page may remain buffered before commit.

## Windows Release

Build Shared targets `shared_transaction_stores_test`,
`shared_transaction_workspace_test` and `shared_transaction_ranges_test`.
All 11 checks passed with `ctest --test-dir build/release-Windows -R 'shared.transaction_|^SourceRules$'`.
The routine crash fixture uses 65,535 records. The larger run below used
4,194,305 records under the inherited 64 MiB Windows process commit limit.
Both precommit replays returned zero rows, decisions and commits. Both
postcommit replays returned 4,194,305 rows, as many decisions and one commit.

```powershell
$env:PYTHONPATH="$PWD\gyldan-shared-py\tools"; @'
from windows_process_cap import process_cap
import os,subprocess
with process_cap(os.getpid(),64*1024**2):
    subprocess.run([__import__('sys').executable,'-B','gyldan-shared/tests/candidate/transaction_ranges_crash.py','gyldan-shared/build/release-Windows/tests/shared_transaction_ranges_test.exe','--operations','4194305'],check=True,timeout=300)
'@ | & "$env:TEMP\gyldan-phase-pinned\Scripts\python.exe" -B -
```

## Remaining gates

The 64 KiB store-record test limit is checked after encoding bounded caller
input. No general maximum object admission, semantic decode envelope,
references, model slots, schema, merges, revision tracking, receipts,
real writer reservation or allocation-free publication is claimed. Preserve
the single-record contract during integration. The restart test verifies
Journal visibility only. Scratch quota refusal differs from OS disk failure.
Power loss, partial sync, durable-end faults, full Shared restart and first
use remain separate gates. No format, installation or release change.
