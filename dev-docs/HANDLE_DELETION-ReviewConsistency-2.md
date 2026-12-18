# ONLINE HANDLE DELETION — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/HANDLE_DELETION_DESIGN.md`, DRAFT at `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c`, targeting `main` for a GyldanDB alpha.  
**Baseline:** Round 1 reviewed `054924536d7c5cbbefb4dba58d00bd463371e72c`. The pinned source revisions are listed below.  
**Date:** 18 December 2026  
**Axis:** Consistency and operator surface. Independent, adversarial, read-only review. This report relies on its own evidence.

**Verdict: NO-GO** — One P1 and two P2 findings block the revised design. One P3 finding affects operator diagnostics. All seven original Consistency counterexamples are addressed at the design level.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Read the committed Main frontier under the admission gate. | Re-traced writer death after durable retirement and before Main publication. Lines 35–37 and 77 deny cached and fresh admission from the old derived view. Previously admitted unrelated work continues. | Resolved at design level |
| P2-2 | Qualify the strict namespace barrier before retirement and require it before completion. | Re-traced the Windows post-name route and interruption after removal. Lines 49, 55, and 83 refuse known unsupported routes while Active and leave completion pending after an unconfirmed barrier. Files exposes a qualified strict local NTFS route internally. | Resolved at design level |
| P2-3 | Convert completed tombstones. Refuse nonterminal conversion and finish on the original source. | Re-traced a deleted child with its birth still present and a partially purged original source with its journal gone. Lines 57, 67, and 84 preserve survivor coordinates, distinguish unexpected loss of an active journal, and prevent source physical authority from reaching the destination. The independently supported offline-copy path exposes a new counterexample in P2-8. | Resolved for the original cases |
| P2-4 | Record the opt-in intent atomically with membership withdrawal. | Re-traced loss of the directory transaction reply and process death before submission or after acceptance. Lines 61 and 82 make the exact intent recoverable with one identity. Logical-only expiry creates no deletion intent. | Resolved at design level |
| P2-5 | Serialize Main close with retirement and reject Main close while deletion is pending. | Re-traced an already closed Main and close during a lease drain. Under line 18, close wins before admission or returns busy while the operation can still finish. Ordinary model close remains terminal. | Resolved at design level |
| P2-6 | Discover and resume through surviving state. | Re-traced loss of the initiating process and the Gadren catalog link. Lines 25–29, 63, and 80 provide database-scoped lookup, stable resume, and a completed receipt without opening the target. | Resolved at design level |
| P3-1 | Identify the Shared exceptions and retain ordinary cleanup protections. | Re-traced routine cleanup with a framed journal and retained mapped resources. Lines 39, 51, and 69 now identify SHR-56, SHR-70, and SHR-72, preserve SHR-84 and JRN-6–7 outside the explicit purge, and pin the resources until release. | Resolved at design level |

## Changed-range analysis

The committed range adds the two round-1 reports and the remediation plan and revises the design. The draft adds a durable admission projection, Main close serialization, target-local resource drain, a strict platform preflight, Windows object disposition, POSIX quarantine, management discovery, lifecycle-aware conversion, and the atomic Gadren intent. The verification matrix follows those changes.

Three materially new architectural roots surfaced in the changed protocols. P1-1 concerns recovery adopting readable Main authority before it is durable, independently of the original post-durability admission race. P2-7 concerns a supported member-path shape that can make a verified purge act on a different object even in a quiescent catalog. P2-8 concerns the newly explicit original-physical-catalog restriction combined with refusal to convert pending work. P3-2 concerns the operator path for a Gadren request that fails before Shared records retirement.

## 0. Evidence base

I verified every HEAD with `git -C … rev-parse HEAD` before and after inspection. All matched. I read committed bytes using `git show`, compared the reviewed range using `git diff`, and numbered the cited passages for inspection. I made no edits and ran no builds, product commands, executable help, or destructive tests. The closure table records source and design retraces.

| Repository | Pinned revision |
| --- | --- |
| Workspace | `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c` |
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

The cold surface inspection covered Gadren `README.md:137–219`, Admin `README.md:39–103`, and Shared Python `docs/cli.md` and `docs/cli-reference.md:1–81,177–223`. I then inspected the pinned parser definitions in `src/gyldan_shared/cli.py:60–119,193–242` and `journal_upgrade.py:22–39`, the workspace upgrade design and release policy, and the source and requirements cited below. The review excludes Gadren working-tree changes.

## Problem, requirement provenance, and scope

The operator requested permanent deletion of a selected child handle and its journal so Gadren can reclaim expired bucket storage. Independent handles must remain available. Open clients must receive notice, drain in order, and hold per-handle access until their last relevant snapshot or mapping is released. Gadren currently withdraws folder membership and leaves the files allocated. Its documentation explicitly distinguishes logical expiry from disk reclamation. The on-disk compatibility policy requires a tested conversion path for each shipped journal format and a recognized older-format diagnostic that points to the separate tool. [Gadren README](../../grip-pyrolyze-wz/gadren/README.md) · [Workspace release policy](../AGENTS.md)

Scope is the workspace design, test strategy, and review on `main` for alpha. Product repositories and real catalogs are reference-only. First delivery covers a child with no surviving dependencies. Cascade, root deletion, and exact interface spelling remain deferred. Existing `DiskLock` modes, Shared's journal recovery barrier, the strict Files directory barrier, and the separate converter provide localized routes. The findings do not require broadening filesystem support or adding another service. The effect of external hard links on allocation reporting remains a separate follow-up identified by the remediation plan.

## 1. Findings

### [P1-1] Resume can act on a readable purge manifest whose durability has not been established

**Location and invariant.** Draft lines 24, 27, and 51–55. Shared must ensure the exact Main authorization will survive a crash before performing any irreversible target mutation. The initial path commits it. The restart path specifies verification of recorded locations and durable namespace state, with no equivalent prerequisite for stabilizing a recovered Main authorization.

**Counterexample.** Make retirement durable. Append all Main purge-authorization frames and stop the process before the data sync. A fresh JournalReader can read a complete transaction from buffered file contents. Its scan reads to a captured file length, and JRN-45 describes outcomes from the bytes read. SHR-49 explicitly distinguishes a readable commit from one that survived to the device and requires a barrier before applying recovered state. A resumer that uses the readable record and synchronizes the target namespace can therefore remove the target journal before Main's authorization is durable. If host failure then loses Main's unsynced tail, recovery sees Retiring and a missing journal. The revised state machine regards that combination as damage.

**Required correction and closure test.** Require Shared to stabilize the exact accepted Main authorization under writable Main authority before the first move or unlink on takeover. Use the existing SHR-49 recovery route where applicable. A read-only observation can fence access or show uncertainty. It cannot grant purge authority. Inject failure after manifest append but before the first sync and again around end-slot sync. Exercise both a process restart that still reads the bytes and a durable-image restart that omits them. A failed authorization barrier must leave target names intact. Retry may mutate only after the authorization has been stabilized. [Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md) · [Journal requirements](../gyldan-journal/dev-docs/REQUIREMENTS.md)

### [P2-7] The POSIX route can verify the referent and remove only a symbolic link

**Location and invariant.** Draft lines 49–55 and 81. Shared must authorize physical removal while the target is still Active, and Files must verify the directory entry the removal actually affects. Catalog CAT-63 permits pre-existing symbolic member paths. POSIX `openat` and `fstat` in `platform/posix/native.inc:333–350` verify the referent. Native removal at lines 409–416 unlinks the entry.

**Counterexample.** Put a valid child's journal at another location on the same volume and use an absolute symbolic link at the catalog member name. Open the catalog normally, then attempt deletion with no competing process or namespace changes. The ordinary identity check sees the correct journal. Moving the symbolic link into quarantine leaves its absolute referent unchanged, so repeating the ordinary open sees the same identity and header. Unlink and the namespace barrier remove the link. Both recorded names are gone, yet the actual journal remains allocated.

**Required correction and closure test.** Define the stricter authority for purge entries. A bounded route requires direct regular entries and a no-follow check before retirement, then rechecks the entry identity within protected mutation. Preserve ordinary CAT-63 open behavior and refuse physical retention by name for unsupported member routes. Qualify the analogous Windows reparse-entry case. Use an existing absolute member link, verify ordinary open still works, then require the new physical-retention refusal to leave the child Active and the journal intact. This fixture requires no concurrent external edit. [Catalog requirements](../gyldan-catalog/dev-docs/REQUIREMENTS.md) · [POSIX Files binding](../gyldan-files/platform/posix/native.inc)

### [P2-8] A complete stable offline copy can have no usable recovery or conversion path

**Location and invariant.** Draft lines 51, 55, and 65–67. Catalog CAT-34 and CAT-62 recognize copied catalogs as separate runtime instances with matching logical UUIDs. Shared Python documents `--offline-copy` for a complete stable journal copy. The upgrader and Shared must define how that supported route interacts with physical authority.

**Counterexample.** Interrupt an original catalog after it has durably authorized purge and unlinked the target journal, but before completion. With the original closed, take a stable offline copy of every extant journal or make a complete physical folder copy. The copy retains Main's pending record and survivor history. Each original file identity remains authoritative only in the original catalog. Now make the original unavailable. A converter reading the copy must direct the operator to finish the purge in its source, but the selected source is the copy and cannot execute that authorization. A fresh catalog containing every journal that existed at capture has no documented way to complete or convert.

**Required correction and closure test.** Specify a supported recovery or conversion behavior for complete offline copies across the pending states without granting them authority over the original namespace. If the release instead restricts when usable copies may be captured, seek an explicit decision on that compatibility boundary and state how operators check it before capture. The current release policy and copy contract provide no such restriction. Exercise copies made in Retiring, before the first unlink in Purging, and after target journal removal. Verify the selected behavior with the original unavailable and prove the copy can never act on the original manifest. [Catalog requirements](../gyldan-catalog/dev-docs/REQUIREMENTS.md) · [Shared Python CLI reference](../gyldan-shared-py/docs/cli-reference.md) · [Upgrade design](JOURNAL_FORMAT_UPGRADE_DESIGN.md)

### [P3-2] Gadren has no stated operator surface for a pre-retirement refusal

**Location and invariant.** Draft lines 27–29 and 61. Gadren's background retention path owns the result when Shared refuses before recording retirement. An operator who opted in needs to distinguish bytes waiting on a client from bytes that will remain until the refusal is addressed.

**Counterexample.** Enable physical retention on unqualified storage. Gadren withdraws membership and can record the terminal refusal internally. Shared leaves the child Active, so its pending and completed deletion discovery has no operation to show. Gadren's existing `sessions --usage` documents logical estimates and aggregate bytes. Continued allocation gives the operator no actionable explanation through the stated surfaces.

**Required correction and closure test.** Give the retention surface a discoverable recording-scoped outcome that reports pre-retirement refusal and its reason. Keep exact presentation open. Restart after the refusal and verify the operator can find why that bucket still occupies disk and tell it apart from a pending drain. [Gadren README](../../grip-pyrolyze-wz/gadren/README.md)

## Surface

The existing CLI selects a database and defaults model commands to `main`. Its `info` command opens the selected handle. The revised explicit database and child UUID requirement prevents implicit Main from becoming the destructive target. The new database-scoped status and resume path also avoids using `info` on a fenced handle. Admin's read-only Handles tool can show status and direct clients to detach without acquiring writable authority.

Gadren documents age and size limits as optional, per recording, and off by default. The revised design preserves logical expiry as the default and requires a separate physical opt-in. In the first-day walkthrough, expiry withdraws the old bucket, an opted-in busy purge remains visible through database management, and a restarted operator can resume it and discover completion. The walkthrough needs the missing background refusal result in P3-2. The irreversible boundary and the absence of an undo after retirement are specified. [Shared Python CLI reference](../gyldan-shared-py/docs/cli-reference.md) · [Admin README](../gyldan-admin/README.md) · [Gadren README](../../grip-pyrolyze-wz/gadren/README.md)

## 2. Invariant analysis

- Both ordinary access modes reach `verify_journal_header` before mapping via `shared/database.h:229–241`. A new application encoding at first publication provides a supported old-reader exclusion point. The qualification case correctly requires usable derived files so a missing working copy cannot mask the actual refusal. [Shared native open entry point](../gyldan-shared/include/gyldan/shared/database.h)
- Files provides shared and exclusive byte-range holds and keeps POSIX descriptors for the lifetime of the hold. The revised design assigns lease ownership to the last provider resource owner and preserves Mapped's existing captured-backing guarantees. A cancelled client wrapper or idle cached entry alone cannot authorize purge. [Files lock design](../gyldan-files/dev-docs/DESIGN.md) · [Mapped handoff](../gyldan-mapped/dev-docs/SHARED_HANDOFF.md)
- A completed tombstone and an unexpectedly missing active journal have distinct recovery meanings. Keeping archived births and version coordinates while projecting surviving units addresses the ordinary traversal and converter seam. Surviving capture or merge dependencies still block retirement. [Deletion design](HANDLE_DELETION_DESIGN.md) · [Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md)

## 3. Risks and next action

Revise the `main` alpha design and verification matrix to require durable recovered authority before removal, define identity-safe treatment of linked member entries, and resolve the pending-copy contract. Add the Gadren refusal outcome to the operator walkthrough. Qualify the durability cases against separate journal and namespace failure images. A process kill alone leaves cached bytes available and cannot establish which changes survive host failure.
