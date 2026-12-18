# HANDLE_DELETION_DESIGN — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/HANDLE_DELETION_DESIGN.md`, DRAFT, workspace commit `054924536d7c5cbbefb4dba58d00bd463371e72c`. Target `main` for a GyldanDB alpha.  
**Date:** 2026-12-18 UTC.  
**Axis:** Safety. Independent, adversarial, read-only review of irreversible steps, restart behavior, leases, and mixed-version use. Filed verbatim by the lane owner.

**Verdict: NO-GO.** One P1 and six P2 findings block. I pre-commit to GO on a revision that resolves P1-1 and P2-1 through P2-6 as specified.

---

## 0. Evidence base

Both `git rev-parse --show-toplevel HEAD` passes matched the supplied tuple. I read the object and cited repository sources from committed blobs using `git show <sha>:<path>`, with `nl`, `sed`, and `rg` for line references. I ran no build or test and made no changes.

| Repository | Verified HEAD |
| --- | --- |
| Workspace | `054924536d7c5cbbefb4dba58d00bd463371e72c` |
| gyldan-shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| gyldan-files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| gyldan-mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| gyldan-core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| gyldan-engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| gyldan-catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| gyldan-journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| gyldan-shared-py | `6ca08819a8528ee7196fd13a718633f4d78de972` |
| gyldan-admin | `8ed4d6051c73024f91eb13845ad9ee7e8b258e03` |
| `/Volumes/projects/limbo/grip-pyrolyze-wz/gadren` | `6672c5fe5d513d7488a029e60c893198e249e49e` |

Evidence read includes the complete deletion draft, `AGENTS_GWZ.md`, the review-loop prompt template, and these controlling paths:

- Workspace `dev-docs/JOURNAL_FORMAT_UPGRADE_DESIGN.md` lines 5–59.
- Shared `dev-docs/REQUIREMENTS.md` lines 285–350, 532–556, 601–655, and 676–746. Shared `authority.h` lines 33–205 and 261–312, `native_open.h` lines 62–109, 260–319, 1788–1833, and 2041–2092, `native_replay_plan.h` lines 157–191 and 342–433, `native_factory.h` lines 81–119, 194–251, and 633–652, and `seal_executor.h` lines 40–187 and 213–249.
- Files `basic_folder.h` lines 248–260 and 332–349, `platform/posix/native.inc` lines 60–67 and 409–416, `platform/windows/native_operations.cpp` lines 328–374 and 428–509, and `dev-docs/DESIGN.md` lines 839–862. Catalog `dev-docs/DESIGN.md` lines 257–276 and 370–397. Mapped `dev-docs/SHARED_HANDOFF.md` lines 104–125.
- Engine `database.h` lines 104–141, 494–547, 560–609, 2540–2601, and 4965–4994. Shared Python `native/journal_upgrade.cpp` lines 470–510, 546–588, and 690–765. Gadren `README.md` lines 209–214, `src/gadren/directory.py` lines 210–273, and `src/gadren/recorder.py` lines 175–217.

## Problem, requirement provenance, and scope

The operator requested permanent removal of an expired handle, including its journal, while other handles remain available. Active processes and GUIs must receive notice and drain in an orderly way. A per-handle lease must protect the last retaining snapshot or mapping. Existing Gadren expiry removes folder membership and leaves journals allocated. Its independent bucket baselines and the draft’s leaf-only restriction are a viable first scope. The user’s explicit journal-deletion request authorizes a narrow design exception to SHR-72. The workspace journal policy still requires a tested conversion path for each shipped format.

The authorized changes here are the `main` alpha design, test strategy, and review artifacts. The production repositories are reference-only for this review. Native implementation changes, production catalog operations, cascade and root deletion, and final interface spelling are outside the deliverable.

Existing primitives support the proposed direction. Files already supplies cross-process shared and exclusive locks, and native replay supports adoption-only history. The Files reuse gap is the removal and durability contract, with a documented local NTFS route that can inform design. Engine and the converter already have adoption traversal points where intentional absence can be interpreted. Gadren already has a Main transaction that can durably associate a handoff with folder withdrawal. These are localized design remedies, with no requirement for a new lock service, a new global cleanup service, or a broader reclamation policy.

## 1. Findings

### [P1-1] Physical identity can change between verification and unlink

**Location and invariant.** Deletion draft lines 43–45 and 67. Shared owns authorization and Files performs removal. The affected namespace entry must designate the authorized object at the removal step. The draft permits a verify-then-remove sequence without specifying namespace exclusion that covers that interval. Files `BasicFolder::remove` takes a name alone. POSIX calls `unlinkat` with the name. Windows separately reopens the name and can clear its read-only flag before removal. None of these paths consumes the caller’s expected physical identity.

**Counterexample and impact.** After purge authorization, Shared opens the recorded path and validates the file’s owner and identity. The name is moved and replaced before `remove(name)` opens or unlinks it. Shared still holds the target handle lease. That lease excludes cooperating target access and does not itself prevent the namespace change. The unrelated file can be removed, and the authorized original remains under its new name. The draft’s preexisting-replacement test would pass without exercising this interval.

**Correction and closure.** Specify the binding between verified identity and the irreversible removal. On Windows, the deletion handle can carry the verification through disposition, including before any guard mutation. A name-based route needs an explicit, enforceable namespace-stability contract for operators that can change it, with a refusal when that contract cannot be met. The design must also specify how retry treats a verified original found at a different name. Pause a disposable fixture after verification, try the substitution before removal, and prove the operation either excludes the substitution or preserves the replacement and refuses completion.

### [P2-1] A purge can pass the forward-only fence without a usable namespace barrier

**Location and invariant.** Deletion draft lines 27 and 43–45. Shared must establish that its catalog can durably remove the authorized names before entering a forward-only retirement. Ordinary Windows `Folder::sync` returns `post_name_file_required`. The private strict directory route has a qualified local NTFS path and refuses or reports a weaker route elsewhere. A deleted file cannot supply the post-name file flush used for publication.

**Counterexample and impact.** On a route without a strict removal barrier, retirement commits and Shared removes one or more files. It then learns that the directory barrier is unavailable. Every retry sees the same limitation, leaving the target fenced indefinitely. Treating the weaker report as success instead permits a durable completion record to outlive removal of a name.

**Correction and closure.** Specify and qualify the deletion barrier for each accepted catalog route. Check capability and authority against the pinned namespace before retirement, then require the actual barrier before completion. Platform or filesystem refusal must occur while the target remains active. Use the existing strict local NTFS route as feasibility evidence without assuming its private creation API is the public purge API. Test qualified and unsupported routes, an injected barrier failure after unlink, and restart from a durable namespace image that predates an unconfirmed barrier.

### [P2-2] An interrupted purge has no defined conversion into a separate catalog

**Location and invariant.** Deletion draft lines 24–27, 43–45, 53, and 69. Shared and the upgrade tool must preserve deletion state while confining purge authority to the original namespace. The mandatory conversion path covers the format that introduces the forward-only `Purging` state. The draft’s upgrade test covers a completed deletion alone.

**Counterexample and impact.** A source crashes after Main commits its physical inventory and removes the target journal. The converter’s existing adoption traversal requires a journal for each committed birth and refuses that source as missing. Simply making the target journal optional leaves a second failure. A copied pending authorization binds physical identities from the source. The destination creates different files and omits derived segments, so its current retry rules cannot establish authority over any copied target journal. A usable source state can become unconvertible, or the destination can inherit a permanently pending purge.

**Correction and closure.** Design conversion semantics for a consistent cut in each lifecycle state. One bounded route is to require ordinary source recovery to resolve specified pending states before recapturing them, with a tested recovery procedure for partial unlink. Another route preserves the logical retirement while establishing any destination-local authority only in the destination. Keep source-local authorizations unusable against copies. Test an interruption both before and after target journal removal, then convert from a staged source to a distinct destination and check survivor replay, lifecycle status, and unchanged source files.

### [P2-3] Retained birth definitions can make survivor operations fail after deletion

**Location and invariant.** Deletion draft lines 18, 41, and 45. Engine must retain the target’s birth and coordinates for history while excluding an intentionally absent target from the operations that enumerate surviving storage. Engine `catalog_unlocked` queues every child in committed metadata and opens each as evidence. Live migration capture in `database.h` lines 2540–2601 uses that traversal with no permissive missing-result collector.

**Counterexample and impact.** Create a leaf T and independent sibling S. Purge T and preserve its birth on Main. A fresh, live migration assessment from S traverses Main’s child metadata, queues T, and attempts to open its storage before selecting affected units. T’s deletion refusal becomes `migration_scan_incomplete`. This persists after every restart even when no retained capture needs T. Direct lookup and ordinary sibling CRUD tests would miss it.

**Correction and closure.** Define the current lifecycle projection consumed by Engine’s survivor enumerations and by the recovery paths that use adoption evidence. Preserve original ancestry and coordinates. Verify that an intentionally retired or purged leaf gets the intended treatment, while an active child with a missing journal still causes the appropriate hard error. Run a live assessment and a structural operation on a survivor after both warm opening and cold replay.

### [P2-4] A queued sealer can retain access indefinitely after clients drain

**Location and invariant.** Deletion draft lines 35, 37, and 43. Shared’s drain must release background owners as well as Engine and Mapped caches. `SealExecutor::Task` owns a `Space`. Its worker retains failed tasks and retries them. The executor’s stop path is database-wide. The draft specifies seal-job exclusion only after the target has already drained.

**Counterexample and impact.** Commit to T and queue sealing. A persistent protection error makes the worker retain and retry T’s task. All application views and handles then detach. Attaching the required access lease to the retained mapping means Shared can never get exclusivity while that executor remains live. Closing the database executor would disrupt the independent handles the design promises to keep available. Omitting the lease from the task would instead allow its mapping to outlive purge.

**Correction and closure.** Specify target-local stopping or bounded draining of asynchronous work. Establish which admitted actions must finish and when a retrying derived-data task can be abandoned after the target’s journal outcome is known. Stop future dispatches and release the task only after its native work and mapping can no longer touch the target. Test queued, running, and persistently failing seals with an unrelated handle kept active. Include an idle entry in Shared’s strong unit registry so the test proves actual eviction and lease release.

### [P2-5] Gadren’s committed folder withdrawal can strand the work to be deleted

**Location and invariant.** Deletion draft line 49. Gadren owns the transition from logical expiry to a durable deletion request. Recovery must recover the request even if the old membership has already been withdrawn. `directory.publish` combines the new bucket’s membership and expired membership removal in one Main transaction. `directory_state` reconstructs the bucket list from remaining entries. Recorder retry considers the matching new list evidence that publication succeeded.

**Counterexample and impact.** Commit the replacement and folder withdrawal. Lose the response or kill the recorder before it durably hands off the expired UUID. On reopening, the reconstructed list contains the replacement and lacks the expired bucket. The existing success test can conclude the publication finished, and the normal state contains no pending deletion. Transient disk data then accumulates while the recorder reports successful logical expiry.

**Correction and closure.** Specify a durable handoff identity associated atomically with the membership change, or persist a recoverable intent before withdrawal. Consume it idempotently and retain it through busy leases, unknown outcomes, and retry. Exercise a lost commit reply and termination between publication and the first retirement attempt. Verify that a restarted recorder can keep publishing to the replacement while reclaiming the original after the last lease releases.

### [P2-6] Warm admission lacks a defined authoritative read after interruption of the Main commit

**Location and invariant.** Deletion draft lines 27 and 33–37. Shared owns the admission check for already-open sessions. A process that takes the target gate after retirement became durable must observe the fence before admitting new work or publishing a durable reference to the target. SHR-31 puts journal durability before visibility. SHR-99 documents the current distinction between header-only read-only open and explicit journal-record inspection.

**Counterexample and impact.** A retiring process holds T’s gate, writes the durable Main fence, then dies before publishing the corresponding derived state or notification. Its kernel lock releases. Another already-open session takes T’s gate and sees the last visible Main state. If it uses that warm view as its fence source, it admits new T work. It can also commit a reference to T in another journal. The final dependency recheck then leaves T forward-only `Retiring` with a surviving dependency added after the fence. A later notification cannot reverse either admission.

**Correction and closure.** Define how admission and dependency publication establish a current, committed answer while the gate is held, including when journal durability is uncertain or the durable journal is ahead of a warm projection. Reconcile any required versioned exception to header-only open explicitly. Pause or kill a process after the fence becomes durable and before the derived publication, suppress notifications, then attempt cached reads, transaction admission, and dependency publication from other processes without reopening them first.

## 2. Invariant analysis

- **Retained parent replay.** The current native plan treats an ordinary child birth as adoption evidence without scheduling the child’s journal merely because of that birth. It follows real recorded captures and dependency coordinates separately. This supports the narrow deletion approach. Qualification must distinguish adoption-only birth, zero-change capture, mixed parents, and recorded merge-source dependencies. A forward replay plan seeded with Main alone cannot prove that a dormant sibling has no reverse dependency. The draft’s full-survivor rule must govern that proof.
- **Lease lifetime and fork.** The design correctly protects lazy attachment, stale snapshots, and the last native owner. The existing Shared process-identity checks and Files fork cleanup give a supported route. Qualify a child that attempts to use a copy of an inherited snapshot after the parent closes its final owner, and prove that child cleanup cannot release the parent’s lease. A timeout or lost watcher delivery gives no purge authority.
- **Unknown outcome.** The draft correctly requires durable evidence before another destructive decision. Keep the actual lookup in the same catalog instance, as SHR-99 requires. Preserve uncertainty when the journal evidence is insufficient. Qualify lost replies at authorization and completion as well as after the retirement commit. P2-6 addresses the distinct admission effect of a durable fence that another session cannot yet see.
- **Old processes and separate catalogs.** A fresh physical destination with an incompatible Main format gives the desired isolation if ordinary old writable and read-only opens refuse it before touching target data, including when derived files already exist. Source readers can keep their source mappings. Replacing live storage in place or reusing source authority through aliases would require a different guarantee and is outside this design.
- **Recorder load.** Held leases can legitimately delay physical reclamation. The design can keep recording available through a durable asynchronous handoff and retry pending work as resources release. An additional load-shedding policy is an optional optimization. It is not necessary for purge correctness.

## 3. Risks and next action

External hard links can keep blocks allocated after catalog names disappear. Catalog already distinguishes known staging aliases and mutable-file link-count conflicts. Qualification should establish how those observations affect physical-retention reporting. Discovery or removal of links outside the catalog is a separate follow-up, with no evidence that it blocks deletion of ordinary catalog-owned buckets.

Revise the deletion state machine and verification table for P1-1 and P2-1 through P2-6, then return the patched `main` alpha draft for re-verdict.
