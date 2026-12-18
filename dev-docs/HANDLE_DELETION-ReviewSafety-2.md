# HANDLE_DELETION_DESIGN — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/HANDLE_DELETION_DESIGN.md`, DRAFT, at workspace commit `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c`. Target `main` for a GyldanDB alpha.  
**Baseline:** Round 1 reviewed `054924536d7c5cbbefb4dba58d00bd463371e72c`. The complete round 2 tuple is recorded below.  
**Date:** 2026-12-18 UTC.  
**Axis:** Safety. Independent, adversarial, read-only review of irreversible steps, restart, concurrent access, and mixed-version behavior. The parallel review played no part in this verdict.

**Verdict: NO-GO.** One P1 and one P2 block. I pre-commit to GO on a revision that resolves R2 P1-1 and R2 P2-1 as specified.

## Prior-finding closure table

A replacement reviewer retraced each original round 1 Safety counterexample against the revised design. Closure here is at the design level.

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P1-1 | Bind Windows disposition to the verified file handle. Protect POSIX quarantine with a namespace gate and revalidate after moving. | With the original name substituted after inspection, Windows checks the object actually opened for disposition before changing its guard. On POSIX, the gate excludes a cooperating publisher. A substitute that reaches quarantine fails validation before unlink. An occupied restore name or an original at an unrecorded path leaves the file preserved and the purge refused. Restart checks both recorded locations. Draft lines 51–55 and 81. | Resolved |
| P2-1 | Preflight the supported removal route and the strict directory barrier while the target is Active. | The original Windows post-name sync result cannot authorize completion. An unsupported route refuses before retirement. Failure of a qualified barrier after unlink leaves the operation pending across restart. Draft lines 49, 55, and 83. | Resolved |
| P2-2 | Complete pending deletion in the source before conversion and transfer only completed logical tombstones. | A source that lost the target journal after purge authorization has a defined source-native discovery and retry path. The converter names the pending operation and refuses before destination publication. After source completion, conversion preserves the tombstone and survivor coordinates. The copied source manifest has no executable authority in the destination. Draft lines 29, 55–57, and 65–67. | Resolved |
| P2-3 | Apply a lifecycle-aware survivor projection to replay, traversal, and evidence collection. | The original live migration scan from sibling S omits the retired T from ordinary storage traversal, while replay keeps T’s birth coordinates and follows real survivor dependencies. A missing journal for an Active child still produces a storage diagnostic. Draft lines 57 and 78. | Resolved |
| P2-4 | Drain target-specific executor work and evict idle target cache owners. | In the original persistent seal failure, T’s queued retry can be discarded once its journal outcome is established. A running native task keeps its lease until file access ends. The strong registry entry is evicted and the executor remains available to S. Draft lines 39–43 and 76. | Resolved |
| P2-5 | Atomically persist the opt-in handoff with folder withdrawal and recover it idempotently. | A lost directory commit reply or a crash before submission leaves the exact pending intent alongside the replacement membership. A crash after native acceptance permits lookup and retry under the original request identity. The opt-out case produces no deletion intent. Draft lines 61 and 82. | Resolved |
| P2-6 | Read Main’s verified committed frontier under the admission gate and refuse while retirement is unresolved. | The original crash after durable retirement and before derived publication now fences warm readers and dependency publishers. The earlier interruption case remains open. The draft does not establish how the authority check distinguishes a recoverable journal tail from a durable lifecycle transition. Draft lines 27, 35–37, and 77. | Partially resolved. See R2 P1-1. |

## Changed-range analysis

The range from `054924536d7c5cbbefb4dba58d00bd463371e72c` to `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c` changes the draft and adds the two round 1 reports and the remediation plan. The draft changes follow the listed dispositions, including terminal Main close, management discovery, authoritative admission, platform qualification before retirement, the POSIX quarantine route, lifecycle-aware replay and conversion, and Gadren’s durable handoff. I found no changed component outside the design-and-review scope.

R2 P1-1 extends the unresolved journal evidence boundary from round 1 P2-6 to retry of an irreversible purge authorization. **R2 P2-1 is a materially new architectural root.** It concerns the reverse dependency proof across independently recovered surviving journals. Proving Main’s retirement record durable does not prove that an earlier interrupted publication in a survivor cannot still add a dependency.

## 0. Evidence base

I checked every HEAD at the beginning and end. Both checks matched. I read committed blobs using `git -C … show <sha>:<path>`, numbered extracts with `nl`, and compared the versions using `git -C . diff <round-1-sha> <round-2-sha> -- dev-docs/HANDLE_DELETION_DESIGN.md`. I ran no build, test, or storage operation and made no changes.

| Repository | Verified HEAD |
| --- | --- |
| Workspace | `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c` |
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

I read the two committed drafts, both round 1 reports, the remediation plan, workspace `AGENTS.md` and `AGENTS_GWZ.md`, the review-loop instructions and template, and workspace `dev-docs/JOURNAL_FORMAT_UPGRADE_DESIGN.md` lines 5–59. The source checks used these committed references.

- Journal `dev-docs/REQUIREMENTS.md` lines 159–181 and 264–298, `include/gyldan/journal/reader.h` lines 169–180, 275–292, and 368–448, and `include/gyldan/journal/writer.h` lines 24–38, 117–166, 392–419, and 640–704.
- Shared `dev-docs/REQUIREMENTS.md` lines 285–350, 486–490, 544–559, and 609–671. Under `include/gyldan/shared/`, I checked `outcome.h` lines 80–123 and 153–201, `native_replay_plan.h` lines 162–204 and 334–428, `native_factory.h` lines 81–119 and 194–251, `seal_executor.h` lines 40–187 and 213–249, `database.h` lines 229–241, and `unit_files.h` lines 20–59.
- Files `dev-docs/DESIGN.md` lines 337–380 and 839–862, `platform/posix/native.inc` lines 409–416, and `platform/windows/native_operations.cpp` lines 328–374 and 428–509. Catalog `dev-docs/DESIGN.md` lines 242–276 and Mapped `dev-docs/SHARED_HANDOFF.md` lines 104–125.
- Engine `include/gyldan/engine/database.h` lines 573–607, 2540–2602, and 4150–4273. Shared Python `native/journal_upgrade.cpp` lines 470–510, 546–589, and 627–757. Gadren `src/gadren/directory.py` lines 65–77 and 210–273, and `src/gadren/recorder.py` lines 175–217.

## Problem, requirement provenance, and scope

The operator asked for permanent child-handle deletion, including the journal, so Gadren can reclaim expired recording buckets while independent handles remain available. Clients must receive notice and drain in order. The per-handle lease must cover the last native snapshot or mapping. Gadren’s current folder transaction removes expired memberships and its restart inventory reads the memberships that remain. That explains both the physical-retention gap and the need for an atomic deletion handoff.

The authorized changes are the `main` alpha design, test strategy, and review. The production repositories and real catalogs are reference-only. Cascade and root deletion, final command and API spelling, and the unrelated Gadren working-tree changes are outside this review. The explicit request authorizes proposing the narrow exception to Shared’s journal preservation rule. Workspace `AGENTS.md` lines 9–15 still requires conversion of every shipped journal format.

Existing `DiskLock` supports shared and exclusive holders. Files has a strict qualified local NTFS directory operation, and the current root-journal validation can exclude older runtimes from the upgraded destination. Journal already distinguishes read-only observations from authority-bound replay and tail protection. These are concrete reuse points. Neither finding requires a new lock service, a new journal implementation, or recovery of every journal in the database before unrelated work can continue. The two requirements are that Shared establish durable purge authority and that its negative dependency check account for earlier publications that recovery may still commit.

The round 1 observation about external hard links remains a reporting follow-up. Catalog accounts for recognized staging aliases and diagnoses conflicting mutable-file names. A link outside the catalog can retain allocated blocks after catalog names are removed. A later storage-reporting proposal can document or qualify that case. There is no evidence that it blocks deletion of ordinary catalog-owned recording buckets.

## 1. Findings

### [R2 P1-1] Readable lifecycle evidence can authorize an irreversible purge before its journal record is durable

**Location and invariant.** Draft lines 27, 35–37, and 49–55. Shared owns the promotion of journal evidence into deletion authority. No rename, guard mutation, or unlink can proceed on retry unless the exact authorization and inventory are durable in the original Main journal. The same evidence distinction governs whether a retirement is established or unresolved for admission. JRN-31–35 and JRN-55 establish the relevant durability and recovery rules.

**Counterexample.** T is durably Retiring. The purger holds exclusive access and appends the complete purge-authorization commit frame on Main. Kill the writer between the append and the first data sync. The process locks release, and a retry in the same boot can still read the complete bytes. Journal’s scanner can report such a frame as committed beyond the older protected checkpoint. Shared’s existing read-only outcome lookup returns a committed result from that scan without a durability step. The draft requires a verified frontier and resolution from the surviving journal, but gives no rule that prevents using that committed result as the retry receipt. If retry accepts it, unlinks T’s journal, and synchronizes the directory, a subsequent power loss can preserve the unlink and lose the authorization. The durable state then says Retiring with a missing required journal, a case the draft expressly treats as damage.

**Correction and closure.** Define the evidence categories for durable lifecycle state and unresolved or recoverable tail bytes. A read-only observation of a possible retirement can deny affected admission. Before authorizing mutation, a writable resumer must establish durability under Main authority using the existing recovery and protection ordering, or keep the operation pending. State this for retirement, authorization, and completion. In a fault fixture, expose complete commit bytes to a second process before the data sync and fail or interrupt each protection stage. Verify that no name or guard changes before durable authorization, then discard unsynchronized journal writes and restart. Also rerun the durable-before-derived admission case to ensure the stronger rule still sees a genuinely committed fence.

### [R2 P2-1] An interrupted survivor publication can escape the pre-retirement dependency check

**Location and invariant.** Draft lines 35–37, 47, and 51. Shared and Engine own the eligibility check. Before a forward-only retirement commits, they must rule out any previously admitted survivor publication that recovery could still make authoritative and that would require T’s history. Holding T’s gate through a commit call only orders the live attempt. The unresolved suffix belongs to the survivor’s journal after the process exits.

**Counterexample.** Active S owns a new child C whose secondary parent is T at a nonzero revision. Engine can commit C’s prepared storage before committing the birth and its capture in S’s journal. The writer exits after appending the birth’s full commit frame and before journal protection. It releases the gates and writer authority. A retirement checker can read S through its last confirmed durable boundary and find no T dependency. The draft says to inspect committed history and fail closed on an unclassified dependency, but it does not require looking for a possible dependency beyond that boundary before accepting a negative result. Retirement can now commit on Main. Ordinary writable recovery of S can discover and protect the complete birth record after the gate has closed. If the final purge check sees C, T is permanently Retiring and cannot be reclaimed. If the purge check uses the same negative cutoff before S recovers, the operation can remove required history and make C fail replay.

**Correction and closure.** Under the retirement exclusion, include potentially recoverable publications in the negative dependency proof. A bounded approach is to inspect candidate tails using existing journal recovery evidence and leave T Active when a candidate can still establish a dependency or cannot be classified. Resolve the candidate through the ordinary owner recovery path before retrying eligibility. This requirement applies to relevant pending publications, with no database-wide drain prerequisite. In a fixture, interrupt a cross-journal birth with a T capture at the commit-frame and slot stages, then race retirement and S recovery. For a recoverable dependency, T must remain Active and C must replay. Retirement can proceed once evidence establishes that the interrupted publication cannot establish a dependency. Keep independent U usable throughout.

## 2. Invariant analysis

- **The namespace design closes the original wrong-file race within its stated contract.** Windows disposition is bound to the verified handle before changing its guard. On POSIX, the pinned directories, publisher gate, no-replace move, and identity check in protected quarantine close the name-based verification gap. An unexpected identity leaves the operation pending. Files documents native no-replace support on Linux and macOS and an existing strict local NTFS directory route. Qualification still needs to exercise purge on each enabled profile, including the barrier for both directories when a move changes two directories.
- **Leases protect delayed and indirect owners.** Existing Files locking accounts for same-process sessions and POSIX fork cleanup. The draft attaches ownership to the final native resource and reaches idle registry entries and executor tasks. This covers a snapshot that lazily maps a segment after its wrapper closes. A missing notification can delay reclamation while a process still holds a lease.
- **The converter and lifecycle projection address intentional absence.** The revised design distinguishes an Active child’s missing journal, an authorized partial purge in the source, and a completed logical tombstone. Archived births preserve historical coordinates. Live enumeration does not fetch intentionally deleted storage, and replay still requires the coordinates actually used by survivors. The older-runtime exclusion has an existing enforcement point at root-journal header validation for both open modes.
- **The handoff survives the application’s existing uncertain-publication path.** The pending request and exact opt-in identity commit with membership withdrawal. Gadren can reconcile a lost reply from durable membership and intent while retaining the replacement bucket’s independent baseline. Management discovery through the surviving catalog covers a deleted bucket whose original link is gone.

## 3. Risks and next action

Platform qualification and the per-owner lease trace remain future implementation evidence. A process kill tests recovery interleavings. The two journal findings also need a fixture that distinguishes bytes visible in the current boot from bytes that survive a storage restart.

Keep the design on `main` for alpha and return the merged review to the lane owner for disposition of the two open findings under the review-loop cap.
