# Mixed parent handles implementation architecture: triage of round 1

Lane owner, 4 December 2026. Inputs:
[MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewConsistency.md](MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewConsistency.md)
(C) and [MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewSafety.md](MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewSafety.md)
(S), both on `c691e73` (blob `95a1a92`). Both verdicts are NO-GO with no P0
or P1. Each reviewer pre-commits to GO on a revision that resolves its P2
findings as specified. Neither asks for a design change.

Status: **settled 4 December 2026.** The operator approved every disposition,
including the proposed birth-admission decision below.

## Stakes

- **The object.** A first-pass implementation architecture for the accepted
  mixed-parent design. It maps capabilities to repositories and sets the
  landing order.
- **The decision.** Whether implementation can start from this mapping and
  landing order.
- **The cost of getting it wrong.** Code lands in the wrong repository, or
  `main` writes journals that commit structural conflicts or misread
  shipped formats.
- **The users.** They are not adversarial. Writers in several processes at
  once are ordinary.

## Merged verdict

- Consistency: 3 P2, 5 P3. Safety: 3 P2, 4 P3.
- **Both reviewers confirm the headline.** No new member repository is
  needed. No capability reverses a dependency, and every safety invariant
  keeps one owner that enforces it end to end.
- **Blind convergence.** The reviewers found four defects independently:
  - **The `run_start` seam** (C-P2-2, S-P2-1). It marks the start of a run
    of equal values and is absent on tombstones, so it is not the latest
    writing change. Both reviewers gave the same same-value-rewrite and
    tombstone counterexamples.
  - **Secondary links land before discovery** (C-P2-1, S-P2-3). The atomic
    landing set allows secondary live links before the committed-definition
    scan and the publication fence exist. Today's discovery walks only the
    owner registry, so the design's `A`/`P`/`C` conflict commits.
  - **The unit ordinal does not exist** (C-P3-3a, S-P3-2). No durable
    database-local unit ordinal exists.
  - **Birth admission refuses rather than waits** (C-P3-3b, S-P3-1). Unit
    writer leases are held for the whole transaction and never wait. Birth
    admission therefore refuses while any overlay-only ancestor has an open
    writer, including single-parent births that succeed today.

## Dispositions

| ID | Finding | Disposition | Reason |
| --- | --- | --- | --- |
| C-P2-2 / S-P2-1 | `run_start` is not the last writing change; tombstones carry none | **fix** | Silent wrong winners. Specify a new derived slot-cell field holding the latest local writing change for values and tombstones. Bump the derived format, as alpha policy allows. `run_start` stays binding provenance. Add both counterexamples to the Core corpus. |
| C-P2-1 / S-P2-3 | Secondary live links can land before secondary/transitive discovery, the fence and mixed-provenance migration-on-read | **fix** | Replay never revisits a committed conflict, so one durable conflict persists. Redefine the atomic set by safety as well as convertibility. Assign every capability row to a slice. State that slices 1–3 are review gates on a branch, not green landings on `main`, and that no release is cut inside the set. |
| S-P2-2 | Atomic format set omits the records-4 bump, Shared's recognized-old refusal (`unit_files.h`) and the tool's `v3` reader | **fix** | Without them, `main` misreads shipped journals or gives the wrong refusal. Add gyldan-shared to the upgrade row and slice 5. Name all four changes, and put them in the same atomic set as the schema change. |
| C-P2-3 | core-py `MigrationProposal` still defaults to `retain_existing` | **fix** | The two layers disagree, and the provider API would break strict approval. Add core-py (and test-py if affected) to the row and slice 4. |
| C-P3-1 | Requirement and contract documents not scheduled | **fix** | DEPENDENCY_CONTRACTS S-05 and rows 106/126, SHR-64/101, PYC-34/40, Engine and Catalog first-build constraints, the conversion matrix and reported policy, and slice-0 docs. |
| C-P3-2 | Catalog/Shared parent-count and order-normalizing checks unmapped | **fix** | Sorted comparison would hide order disagreements that now change precedence. |
| C-P3-3a / S-P3-2 | Frontier keyed by a nonexistent unit ordinal | **fix** | Key by UUID or the publishing unit's own intern IDs, and bump `UnitMetadataVersion`. |
| C-P3-3b / S-P3-1 | Birth admission refuses on any busy overlay-only ancestor | **fix — operator decision needed** | See below. |
| S-P3-3 | Lazy-frontier fallback lacks persisted merge-source captures | **fix** | State that it needs persisted merge-source captures and the dependency set that includes sources. |
| S-P3-4 | No write-authority or decoder invariants for the legacy marker | **fix** | Only the upgrade tool sets it. Runtime writers always write false, and no API exposes it. Absent means false. |
| C-P3-4 | Extraction trigger names Shared, which already depends on Engine | **fix** | Trigger: a production consumer that must not depend on Engine. |
| C-P3-5 | Status paragraph contradicts the body; equality and round trip claimed settled | **fix** | Recast it as a proposal under the design's open decision, and update the status. |

## Decision needed: birth admission contention

Unit writer leases never wait and are held for a writer's whole
transaction. The planned birth fence therefore refuses a child creation,
with `WriterBusy`, whenever any overlay-only ancestor has an open writable
transaction in any process. That includes ordinary single-parent overlay
births, which succeed today.

**Decision (operator-approved):** accept refusal with a diagnostic that names the busy
unit, and give retry guidance.

- **Lease scope.** Take ancestor leases only when the prospective child has
  more than one link. A single-parent birth keeps today's owner-plus-child
  leases, so it does not regress.
- **Why this is safe.** A single-parent child's only live route is through
  its owner, and the owner's lease already excludes a concurrent schema
  publication on the owner.
- **Ancestors above the owner.** The existing migration path reaches them
  through the owner registry walk.
- **Admission lease.** The owner lease taken for admission is handed to the
  owner's creation writer, so the session does not refuse itself.
- **When to revisit.** If measured refusal rates prove unacceptable, revisit
  with a shared/exclusive schema fence in Files (FILES-39). That would be a
  separate design change.
