# Alpha 7 map order and journal upgrade — STATE-AXIS REVIEW

**Review object:** DRAFT `dev-docs/JOURNAL_FORMAT_UPGRADE_LANDING.md` at `3d56282a0a64d7194a4856bb5965f07b6c03a070` and the frozen Alpha 7 member revisions below.  
**Baseline:** The preceding exact map candidate for each repository, read through `git diff <previous> HEAD`, `git show`, and line-scoped inspection of the clean frozen checkouts.  
**Date:** 2026-11-30  
**Axis:** Durable state, filesystem publication, locking, crash and restart legality. Independent, adversarial, and read-only. The other axis ran in parallel. This report relies on independent evidence and is filed verbatim by the lane owner.

**Verdict: NO-GO** — Five P2 findings block landing on `main` for Alpha 7. I pre-commit to GO on a revision that resolves P2-1 through P2-5 as specified and passes the focused regression tests.

---

## 0. Evidence base

| Repository | Frozen candidate | Previous map candidate |
| --- | --- | --- |
| Workspace | `3d56282a0a64d7194a4856bb5965f07b6c03a070` | `e61f053b3d415db36c3f401c6980af38bb48282b` |
| `gyldan-core` | `7e7535fbf838f47dc59e303ca4361bdc5f86252c` | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| `gyldan-engine` | `88d8b52aaef8ee76df6dd321cfeea713096ee548` | `a18751a66b0371e18a91ba236d349d343150d7b8` |
| `gyldan-shared` | `67285e0f8f2b67df414a523bfa7f2d94ab5e48bc` | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| `gyldan-core-py` | `eb31f8bcf828019bdd9cb688d563b6f220011955` | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| `gyldan-python` | `8261d3e73e843def806368018f129d6f61f3e95e` | `4efe20fe4b5a6be25047a06bff4a44eb15945cb8` |
| `gyldan-test-py` | `533bee950e56241b6c9637bf9b66d865297f48d9` | `4478620aabf4141ca8386c4b43bf9e5728c101b0` |
| `gyldan-shared-py` | `69ef47a6a1e098a7d874406256a03bc9c171efc7` | `002bce598e71a3281bf4611fc762a4f64d6e59a1` |
| `gyldan-docs` | `01da164c1887af0d93df7957a8c59162350b1cbd` | `02d6467834effc4ce2a632ab8ab04f478216fc0e` |

`git rev-parse HEAD` matched the frozen manifest for all nine repositories at entry and exit. `git status --porcelain` was clean in the eight member checkouts. The root reported only those nested checkout directories as untracked on both passes.

Read the frozen rules, landing draft, upgrade design and plan, public upgrade guide, and relevant Shared, Engine, and Core requirements. Inspected the converter end to end in `gyldan-shared-py/native/journal_upgrade.cpp`, its Python wrapper, and the fixture and regression source in `tests/test_journal_upgrade.py` and `tests/test_map_position_publication.py`. Traced the changed Core decoder, Shared native replay and outcome adapters, and Engine `database.h` at the lifecycle writer and replay-receiver paths, `model_layout.h:270–284`, and `model_view.h:846–1150`. For durability and catalog inventory, used only reference reads from the root lock’s Files `5736befbeffb6d99c47ecdc60205418ca596d2d2`, Journal `0246714c7103c3e3aaf59915e49e802a935f2af2`, and Catalog `006c256a12771c791600989a469281354ffaaaf0`. The review used static walkthroughs. No builds, tests, or catalog opens were run.

## Problem, requirement provenance, and scope

The operator requires Python insertion order and existing overlay behavior, with the writer responsible for publishing carry and the committed journal authoritative. The new format must ship with a tested path from released journals to a separate destination, preserve committed data and history, select all databases by default, and optionally rebuild every adopted handle. The operator set the 500,000-item default and requested a reader override and normal layout defaults. Frozen `AGENTS.md` makes the older-format conversion path part of release compatibility.

The observed format mismatch requires a separate converter and a recognized-format diagnostic at normal open. Existing Journal readers, file durability primitives, and Shared recovery supply the supported route. The candidate reuses those primitives. The findings concern the converter’s source and destination admission and its full-history scheduler. They do not require changes to the Journal, Files, or Catalog dependencies, a new storage representation, an extra-large test, or independent verification of writer-published carry. The frozen tuple defines the editable package. Files, Journal, and Catalog are references for this review.

## 1. Findings

### [P2-1] Replay can close a merge source before applying its earlier recorded merge

`gyldan-shared-py/native/journal_upgrade.cpp:267–315` gates replay on published version coordinates and visits journal heads in handle UUID order. Full Engine replay rejects a merge when the source is already closed (`gyldan-engine/include/gyldan/engine/database.h:4580–4604`). Close is an unnumbered lifecycle event in the child’s journal. It leaves the child’s last numbered coordinate available in the converter’s dependency set.

Create a copy-on-write child whose UUID sorts before the parent’s. Commit a child change, merge it into the parent, and then close the child. After the converter applies the child change, it can advance the child’s close before the parent’s merge on the next pass. The merge’s coordinate dependency is satisfied, but Engine rejects the closed source. The converter fails before staging a catalog that the original runtime legally produced. This affects both format routes because both use `ReplayConversion`. The invariant is preservation of recorded branch effects and lifecycle under the upgrade design and ENG-84. The converter owns the causal scheduling.

Honor outstanding recorded merges from a source before applying its terminal close, or use an equivalent replay route that evaluates each recorded merge at its valid causal cut. Add a committed merge-followed-by-close fixture for both UUID orderings. Assert that conversion and cold recovery preserve the merged data, the child’s history, and the final closed state.

### [P2-2] A prepared child journal prevents conversion of an otherwise recoverable catalog

`gyldan-shared-py/native/journal_upgrade.cpp:319–325,430–448` collects every inventoried handle and requires a committed creation for each. Shared deliberately makes a child journal and its name durable before the parent’s adoption commit (`gyldan-shared/include/gyldan/shared/unit_files.h:92–105`, SHR-67 and SHR-80). Kill the original writer after the child journal is durable and before its adoption commits. The catalog contains a valid header-only child journal, with the previously committed parent history intact. Ordinary Shared recovery ignores that prepared child. The converter scans it, then rejects the database as missing a child creation. With default selection it also prevents all other selected databases from landing.

Drive the published journal set from committed adoption, while continuing to reject missing journals for adopted children and unresolved committed dependencies. Add a fixture at the child-journal-before-adoption crash cut and assert that conversion preserves the parent, omits the prepared child, and leaves the source intact. Pair it with a committed adoption whose required journal is missing to prove the error remains closed.

### [P2-3] The converter refuses a valid empty database before its first handle access

`gyldan-shared-py/native/journal_upgrade.cpp:319–325,441–448` requires a root creation in replay and then derives the root label from its first committed record. A supported database can have a durable root journal with no committed root record. Shared intentionally defers root and bootstrap publication to the first `get_handle` (`gyldan-shared/include/gyldan/shared/native_open.h:973–977`, `gyldan-shared/tests/native_open_test.cpp:237–250`). SHR-14 also allows interrupted creation to leave a database that opens empty.

Create a database and close it before requesting the first handle. Its valid journal enters the converter with an empty commit vector and is reported as missing a creation. A second, populated database in the source directory does not reach the destination either. The converter owns complete catalog selection and must preserve the valid empty state rather than treating it as damage.

Recognize the supported empty-root state, preserve its file and database identities, and keep the ordinary first-handle bootstrap boundary. Add a mixed directory with a valid empty database and a populated database, covering current copy and older-format conversion with and without eager recovery. Verify that journals-only conversion invents no commits and that the destination can initialize the empty root normally.

### [P2-4] A destination inside source storage can make the source unopenable

`gyldan-shared-py/native/journal_upgrade.cpp:489–510` checks destination occupancy by creating its directory. It performs no source containment check. For a closed source at `old`, pass the unused destination `old/.gyldan/nested`. The parent exists and the final inventory scan runs before the directory is made. Conversion can therefore succeed after creating `nested` in source storage. Interruption immediately after directory creation produces the same source-side change.

On POSIX, Catalog inventory enumerates `nested` and attempts to open it as a file (Catalog `catalog.h:153–175`). Files rejects the directory with `EINVAL` (Files `platform/posix/native.inc:332–351`). The old catalog then fails its normal inventory until the new directory is moved or removed. This violates the operator requirement for a separate destination and a source that remains usable. The converter owns that boundary.

Resolve the existing destination parent before creating anything and reject paths into source storage, including paths through filesystem aliases. Keep the exclusive new-directory check. Add a direct and aliased inside-source case and assert refusal, unchanged source entries, and a successful original-format reopen.

### [P2-5] A missing source lock file becomes a prerequisite for otherwise complete offline journals

`gyldan-shared-py/native/journal_upgrade.cpp:386–394,465–472` refuses a source without its database-open lock file and tells the operator to open and close it with its original release. The fixture supplies the lock artificially (`tests/test_journal_upgrade.py:20–30`). The converter’s own successful journals-only output provides a direct counterexample. Neither `write_history` nor `copy_journal` creates a database-open lock in the output. Using that closed, complete current-format catalog as the source of a second upgrade consequently fails at `lock_source`, before the current-copy branch can run. A genuinely offline copy with complete old journals and no operational lock file hits the same prerequisite.

A live source needs the existing exclusive database-open lease. An existing lock file is not evidence required to interpret committed history. The public command accepts an offline copy and includes current-format databases by default. Its supported route must permit a complete, genuinely offline journal set without requiring an original-release writable open that changes the source. Scope any unlocked mode to a source explicitly supplied as an offline copy under the operator’s control, or provide equivalent coordination that preserves the source. Add a no-lock older-format offline case, reprocess a journals-only current result, and retain a live-writer refusal test. Verify source entry names and contents in every case.

## 2. Invariant analysis

For an ordinary disjoint destination and a closed source with the existing lock files, the converter sorts the database IDs, acquires all selected exclusive leases, rereads the selected journals under those leases, and checks the inventory again before staging. The current-copy path verifies the opened physical journal identity and copies the bytes. The old-format route retains transaction IDs and logical coordinates and uses the normal writer to recompute destination framing and offsets. The replay counterexamples above occur before the first destination write.

The filesystem walkthrough covered the cuts after destination creation, after staging-directory creation, between journal-file publications, between the legacy writer’s data and slot flushes, after the rename, and after the final parent flush. Before the rename, partial work is under `.journal-upgrade` and absent from the runtime’s `.gyldan` namespace. Current copies use the file creation primitive that flushes the candidate before publishing its name. Legacy writes use the normal journal writer’s data sync and end-slot sync. On the supported directory durability route, the same-parent rename exposes the staged set together and the final `make()` flushes the publication entry. A failure after visibility and before confirmed directory durability is reported separately. Eager segment recovery runs after journal publication. Its failure path leaves the converted journals available to ordinary recovery.

The ordinary opener classifies the older root header before native writable setup. The budget path emits a typed refusal and carries the item limit through the native replay and Python recovery paths. The stored activation reader bounds item counting by the admitted row’s physical size, while keeping the codec’s byte and depth checks. Historical map fallback checks the selected cut, binding, and incarnation before accepting retained activation data. These seams yielded no additional blocking finding under the operator’s journal-authority rule.

## 3. Risks and next action

The static review did not independently qualify filesystem power-loss behavior or run the proposed regressions. The next action is one Alpha 7 remediation patch on `main` covering the five converter defects, followed by the focused closure tests and State re-verdict on the corrected tuple.