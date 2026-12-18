# Online handle deletion — Safety re-review

**NO-GO for `main`, GyldanDB alpha.** The revision closes the original two-database race for cooperating runtimes. A legacy runtime can still add a database after Shared validates the catalog and before Cowar inventories it. I pre-commit to GO once qualified capture verifies that the archive contains exactly the validated Gyldan members before publishing it, or establishes an enforceable directory-wide exclusion against legacy creation.

## Scope and evidence

The operator requires permanent child deletion, including its journal, while independent handles remain live. A write-once Main marker fences opens and distinguishes deleted from unknown UUIDs. Clients receive notice and drain under per-handle access leases. Cowar is the sole supported backup and restore route. This review covers the root design and test strategy. Production repositories and real catalogs were reference-only.

I read committed `AGENTS.md`, `AGENTS_GWZ.md`, `dev-docs/HANDLE_DELETION_DESIGN.md`, `dev-docs/HANDLE_DELETION-UUID-RemPlan.md`, and the prior Safety report. I checked the pinned Shared creation, authority, sealing and replay paths, Catalog names and membership, Files POSIX locks, Journal checkpoint protection, and Cowar traversal and publication. HEAD matched this tuple at both start and end. I made no writes and ran no builds or catalog operations.

| Repository | Start and end HEAD |
| --- | --- |
| Workspace | `6a161b0e23c4f0f79f0db4c852aa88f8670c6068` |
| gyldan-core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| gyldan-engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| gyldan-catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| gyldan-shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| gyldan-files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| gyldan-mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| gyldan-journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| gyldan-cowar | `c91a245ab1c7c369a2e920148cd3c658f522ef9f` |

## Prior findings

| Finding | Closure on the revised draft |
| --- | --- |
| UUID Safety P2-1 — Unchecked second database | **Original sequence closed.** Capture has no selector. It acquires exclusive directory authority before inventory, takes open and format exclusion for every discovered database, and refuses B’s interrupted purge even after B’s journal is removed. Creating a database with the current runtime requires the shared side before it can publish. The mixed-version case below remains open. Draft lines 86–90, 111. |
| UUID Safety P3 — Retained work, intent and replay cuts | **Covered in the test strategy.** Shared authority follows retained work through its last mutation, including a seal after session close. Capture refuses unresolved structural intents. Main and non-Main crash cuts, mismatched intent rejection, and cold replay after secondary-parent deletion are included. Draft lines 88–90, 104, 111. |
| Earlier R2 P1-1 and P2-1 — Readable purge authority and late dependencies | **Closure retained.** An authorization beyond the protected end now requires writable recovery and checkpoint protection before use. Journal `writer.h:117–166,642–703` supplies the ordered frame rewrite and sync, then slot write and sync. Missing or mismatched proof still fences mutation. The durable exact-attempt intent continues to protect a late-adoptable birth or merge. Draft lines 52–68, 107. |

## Finding

### P2 — Legacy creation can change the inventory between Shared validation and Cowar capture

**Invariant and location.** Every archived database must be covered by the coordinator’s exclusions and lifecycle validation. Draft lines 78 and 86–90 rely on incompatible Main headers and a new shared catalog authority. The header check excludes legacy opens of an upgraded database. The legacy create path can publish a different database without opening any upgraded Main.

**Sequence and impact.** Shared takes the new catalog lock and validates A. Before Cowar enumerates the directory, the pinned legacy runtime creates C with a fresh stem and UUID, then closes it. Shared `database.h:138–178` takes only the new database’s open and root writer authorities, creates its files, and selects it by UUID. C never contends on A’s locks or examines A’s record encoding. Cowar `archive.h:545–570` snapshots the children when its own walk begins. It can observe a stable A+C directory, obtain C’s writer lock, and verify an archive that includes unchecked legacy storage. The revised draft requires refusal for unexpected members, but the specified check happens before Cowar sees C. The new-writer race test cannot reproduce this gap.

**Closure and test.** Verify the actual captured Gyldan inventory against the pinned validated inventory before final publication, or provide an enforceable creation exclusion that covers legacy runtimes. Cowar can write to private staging using its existing interface. The coordinator can verify membership and publish while it still owns the exclusions. Pause after validation, create and close C with the pinned legacy runtime, then resume Cowar. Require refusal with no published archive. Repeat with an interrupted legacy creation.

## Implementation qualification

The lock hierarchy has a viable route. Shared holds catalog, database-open and format authorities. Cowar takes distinct unit writer locks. A same-process Cowar call on POSIX can close its own ordinary descriptor for an `.open.lock` file and drop Shared’s process-owned lock on that inode. Cowar scans operational files, and Files preserves these locks only for descriptors managed by its registry. A separate Cowar process writing to private staging avoids that descriptor interaction. Coordinator-only final publication also prevents a helper from publishing a qualified archive after the coordinator dies. Exercise both contention through final publication and coordinator death while the helper is active. See Cowar `gyldan_lock.h:62–90`, `src/cli.h:184–218`, and Files `dev-docs/DESIGN.md:358–370`.

No open P0 or P1 findings. The P2 concerns capture membership across versions. The remaining lease and platform checks belong to implementation acceptance.
