# Main UUID handle deletion consistency re-review

**Verdict: GO** for the root design and test strategy targeting `main` for a GyldanDB alpha. The staged Cowar check closes the legacy-creation race. No P0–P2 findings remain. The Gadren refusal diagnostic remains a nonblocking P3.

## Evidence and scope

I inspected the committed deletion design, the second remediation plan, the release and upgrade policies, and the pinned dependency source. I verified the following HEADs at the start and end. All matched. Production repositories were reference-only. I made no edits and ran no builds or catalog operations.

| Repository | Start and end HEAD |
| --- | --- |
| Workspace | `41e39a8c4ba8ff13764f08e54eef4d3c80325ee1` |
| Core | `7048277334eb6fb83f197a376ee876f1f2b91708` |
| Engine | `10fb7acc9f5bc063c43320c53f65cb23c3452909` |
| Catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| Shared | `c88e2087101e8519a7f6722e943a65e98f84e35f` |
| Files | `65e76a04bb00b8a5880f339c1198f052dd85eac0` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| Journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| Cowar | `c91a245ab1c7c369a2e920148cd3c658f522ef9f` |

## Closure table

| Finding | Verified disposition |
| --- | --- |
| Legacy creation bypasses the new catalog gate | **Closed.** Shared’s existing creation path can add a fresh database UUID without opening an existing Main. Lines 86–92 now require Shared to compare the actual staged archive’s paths and Gyldan member identities with the pinned inventory. A late legacy member included by Cowar prevents final publication. A legacy database already present at preflight is identified in the refusal. |
| Helper outlives coordinator or releases its POSIX locks | **Closed.** The helper receives only a private staging destination outside the source tree and on the publication volume. Shared owns the exclusions and publishes the final name after validation. Closing the helper’s descriptors does not release the coordinator’s process-owned locks. |
| Unchecked second database, cooperating creator, or surviving seal | **Closure retained.** Shared excludes captured mutations before whole-catalog inventory. It checks every Main and refuses pending deletion, unresolved structural intent, or uncertain state. Retained seals keep their catalog authority after the public session releases its database-open hold. |
| Readable purge authorization and absent target journal | **Closure retained.** Takeover must establish the protected Main prefix through Journal recovery before mutation. Main-first UUID lookup and survivor replay distinguish a marked child from missing live storage. |
| Gadren refusal before retirement | **P3 remains.** The recording retains the request outcome, but the design leaves the recording-scoped operator lookup for a refusal before retirement to follow-up. |

## Contract checks

The existing Cowar reader exposes the verified manifest and checked payload units. Its stream references let Shared read captured common headers and compare logical member identities at their paths. Shared can validate the staged file and publish it without replacing an existing destination. A helper that finishes after coordinator death can expose only the private stage. Lines 92 and 113 cover the authority handoff and its fault cases. [Deletion design](HANDLE_DELETION_DESIGN.md) · [Remediation plan](HANDLE_DELETION-UUID-RemPlan-2.md) · [Cowar reader and staging](../gyldan-cowar/include/gyldan/cowar/archive.h) · [Files lock ownership](../gyldan-files/dev-docs/DESIGN.md)

The mixed-format refusal applies to qualified Cowar capture. Legacy-only offline inputs and the separate journal conversion paths remain available. Recognized older formats still require an upgrade diagnostic during normal open. The conversion matrix must preserve completed deletion state and survivor coordinates, and unfinished purges stay with the original physical catalog. [Workspace release policy](../AGENTS.md) · [Upgrade design](JOURNAL_FORMAT_UPGRADE_DESIGN.md) · [Shared journal header checks](../gyldan-shared/include/gyldan/shared/unit_files.h)

Implementation qualification remains open. Run the legacy creation and preflight refusal cases, coordinator death during capture, lock contention after the helper reads operational lock files, and restore with the original source unavailable.
