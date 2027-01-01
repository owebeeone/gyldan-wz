# Two journal-only restarts above physical RAM

Target `main` for next alpha, no backport. Windows Release, 2027-01-02.
[Harness and scope](BEYOND_MEMORY_TRANSACTIONS_OVERSIZED.md) at root
`5da47db622fb35ed30f6dcaf58c25e41ce96bd3f`, Shared `a2ecdeb`.
Used the previously built executable throughout, in a temporary directory
under Shared's D: build tree. Concurrent builds and experiments ran during
the test. Later activation regressions at root `f9477f0` passed all 21
selected Shared tests on Windows, including the reduced crash control.

## Observations

Run the documented `--34-gib` procedure. Assign the supervisor to the
Windows Job before spawning the harness. The 64 MiB private commit limit
applies per process. Sample temporary allocated file bytes every 50 ms.
The venv launcher obscured native workers from direct-child enumeration,
so separately sample processes by executable and argument every 150 ms.
Record the largest observed native peak pagefile and working set counters
in bytes. Handles are sampled. Two overlapping observers covered every
worker, with the first starting during precommit writing.

| Boundary | Journal bytes | Writer exit | Recovered rows | Decisions | Commits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before commit | 36,509,454,848 | 73 | 0 | 0 | 0 |
| After commit | 36,509,455,272 | 74 | 34,816 | 34,816 | 1 |

Each row reports the result of **each** of two fresh verification processes.
Both cases first refused a one-byte scratch quota. Directory and SHA-256
checks passed after that failure and each recovery. Elapsed time for both
cases including copies and hashing was 1,468.79 seconds. Sampled temporary
disk peak was 73,018,916,864 bytes including duplicate journal storage.

| Native worker | Peak private | Peak working set | Handles |
| --- | ---: | ---: | ---: |
| Before writer | 5,120,000 | 9,220,096 | 65 |
| Before refusal | 901,120 | 4,997,120 | 64 |
| Before verification 1 | 1,953,792 | 6,082,560 | 65 |
| Before verification 2 | 1,941,504 | 6,070,272 | 65 |
| After writer | 5,132,288 | 9,228,288 | 65 |
| After refusal | 1,929,216 | 6,156,288 | 64 |
| After verification 1 | 1,953,792 | 6,078,464 | 65 |
| After verification 2 | 1,949,696 | 6,082,560 | 65 |

The isolated generic journal passed with 36,507,222,016 input bytes on
33,567,862,784 bytes of physical memory. File cache and mapped residency
are separate from private commit. No production format, database model,
power failure, live concurrency or full catalog qualification follows.
Keep the release gate closed.
