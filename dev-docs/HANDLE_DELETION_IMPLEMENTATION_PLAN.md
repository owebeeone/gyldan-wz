# Online handle deletion implementation plan

Draft for GyldanDB alpha on `main`. The [verdict](HANDLE_DELETION-ReviewVerdict.md)
accepts the [design](HANDLE_DELETION_DESIGN.md) at `41e39a8`, including its
verification table. This change adds the plan only. All components below are
reference-only until implementation is authorized. Use disposable catalogs
for qualification. Limit deletion to an explicitly selected database and
independent child UUID in a managed namespace. Exclude roots, cascades,
deliberate symlink handling and general orphan cleanup changes.

## Delivery order and ownership

Each row names its prerequisites. Advance when the local gate passes and
the scenarios assigned to that row below pass. Run independent rows in
parallel. Keep destructive entry points internal to fixtures until release
qualification. The order is a delivery proposal, not an API commitment.

| Step | Depends on | Owner and work | Local gate |
| --- | --- | --- | --- |
| 0. Contracts | — | Shared, Core, Engine and client owners agree UUID lookup, stable operation identity, committed/refused/uncertain outcomes, pending discovery, writable resume and opt-in spelling. Trace registry, view guards, native tasks and last mapping owners. | Review ownership, lock order and fault injection points against the accepted design. Record narrow SHR-56/70/72 and CAT-62 changes, retaining SHR-84 and JRN-6–7 protections. |
| 1. Main records | 0 | Journal and Shared encode permanent UUID reservation, marker, exact purge inventory, completion and structural intent/resolution. Build the index from Main alone. Introduce incompatible Main header at first destination publication. | Round-trip records, reject invalid transitions and rebuild without derived state. Check the current control frontier before trusting negatives. Refuse access on a readable marker, report unsettled outcomes and require writable stabilization and reread for durable decisions. Preserve ordinary published reads. |
| 2. Authorities | 0 | Files, Catalog and Shared implement pinned catalog capture exclusion and per-file mutation serialization. Qualify strict barriers and identity-safe removal primitives independently. | Prove every creator, writer, replay, cleanup, purger and retained seal holds shared capture authority before database/unit locks through its last mutation. Test exclusive capture first in lock order and busy return without archive creation. |
| 3. Admission and drain | 1, 2 | Shared gates flag checks and shared DiskLock acquisition together. Engine and Mapped retain leases across inherited and merged layers. Keep writer locks. Reconcile durable state on wakeup, idle polling, admission and reconnect. | With fixture markers, block new work, evict cached units, finish writer outcomes, cancel queued or failed derived seals and wait for native work. Demonstrate exclusive acquisition only after final release. |
| 4. Structural safety | 1, 2 | Shared and Engine serialize publication and retirement under structural authority, UUID-ordered gates then writers. Durably register publisher, attempt and dependencies before recoverable writes. Apply the same protocol on adoption. | Protect committed evidence before resolving intents or make abort irrevocable. Retry busy writers after releasing short guards. Block on unknown incoming edges or unresolved attempts. Permit the child's own outgoing parent link. Keep ordinary writes outside structural serialization. |
| 5. Retirement and recovery | 3, 4 | Shared checks platform support, identity, dependencies and Main close under the required guards before committing the flag. Notify only after durability. Engine loads lifecycle before traversal, migration and replay. | Closed Main leaves child active. Pending deletion makes Main close busy. Drain without short locks. Skip marked children in enumeration, preserve births and coordinates and diagnose missing Retiring storage. |
| 6. Purge and takeover | 5 | Shared takes exclusive target access and unit exclusion, settles writers, rechecks dependencies, fence and ownership, then journals exact identities and locations bound to catalog, unit and operation. Files removes only authorized objects. | On every execution verify marker and inventory in the pinned Main protected prefix under writer authority before mutation (SHR-49, JRN-51–55). Sync every changed directory before completion. Keep lock and tombstone. Retry in the source only. |
| 7. Backup | 5 | Shared and Catalog coordinate whole-directory offline capture using the existing Cowar child process and archive reader. | Pass capture tests with fixture states, then repeat against actual step 6 purge before release. |
| 8. Conversion | 5 | Separate [journal upgrader](JOURNAL_FORMAT_UPGRADE_DESIGN.md) and Shared reuse lifecycle-aware adoption. Preserve source, logical deletion identity, order and coordinates in a separate destination. | Pass legacy fixtures independently. Finish interrupted-source and qualified restore cases after 6 and 7. |
| 9. Clients | 5 | Shared CLI and bindings, Admin Handles and Gadren implement status without target open, explicit writable requests and restart handling. | Test against pending operations first. Complete retention and viewer tests with step 6. |
| 10. Release | 6–9 | Component owners and product docs ship format, conversion, callers, requirements, recovery instructions and Cowar-only backup guidance together. | Record revisions, profiles and results for every scenario. Recheck scope and design compliance. Keep unqualified removal routes disabled. |

## Acceptance evidence

Scenario names follow the [verification table](HANDLE_DELETION_DESIGN.md#verification-before-implementation-acceptance).
Where two steps appear, repeat the integrated case at the later gate.

| Scenario | Step | Test and required result |
| --- | --- | --- |
| Two reader processes, two sessions in one process, and a writer | 3, 6 | Hold each owner in turn. Unrelated reads and commits continue while purge waits for the last mapping. |
| Pinned and cached resources | 3 | Retain a cursor past wrapper close, inherited view, forked snapshot, idle cache and cancelled native read. Queue, run and repeatedly fail seals. Verify target-only drain and continued executor service. |
| Write-once flag and open race | 5, 6 | Kill after marker durability before projection, suppress events and race fresh read-only/writable, child, saved, historical, cached read/watch, transaction and structural admission. All refuse. Admitted work can finish lazy access. Retry during drain and after deletion returns one operation. |
| Main UUID lookup | 1, 6 | Distinguish active, unknown, damaged live and marked UUIDs through stale negatives and unprotected tails. Rebuild from Main alone after nested target removal and query all lifecycle states. |
| Dependency race and survivor traversal | 4, 6 | Race births, secondary captures and merges with retirement across nested, mixed and dormant branches. Kill Main and other publishers after registration, during preparation, before protection and before resolution. Reject absent/mismatched intents, late abandoned commits and deletion with surviving merge/replay needs. Delete child then freed secondary parent. Cold-replay journals, assess migration and perform a survivor structural write. |
| Lost notifications and process exit | 5, 9 | Drop events, reconnect UI and kill a reader. Verify durable refusal and no reclamation while another lease survives. Stop watches and commands, await native reads, detach fixed views, switch to Main or available target and show status on old links. |
| Crash and restart | 6 | Interrupt before marking, during drain, after authorization, between moves and unlinks, after directory sync and before completion. Lose replies and race Main close. Discover without target open, reconcile both recorded paths, resume idempotently and cold-replay survivors. |
| Readable authorization before durability | 6 | Kill before Main sync. Fail takeover sync then discard tail and prove zero mutations. Repeat with successful protection and crash after namespace sync. Exact durable records must explain every absence. |
| Wrong file and unexpected loss | 2, 6 | Substitute after verification. On Windows verify and dispose via one handle before any guard change. On POSIX gate each no-replace move to private same-catalog quarantine, reverify before unlink and release between files. Preserve and report substitutes on restore collision. Refuse off-manifest moves and missing active journals. |
| Retention integration | 9 | Commit independent replacement and stop old writes. Atomically publish replacement, withdraw membership and persist opt-in recording/child request in Main. Lose reply, stop before submission and after acceptance before acknowledgement. Resolve uncertainty by exact lookup, retain busy intent until terminal result, continue recording through Admin drain and verify reclamation. Default logical expiry preserves files. |
| Platform and namespace durability | 2, 6 | Run cross-process lock and removal tests on qualified POSIX and local NTFS. Refuse remote, ReFS and inadequate rights before marking. Reject file flush as unlink proof. Fail directory barrier, restart with unconfirmed names and require pending then repeatable completion. |
| Cowar capture and restore | 7, 10 | Run the catalog matrix below. |
| Upgrade and discovery | 8, 10 | Convert every shipped format. Normal old-format open directs users to the tool. Old readers and writers reject new headers despite usable segments. Refuse unfinished sources by operation, including Purging after journal removal. Finish in source, recapture, restore and convert. Rebuild survivors without resurrecting children or importing executable source authority. |

## Cowar catalog matrix

1. Pin and exclusively lock one whole directory before inventory, then
   exclude opens and format access for every database. Accept no selectors
   or exclusions. Reject nested roots, stray members, mixed legacy databases,
   uncertain state, pending structural intents and unfinished deletion in
   database two, even after journal removal. Name the blocker. Preserve
   legacy-only conversion routes.
2. Race marking, purge, a cooperating creator and a seal retained past
   session close. Verify exclusion or busy. On POSIX challenge both locks
   after the child reads lock files. Kill the coordinator and verify the
   child can leave only private staging outside the source on the publication
   volume.
3. Race a legacy creator after validation. Under all exclusions the
   coordinator waits for child exit, validates payloads and compares actual
   manifest paths and member identities with the pinned inventory. Reject
   extras, omissions, substitutions and corruption. Only the coordinator
   publishes at a new name. Preserve existing destinations on failure.
4. Finish pending work, capture again and restore separately with the source
   absent. Compare membership, completed tombstones and survivor history.
   Verify no authority over source files transfers.

The verdict's recording-specific diagnostic for pre-retirement refusal
remains an optional Gadren follow-up. It does not block these gates.
