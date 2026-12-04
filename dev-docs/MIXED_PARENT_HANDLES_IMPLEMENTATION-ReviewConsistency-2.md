# Mixed parent handles implementation architecture — Consistency-axis review, round 2

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` at gyldan-wz `0850dc867b7b069c8ceb4cd5fd32b2f3cd31d740`, blob `fec1ee8671e3074daf6e241e7eb6ef2be0a3f9c7`. This is the round-1 revision of the implementation architecture. Changed range: `c691e73..0850dc8`. Controlling design is unchanged: `MIXED_PARENT_HANDLES_DESIGN.md`, blob `a04fedb5eed6371116ab69665412ce701df222cb`.
**Baseline:** Member repositories are unchanged from round 1: core `f2305478`, engine `53901d62`, core-py `8cdaf7d8`, python `777b2dc0`, test-py `45e2b148`, shared `29ecf672`, shared-py `8987b889`, catalog `006c256a`, journal `6ba51a0a`, mapped `39be3d15`, memory `13085fcf`, radix-map `5c0fd3a6`, bplus-tree `06cf68fc`, docs `38cba30e`. gyldan-files `65e76a04` was read only to check FILES-33 and FILES-39. Sources were read with `git show <sha>:<path>` and `git -C <member> grep -n`. Round-2 inputs were the Triage and RemPlan files at `0850dc8`. No `Review*-2.md` file was opened. I verified the tuple at the start and again at the end, and it had not moved.
**Date:** 4 December 2026
**Axis:** Consistency of the document with the accepted design, the dependency contracts, the release policy and the code seams it cites. This review is independent, adversarial and read-only. The other axis runs in parallel, and nothing here depends on it. The lane owner files this verbatim.

**Verdict: GO.** 0 P0, 0 P1, 0 P2, 1 P3 (new, nonblocking). All three round-1 P2 findings and all five round-1 P3 findings are closed on the revised text.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Fix. The atomic set is now chosen for safety. Every capability row is placed in a slice. Slices are review gates on an integration branch, and no release is cut inside the set. | **Atomic set.** Lines 345–367 make slices 2–5 the atomic set and describe its slices as gates on an integration branch. That set contains: the committed-definition scan over secondary and transitive links, the structural check at every publication kind and at birth, and migration on read across mixed provenance (all slice 3); birth admission and the publication fence (slice 4). §5 (lines 223–245) replaces the descendant walk that uses only the owner registry. **Re-trace.** In the A/P/C counterexample, `C` is a birth with several links. It cannot reach `main` without the scan and the fence. The slice 3 and slice 4 gates name the secondary-receiver fixture and A/P/C through Shared with two sessions. **Residual.** Slice assignment is still incomplete for a few rows; see R2-P3-1. That gap does not reopen the safety defect. | Closed |
| P2-2 | Fix. A new derived `last_write` field, with the derived format bumped. `run_start` remains binding provenance only. Both counterexamples go into the corpus. | **Text.** §3 (lines 174–196) and the §2 test (line 148) use `last_write` for both values and tombstones, and say "never `run_start`". The seam description matches the code: `encode_slot` reuses the earlier run on an equal rewrite (`model_layout.h` 582–586), and a tombstone cell has no metadata (decode check at about line 770). Row 65 and row 58 (corpus) carry this. **Re-trace.** `R@2 x=1`, `C@3 x=2` after capturing `R@2`, `R@5 x=1`. `frontier(C@3)[R] = 2 < 5`, so the two writes are unordered. The overlay link to `R` comes first, so the read is `x=1`, which is correct. The tombstone at `C@3` now has a defined change. | Closed |
| P2-3 | Fix. core-py, gyldan-python and test-py are added to the row and slice. | Row 61 and slice 1 (line 356) name the core-py `MigrationProposal` default (the current value at `gyldan_core/migrations.py:90` is `RETAIN_EXISTING`), gyldan-python, test-py, the Core requirement and the docs. The gate requires the same omitted-policy A/P/C record through both layers. Slice 1 changes no topology or format, so it can land on its own. | Closed |
| P3-1 | Fix. Requirement and contract documents are scheduled. | Rows 57, 60, 73, 74, 78 and 82 cover CORE-21/64/131–137/144, PYC-34/40 with `CATALOG_AND_HISTORY_API.md`, Engine and Catalog first-build constraints, SHR-64/101, and DEPENDENCY_CONTRACTS S-05 with rows 106 and 126. §7 covers the conversion matrix and the reported policy. Slice 0 now lists Core requirements and gyldan-docs. The mapping is complete; two of these rows have no slice (R2-P3-1). | Closed (mapping) |
| P3-2 | Fix. Catalog and Shared parent checks are named. | Row 74 names `invalid_parent_order`, `unsupported_parent_count`, `noncanonical_parent_order` and the `detail::normalized` comparisons in `catalog.h` and `inventory.h`, and requires order-preserving equality. Row 76 and §6 name the single-parent checks in Shared's `discovery.h` and `native_factory.h`. | Closed |
| P3-3 | Fix. The frontier key is UUID or the unit's intern ID, with a `UnitMetadataVersion` bump. Birth admission follows the operator decision. | **Key.** Lines 150–156 state the key and that no durable ordinal exists. `UnitMetadataVersion` exists at `unit_metadata.h:85`. **Birth admission.** §6 (lines 269–290) states the protected decision exactly as recorded: leases are taken on ancestors only for a child with several links; a single-parent birth keeps the owner plus child leases; refusal raises `WriterBusy` naming the busy unit, with retry guidance; the admission lease is handed to the creation writer; FILES-39 is a later separate change. FILES-33 ("never waits") and FILES-39 match the Files requirements, lines 186 and 203. **Single-parent safety argument.** It holds. A birth with one link adds no local bindings. A publication on any live ancestor fences the owner as an affected receiver, and the owner lease is exclusive. **Gate.** The slice 4 gate omits the RemPlan case "single-parent birth under a busy root still succeeds"; see R2-P3-1. | Closed |
| P3-4 | Fix. The extraction trigger is a consumer that must not depend on Engine. | Lines 47–49 now say this, and note that Shared and Memory can include the header group directly. | Closed |
| P3-5 | Fix. The status is updated, and §1 becomes a proposal. | Lines 3–13 cite acceptance at `89c18b2` and the corrections at `64f6ac7`, and say the document "settles none" of the open decisions. §1 (lines 104–109) labels the encoding an "Encoding proposal (open in the design)". It also requires the decision to be settled in the design before slice 2 freezes the record encoding. No sentence settles an open decision. | Closed |

## Changed-range analysis

- **Scope of the change.** `git diff c691e73 0850dc8` changes only the object among the review targets. The same commit adds the round-1 reports, the triage and the RemPlan as inputs.
- **Edits that trace to a disposition.**
  - The `last_write` row and §3 trace to C-P2-2 and S-P2-1.
  - The landing sequence was restructured into slices 0 and 1 plus the atomic set 2–5 and the release slice 6 (C-P2-1, S-P2-3).
  - Records 3 → 4, Shared's recognition of records 3 in `is_previous_journal_encoding`, and the tool's `SourceEncoding::v3` reader trace to S-P2-2. I verified the seams. `unit_files.h:20–24` currently recognizes records 1 and 2, and line 38 raises `journal_upgrade_required`. The tool's `supported_encoding` currently maps anything not v1 to v2. The v3 reader that §7 names for the same atomic set is therefore required, and it is scheduled.
  - The core-py policy default (C-P2-3).
  - The documentation and contract rows (C-P3-1).
  - The parent-check rows (C-P3-2).
  - The frontier key and the birth-admission decision (C-P3-3, plus the operator decision).
  - The lazy-frontier caveat (S-P3-3).
  - The marker invariants (S-P3-4).
  - The extraction trigger (C-P3-4).
  - The status text (C-P3-5).
- **Edits outside the dispositions.** None of substance. The rest is restructuring the prose into lists.
- **New architectural root cause.** None. `last_write` is a derived-segment field, which the alpha policy permits. The atomic-set structure is the remedy that was asked for.

## 0. Evidence base

- The revised object, in full (390 lines).
- Triage and RemPlan at `0850dc8`.
- Shared:
  - `unit_files.h` 15–45, the recognition of older journal formats;
  - `types.h` 152–169, `journal_upgrade_required`.
- Engine:
  - `unit_metadata.h:85`, `UnitMetadataVersion`;
  - `model_layout.h` 572–632 and 760–780.
- Files: `dev-docs/REQUIREMENTS.md` 186 and 203 (FILES-33 and FILES-39).
- gyldan-python: `migrations.py` 1078–1161 and `objects.py` 188–243, its use of `Version` and `layers`.
- Round-1 evidence, for re-tracing: engine `database.h` 2340–2400, the registry-based descendant walk; core-py `migrations.py:90`; the catalog and Shared parent checks.

## Problem, requirement provenance, and scope

- **What was asked.** The task is unchanged: an implementation architecture, plus an answer on whether a new member repository is needed. The verdict "no new member repository" stands.
  - Query stays below Core.
  - Engine gains no filesystem dependency.
  - Catalog sees only ordered lists of parent UUIDs.
  - Journal is untouched.
  - The extraction trigger is now coherent.
- **Operator decision.** The birth-admission decision is protected. Its statement in §6 matches the triage exactly.
- **Scope of the revision.** It adds no component outside the dispositions. The Files FILES-39 fallback is correctly deferred to a separate design change.

## 1. Findings

### [R2-P3-1] Several capability rows and one lockstep dependency are outside every slice, despite the closure claim

- **Location.** The capability map (rows 73, 74 and 80), the landing table (lines 353–361), Risks line 383–385, and line 347.
- **Violated invariant.**
  - RemPlan closure for C-P2-1: "Every capability row belongs to a slice."
  - Line 347: the alpha policy requires APIs, callers and docs to land together.
- **Evidence.**
  - Row 80 (gyldan-python `objects.py`, object facade parents and destination API) is named in no slice. gyldan-python appears only in slice 1, for the policy default.
  - Risks lines 383–385 require the Python `Version` round trip and the read-version token to change together across "core-py, test-py, gyldan-python's cache and the shared-py bindings". gyldan-python is still absent from slices 2–5. It consumes the result of `get_version()` and `layers[0]` (`migrations.py` 1078, 1090, 1161).
  - The requirement-doc parts of row 73 (Engine REQUIREMENTS) and row 74 (Catalog REQUIREMENTS) are not named in any slice's content.
  - The public handles and migrations guides are in slice 6, which "follows the set". `main` would therefore carry behaviour with several links under the old single-parent public docs.
  - The slice 4 gate omits the RemPlan closure case "single-parent birth under a busy root still succeeds".
- **Reproduction.**
  1. Land slices 2–5 as written.
  2. gyldan-python's facade has no API for multiple parents or the merge destination, and its token use is unchanged.
  3. The public handles guide still describes single-parent handles until slice 6.
- **Impact.** This bounds parity and documentation. The facade lacks the core-py surface, and docs lag behaviour on `main`, against the doc's own stated policy. It is not a structural-conflict or format risk, so it is nonblocking.
- **Remedy.**
  - Add gyldan-python (`objects.py` and any token or `Version` consumer) to slice 2 or slice 3.
  - Name the Engine and Catalog requirement updates in slice 3.
  - Move the handles and migrations guide updates into the atomic set, leaving only release notes in slice 6.
  - Add the case of a single-parent birth under a busy root to the slice 4 gate.
- **Closure test.** Each row of the capability map appears in the content of some slice. gyldan-python appears in the atomic set. Slice 6 contains only release notes and qualification.

## 2. Invariant analysis

These attacks failed and are part of the result:

- **Safety of the atomic set.** No slice outside 2–5 enables links to more than one parent. Slices 0 and 1 change no topology or format. Slice 0 uses today's registry walk, which is sufficient for single-parent topology.
- **Format convertibility.** Every item that bumps the format lands in the same set: the records-4 schema and marker (slices 2 and 5), Shared's recognition of records 3, and the tool's v3 reader with conversion. The gate "Core-only bump fails a test" catches a partial landing. The records-3 fixture gate checks that the refused journal is left unchanged.
- **Frontier.** It is still consistent with the design's causal rule: local order, `Begin` occurrences with their transitive frontiers, both merge captures, converted merges contributing the destination base only, masked witnesses counting, and absence from a frozen capture adding nothing. It is now keyed durably. The lazy fallback correctly requires the merge-source captures to be persisted.
- **Replay dependency of a converted merge.** §6 (lines 296–299) states it explicitly, matching design lines 772–775.
- **Marker invariants.** They are coherent with the design ("the marker belongs to the converted record"; "it selects no read mode"). No public API exposes the marker, and records 4 decodes an absent marker as false.
- **Single-parent birth under the operator decision.** It still meets the design's coordination requirement (design lines 446–456). The owner is in every live-ancestor publication's fenced set, and leases are exclusive and refuse at once rather than wait. A publication either sees the committed birth at its final recheck or fails to take the owner lease.
- **Child-creation check.** §5 now says "overlay-only closure through each … live direct link", which matches design lines 517–523 and the lease set in §6.
- **Status and open decisions.** No sentence settles a design open decision.

## 3. Risks and next action

- **Residual risks.** These are unchanged and correctly listed: frontier cost and size, the read cost of the winner rule including the size of `last_write`, the lockstep change to the Python `Version`, and the measured refusal rate for births.
- **Next action.** Implementation may begin from this mapping and landing order. Fold R2-P3-1 into the next text revision, before the atomic-set integration branch starts slice 2, so that gyldan-python and the public guides travel with the set.
