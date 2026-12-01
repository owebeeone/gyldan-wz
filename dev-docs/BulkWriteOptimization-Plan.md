# Bulk-write optimization plan

**Status** — DRAFT for plan review. Target `main`, GyldanDB alpha.

## Scope and evidence

Reduce repeated work in GyldanDB’s durable write path with the three changes demonstrated in scratch probes. Preserve the typed create API, durable outcomes, and the observable records, order, indexes, versions, and history. The plan targets current journal records and existing segment-capacity settings. The per-record idea of promoting inline creation history to a tree on the first later update is a separate design. The measured packed history is the list shared by a commit, covering both initial field assignments and later edits.

All three comparisons used 1,000 typed inserts with two scalar fields in one durable transaction on Windows x64 Release. The selected writer-cache and history-packing runs used 16 MiB segments and recorded zero retries in both arms. The typed staging harness also selected 16 MiB segments. Its timing log has no native retry measurements. The controls belong to each experiment.

| Change | Control median | Candidate median | Paired elapsed saving |
| --- | ---: | ---: | ---: |
| Writer-local ID cache | 706.1 ms | 645.9 ms | 8.2% across nine pairs |
| Typed staging reuse | 711.2 ms | 650.6 ms | 8.5% across seven blocks |
| Packed per-commit history | 754.8 ms | 652.9 ms | 13.6% across nine pairs |

The roughly 27% compounded figure is a planning estimate. The writer cache and the packing change both reduce work during history recording, and their interaction is unmeasured. The probes were built against the write-relevant member tuple pinned by workspace `6ad6ea4cb35e5c4da64326c5833530229adc14b5`. Establish the then-current `main` member tuple before implementation.

## 1. Writer-local ID cache

Place the cache on the native writer that owns the encoded intern keys and their IDs. Retain the existing liveness checks. Cache exact, owning encoded keys after a successful resolution. Keep each first assignment in the replay log. During replacement of the private writer, use the existing replay and identity verification before reusing those cached IDs. A replay error or changed ID abandons the candidate and closes the writer through the existing failure path. Ordinary lookup serves misses or ineligible entries on a usable writer. Close or abort retires the cache.

The scratch build reused 9,998 resolutions and cut 20,005 logged operations to 10,007. With 4 MiB segments, a capacity retry still occurred and exercised replay with a populated cache. Verify same-ID replay, failure and rollback, reopen, mixed keys, and memory growth on large transactions with distinct keys. Exercise an injected replay identity mismatch after a logged put carries the original ID, and verify writer closure and absence of publication. [Writer and replay paths](../gyldan-shared/include/gyldan/shared/native_store.h)

## 2. Typed staging reuse

Reuse the resolved concept and schema while the native provider can prove they remain valid for the active write attempt. Evaluate fresh wrapper construction separately, using metadata the successful native create can certify for that record. Keep the same typed return value, canonical object identity, regular native validation, transaction and liveness checks, and rollback registration. A proof miss before mutation takes the full ordinary route. When native creation succeeds first and the optional wrapping proof is unavailable, use the returned UUID for the ordinary point lookup and register the wrapper once. Preserve ordinary operation errors and transaction handling.

Check invalidation for schema mutations through aliases and under callback re-entry, plus migration-aware concepts, invalid input, collections, references, and unsupported providers. Force a proof miss after one native create. Verify canonical identity, exactly one recorded creation on commit, and wrapper invalidation on rollback. Qualify resolved schema reuse and direct fresh wrapping independently. The combined scalar probe cut staging from 217 to 150 ms, keeping every native create and both transaction checks per record. Its scoped admission and synthetic metadata provide evidence for the narrow workload. Production admission and capture provenance still need to be established. [Typed create path](../gyldan-python/src/gyldan/objects.py) · [Shared provider](../gyldan-shared-py/src/gyldan_shared/core_provider.py)

## 3. Packed per-commit history

Pack the ordered creation and touched-property lists into bounded blocks in derived segment metadata. Preserve the complete selectors and order for each change, historical version reads, lazy hydration, and read-index catch-up. Apply the same logical interpretation to ordinary commit, replay, and reopen paths. Retain explicit incomplete history states, including bootstrap cases. Engine must decode history using the format of each admitted retained publication, including row-wise publications in a working set that later receives packed commits. Identify and validate each block representation before exposing its decoded rows.

The scratch build cut 3,000 history puts to 17 and the history and metadata phase from 145 to 35 ms. It verified ordered history, keyed selectors, rollback, reopen, and read-index catch-up. A pre-probe Release build rebuilt the packed fixture from its original journals and returned identical values and history. Those journal bytes stayed identical through rebuild.

Design for the full currently supported selector range. The probe framed each entry with eight additional bytes and tested a 4,600-byte UTF-8 key. Preserve existing accepted size limits at the native boundary, including any singleton representation needed there. Test lengths at block boundaries, multiple blocks, mixed keys, malformed or truncated blocks, and descriptor counts. Start the compatibility test with a catalog created by the old build, including ordered creations and keyed touches. Open it normally, append a packed commit, reopen again, and verify both histories and indexed reads. Qualify the documented rebuild path using the same journal bytes. The journal wire format and current upgrade policy continue to govern recovery. [Current history representation](../gyldan-engine/include/gyldan/engine/unit_metadata.h) · [History consumers](../gyldan-engine/include/gyldan/engine/database.h#L166)

## Implementation and acceptance

1. Start the writer cache first. The typed proof and packed representation can proceed independently against the same materialized GWZ lock. Integrate after focused tests establish each change’s result.
2. Exercise the normal typed API on the integrated candidate. Check values and order after reopen, exact history and indexed reads, abort and retry, and journal replay. Run the relevant native and Python suites. Reconcile the derived format, callers, and documentation together under the alpha policy. Include short writes and capacity crossings for correctness as well as replay-free bulk writes.
3. Record the functional qualification evidence and exact root and member revisions. Take the settled implementation through Code and State review. The existing independent timing probes supply the performance evidence for this plan.

The current gate reviews this plan and its evidence. The operator authorized implementation after both plan reviewers give GO.
