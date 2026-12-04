# Native handles with mixed parent links: Consistency-axis review, round 5

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at gyldan-wz `89c18b221d71d8143208442fb12d2c17fbdeed3e`, blob `808a9460cd42f9a6779f7599347bfba505d27849`. Draft-stage round 5. Changed range `2a109f70e0e6aae841e87756022b90ed865f7cc4..89c18b2`. Prospective target `main` (alpha), release slot unassigned.
**Baseline:** gyldan `0bd5385e1ddb`, gyldan-core `f2305478717f`, gyldan-engine `53901d62a032`, gyldan-core-py `8cdaf7d8b910`, gyldan-python `777b2dc06562`, gyldan-test-py `45e2b1489fe6`, gyldan-shared `29ecf672eed0`, gyldan-shared-py `8987b8896de2`, gyldan-catalog `006c256a1277`, gyldan-journal `6ba51a0a1eaa`, gyldan-mapped `39be3d155f37`, gyldan-store `955a6540818a`, gyldan-query `2acc9a6e1a66`, gyldan-docs `38cba30e4c4f`. The full SHAs match the assigned tuple. I read the draft and the workspace documents with `git show 89c18b2:<path>` and read member sources with `git -C <member> show <sha>:<path>` / `git grep <sha>`. I read the prior-round inputs from the working tree.
**Date:** 4 December 2026
**Axis:** Consistency of the draft against itself, its controlling contracts, the cited sources and its own qualification. Independent, adversarial and read-only. The other axis runs in parallel, and nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO.** 0 P0, 0 P1, 0 P2, 3 P3 (nonblocking, text-only).

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 (sibling overlays with incompatible `sample` joined by a new child) | Child creation becomes a structural publication case and is checked at owner admission under creation coordination. | Re-traced the case. `R` holds `Instrument`/`i` with no `sample`. `P` defines text `sample` and `A` defines numeric `sample`, both committed, with no schema writer. `C` is created live to owner `P` first and live to `A` second. Lines 501–517 name child creation in the invariant. They compare the prospective child's effective binding (text, via `P`) with every binding reachable through its live links (numeric, via `A`) under `copy_compatible` (UUID plus shape, lines 490–496). Refusal comes "before the owner's committed record", with no registry entry or ordinal. Lines 721–725 put the check inside the coordinated creation step. Coordination holds "from the check through the owner's decision", and lines 438–447 reserve the overlay-only ancestors of every live direct link, including `A`, so a racing schema change on `A` cannot slip in. Qualification lines 915–925 cover refusal, independent same-type UUIDs, the shared-definition positive control, a frozen `A` link that is admitted, and replay with no scan (consistent with lines 760–768). The reverse order (frozen numeric `A` first, live text `P` second) is refused by the same rule because `P`'s live text conflicts with the effective numeric binding. | Closed |
| P2-2 (old-format `R → B → D`, selected merge, `D.at(d1)` must still read x = 1) | Operator decision: converted pre-design merges carry no source ordering evidence. | Re-traced the case. `B@b1` writes x = 1 and z = 1. A converted selected merge of `z` lands at `R@r2`, then `R@r3` writes x = 3 and `D@d1` writes `title` with base {`B@b1`, `R@r3`}. With the source observation withheld (lines 179–181, 285–293), `R@r3` can be ordered after `B@b1` only by an observation of `B` recorded at or before `R@r3` in `R`'s order. `R`'s `Begin` records capture only `R`'s own ancestry (records schema `Begin.version`, Engine `merge_unit` writes only a `Merge` record, `database.h` 4161–4163), so none exists. The two writes are unordered, `B` precedes by depth-first order, and `D.at(d1)` reads x = 1. The old effective-history order also matches. Engine `history.h` `select()` visits ancestor changes beyond a local checkpoint's recorded base as newer than that checkpoint, and nearer layers win ties. That equals the draft's anchor rule plus its "earliest depth-first path" tie rule, so `R@r3` stays masked and produces no entry. Qualification line 940–946 is satisfiable. | Closed |
| P3-1 (PYC-34, SHR-101, SHR-64 inventory) | Name all three in the inventory. | Lines 100–104 name PYC-34 (pair equality and hashing become the captured graph), SHR-101 (one-parent ancestry becomes the ordered link list with modes) and SHR-64 (owner journal, owned-only enumeration). They agree with gyldan-core-py REQUIREMENTS 170–174 and gyldan-shared REQUIREMENTS 524–553. The Shared requirements link was added at line 107. | Closed |
| P3-2 (direct native effective-history entry point in phase 2) | Phase 2 names the native Core history API. | Line 801 now drives effective history directly through the native Core history API for receiver-bound ancestor-sourced entries, with the Python route covering only what it exposes. This agrees with lines 933–939 and HISTORY_API.md 55–58. | Closed |

## Changed-range analysis

`git diff 2a109f7 89c18b2 -- dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` (+102/−15 in the design; the marker YAML is out of scope) contains:

- the status header;
- the inventory sentence for PYC-34, SHR-101 and SHR-64;
- the converted-merge exception in the causal rule (179–181), temporal history (639–640), merge (688–689), replay (755–756) and upgrade (787–789) sections;
- the new "Legacy merge evidence" subsection;
- child creation added to the structural invariant (501–517) and to durable creation (723–725);
- the phase-2 and phase-4 row edits;
- two qualification entries.

Every change maps to a Triage-4 disposition. No change falls outside the dispositions. **No new architectural root cause** was found. The three P3s below are editorial or routing defects introduced by the remediation text.

## 0. Evidence base

The HEAD and design blob resolved to the tuple at entry and exit. All 14 member HEADs matched the assigned SHAs at entry and exit, re-listed at exit. No file named `MIXED_PARENT_HANDLES-Review*-5.md` existed or was opened. Sources consulted:

- the full design at the blob above;
- the round-4 Consistency report, Triage-4 and RemPlan-4;
- `JOURNAL_FORMAT_UPGRADE_DESIGN.md` lines 1–80;
- `MIGRATION_CONTRACT.md` 964–984 and 1016–1030;
- gyldan-core `schema/records.taut.py` 1–45, `dev-docs/REQUIREMENTS.md` 270–300 and 1236–1243, and `dev-docs/HISTORY_API.md` 1–113;
- gyldan-engine `include/gyldan/engine/history.h` 1–320, `database.h` 3950–4000 and 4140–4175, and the `MapActivation` usages;
- gyldan-shared `dev-docs/REQUIREMENTS.md` 520–575;
- gyldan-core-py `dev-docs/REQUIREMENTS.md` 168–180;
- gyldan-docs `docs/concepts/handles.md` 1–60.

All of this is static tracing. Nothing was built or run.

## Problem, requirement provenance, and scope

The operator requested native children with ordered, per-link live or COW parents, ordered precedence, pinned and distinguishable shared-root captures, durable history, and refusal when a newly incompatible live binding is introduced, even with no stored value. For this round the operator approved the Triage-4 dispositions, including the C-P2-2 semantic decision: converted merges are destination-base only and current-format merges carry both observations. The remediation adds:

- one admission check, local to the prospective child, inside existing creation coordination. It needs no new scan or index.
- one per-record conversion marker. It is not a read mode or shim, so it is consistent with the AGENTS.md alpha no-shim policy and the tested-conversion requirement.

Both are the minimal fixes the findings called for. No prerequisite or dependency change was introduced. The design document is the only editable artifact, and member repositories were used as evidence only. I found no unauthorized scope expansion.

## 1. Findings

### [P3-1] The child-creation paragraph absorbed the general structural-publication obligations

**Location:** lines 501–529.

**Problem:** The remediation inserted the bold "**Child creation.**" paragraph between "Make this a publication invariant for …" and its original continuation. These continuation sentences now sit inside the child-creation paragraph, and "it" now reads as child creation:

- "Apply it under both `require_repair` and the deprecated explicit `retain_existing` option" (child creation has no validator policy);
- the publisher recheck "through the publisher's durable commit";
- the `migration_conflict` diagnostic fields;
- "Merges receive the same refusal".

**Violated invariant:** Each obligation states its scope unambiguously. The general invariant (direct edits, migrations, merges) must not appear to be child-specific, and the child-creation refusal surface must be explicit.

**Reproduction:** Read lines 505–529 as one unit. The text gives child creation a policy it cannot have. Child creation's refusal identity is implied only by the trailing `migration_conflict` sentence. The text never states that `create_child` gains a new refusal, although CORE-21 (gyldan-core REQUIREMENTS 272–280) and the public handles guide list only transaction-state refusals for creation.

**Impact:** An implementer could scope the retain-existing clause and the publisher-recheck clause to births. The `create_child` fault and its CORE-21 and handles-guide impact also go unstated. The behaviour itself is unchanged.

**Remedy:** End the child-creation paragraph after "no creation-order position is consumed." Restore "Apply it under both …" through "Merges receive the same refusal …" as a separate general paragraph. State that a refused birth raises `migration_conflict` (or name the fault) with the same diagnostic fields, the prospective child standing in for "affected receiver". Add CORE-21's new creation refusal to the inventory at lines 95–109.

**Closure test:** The structural section reads with child creation as a self-contained paragraph, and the inventory names the CORE-21 creation-refusal change.

### [P3-2] The legacy-merge rule is not routed into the converter's reported policy, the conversion matrix or the user documentation

**Location:** lines 285–320 and 781–794. Controlling document: `JOURNAL_FORMAT_UPGRADE_DESIGN.md`, line 9 ("tell the operator which rules applied"), lines 16–17 (the matrix records interpretation rules) and line 49 (the converter "reports … reconstruction policy").

**Violated invariant:** A conversion rule that changes how recorded evidence is interpreted must be reported by the tool, recorded in the conversion matrix, and documented for users.

**Reproduction:** After upgrade, create a new current-format mixed child `E` with live links to converted `B` first and converted `R` second, using the legacy example's data. `E` reads x = 1, because the converted merge does not order `B@b1` before `R@r3`. Repeat the same sequence with a post-upgrade merge, and a later `R` write wins under the ordinary rule. The design specifies the marker but not that the upgrade report, the matrix row or the user documentation explain this difference. It says only "with the release's conversion step and user documentation."

**Impact:** Results differ, without documentation, depending on whether a merge predates the upgrade, which undermines diagnosability. Committed fixed views are not affected.

**Remedy:** Require the converter's reported reconstruction policy and the `JOURNAL_FORMAT_UPGRADE_DESIGN.md` matrix to list "converted merges supply no source ordering evidence". Require the user upgrade or handles documentation to state its effect on views formed after conversion.

**Closure test:** The legacy-fixture conversion report names the rule, and a documented example covers a post-upgrade mixed child over converted data.

### [P3-3] The replay clause is ambiguous about resolving a converted merge's retained source capture

**Location:** lines 754–756 ("resolve both captures … and preserve both causal observations, or the destination base alone for a converted merge"), compared with line 291 ("Only the source observation is withheld from the causal rule"), line 714 (store both merge sides) and `MIGRATION_CONTRACT.md` 1022–1023 ("validate real merge source dependencies through the ordinary merge coordinates").

**Violated invariant:** Withholding causal evidence should not silently drop replay dependency validation of the recorded source coordinates.

**Reproduction:** One reading of line 754 resolves only the destination base for a converted merge. Shipped merges can carry migration receipts (Engine `database.h` 4001–4152, `merge_receipts`), and their source dependencies are validated under the migration contract. Under that reading, replay of a converted journal whose merge-source revision is missing would proceed where the original would refuse.

**Impact:** Recovery could weaken damage detection on converted catalogs. Results on intact journals are unaffected.

**Remedy:** State that a converted merge still retains and resolves its recorded source capture as a replay dependency, and only stops using it as causal evidence.

**Closure test:** Replay a converted journal with the merge-source revision removed and verify refusal. With the revision present, verify that the legacy read results are unchanged.

## 2. Invariant analysis

These attacks failed:

- **Legacy first-match equivalence across all legal shipped single-parent journals.** Shipped records with cross-handle coordinates are `Child.version`, `Begin.version`, `Merge.source_version`/`destination_version` and `MapActivation` (owner, before, supplied_by). Only `Merge.source_version` can place a descendant before an ancestor. `MapActivation` is the receiver's own prior view, and `Child`/`Begin` capture the writer's own ancestry. With source observations withheld, no ancestor write in a chain view causally follows a nearer layer's write, so the nearer write is maximal and wins ties.
  - This holds for overlay and COW chains, full and selected merges, merges at different depths, and grandchild chains.
  - It holds for later `Begin` records after a merge into the parent. For example, `B@b2` capturing `R@r3` orders `R@r3 < B@b2` but never `R@r3 > B@b1`.
  - Keyed slots, queries, and integer and exact-version opens reuse the same per-slot rule.
- **Effective-history order.** The old `history.h` `select()` order (ancestors beyond a local base are newer, nearer layers first in ties) equals the draft's anchor and tie rule, so entry sets and order match.
- **Post-conversion merges.** "A later merge cannot change earlier fixed views" holds. Ordering evidence for an event pair in a fixed capture must be recorded at or before the later event, so a merge published after the capture cannot join that chain.
- **Unconditional "both observations" text.** Every remaining occurrence (171–174, 639, 688, 714, 754) now carries or is followed by the converted exception.
- **Equivalence and transitivity of `copy_compatible`.** It requires the same UUID and attributes, so comparing the child's effective binding against each reachable live binding detects every pairwise live conflict.
- **"Existing receivers are unaffected by a birth".** The claim holds: a new child adds no bindings to any existing receiver's live routes.
- **Satisfiability of the new qualification entries** (915–925, 940–946). Both are satisfiable as written.
- **Consistency of the inventory additions** with the cited requirement text.

## 3. Risks and next action

No blocking finding remains on this axis. The three P3s are text-only and can be folded into the next editorial pass without another review round. The residual risk is implementation fidelity: whether the old `history.h` order is reproduced exactly by the new anchor and tie traversal. The legacy fixture at lines 940–946 is the right guard for it. The tuple was unchanged at the end of the review. This review makes no implementation or release decision.
