# Shared durability and records-4 — State review

**Verdict: GO for this preliminary, read-only Slices 4–5 State review.** No P0–P2 finding established. This is not aggregate acceptance or authorization to land.

Target: `main`, GyldanDB alpha; no backport target assigned.

# Reviewed object and boundaries

Workspace: `E:/projects/limbo/gyldan-mixed-parent-durability-review`.

The following tuple matched at both inspection boundaries:

| Repository | HEAD |
|---|---|
| Root | `496ee32c341659b4cb45eda1dab8501e47103751` |
| Core | `f6fdb835ed6a75d043b3bec1e00714449352bf40` |
| Shared | `2d7bc9ea66c8b9e265506a0df69363c50cdfab27` |
| Shared Py | `36547dc2c1cd57892f8c788e6df3e26e9ddd13cb` |
| Docs | `84da98c7939b492d8a15a525a5ef3092198f2958` |

Initial `gwz status` reported clean; final `gwz status --porcelain` returned no entries. No files were modified, and no builds or tests were run. No peer report was read.

# Problem and scope

The controlling implementation architecture assigns ordered durable topology, birth/publication fences, replay dependencies and retention to Slice 4, and records-4 refusal/conversion/documentation to Slice 5. These changes address the authorized mixed-parent and journal-compatibility requirements. I found no unauthorized prerequisite or scope expansion in this review.

The explicitly deferred first-attachment race and separately corrected Engine history/transaction defects are excluded.

# State checks and proof

- **Owner-journal crash windows:** Child visibility requires the owner’s committed definition, with exact link-definition comparison (`native_factory.h:253`). Physical child preparation does not grant adoption. Rebuild checks adoption and required revisions before rebuilding missing parents (`native_open.h:1808`).
- **Ordered topology and fences:** `Authority::units_ordered` sorts and deduplicates reservations; `begin_birth` transfers the already-held owner lease into its writer while retaining the other leases (`authority.h:315`, `native_factory.h:552`). Header parent comparisons preserve semantic order.
- **Journal-only replay and retention:** Preflight visits every captured graph occurrence, including converted-merge sources (`native_replay_plan.h:164`). Publication bounds prevent numbered overlays from rewinding observed ancestry (`:527`, `:577`). Pinned observation frontiers preserve transitive source evidence; legacy markers suppress source ordering evidence without suppressing source dependencies (`:731`). Logical preflight precedes journal preparation and derived-file mutation (`native_open.h:1849`).
- **Recognized-old refusal:** Records 1–3 receive the upgrade-required diagnostic. Root format classification precedes writable session and logging setup (`database.h:241`, `unit_files.h:20–54`).
- **Conversion integrity:** Source histories are locked and validated before destination creation; journals are staged before `.gyldan` publication (`journal_upgrade.cpp:709`, `:742–765`). Legacy chains retain coordinates and modes. Every converted merge retains both captures and receives the legacy marker (`:97`). Metadata conversion rewrites capture-bearing fields and format identifiers while leaving stored attestations intact (`journal_legacy_catalog.h:117–198`).

# Evidence and closure

Inspected regression cases cover all-mode cyclic birth refusal with unchanged journal bytes, owner-only adoption and frozen-subtree rebuild, busy ancestors, records-3 refusal/conversion/migrations, and missing converted-merge source revisions.

The reported **38/38** result belongs to a prior snapshot; I did not independently execute it. Current full-repeat evidence remains pending with the lane owner.

No findings require remediation or originating closure. Final acceptance still requires the applicable current-tuple gates and the separate Engine review.