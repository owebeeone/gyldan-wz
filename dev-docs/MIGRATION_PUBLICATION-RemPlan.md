# Phase 3 guarded publication remediation

The first Code and State reviews returned NO-GO at
`b5f27a1ab845f4a9efb9483e0a2e7cb2587d46cc` on `main` for alpha. Both
reviews confirmed the scope of caller-owned record-local publication. The
focused State tests reproduced the successful rollback, reopen, replay and
authority cases. The findings below remain open until the reviewers verify
their closure on the corrected tuple.

| Finding | Disposition | Focused closure |
| --- | --- | --- |
| Code P2-1 | Classify effects on existing protected bindings before enforcing a migration pin or acquiring extra authorities for an ordinary schema commit. Check affected live overlay paths, including local heads. | Commit an ordinary overlay schema and data edit after an independent parent data commit. Assert the overlay's stored ancestor base is unchanged. Exercise Engine and a provider. Keep the incompatible overlay fallback refusal. |
| State P2-3 | Use the same ordinary-commit correction. Skip migration capture for new schema records that leave all existing bindings alone. Only live receiving descendants participate in the ordinary compatibility proof. Detached migration preflight retains its existing scan of COW evidence. | Displace the journal for an unadmitted COW child and commit a new empty concept on the healthy parent. Keep stale-token and contention tests on genuinely participating live overlays. |
| Code P2-2 and State P2-2 | Keep capture identity separate from cache reuse and use a read-mode selector that distinguishes committed or fixed transient evaluation from live admission, including read-only and callback constraints. | On an installed Shared read-only endpoint, pass a committed or fixed converted reading to the same live request. Both cached and uncached live reads must refuse with `migration_requires_write` without opening an attempt. Retain equivalent current cache reuse and the writable rollback and replay tests. |
| State P2-1 | At assessment, prove the new publisher head is reachable through each affected overlay's ordinary property resolution. Report a blocking `migration_conflict` when a nearer divergent head would shadow it. Recheck the effective path against the same evidence under publication reservations. | Commit an independent overlay note transition and materialize an inherited record, then assess the parent's split. The refusal preserves both Versions, heads, receipts and fixed views across reopen in Shared and Reference. Keep the normal inherited publication control. |
| Code P3-1 | Mark the implemented authoring examples available and include transactional vocabulary setup in the public usage block. | Walk the documented field split through a fresh database with setup, rollback and commit. |

Apply these corrections as one candidate. Rebuild and rerun the Windows
Engine, Memory, Reference and installed Shared tests for the changed paths,
including the field split, external-input overlay recovery and two-process
qualification. Return the revised tuple to the original two reviewers for
closure. Bulk conversion, COW merge and final platform qualification follow
Phase 3 acceptance.
