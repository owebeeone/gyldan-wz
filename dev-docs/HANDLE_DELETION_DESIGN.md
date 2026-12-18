# DRAFT — Online handle deletion

Target `main` for a GyldanDB alpha. This package covers the design, test strategy, and peer review. Gyldan Core, Engine, Catalog, Shared, Files, Mapped, journal upgrade, Admin, and Gadren source are references for this design. The review does not authorize production changes or deletion of catalog data.

## Requirements

- Permanently delete a selected child handle, including its journal and data files. Gadren needs this to reclaim disk space from expired process-recording buckets.
- Keep independent handles available while the selected handle drains and is deleted. A handle's users include processes with readers, writers, live queries, pinned snapshots, or cached mappings.
- Notify open clients that the handle is retiring. Each client must stop admitting new work for it, finish or cancel in-flight work, and release the relevant snapshots and mappings in order.
- Use a per-handle access lease as the authority for reclamation. A notification, timeout, or application acknowledgement alone supplies no authority to unlink a file.
- Distinguish an intentionally deleted handle from a missing or damaged journal after restart and replay. Preserve surviving history and refuse deletion when a surviving handle or recovery dependency still needs the target history.
- Preserve the workspace's journal compatibility policy. Every shipped journal format needs a tested conversion path to the revised format.

The operator explicitly asked for journal deletion, notification and orderly release by active clients, and per-handle leases. The current per-handle writer lock excludes writers. Read-only sessions hold a database-wide format-reader lock, and read-write sessions hold a database-wide open lock. Gadren's current expiry removes membership from the machine folder, with no physical deletion. Those paths explain the gap. The proposed first implementation limits deletion to a child handle with no surviving dependencies, including Gadren's independently initialized expired buckets. A root handle, a subtree deletion, and a cascade through dependent branches are separate operations.

## Lifecycle and ownership

Main's surviving journal is the authority for database-managed deletion. It records the target handle UUID and an operation identity. Main also keeps the target's identity reserved after deletion. Child creation and existing replay dependencies retain their historical coordinates.

| State | Authority and result |
| --- | --- |
| Active | Shared admits readers and writers under the target's lease. |
| Retiring | A committed retirement record rejects new opens and new work through existing handle references. Processes receive a wakeup and drain. The target journal and data files remain available to work that was already admitted. |
| Purging | Shared holds exclusive access and has committed the authorized file set on Main. A missing file in that set may mean interrupted purge progress. A retry verifies ownership and resumes. |
| Deleted | Shared has durably removed the authorized files and committed completion on Main. An explicit open reports that the handle was deleted. Retrying the same deletion reports completion. |

Retirement is forward-only once committed. Busy leases leave the operation pending. A dependency refusal occurs before retirement. Deletion can be retried after a crash, I/O error, or busy result. A failed operation must report whether retirement was committed. If the commit result is uncertain, resolve it from the surviving journal before making another destructive decision. Use the existing database identity and handle UUID, rather than a label or a path supplied by the caller, as the target.

## Admission, leases, and notifications

**Shared owns admission and reclamation.** Reuse the existing cross-process `DiskLock` primitive for a shared handle access lease, with a stable per-handle lock identity. Its POSIX registry retains descriptors for a physical inode while any hold is live, and its Windows implementation supports shared and exclusive byte locks. Use that primitive instead of assuming raw POSIX descriptors own their locks independently. A writer continues to use the existing writer lock in addition to its access lease.

Take a short per-handle admission gate around checking current retirement state and acquiring shared access. Retirement commits the fence under the same gate. In every process, an already cached handle must check the fence before starting a new transaction, opening a new snapshot of the target, or admitting another public read or watch. Work admitted before retirement retains its lease and can finish, including lazy mapping needed by that work. Follow the current fence even when a caller requests a historical version that predates the retirement record.

Hold access for every handle whose journal or mapped segments a snapshot can use, including inherited layers and merged coordinates when needed. The lease follows the last owner of the provider resources. It covers handles, active operations, pinned cursors, retained snapshots, lazy mappings, and idle cached mappings. Closing one wrapper releases only its own reference. Engine and Mapped must drop cached target resources after active work drains and release the shared lease only after the last mapping, descriptor, and operation using those resources is closed. An implementation check must identify these owners in the existing unit registry and view guards before changing the storage path.

Persist retirement before announcing it. Reuse catalog change wakeups and periodic reconciliation as delivery mechanisms. Gyldan's existing filesystem watches and Darwin notifications wake a read of durable state. Receivers also reconcile on admission, after a lost watch, and after reconnecting. The notification can identify the database and retiring handle, with the committed state supplying the reason and status. Loss or coalescing of notifications must leave reclamation blocked by leases. A dead process releases its kernel locks after OS cleanup. A live process that still holds a lease keeps the operation pending.

## Dependencies and file removal

Before fencing the handle, Shared and Engine inspect surviving lineage and replay dependencies. A surviving descendant, parent link in a surviving unit, or merge or recovery coordinate that still needs the target journal blocks deletion. The target's own link to a surviving parent is permitted. Treat an unclassified dependency as a refusal to proceed. Creation, merge publication, and any other operation that can add a durable dependency must serialize their admission or final publication with that decision. Their publication must reject a target already fenced for retirement. Repeat the dependency and target-identity checks before authorizing purge.

Release short admission and journal locks before waiting for clients. After they drain, take exclusive access to the target and the existing per-unit authority needed to exclude writers, sealing, and maintenance. Recheck the durable fence and any uncertain writer outcome. Freeze the file set under that authority. Inventory it using catalog ownership and exact file identities, including retained journal and derived data generations. Record purge authorization and that file set on Main before the first unlink. For each removal verify that the physical file still matches the authorized owner and identity. An unrelated or replaced file is a refusal rather than a deletion candidate. Keep the stable authority file and the surviving deletion record available for stale clients and retries.

Removal runs only under the exclusive lease. Synchronize the resulting namespace before recording completion. A crash before purge authorization leaves the files protected. A crash during purge leaves a durable authorization and a retryable set. A crash after removal and before completion allows recovery to verify the remaining namespace and record completion. Recovery must distinguish a matching file already absent from an unexpected or replaced file, and must never rebuild the retired target as an ordinary missing child. Cold replay from retained journals must rebuild surviving handles and expose their original coordinates.

## Client behavior and rollout

**Gadren** first commits and publishes the replacement bucket with its independent baseline. It stops writing the expired bucket, withdraws its folder membership, and hands off durable deletion of that handle. Recovery must be able to resume a pending handoff after a crash between those steps. Existing age and size limits already perform logical expiry. Physical retention is explicitly enabled by the operator because journal removal changes the effect of those limits. Choose the concrete retention option and API during implementation design review.

**Gyldan Admin and other clients** display that the target is retiring. Stop watches and new commands on the target, drain operations already executing, and release fixed views and cached readers. Cancelled asynchronous wrappers must still wait for their underlying reads to stop touching mappings. Move the active view to Main or an available configured target after detaching. A link to the retired handle displays its lifecycle status. UI progress is informational. The exclusive lease proves closure across processes.

**Compatibility.** Add lifecycle records to the surviving journal format and wire a conversion into the existing separate journal-upgrade tool. Normal writable and read-only open must reject incompatible catalog formats before mapping target data or taking new leases. Older binaries must reject the new format, so users cannot join a deletion-enabled catalog while bypassing the lease. Upgrade from a consistent journal set to a separate catalog as specified in the existing upgrade design. Pin compatibility and lock ownership at open. A rollout must establish that every process admitted to the new catalog follows the protocol. Preserve the source catalog during conversion.

This design proposes a narrow exception to Shared requirement SHR-72 and the current exclusions on physical reclamation. The exception permits deleting the whole journal and files of a deliberately purged handle after the durable and lease checks. Retained journals continue to preserve their existing bytes and history. Update the Shared requirements, recovery contract, and conversion matrix together when implementing the exception.

## Verification before implementation acceptance

| Scenario | Required evidence |
| --- | --- |
| Two reader processes, two sessions in one process, and a writer | Purge stays pending while any owner retains a lease. Other handles continue to read and commit. Releasing the final mapping permits exclusive access. |
| Pinned and cached resources | Hold a cursor after closing its wrapper, retain an inherited layer in another view, and leave an idle mapped unit cached. Each delays purge until released, including a read cancelled while native work is running. |
| Open and retirement race | Interleave direct lookup, restored historical opens, cached reader reuse, transaction start, and retirement. An open is either admitted before the fence with a lease or rejected after it. |
| Dependency race | Test nested and mixed-parent branches, retained merge/replay dependencies, and a publication racing retirement. Dependency refusal leaves the target active. A later operation cannot add a dependency to a fenced target. |
| Lost notifications and process exit | Suppress events, reconnect an interested UI, and kill a reader in a disposable fixture. The durable fence stays visible and no file disappears while a live lease remains. |
| Crash and restart | Interrupt before retirement, during draining, after purge authorization, between unlinks, after directory synchronization, and before completion. Reopen, retry, and cold-replay survivors after each cut. |
| Wrong file and unexpected loss | Remove an active child's journal in a disposable fixture and replace an authorized path with another file. Both are diagnosed distinctly from intentional deletion. The unrelated file survives. |
| Retention integration | Seed data across two Gadren buckets, retire the older one after publishing the replacement, keep one Admin viewer open, and verify pending, release, reclamation, and the retained bucket's complete baseline. |
| Platform and upgrade checks | Run the cross-process lock and unlink cases on supported POSIX and Windows targets. Pass the shipped-format conversion matrix, old-binary rejection, and rebuild against retained journals including a completed deletion. |

## References

- [Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md), particularly SHR-67, SHR-68, SHR-72, SHR-100, and the missing-child recovery cases.
- [Shared authority and native open](../gyldan-shared/include/gyldan/shared/authority.h) and [native open resource ownership](../gyldan-shared/include/gyldan/shared/native_open.h).
- [Files lock design](../gyldan-files/dev-docs/DESIGN.md) and [Mapped lifetime handoff](../gyldan-mapped/dev-docs/SHARED_HANDOFF.md).
- [Journal format upgrade design](JOURNAL_FORMAT_UPGRADE_DESIGN.md) and [workspace release compatibility](../AGENTS.md).
