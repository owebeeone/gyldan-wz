# Online handle deletion consistency review

**Verdict: NO-GO** for the design targeting `main` for a GyldanDB alpha. One P2 blocks acceptance. The proposed Cowar exclusion does not cover everything the archive can contain. The redesigned purge authority closes the prior durability finding. The Gadren refusal diagnostic remains P3.

## Evidence and scope

I verified the following HEADs at the start and end. All matched. I read committed bytes of the deletion design, the prior consistency report, the workspace release and upgrade policies, and the referenced dependency contracts and source. I made no edits and ran no builds or catalog commands.

| Repository | Commit |
| --- | --- |
| Workspace | `a83998c1ce2402294f7c0a723e466dfcd83da5c4` |
| Core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| Engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| Catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| Shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| Files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| Journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| Cowar | `c91a245ab1c7c369a2e920148cd3c658f522ef9f` |

Gadren’s membership withdrawal leaves the expired child’s storage allocated. The operator requires permanent journal and data removal for the selected child while independent handles remain usable. Main’s write-once UUID marker supplies lasting refusal and status after removal. Notifications initiate drain. Per-handle leases establish when reclamation is safe. The operator selected coordinated Cowar backup and restore and placed deliberate symlinks outside the deletion contract. Scope is root design, test strategy, and review. Production members are reference-only. The first implementation covers a child with no surviving dependencies.

## Prior-finding closure

| Prior finding | Disposition at reviewed commit |
| --- | --- |
| P1-1 readable purge authority | **Closed.** Lines 62–68 require exact Main identity, writer authority, a successful durability barrier, and re-reading the protected marker and manifest before any mutation on takeover. Readable unconfirmed records can deny admission only. JRN-51–55 controls how a recovered prefix becomes protected. |
| P2-7 symlink referent | **Removed by operator scope.** Line 19 excludes deliberately created member symlinks from deletion. CAT-63 still describes ordinary open behavior. No deletion-specific symlink handling or test is required. |
| P2-8 stable partial copy with no recovery path | **Closed by the authorized support boundary.** Lines 80–88 keep unfinished operations in the original physical catalog and withdraw external folder copies as supported backups for the new format. Older supported conversion inputs remain covered. The new finding concerns making the supported Cowar route honor this boundary. |
| P3-2 Gadren refusal visibility | **Open.** Line 74 preserves and resolves the request durably. It leaves discovery of a pre-retirement refusal unspecified. |
| Earlier P2-1 through P2-6 and P3-1 | Their closures are retained in the frontier check, strict namespace barrier, survivor conversion, atomic Gadren handoff, Main-close serialization, management lookup, and narrow requirements exceptions. |

## Consistency checks

A Main marker can answer for a purged nested UUID with its journal and derived index absent. A Main index miss requires a settled control frontier and then ordinary birth-based discovery. SHR-64 and SHR-67 distinguish committed adoption from a prepared file header. A known active child with missing storage therefore still produces damage. Engine’s `child_by_id` checks the parent registry before admitting storage. Its evidence traversal queues children from that same registry. Lines 40–42 and 70 require the current UUID fence before target admission, including historical opens, and filter survivor evidence before storage access. The native replay adoption-only path provides a route to retain birth records and original coordinates without opening every born unit. Real surviving capture and merge dependencies still block purge. [Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md) · [Engine database](../gyldan-engine/include/gyldan/engine/database.h) · [Shared native open](../gyldan-shared/include/gyldan/shared/native_open.h)

## Findings

No P0 or P1 findings.

### P2 — A qualifying archive can include an unchecked pending deletion

**Invariant and location.** Lines 84–88 require the complete captured catalog to contain only absent or completed deletions. CAT-31 permits several databases in one folder. Cowar walks the directory tree and identifies members for per-unit writer locks. Its traversal and archive verification carry no lifecycle check.

**Counterexample and impact.** Select database A for a coordinated capture. In the same folder, database B has crashed after durably authorizing purge and unlinking its child journal, before recording completion. No process holds B’s writer locks. Shared checks and excludes A. An ordinary Cowar walk can include B’s remaining files and successfully verify the archive. Restore then contains B’s unfinished operation with no authority to finish it in that physical destination. Checking every database in an initial scan also leaves a gap if another database can appear before Cowar’s separate scan. Shared database creation takes authority keyed to the new database UUID.

**Required closure and test.** Bind captured membership to the checked databases through archive publication. Protect a whole-catalog inventory against database creation and other catalog mutations, or use an enforced database-scoped inventory that cannot admit unchecked files. Captured mutators also need exclusion. In particular, Shared can release a stale session’s database-open hold while a retained ordinary seal task still uses separate seal-job authority. Test a two-database catalog with interrupted purge, a new database arriving between the lifecycle check and Cowar inventory, and a retained seal in a captured database. Capture must either refuse or publish only a fully covered, stable archive. This closure requires no Cowar format change. [Catalog requirements](../gyldan-catalog/dev-docs/REQUIREMENTS.md) · [Cowar traversal](../gyldan-cowar/include/gyldan/cowar/archive.h) · [Shared creation](../gyldan-shared/include/gyldan/shared/database.h) · [Shared seal executor](../gyldan-shared/include/gyldan/shared/seal_executor.h)

### P3 — A pre-retirement refusal lacks an operator lookup

Under line 74, Gadren can withdraw a bucket and record Shared’s refusal on unqualified storage. The UUID stays Active, so Shared’s deletion management shows no operation. The operator cannot use that surface to distinguish continued allocation due to refusal from a lease drain. Expose the recording-scoped outcome and reason. Restart after refusal and verify the operator can retrieve it.

## Precommit gate

Close P2 and add its capture cases before accepting the design. Implementation qualification must exercise JRN-55 recovery where required to establish the protected prefix, the independent namespace barrier, journal-only Main replay, and the shipped-format conversion matrix with upgrade-required diagnostics. API spelling and native platform qualification remain implementation decisions.
