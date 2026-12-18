# Online handle deletion — Final Safety re-review

**GO for the design and test strategy on `main`, GyldanDB alpha.** The revised design closes the legacy-creator race at final publication and keeps the Cowar helper from releasing the coordinator’s locks or publishing after the coordinator dies. No open Safety blockers remain.

## Scope and evidence

The operator requires permanent deletion of a selected child and its journal, a write-once UUID marker in Main, and orderly client drain under per-handle leases while independent handles remain available. Cowar is the sole supported backup and restore route for the deletion-enabled format. This review covers the root design and test strategy. Production repositories and catalogs were reference-only.

I read the committed workspace instructions, `dev-docs/HANDLE_DELETION_DESIGN.md`, `dev-docs/HANDLE_DELETION-UUID-RemPlan-2.md`, and the preceding Safety report. I checked the pinned Shared create and authority paths, Catalog lock names, Files lock lifetime and no-replace publication, Journal recovery, and Cowar traversal, reader and CLI staging. Start and end HEADs matched. I made no writes and ran no builds or catalog operations.

| Repository | Start and end HEAD |
| --- | --- |
| Workspace | `41e39a8c4ba8ff13764f08e54eef4d3c80325ee1` |
| gyldan-core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| gyldan-engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| gyldan-catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| gyldan-shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| gyldan-files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| gyldan-mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| gyldan-journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| gyldan-cowar | `c91a245ab1c7c369a2e920148cd3c658f522ef9f` |

## Closure

| Prior finding | Resolution |
| --- | --- |
| P2 — Legacy creation between preflight and Cowar traversal | **Closed.** The legacy runtime can still create C using its fresh database and root writer locks. If Cowar captures C, Shared detects the extra path or member identity in the verified private archive and refuses final publication. A legacy database present at preflight also causes a named refusal. The acceptance cases cover both creator generations. Shared `database.h:138–178`, Cowar `archive.h:161–210,545–570`, draft lines 86–92 and 113. |
| Earlier P2 — Existing second database with an interrupted purge | **Closure retained.** Exclusive catalog authority precedes discovery. Shared validates every database and refuses pending purge even after its target journal is gone. A retained seal carries shared authority through its last mutation. Draft lines 86–90 and 113. |
| POSIX lock lifetime and coordinator death | **Covered.** Cowar’s separate process can close its own source descriptors without dropping the coordinator’s process-owned locks. Its only destination is private staging outside the source tree. A surviving helper can finish only that private archive. The coordinator alone can publish the verified archive at a new name while it holds the exclusions. Files `dev-docs/DESIGN.md:250–258,358–370`, Cowar `src/cli.h:184–218`, draft lines 92 and 113. |
| Readable purge authorization and late recoverable dependencies | **Closure retained.** Writable recovery protects Main’s exact authorization before mutation. Durable exact-attempt intents fence publication and recovery until the outcome is resolved. Draft lines 52–68 and 106–109. |

The existing Cowar reader exposes manifest paths and verified payload units, sufficient to compare captured Gyldan header identities with the pinned inventory. Implementation acceptance still needs to run the specified race, coordinator-death, lease and platform fault cases.
