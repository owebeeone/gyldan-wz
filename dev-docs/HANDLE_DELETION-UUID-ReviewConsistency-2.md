# Main UUID handle deletion consistency re-review

**Verdict: GO** for the design and test strategy at `6a161b0e23c4f0f79f0db4c852aa88f8670c6068`, targeting `main` for a GyldanDB alpha. The whole-catalog exclusion closes the prior P2. The Gadren refusal diagnostic remains a nonblocking P3.

## Evidence and scope

I verified each HEAD at the start and end. All matched. I inspected the committed design, remediation plan, prior Consistency report, workspace release policy, and pinned source and requirements cited below. This review covers the root design and verification plan. Production members were reference-only. I made no edits and ran no builds or catalog commands.

| Repository | Start and end HEAD |
| --- | --- |
| Workspace | `6a161b0e23c4f0f79f0db4c852aa88f8670c6068` |
| Core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| Engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| Catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| Shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| Files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| Journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| Cowar | `c91a245ab1c7c369a2e920148cd3c658f522ef9f` |

## Closure table

| Prior finding | Verified disposition |
| --- | --- |
| P2, an archive includes an unchecked database with an unfinished purge | **Closed.** Design lines 86–90 bind capture to one managed catalog and every database in it. Shared takes exclusive catalog authority before inventory, checks each authoritative Main, and refuses pending deletion, unresolved structural intent, or uncertain state. A second database whose child journal was already unlinked now causes refusal before publication. |
| P2, database creation enters between the two inventories | **Closed.** Creation takes the shared side of the catalog authority before database and unit authority. An already admitted creator prevents exclusive acquisition. A later creator cannot publish through the archive’s publication point. |
| P2, a stale session releases its database-open hold while a seal survives | **Closed.** The retained task keeps shared catalog authority until its last action affecting captured storage. A seal can finish or keep capture busy even after the public session releases its hold. |
| Earlier P1-1, a readable purge authorization grants authority before durability | **Closed.** Line 64 explicitly requires normal writable Journal recovery and checkpoint protection for authorization beyond the protected end. The purger re-reads the protected marker and exact manifest under Main writer authority. A failed barrier leaves target names intact. |
| P3, Gadren refusal before retirement is hard to discover | **Open.** The remediation plan retains a recording-scoped diagnostic as a follow-up. |

## Contract checks

Cowar’s traversal and verification can use the existing archive format. Shared validates the same pinned directory Cowar will walk and rejects nested catalog roots and recognized members outside the validated inventory. Shared’s database-open and format leases use the database `-open.lock`. Cowar obtains byte zero on each unit’s distinct `-writer.lock`. Shared reads Main directly under capture exclusion, so it can validate without normal open or taking the unit writer locks Cowar needs. Hold the outer exclusion through publication, including Cowar’s final verification. [Design](HANDLE_DELETION_DESIGN.md) · [Catalog lock names](../gyldan-catalog/include/gyldan/catalog/names.h) · [Shared authority](../gyldan-shared/include/gyldan/shared/authority.h) · [Cowar unit locks](../gyldan-cowar/include/gyldan/cowar/gyldan_lock.h)

The current UUID fence still precedes target admission, including historical opens. A settled index miss follows birth-based discovery, preserving the distinction between an unknown UUID and missing storage for a known child. The added cold-replay case loads lifecycle state before following archived secondary-parent births. The converter retains completed logical deletion state and survivor coordinates while physical purge authority stays bound to the original catalog. [Design](HANDLE_DELETION_DESIGN.md) · [Journal requirements](../gyldan-journal/dev-docs/REQUIREMENTS.md) · [Remediation plan](HANDLE_DELETION-UUID-RemPlan.md)

## Remaining finding and qualification

**P3 — Gadren refusal visibility.** Line 74 preserves the outcome, but a refusal before retirement leaves the handle Active and produces no Shared deletion entry. After restart, the operator needs a recording-scoped reason to distinguish that refusal from a pending lease drain.

Implementation qualification should run the specified two-database, concurrent creation, stale seal, and source-independent restore cases, including a successful capture that exercises Cowar’s unit locks under Shared’s exclusion. Exercise both data-sync and end-slot failures during takeover and confirm that only the protected manifest permits namespace changes. No P0–P2 findings remain on this design revision.
