# Phase 2 capacity feasibility experiment

Target `main`, next alpha, no backport. Isolated Shared test under the
[implementation plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md).
Investigate the quadratic replay measured in [phase 0](BEYOND_MEMORY_TRANSACTIONS_CONTROLS.md).
This experiment depends only on the existing configured storage backend.
It does not advance the production activation or close the memory gates.

Two disposable Mapped units have identical logical coordinates in separate
directories. Hold their exclusive leases. Seed matching nonempty checkpoints
and retain both readers. A test-only segment space allows synchronous segment
creation only for the private shadow. The shadow uses the same Engine storage
and Generations allocation, including commit finalization. Capture its final
allocation mark. Prepare through that segment on the second unit before
application. Verify the start checkpoint. The second writer uses normal
preparation refusal with no restore loop. Compare the full candidate checkpoint,
every completed extent and the final used tail before counting the durability
boundary. This hook performs no journal I/O.

From gyldan-shared, with the [baseline environment](BEYOND_MEMORY_TRANSACTIONS_CONTROLS.md)

```powershell
cmake --build --preset release --target shared_transaction_capacity_test
ctest --test-dir build/release-Windows -R shared.transaction_capacity -V
```

The Windows Release test passed. Eighty large distinct puts, eighty repeated
puts on one key and eighty single-row fresh puts each ended on segment 80.
The prepared pass completed once with matching bytes and intern identity
and exactly one counted boundary. Changing one payload byte without changing
the input length prevented publication and kept the original checkpoint.
Earlier snapshots retained the old value in every case. All six candidate
tests passed together.

Scope is controlled physical equivalence on synthetic units. The shadow
starts by replaying a known seed, not by cloning an arbitrary dirty tail.
The experiment keeps both mappings live and uses normal Engine storage
directly under the unit lease. It bypasses Shared's native operation log.
The production design still needs bounded pinning, a scratch-backed shadow
of an existing checkpoint, identity revalidation, byte-exact repair and
real durability integration. Do not use this experiment on live catalogs.
