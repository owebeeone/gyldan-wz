# Online handle deletion implementation plan

**Superseded on 2026-12-26** by the [delivery plan](HANDLE_DELETION_DELIVERY_PLAN.md), which describes what was built.

Remaining work for GyldanDB alpha on `main`. The [verdict](HANDLE_DELETION-ReviewVerdict.md)
accepts the [design](HANDLE_DELETION_DESIGN.md) at `41e39a8`, including its
verification table. This revision changes the plan only. Design, code,
tests and dependencies are reference-only. Use disposable catalogs
for qualification. Limit deletion to an explicitly selected database and
independent child UUID in a managed namespace. Exclude roots, cascades,
deliberate symlink handling and general orphan cleanup changes.

## Baseline and next decision

At saved workspace `003df4f`, **native retirement is experimental and
irreversible**. Use disposable catalogs only. The child remains on disk.
Main handle close and upgrade stay blocked after marking. Completing the
native core below is an engineering gate, not permission to ship deletion.

| Evidence in the saved revisions | Landed | Partial or unverified |
| --- | --- | --- |
| [Milestone 1](HANDLE_DELETION_MILESTONE_1.md), `f00a427` and `0c15516` | Structural registration and resolution, shared access leases, inherited snapshot and seal drain fixtures | Real purge after the last native owner, complete race matrix and platform coverage remain. |
| [Milestone 2](HANDLE_DELETION_MILESTONE_2.md), `7df6e8c` | Normal open, records 5, dormant publisher settlement and conversion of four prior encodings. See Shared Python `tests/test_journal_upgrade.py:781` for nested births. | Completed tombstones, authorization isolation and conversion after interrupted physical deletion remain. |
| [Milestone 3](HANDLE_DELETION_MILESTONE_3.md), `003df4f` | Shared `d4abdd1` and Engine `ec712a9` fence cached handles and serialize Main close. Shared `tests/native_process_test.py:99–112` races close and kills before notification. `tests/public_api_test.cpp:554` exercises an admitted writer and inherited cursor. | Native opt-in and a point-in-time drain probe only. No qualified removal, completion, coordinated capture or client rollout. Existing macOS results do not qualify other platforms. |

**Rollback regression reproduced and fixed after milestone 3.** Journal
`include/gyldan/journal/writer.h:395–415` can truncate a readable commit
on data-sync failure. During that window a poll could permanently evict
a live child. The pre-fix reader reported a closed handle after cleanup.
Shared `tests/structural_process_test.cpp` now pauses data sync while a
cached reader polls and another session opens. Both refuse new work and
both can use the child after rollback. When cleanup fails, writable
recovery confirms the original operation. Both cases passed on macOS.

Shared `native_open.h` rechecks Main instead of retaining positive markers
from session open. Admission and polling share `StructuralJournal::inspect`.
For local eviction only, the poll requires checkpoint evidence covering the
last observed commit. Journal writes the checkpoint after syncing data.
An unrelated unresolved suffix can delay eviction until a later poll or
writable settlement. Preserve that conservative behavior until a narrower
prefix proof is available. Every destructive decision still requires fresh
writable stabilization. No format or removal authority changed.
Headers here and below are under each member's `include/gyldan/<component>/`.

## Implementation choices

* Use one Main lifecycle reader for admission, status, reconciliation,
  migration and recovery. A verified negative covers the current frontier
  and any recoverable tail. A readable marker fences immediately. Unsettled
  evidence permits temporary refusal only. Reserve permanent eviction and
  terminal reporting for confirmed evidence. Preserve ordinary published
  reads. Begin with full scans. Measure before caching a protected prefix,
  always inspecting the remaining tail and invalidating on identity or
  boundary uncertainty. Even confirmed retirement gives no purge authority.
* Keep one StructuralIndex and exact Main intents. A dead publisher can
  leave a complete recoverable secondary capture beyond its checkpoint
  ([counterexample](HANDLE_DELETION-ReviewSafety-2.md)). Retain the full
  publisher audit in Shared `structural_publication.h:243–271` until a
  replacement proves equivalent coverage. Separate immutable historical
  evidence from live replay needs in `structural_index.h:161–196`. After
  completion, account for authorized missing publishers and release only
  edges no survivor needs, including a deleted child's secondary capture.
  Never erase a surviving merge requirement or treat a pending flag as
  proof that history can be dropped.
* Carry the existing access lease through the last mapping, descriptor,
  inherited layer and native task. Reuse eviction and seal cancellation.
  No acknowledgement registry. A drain probe releases its locks. Reacquire
  exclusive authority for actual removal.
* Use one idempotent procedure for submission, retry and takeover. Rebuild
  from Main, verify the protected authorization on every execution, then
  reconcile the immutable manifest against both recorded locations per
  file. No per-file progress journal. Missing Retiring storage is damage.
  Accept authorized absence only after namespace verification and sync.
  Retain exclusive target and catalog authority through completion, release
  short gates between mutations and never chase an unrecorded name.

## Delivery order and ownership

Step numbers are stable scenario references. Gates cover remaining work
and regression of landed behavior. Keep the rollback test green through 0–10.
Run 1 and 2 in parallel, then 3 and 4 together. After 5, develop 6–9 in
parallel with fixtures. Integrate 7 and 9 with real purge, then qualify
8 against a restored capture before 10. Pass each local gate and the
corresponding scenarios below. Limit destructive tests to disposable
catalogs and keep production enablement off until release qualification.

| Step | Depends on | Owner and work | Local gate |
| --- | --- | --- | --- |
| 0. Contracts | — | Shared, Core, Engine and client owners agree UUID lookup, stable operation identity, committed/refused/uncertain outcomes, pending discovery, writable resume and opt-in spelling. Trace registry, view guards, native tasks and last mapping owners. | Review ownership, lock order and fault injection points against the accepted design. Record narrow SHR-56/70/72 and CAT-62 changes, retaining SHR-84 and JRN-6–7 protections. |
| 1. Main records | 0 | Shared extends existing Main controls with catalog-bound authorization and completion. Unify lifecycle reads and rebuild UUID reservations from Main alone. Journal and Core verify format discrimination from first destination publication. | Round-trip records, reject invalid transitions and rebuild without derived state. Check the current control frontier before trusting negatives. Refuse access on a readable marker, report unsettled outcomes and require writable stabilization and reread for durable decisions. Preserve ordinary published reads. |
| 2. Authorities | 0 | Files, Catalog and Shared implement pinned catalog capture exclusion and per-file mutation serialization. Qualify strict barriers and identity-safe removal primitives independently. | Prove every creator, writer, replay, cleanup, purger and retained seal holds shared capture authority before database/unit locks through its last mutation. Test exclusive capture first in lock order and busy return without archive creation. |
| 3. Admission and drain | 1, 2 | Shared gates flag checks and shared DiskLock acquisition together. Engine and Mapped retain leases across inherited and merged layers. Keep writer locks. Reconcile on catalog wakeup, idle polling, admission and reconnect. Stop dispatch, settle writers before cancelling derived retries and wait for running native seals. | With fixture markers, block new work, evict cached units, finish writer outcomes, cancel queued or failed derived seals and wait for native work. Demonstrate exclusive acquisition only after final release. |
| 4. Structural safety | 1, 2 | Shared and Engine serialize publication and retirement under structural authority, UUID-ordered gates then writers. Durably register publisher, attempt and dependencies before recoverable writes. Apply the same protocol on adoption. | Protect committed evidence before resolving intents or make abort irrevocable. Retry busy writers after releasing short guards. Block on unknown incoming edges or unresolved attempts. Permit the child's own outgoing parent link. Keep ordinary writes outside structural serialization. |
| 5. Retirement and recovery | 3, 4 | Shared checks platform support, identity, dependencies and Main close under the required guards before committing the flag. Notify only after durability. Engine loads lifecycle before traversal, migration and replay. | Closed Main leaves child active. Pending deletion makes Main close busy. Completed tombstones permit close again. Drain without short locks. Skip marked children in enumeration, preserve births and coordinates and diagnose missing Retiring storage. |
| 6. Purge and takeover | 5 | Shared takes exclusive target access and unit exclusion, settles writers, rechecks dependencies, fence and ownership, then journals exact identities and both locations bound to catalog, unit and operation. Reuse existing authorization on retry. Files removes only authorized objects. | On every execution stabilize the exact pinned Main journal under its writer authority and reread the protected marker and inventory before mutation (SHR-49, JRN-51–55). Sync every changed directory before completion. Commit completion on Main. Keep lock and tombstone. Retry in the source only. |
| 7. Backup | 5 | Shared and Catalog coordinate whole-directory offline capture using the existing Cowar executable in a child process and archive reader (Cowar `archive.h:162–204,637–639`). | Pass capture tests with fixture states, then repeat against actual step 6 purge before release. |
| 8. Conversion | 5 | Separate [journal upgrader](JOURNAL_FORMAT_UPGRADE_DESIGN.md) and Shared reuse lifecycle-aware adoption. Preserve source, logical deletion identity, order and coordinates in a separate destination. | Pass legacy fixtures independently. Finish interrupted-source and qualified restore cases after 6 and 7. |
| 9. Clients | 5 | Shared CLI and bindings, Admin Handles and Gadren implement status without target open, explicit writable requests and restart handling. | Test against pending operations first. Complete retention and viewer tests with step 6. |
| 10. Release | 6–9 | Component owners and product docs ship format, conversion, callers, requirements, recovery instructions and Cowar-only backup guidance together. | Record revisions, profiles and results for every scenario. Recheck scope and design compliance. Keep unqualified removal routes disabled. |

## Remaining effort from `003df4f`

**Budget 6–10 engineer-weeks for the native safety gate and 10–18 in
total for release.** These are effort ranges for engineers familiar with
the code. Parallel work reduces elapsed time only where dependencies allow.
The full total includes the native subtotal once.

| Remaining area | Production lines | Test lines | Engineer-weeks |
| --- | ---: | ---: | ---: |
| A. Lifecycle reader, rollback handling, UUID status and Main transitions (0, 1, 5) | 300–600 | 600–1100 | 1–2 |
| B. Ownership gaps, survivor dependency projection, cold replay and migration (3–5) | 500–900 | 800–1400 | 1–2 |
| C. Files and Catalog barriers, identity-bound removal, shared capture and mutation locks across native paths (2) | 700–1300 | 1100–1900 | 2–3 |
| D. Authorization and completion codecs, restartable purge, fault cuts and takeover (1, 6) | 700–1200 | 1200–2200 | 2–3 |
| **Native safety gate A–D** | **2200–4000** | **3700–6600** | **6–10** |
| E. Offline coordinator, staged archive validation and restore (7) | 400–800 | 700–1200 | 1–2 |
| F. Upgrader adoption, tombstones and compatibility matrix (8) | 250–500 | 450–900 | 0.5–1 |
| G. Bindings, CLI, Admin watch and view handling, Gadren durable handoff (9) | 650–1200 | 900–1600 | 1.5–3 |
| H. Cross-component release scenarios, profile reruns, review and docs (10) | 0–0 | 250–500 | 1–2 |
| **Full rollout A–H** | **3500–6500** | **6000–10800** | **10–18** |

Count added handwritten source lines including replacements, test harnesses
and fixtures in their respective columns. Exclude deletions, generated
outputs, data, documentation and already landed work. As a scale check,
Shared alone added 1,244 include and 879 test lines from `c88e208` to
`d4abdd1` by Git numstat. The last retirement change accounted for 281
and 234 of those lines. The remaining fault matrix spans more platforms
and interruption points. Estimates reflect that extra test work.

Charge each shared primitive and its local qualification once. A owns
state interpretation, D owns new record encoding and execution, C owns
native exclusion and E owns its orchestration. H covers only additional
integrated cases and release work. Assume existing DiskLock, directory
sync routes (Files `basic_folder.h:427–454`), journal recovery, Cowar
reader and upgrade fixtures can be reused. Allow for macOS, Linux and
local NTFS qualification with machines available. Biggest uncertainties
are Windows disposition and barrier behavior, POSIX no-replace support,
survivor replay and detached task ownership. Re-estimate if a platform
needs a new primitive, a new journal generation needs wider conversion
work or the client integration requires a redesign. Keep unsupported
routes disabled. No allowance for infrastructure wait time, optional
scan optimization or unrelated lint migrations.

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
| Wrong file and unexpected loss | 2, 6 | Substitute after verification. On Windows verify and dispose via one handle before any guard change. On POSIX gate verification and each atomic no-replace move to private same-catalog quarantine, reverify before unlink and release between files. Restore substitutes only to vacant names when safe. Otherwise preserve and report them. Refuse off-manifest moves and missing active journals. |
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
