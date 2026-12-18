# Online handle deletion — Safety review

**NO-GO for `main`, GyldanDB alpha.** Cowar can include a database whose deletion state Shared never validated. I pre-commit to GO once the design binds every captured database to the locked and validated set and adds the acceptance case below. The two previous Safety blockers are resolved at the design level.

## Scope and evidence

The operator requires permanent child deletion, including its journal, with unrelated handles available. A write-once marker in Main must fence opens and distinguish deleted from unknown UUIDs. Notifications request orderly release. Exclusive per-handle access authorizes reclamation. Cowar is the sole supported backup and restore route. The review covers the root design and test strategy. Production repositories and catalogs were reference-only.

I read committed blobs, including `AGENTS.md`, `AGENTS_GWZ.md`, `dev-docs/HANDLE_DELETION_DESIGN.md`, `dev-docs/HANDLE_DELETION-ReviewSafety-2.md`, and the journal upgrade design. The pinned evidence included CORE-23/27/107, Engine birth and merge in `database.h`, Catalog multi-database layout, Shared authority, outcome and native replay paths, Files lock and strict-barrier contracts, Mapped retained views, Journal writer recovery and Cowar capture. HEAD matched the following tuple at both start and end. No writes, builds, or catalog operations were performed.

| Repository | Start and end HEAD |
| --- | --- |
| Workspace | `a83998c1ce2402294f7c0a723e466dfcd83da5c4` |
| gyldan-core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| gyldan-engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| gyldan-catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| gyldan-shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| gyldan-files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| gyldan-mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| gyldan-journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| gyldan-cowar | `c91a245ab1c7c369a2e920148cd3c658f522ef9f` |

## Prior findings

| Finding | Closure on the committed design |
| --- | --- |
| R2 P1-1 — Readable purge authorization | **Resolved.** At takeover, Main’s writer authority and exact physical journal bind the marker and manifest to the protected prefix before any relocation, guard change or unlink. Failed stabilization, missing evidence or mismatch leaves the files intact. Admission can conservatively refuse a readable marker before confirmation. Draft lines 40, 64–68. |
| R2 P2-1 — Late recoverable reverse dependency | **Resolved.** Before dormant S can append a birth capturing T, Main durably records the exact attempt. After the crash, retirement sees that intent even while S’s birth remains outside its protected prefix. Clearing it requires durable committed evidence visible to retirement or proof the exact attempt can never commit. The invariant covers Main as publisher and merge captures. Draft lines 52–58. |
| Earlier file identity, namespace durability, survivor traversal, draining, conversion and Gadren handoff | **Closure retained.** The design preserves object identity checks, strict namespace barriers, lifecycle-aware survival, last-owner leases, source-native completion and the durable application handoff. |

## Findings

### P2-1 — Cowar can publish a catalog containing an unchecked deletion

**Invariant and location.** Every database represented by a supported archive must have settled deletion state under exclusion that lasts through archive publication. Draft lines 14 and 82–88 acquire database-open and format authority for selected databases. Catalog permits several databases in one directory. Cowar captures a directory tree and applies per-unit writer locks, with no deletion-state admission check. See Catalog `dev-docs/REQUIREMENTS.md:563` and Cowar `README.md:12,97`.

**Sequence and impact.** Put A and B in one catalog folder. Put B’s child into Purging, durably remove its journal, then kill the purger before completion. Select A for coordinated capture. A passes validation. B has no active writer or changing directory entries. Cowar can acquire the available writer locks and publish an archive containing B’s unfinished purge. The restore rules preserve physical authority in the original catalog, so the restored B has an unfinished deletion whose authorized cleanup belongs to the source. This violates the capture requirement even with a clean archive verification and zero concurrent writes.

**Closure and test.** Require the archive’s included database set to equal the set Shared excludes and validates. A full-directory route can freeze catalog membership and validate every included database. A subset route can constrain Cowar input to the validated inventory and refuse any uncaptured membership change that would alter its inclusion set. Existing Cowar exclusions provide a candidate subset mechanism. No Cowar redesign is a prerequisite. Exercise A and B with B stable in Retiring and in Purging after journal removal, then race a new database’s publication with capture. Verify refusal before publishing a full archive or prove the subset contains only A.

### P3 — Add fault cuts to implementation qualification

- **Attempt resolution and early replay, lines 54–58 and 70.** Existing Shared `outcome.h:84–122` treats a missing attempt as unknown. Journal `writer.h:117–166,642–703` has distinct preparation and torn-slot repair paths. Test same-journal Main plus dormant non-Main publishers. Interrupt after registration, during journal preparation, with complete unprotected commit bytes, and after committed resolution. Verify that an old publisher cannot resume after a resolver closes its absent attempt and that an absent or mismatched registration fails before recovery protects or applies the structural outcome. Include a prepared two-journal birth that never adopts and a Cowar restore carrying an unresolved structural intent. Resolution on the restore must verify the restored publishing journal or the capture must refuse that state.
- **Cold survivor traversal, lines 70 and 80.** Shared `native_replay_plan.h:349–425` follows birth captures during discovery. Delete a child that captured a secondary parent, then delete that parent after its last surviving dependency disappears. With derived files absent, establish lifecycle state before dependency discovery follows the archived birth. Verify preserved birth coordinates, normal survivor operations, and a named error for missing live storage.
- **Takeover and exclusivity, lines 58–68.** Exercise purger and structural publisher lock contention, plus a failed Main journal barrier followed by recovery on the original catalog. Prove the retry can use journal protection to advance a valid authorization beyond an old end slot and then take the exact manifest from the protected prefix. A conflicting writer must release short authorities and retry. Keep an independent handle live throughout.

No open P0 or P1 findings. The P3 cases qualify the proposed invariants during implementation. Platform barriers and final native resource ownership also remain implementation acceptance evidence.
