# Restarting the fixed-schema mapped model from the journal

Target `main` for next alpha, no backport. Tie the
[activation experiment](BEYOND_MEMORY_TRANSACTIONS_ACTIVATION.md) to
the [process exit control](BEYOND_MEMORY_TRANSACTIONS_OVERSIZED.md).
This tests a single fresh model change in an isolated candidate. Ordinary
Shared still selects the existing journal format and transaction path.

## Boundaries

Generate one creation and 128 scalar sets per row. Apply to shadow and
live private units with 1 MiB segments. Compare used extents before the
single hook commits the journal. Exit inside the hook immediately before
commit or immediately after it returns, before mapped publication.
Require the matching marker and process exit code. The harness owns
all worker temporary paths, including the abandoned mapped files.

Copy just the journal into a separate directory. Check its digest after
each process. Force a one-byte scratch quota refusal and then run two
fresh recovery processes independently with 80 MiB of combined mapping
allowance versus 96 MiB for writing. Require trusted checkpoints.
Before commit, prove the unfinished attempt exists, require zero replay
callbacks and check absence of the first instance. After commit, check
the durable end and identity. Derive the allocation plan anew. Rebuild
and compare against the recovery shadow. Validate every creation rank,
decision, property value and last write. Activate, read the first slot
and check every row again in the ready context. Once ready, ordinary
unmap retains handles. Each recovery must release every mapping charge.

## Reproduction

Run Shared Release CTest `shared.transaction_restart` for 128 rows.
For the RC2 regression shape use this command in Shared on Windows.

```powershell
python -B tests/candidate/transaction_ranges_crash.py build/release-Windows/tests/shared_transaction_restart_test.exe --model-rows 1024
```

On Linux pass the corresponding Release executable without the suffix.
The Windows measurement uses the inherited 64 MiB private process cap
and a separate supervisor sampling the native descendants every 20 ms.
The Linux run uses the mapping allowance only.

## Results

Both platforms passed the 128-row control and the 1,024-row case.
All 17 selected Windows Release checks passed with
`-R '^SourceRules$|shared.transaction_'`. Both fresh precommit processes
saw zero replay callbacks. Both postcommit reopens checked 1,024 rows,
132,096 decisions and one commit after scratch refusal. Windows elapsed
57.84 seconds and Ubuntu WSL 37.05 seconds for the larger harness under
concurrent build load.

| Windows native process | Peak private bytes | Peak working set bytes | Sampled handles |
| --- | ---: | ---: | ---: |
| Precommit writer | 7,565,312 | 59,576,320 | 118 |
| Postcommit writer | 7,675,904 | 59,658,240 | 119 |
| Postcommit rebuild 1 | 9,175,040 | 90,677,248 | 147 |
| Postcommit rebuild 2 | 9,265,152 | 90,746,880 | 147 |

The mapping cap covers private unit mappings. The working set includes
other pages. Neither value is a production admission envelope. The
[34 GiB run](BEYOND_MEMORY_TRANSACTIONS_OVERSIZED_RESULTS.md) used a
separate generic journal workload. This model run has bounded input and
a known layout. It does not cover general pending semantics, ordinary
catalog open, retained-history access, real disk failure or power loss.
No release or production activation.
