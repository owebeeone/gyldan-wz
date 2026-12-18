# ONLINE HANDLE DELETION — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/HANDLE_DELETION_DESIGN.md`, DRAFT at `054924536d7c5cbbefb4dba58d00bd463371e72c`, targeting `main` for a GyldanDB alpha.  
**Date:** 18 December 2026  
**Axis:** Consistency and operator surface. Independent, adversarial, read-only review. This report relies on its own evidence.

**Verdict: NO-GO** — Six P2 findings block design acceptance. I pre-commit to GO on a revision that resolves P2-1 through P2-6 as specified.

## 0. Evidence base

All revisions matched at the start and end of the review. Evidence came from `git show` at the pinned commits, with numbered lines for inspection. This review ran no builds, tests, or executable help and made no edits.

| Repository | Pinned revision |
| --- | --- |
| Workspace | `054924536d7c5cbbefb4dba58d00bd463371e72c` |
| Shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| Files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| Core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| Engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| Catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| Journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| Shared Python | `6ca08819a8528ee7196fd13a718633f4d78de972` |
| Admin | `8ed4d6051c73024f91eb13845ad9ee7e8b258e03` |
| Gadren | `6672c5fe5d513d7488a029e60c893198e249e49e` |

The cold surface inspection covered Gadren `README.md:137–219`, Admin `README.md:39–103`, and Shared Python `cli.py:60–119,193–242` and `journal_upgrade.py:22–39`. Technical inspection covered both workspace designs, the sources cited below, Files `dev-docs/DESIGN.md:337–380`, Catalog CAT-65–67, Journal JRN-6–7 and JRN-18, and Mapped `dev-docs/SHARED_HANDOFF.md:34–37,104–125`. Gadren inspection used its committed sources.

## Problem, requirement provenance, and scope

The operator requested reclaiming expired process data by permanently deleting a selected child handle and its journal while independent handles stay live. Active clients need notice and time to release their snapshots and mappings, with the access lease held until the last resource owner releases it. Gadren currently withdraws folder membership while keeping the bucket and its journal. Shared's existing per-unit writer authority excludes writers, with no corresponding access lease for the lifetime of every reader and retained mapping.

The authorized deliverable is the design, test strategy, and peer review. Production repositories and real catalogs are reference-only. The user authorized proposing a narrow whole-handle exception to journal preservation. Workspace `AGENTS.md:9–15` still requires a tested conversion from every shipped journal format. Core close behavior, survivor history, and normal recovery remain controlling contracts.

The existing Files lock primitive and Shared's existing root-journal open check provide viable foundations. The findings require explicit rules at those boundaries and at the Gadren handoff. The verified Windows gap concerns a strict directory barrier for the affected catalog folder. A narrowly exposed qualified route or an explicit refusal on unsupported storage addresses that gap without a general filesystem redesign.

## 1. Findings

### [P2-1] A committed fence can disappear behind the published-view boundary

The draft at lines 23 and 31–37 makes the retirement commit the admission cutoff, including for cached handles. Shared SHR-56 explicitly permits read-only opens to see the last published state after a journal commit has become durable. SHR-66 refreshes the parent's published child list on lookup. A process can make the retirement record durable and die before publishing Main's derived view. Its kernel gate is released. A surviving reader can then take the gate, consult the older publication, and admit work against the target. The resulting lease protects the files while held, while the reader has violated the requested cutoff and may prolong the drain indefinitely.

Shared must define the admission and polling source that sees durable retirement under the gate, or refuses target admission while a possible retirement is unresolved. Ordinary last-published reads of unrelated handles should remain available. **Closure test:** stop the writer after durable retirement and before derived publication, release the gate through process exit, suppress notifications, and verify both an existing cached handle and a fresh read-only session refuse new work on the target. Verify an unrelated handle remains usable.

### [P2-2] The ordinary Windows folder sync cannot prove that unlinks survived

The draft at lines 43–45 and 69 requires durable namespace removal before completion on supported Windows targets. Files `platform/windows/native_operations.cpp:328–374,428–444` shows that removal returns a namespace result and ordinary folder sync returns `post_name_file_required`. Files `include/gyldan/files/basic_folder.h:196–220,336–342,422–459` uses the post-name file flush for creation and a separate strict operation for recursive directory creation. After an unlink, that creation fallback has no named file to flush. The strict directory route has native evidence for qualified local NTFS, with limited permissions and no ReFS durability qualification.

Shared and Files must identify the supported strict operation and its provisioning or refusal point before forward-only retirement. An ordinary post-name or best-effort result cannot authorize completion. **Closure test:** demonstrate successful use of the strict route on qualified Windows storage, inject failure after removal and before the barrier, and verify retry after restart without false `Deleted` status. On a known unsupported route, verify an early named refusal and an active target.

### [P2-3] The journal-only converter has no lifecycle interpretation for a purged child

The draft at lines 18, 43–45, and 53–69 keeps birth history and an exact physical purge manifest on Main, then delegates conversion to a separate journal-only catalog. The current native converter inventories present journals, then `retain_adopted_histories` refuses any committed child birth whose journal is absent (`native/journal_upgrade.cpp:546–589,627–666`). The Python `--rebuild-segments` path walks the handle iterator (`journal_upgrade.py:81–99`). Once a child is intentionally purged, its journal is absent while its birth survives. A second case arises after a partial purge: copying journals and omitting derived files changes physical identities, so an outstanding source authorization cannot serve as the destination's deletion authority.

The upgrade design and Shared recovery must define how committed lifecycle records affect child adoption, how a completed tombstone survives conversion and survivor enumeration, and what the converter does with each nonterminal phase. A named, source-preserving refusal that directs the operator to resume a pending deletion on the source is a bounded option. **Closure test:** convert a completed deletion alongside a surviving child, exercise journal-only open and `--rebuild-segments`, and verify the tombstone, reserved UUID, and survivor coordinates. Repeat with an active child missing its journal and require the existing storage diagnostic. Exercise Retiring and partially purged sources and verify the documented outcome, unchanged source, and no actionable source physical identities in the destination.

### [P2-4] Gadren can lose the physical-deletion intent during ordinary rotation recovery

The draft at line 49 puts withdrawal before durable handoff and requires recovery across the intervening crash. Gadren `src/gadren/directory.py:210–243` atomically publishes the replacement and removes expired folder memberships. Its restart inventory derives the buckets from remaining membership at lines 246–273. The recorder's uncertain-publication check at `src/gadren/recorder.py:175–211` already treats the new membership as evidence of success. Kill the recorder after that Main commit and before handoff. A new process can see the replacement and no pending deletion. The old journal remains indefinitely. Sweeping all detached entries would also select data from recordings for which physical deletion was never enabled.

Gadren must describe a durable, opt-in-scoped intent for the exact recording and child, recoverable at the point the withdrawal becomes visible. An intent in the same Main directory transaction is a localized option. Submission to Shared must be idempotent and reconcile uncertain results. **Closure test:** kill at the withdrawal commit boundary and again after Shared accepts retirement but before Gadren records the result. Restart through the supported flow, verify the same child is reclaimed, retain a logically expired bucket with physical deletion disabled, and read the replacement baseline throughout.

### [P2-5] Closing Main can strand forward-only retirement

Draft lines 18–27 and 43–45 require three durable transitions on Main and release short journal locks while clients drain. Core CORE-23 and CORE-27 and Engine ENG-84 permit an idle handle to close and preserve its readability. The Engine close path directly accepts the root as a unit (`include/gyldan/engine/database.h:4281–4333`). Shared replay generally refuses records after their journal owner has closed (`include/gyldan/shared/native_replay_plan.h:619–637`). Retire a leaf while a reader pins it, close Main while deletion waits, then release the reader. The ordinary journal lifecycle path now has no defined way to accept purge authorization and completion. The same conflict exists for a legal catalog whose Main was closed before deletion was requested.

Shared and Engine must specify how administrative records remain writable and replayable across a model `Close`, preserving ordinary close semantics, or define a supported pre-retirement refusal plus serialization that rules out a concurrent close stranding an admitted operation. **Closure test:** exercise a leaf with an already closed Main and race Main close between retirement and purge. Verify the specified result on live use and cold replay, with no irreversibly stranded target and no revived model write capability.

### [P2-6] Pending deletion cannot be rediscovered through the specified management surface

Draft lines 20–27, 49–51, and 68 describe a pending outcome, retry, and a status shown by a link. They give no management route through surviving state after the operator loses the original process, response, or link. In the existing flow the expired bucket leaves Gadren's directory. Admin's Handles tool follows the available handle tree and its links validate existence before switching. Shared's existing CLI `info` loads the selected handle, an operation retirement now fences. A restarted operator can have a blocked purge or missed completion receipt and no stated path to recover the target and operation identity from the surviving catalog.

Shared must expose read-only lifecycle lookup and discovery from the surviving database, and the operator-facing design must say where to find pending work and how to resume the original operation by stable identity. This can use the existing management surfaces. Exact command and API spelling can remain deferred. **Closure test:** interrupt the initiating process after retirement, restart with only the catalog and database selection, find the pending target, observe its disposition without loading it, resume it, and verify both the recorded result and an idempotent retry after completion.

### [P3-1] The draft identifies the journal-preservation exception but omits related contract boundaries

Draft lines 43 and 55 name SHR-72, while SHR-70 says journals contain no information about segments and the proposed purge manifest explicitly names derived files. SHR-84 forbids ordinary leftover cleanup of framed journals and referenced files. Journal JRN-6–7 and Mapped `SHARED_HANDOFF.md:104–125` also define preservation and ownership boundaries. Record explicit applicability by clause. Treat the manifest as a narrow administrative exception to SHR-70 and keep its physical entries outside reconstruction inputs. Keep ordinary leftover cleanup rules and the Journal layer's protections for retained files. **Closure test:** cross-check the amended clause list against a fixture where routine cleanup leaves a framed journal intact and only a valid deletion operation reclaims its authorized target.

## Surface

Gadren documents age and size limits as optional, per recording, and off by default. Its usage output distinguishes estimated retained data from catalog-wide file usage. The draft calls for explicit physical opt-in. The release surface should carry those defaults forward and explain that a busy purge can leave storage allocated after logical withdrawal. P2-4 covers preserving that deliberate choice through restart.

The current CLI has a database selector and a handle selector that defaults to Main. It already distinguishes removing folder membership from other mutations. The new destructive operation should require an explicit child identity in the selected database and state that it permanently deletes the child's journal and data. A normal Core close remains the documented writes-only shutdown operation. Once retirement has committed, retry resumes the same forward-only operation. The draft may defer the exact verb and flag names while specifying these semantics.

For a pending operation, Admin's retiring notice and existing typed links can explain why the viewer detaches. The surviving status path in P2-6 is needed when the link has disappeared. The first-day test should show logical retention, opt-in physical retention with a busy reader, restart and discovery, and confirmed completion. A surviving historical Gadren `Bucket.handle_id` is a navigational link. It should display lifecycle status, while the replay dependency check still refuses an actual retained capture or merge coordinate requiring the journal.

## 2. Invariant analysis

- **Old-reader exclusion has an existing enforcement point.** `shared/database.h:229–241` verifies the selected root journal header before native open for both access modes. `shared/unit_files.h:12–59` classifies the application encoding and refuses unsupported formats. Use an incompatible root-journal header encoding from first publication of the separate destination, including before any retirement, and keep the source at its original location. An old-binary test should exercise both read-only and writable opens with usable derived files present. A cold-only refusal could otherwise pass merely because the segments were absent.
- **The lease primitive supports the proposed arbitration.** Files `DESIGN.md:337–380` describes native shared and exclusive locks plus the POSIX descriptor registry. Shared `authority.h:143–173` releases the underlying hold when the `Lease` dies even if a `Proof` survives. Pin the owning lease with the last resource owner. Mapped's existing retained context behavior fits this approach. Qualification must exercise an uncached lazy read from an already retained view, including the stale-view case under SHR-100 and CORE-143.
- **Unrelated history remains a hard boundary.** SHR-64 and SHR-68 retain birth and version coordinates. The draft keeps the target's outgoing link to a surviving parent and rejects surviving dependencies on the target. Replaying survivors must preserve valid coordinates and distinguish absence in Active or Retiring from absence authorized by a committed purge. A denied dependency check must leave the target active.

## 3. Risks and next action

Revise the design and verification matrix on `main` for the alpha target, then re-review the same counterexamples. For platform qualification, a process-kill fixture demonstrates protocol ordering and recovery. Durable unlink evidence also requires a namespace failure or restart scenario that exercises the selected barrier. The committed Files evidence establishes a local NTFS route for strict directory sync. Wider filesystem coverage is a separate qualification proposal and does not block the design if unsupported storage refuses physical deletion before retirement.
