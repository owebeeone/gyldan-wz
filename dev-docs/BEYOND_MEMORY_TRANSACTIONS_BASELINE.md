# Phase 0 initial release controls

[Implementation plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md),
`main`, next alpha, no backport. Workspace published at `916c067` before
starting. This experiment uses the published RC2 wheel on Windows, Python
3.13.5, disposable NTFS catalogs, default segment configuration and
best-effort directory durability. Inputs are deterministic decimal row
numbers repeated across the specified string fields. No campaign data.

```powershell
uv run --isolated --python 3.13 --with gyldan==0.1.0rc2 --with psutil==7.2.2 python gyldan-shared-py/tools/transaction_baseline.py
```

The supervisor starts separate writer and reader interpreters per case.
The reader checks all values and the change number after ordinary reopen.
The schema starts at change 2. RSS is the maximum observed at roughly
10 ms intervals in each interpreter, in bytes. Discarded initial launcher
samples on Windows and repeated all controls using interpreter PIDs.

| Workload | Staged | Outcome | Change | Rows | Writer RSS | Reader RSS |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Distinct creates | 64 | Commit | 3 | 64 | 33595392 | 30973952 |
| One create then repeated writes | 64 | Commit | 3 | 1 | 32366592 | 30175232 |
| Distinct creates | 64 | Rollback | 2 | 0 | 32415744 | 30060544 |
| Distinct creates | 64 | Abrupt exit before commit | 2 | 0 | 32440320 | 30072832 |
| Creates with 128 fields | 1024 | Commit refused with value_too_large | 2 | 0 | 904826880 | 46735360 |

The wide run staged in 2.49 s and spent 26.71 s in the failed commit.
Reopen took 0.208 s and the first records call took 0.017 s. These single
observations include interpreter and mapped working sets. They establish
neither a minimum memory requirement nor a cause for the peak.

The small oracle materializes results. Use `--expect-wide committed` when
running against a candidate that should accept the wide case. Phase 0
remains open for pinned builds, enforceable resource caps, ordered maps,
native segment retry counters, rollover scaling, journal-only recovery
and performance thresholds. The exit before commit tests process death
during staging only. It does not simulate power loss during a flush.
