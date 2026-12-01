# Bulk-write optimization implementation

Target `main`, GyldanDB alpha. The plan was accepted at `28ee8f6c5fa559c04bd2081688f5d75731d290e2`. The write-relevant member baselines match the committed member lock in workspace main `cba2153148392f012a31018b9619ecdaa19ac826`. [Accepted plan](BulkWriteOptimization-Plan.md) · [Plan verdict](BulkWriteOptimization-PlanVerdict.md)

## Writer ID cache

Shared’s native writer owns a memo of successful exact byte-key resolutions. The first resolution still enters the retry log. A cache hit retains the writer’s liveness check. Replacement replays recorded operations against the new private candidate and verifies their returned IDs. Replay failures close the writer through the existing path. Terminal closure releases the memo.

The focused native test exercises real growth and an injected identity mismatch using two genuine mapped snapshots. It checks that the recorded put carries the original ID, that the mismatch closes the writer without publication, and that a fresh writer can acquire the unit. It also exercises distinct byte keys and rollback with the old writer still alive.

## Typed staging

Shared Py supplies a private native create proof for a narrow committed scalar schema. It binds the exact native handle, concept, active attempt and revision. The native create checks the proof in the connection’s synchronization boundary and advances the proof after an admitted creation. The typed facade retains its normal validation and lifecycle checks and registers the canonical result for rollback. The ordinary provider path remains available before native mutation. After native creation succeeds, a missing or overtaken metadata receipt finishes the returned UUID through the ordinary point lookup.

The focused tests cover repeated creates, alias mutation, callback re-entry, migration and non-scalar fallback, and an injected post-create receipt miss with commit and rollback. Scalar admission uses type identity without invoking a user-defined metaclass comparison. A list-subclass regression proves that the ordinary path stages exactly one record.

## Packed per-commit history

Engine metadata version 3 writes the ordered creation and touched-property lists in bounded blocks. Its descriptor carries both block counts. Dedicated block keys and those counts keep inherited trailing cells outside a successor’s history. Each row retains its existing encoding. An oversized selector occupies its own block at its original allocation size. A retained publication is read according to its own descriptor version, preserving row-wise and packed history in one open working set. Journal records and normal rebuild authority are unchanged. The representation and retained-version policy are described in the Engine design documents.

The focused Engine tests exercise mixed publications, counted and malformed blocks, heterogeneous keyed selectors, and the native allocation boundary. The cross-version Release fixture starts with two ordered creations and 16 ordered field touches in one old-build commit. It appends a candidate commit, verifies both histories and indexed reads after reopen, and reconstructs derived storage from unchanged journal bytes. It also checks exact records and history for a 1,000-insert commit at both 4 MiB and 16 MiB.

The settled implementation gate uses functional evidence. The independent scratch timings remain the measured performance evidence.
