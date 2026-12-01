# Bulk-write optimization implementation verdict

Status: **accepted at `34b85939a353868d5f335526fef158dfcec95018` after the Code and State re-reviews reported GO.** This accepts the implemented writer ID cache, typed staging reuse, and packed per-commit history for `main`, GyldanDB alpha. The acceptance record is on the local `codex/bulk-write-optimization` branch. [Code re-review](BulkWriteOptimization-Implementation-ReviewCode-2.md) · [State re-review](BulkWriteOptimization-Implementation-ReviewState-2.md)

The first implementation review found that scalar admission could invoke a user-defined metaclass comparison and that the old-build fixture needed multiple creations to prove ordering. The revised predicate uses type identity, with a regression that exercises exactly one ordinary create. The expanded fixture verifies the exact old-build order. Both reviewers verified the revised tuple with no open findings. [Round-one Code review](BulkWriteOptimization-Implementation-ReviewCode.md) · [Round-one State review](BulkWriteOptimization-Implementation-ReviewState.md) · [Remediation](BulkWriteOptimization-Implementation-RemPlan.md)

## Qualified tuple

| Object | Revision |
| --- | --- |
| Reviewed workspace | `34b85939a353868d5f335526fef158dfcec95018` |
| Root lock blob | `335c8f5428bde1a408df3dde1dd627cf8ab73add` |
| Implementation document blob | `e002addd88935ac486d66a3822ba89c3c109c781` |
| Shared | `a8662ee1e109db0df357d46d43c0fc5292a6fb37` |
| Engine | `a2331d524f44d75de48f0e396691bd3def8b1f01` |
| Shared Py | `6667d6391e485ea04d67fd96f4a04543cfc28dec` |
| Python | `99a377e3e0cb369d2b089bf4db76be75b881b39a` |

The remaining 28 member revisions are pinned by the reviewed lock. The installed Windows x64 Release extension SHA-256 is `048f8adc0dcc56009fd7036b7cfd58cfe3aff66f54a8ced00163c12f57c8c657`. Packaging verified equality with the built extension and the lane's Python sources.

## Functional qualification

| Gate | Result | Evidence |
| --- | --- | --- |
| Python typed suite | 151 passed | Scratch `r2-test-typed.log` |
| Shared Py suite | 284 passed, 10 skipped | Scratch `r2-test-shared-py.log` |
| Focused typed create | 11 passed, included in Shared Py | Scratch `r2-typed-proof.log` |
| Engine native Release | 14 passed across metadata, history, and read-index checks | Packed history `Testing/Temporary/LastTest.log` |
| Shared native Release | 1 passed, including real capacity growth and injected replay ID mismatch | Writer cache `native-store-final.log` |
| Cross-version catalog | Exact historic values and order at open, append, reopen, and rebuild. Same journal bytes, rollback, and read-index catch-up verified. | Scratch `r2-mixed-history.log` |
| Durable bulk insert | Exact values and ordered history for 1,000 inserts at both 4 MiB and 16 MiB | Scratch `r2-mixed-history.log` |

Scratch refers to `C:/Users/gianni/scratch/bulk-write-implementation`. Engine's CTest log is under `C:/Users/gianni/scratch/packed-history-native-qualification`. The Shared native test log is under `C:/Users/gianni/scratch/writer-id-cache-implementation-20261201-f4b7`. The cross-version script has SHA-256 `9127c56bb08439d024f9f536bde5ffb145b8da6be9ebeaa5b655850012227b18`.

The journal format and typed public API are unchanged. History packing changes the derived segment metadata. The Windows qualification exercises the regression and recovery paths above. The three independent scratch performance results remain the timing evidence. The combined speedup and updated LMDB ratio are unmeasured. [Accepted plan](BulkWriteOptimization-Plan.md)
