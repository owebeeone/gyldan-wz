## Prior-finding closure table

| Round 2 ID | Disposition in revised draft | Verified on the revised checkpoint | Status |
| --- | --- | --- | --- |
| P2-1 | Discover secondary and transitive live receivers from committed definitions, independently of owner navigation. | Retraced `P` frozen against `A`, with `P` owning `C` and `C` following `A` through a secondary overlay. The catalog includes committed `C` even though traversal through the owner stops at `P`. The detached trial on `C` rejects its invalid record, and publication rechecks the same capture under a fence shared with secondary-link admission. Draft lines 341–413 and 711–728. | Original counterexample closed at design level. This round finds a distinct structural-coverage defect. |
| P2-2 | Use both saved merge observations for causal proof, with eligibility bounded by the receiving capture. | Retraced `B@1` writing `x` and `z`, the selected merge copying only `z` to `R@1`, and `R@2` setting `x = 3`. The saved source proves `B@1` before `R@1` and hence before `R@2`. `D` sees `x = 3` despite its first link to `B`. The earlier fixed view keeps `x = 1`. Draft lines 159–172, 257–273, 508–518, 550–559 and 620–625 carry the same rule through lookup, history and replay. | Closed at design level. |
| P3-1 | Carry forward the incomplete contract inventory. | Draft lines 93–101 still omit PYC-34 and SHR-101. Lines 565–574 describe the owner-only effect but leave SHR-64 unnamed. | Open, nonblocking. |
| P3-2 | Carry forward the native effective-history qualification entry point. | The new merge-source case names direct native history at lines 732–738. Phase 2 still assigns history to Python provider interfaces at line 644, and the existing effective-history case at lines 669–692 has no direct native entry point assigned. The pinned Shared Python wrapper filters out ancestor-sourced entries. | Partially addressed, nonblocking. |

## Changed-range analysis

`7943d61c1b42078323f03dd916c13484021521b6..04d438e23adbec10ee93793c2eb245028e29fdc0` changes only `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md`, with 229 insertions and 16 deletions. The draft adds the strict default and deprecated opt-in, committed-catalog discovery, detached assessment, publication coordination, and the recovery playbook. It also integrates merge source evidence into lookup, history, replay and qualification. These changes match the authorized design scope.

**NEW ARCHITECTURAL root cause.** A complete committed-definition scan can still produce an incomplete migration participant set if it treats a change to the receiver’s effective schema as the inclusion criterion. Existing structural fallback protection applies even when that schema stays the same. The prior discovery defect omitted the receiver from navigation. The new defect concerns which receivers qualify for a structural check after discovery finds them.

# Native handles with mixed parent links — Consistency-axis review

**Review object** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `04d438e23adbec10ee93793c2eb245028e29fdc0`, blob `5b480f2537bbe58e9761199ab4737b1d12a73ccf`. Draft-stage review. Prospective target `main`, GyldanDB alpha, release slot unassigned.  
**Baseline** The immutable tuple below.  
**Date** 4 December 2026.  
**Axis** Consistency across the draft, its controlling contracts and qualification. Independent, adversarial and read-only.  
**Verdict: NO-GO.** One P2 finding blocks the draft. Two carried-forward P3 findings are nonblocking.

## 0. Evidence base

SHA-qualified `git cat-file` and `git rev-parse` verified the root commit, draft blob and all member commit objects at entry and exit. Both checks matched the assigned tuple. All design and reference evidence reads used SHA-qualified objects. `git diff --check` passed for the changed range. The prior Consistency follow-up matched the assigned SHA-256 `E3194CC855DD6AA27869344E92D757A50E23422BCEDE777D174E2675624211C8`. Verification was static. No tests or builds ran.

| Repository | Pinned commit |
| --- | --- |
| `gyldan-wz` | `04d438e23adbec10ee93793c2eb245028e29fdc0` |
| `gyldan` | `0bd5385e1ddb3c7c78eb1f7ce23fc3eb467587ad` |
| `gyldan-core` | `f2305478717f8b80f56d044b4c008fffe1cda5cc` |
| `gyldan-engine` | `53901d62a03238bb02251edd756f87abb7d5b1b9` |
| `gyldan-core-py` | `8cdaf7d8b91072db6669c52f324e1dd74172fbaf` |
| `gyldan-python` | `777b2dc065629bf35355bea0a6c5d92370eb2221` |
| `gyldan-test-py` | `45e2b1489fe632aa4da58b79869718f162b0166a` |
| `gyldan-shared` | `29ecf672eed00660b03a4e6dfc80a367a3cb1741` |
| `gyldan-shared-py` | `8987b8896de26cddc2164c44b89704229290ad5d` |
| `gyldan-catalog` | `006c256a12771c791600989a469281354ffaaaf0` |
| `gyldan-journal` | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| `gyldan-mapped` | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| `gyldan-store` | `955a6540818ab89589de968464f86e2ce41c99b6` |
| `gyldan-query` | `2acc9a6e1a669c3f8dd064178b1037b021b65cc2` |
| `gyldan-docs` | `38cba30e4c4fe1537c2864efc2fa307e8cd31376` |

Read the full draft and changed range, applicable workspace guidance, and assigned prior report. Checked relevant sections of `MIGRATION_CONTRACT.md`, `JOURNAL_FORMAT_UPGRADE_DESIGN.md`, the Core requirements and history API, Core Python requirements and catalogue/history API, Engine Memory plan, Shared and Catalog requirements, and the public migrations guide. The decisive source evidence is in Engine `database.h`, `migration.h`, `migration_publication.h`, `replay.h`, `tests/migration_test.cpp` and `tests/database_test.cpp`, and Shared Python `native/core_provider.h`.

## Problem, requirement provenance, and scope

The operator requested native handle creation with ordered, distinct overlay and COW links, pinned branch views and support for distinct captured revisions of a shared ancestor. The existing native single-parent model and unique-coordinate versions cannot express that capture. The operator separately authorized the strict-default migration policy, committed-definition discovery, read-only trials, coordinated publication, use of both recorded merge observations, and explicit recovery workflows. The current approval contract requires preserving live fallback compatibility through publication. The finding below uses the selected catalog scan and the existing Engine checks. It requires an explicit coverage rule, with no dependency index or independent verifier.

The only editable product in this round was the committed design. Member repositories served as reference evidence. Implementation, interface freeze, wire encoding, topology mutation, cross-record conversion, broader custom merge repair and release assignment were outside this review.

## 1. Findings

### [P2-1] Migration coverage can omit a live fallback whose receiver schema stays unchanged

**Location** Draft lines 341–369, 375–384, 437–444 and 711–728.

Engine migration preparation and publication must reject a newly incompatible live fallback even if the receiver’s selected definition stays unchanged and no affected slot contains a value. `MIGRATION_CONTRACT.md` lines 968–981 requires a separate structural check for guarded changes, compatible direct schema edits and schema-changing merges. `migration.h` lines 505–539 and 693–698 implements the check for affected pinned views. `migration_publication.h` lines 345–349 and 436–454 explicitly covers the unchanged receiver graph. The pinned single-parent regression at `tests/migration_test.cpp` lines 299–341 checks the empty-value case.

Let `A` define `Instrument` and create `i` with no `sample` binding. Let owner `P` freeze `A`. Give `C` a frozen first link to `P` and a secondary live link to `A`. On `C`, define an optional string `sample` and leave `i.sample` absent. Now `A` proposes its own optional numeric `sample`. `C`’s local binding still wins, so its effective `Instrument.sample` definition stays string. Its current records also have no `sample` value to reject. If the catalog scan identifies participants by changes to the effective schema and assessment checks only projected records, the draft permits either skipping `C` or passing it. A later valid `A` write of `i.sample = 7` can reach `C` through the live overlay beneath its string binding. That is the existing `migration_conflict`. Repeating the same participant selection under the publication fence leaves the conflict undetected.

Require the scan and recheck to include views whose reachable live fallback or migration authority can change, including a receiver whose local binding masks the publisher’s changed definition. Keep the structural check distinct from present-record validation, under both policies. Carry that coverage into the existing compatible-direct-edit and schema-changing merge guards whenever those routes are used. Qualify the empty-slot secondary-link case after cold reopen. Both policy variants must refuse publication, preserve the earlier captures and identify the conflicting receiver and property. An equivalent COW-only path should remain outside live fallback. Exercise the compatible intermediate route with a protected local binding and verify it also refuses.

### [P3-1] The contract change inventory still omits affected clauses

Draft lines 93–101 and 565–574 describe the changes but leave PYC-34’s pair-based version equality and hash, SHR-101’s one-parent limit, and SHR-64’s child-journal enumeration clause out of the inventory. Name these in the eventual coordinated contract update. An exact graph round trip with distinct occurrences and owner-only enumeration after reopen would exercise the affected clauses.

### [P3-2] Phase 2 still leaves an effective-history case on a filtered test path

Draft line 644 assigns phase 2 to Python provider interfaces and references the effective-history qualification at lines 669–692. The pinned wrapper filters out every history entry whose source differs from the selected layer at `gyldan-shared-py/native/core_provider.h` lines 1898–1918. This path cannot verify `R@5` as an ancestor-sourced entry with a state bound to `D`. Assign the full effective-history case to direct native Core/Engine qualification, as the new merge-source case already does. Keep Python coverage for explicitly selected-layer behavior.

## 2. Invariant analysis

- The revised scan catches the original missed participant even when the lifecycle owner is behind a frozen edge. The proposed publication fence shares per-unit authority with admission through secondary live links. The original race test can distinguish an admission before the final scan from one held through the publisher commit. The structural coverage in P2-1 is a separate condition.
- The proposal correctly identifies today’s `retain_existing` default and labels the change to `require_repair` as proposed. The existing Engine distinguishes untouched invalid stored values from invalid assignments and required conversion failures. The draft preserves those distinctions for the deprecated explicit opt-in. Public migrations guide line 110, `gyldan-python/src/gyldan/migrations.py` line 1062, and Engine `migration.h` lines 1239–1276.
- The selected-merge example is consistent with the stored evidence. Engine captures source and destination before computing effects, records them independently, and replay decodes both. The draft retains only the selected effects and preserves the destination base as ancestry. Engine `database.h` lines 3972–3990 and 4157–4164, and `replay.h` lines 149–153.
- The earlier temporal example still orders `R@10`, `B@8`, `R@20`, `A@3` under the first-path tie rule. `A@3` follows both middle events and wins `label`. The winning root write gives `C` rate 20, and the frozen `B` projection retains rate 10. The migration-on-read example still places the conversion in `C`’s writable attempt and preserves the two earlier fixed views. Draft lines 211–255 and 275–327.
- The recovery workflow distinguishes a pre-write seal failure, a proven noncommit and an unresolved result. Core and Shared support a fresh-session lookup of the exact unit and attempt, with incomplete evidence unable to establish noncommit. Explicit repair batches remain independent of the publisher attempt, and rolling back a later receiver conversion leaves the proven schema publication in place. Core requirements lines 140–164, Shared requirements lines 290–298, and `MIGRATION_CONTRACT.md` lines 749–764.

## 3. Risks and next action

File this report and close the round under the operator’s stop rule. The blocking design decision concerns preserving structural fallback coverage for live secondary and transitive links whose effective receiver schema stays unchanged. The exact public version and branch-selector forms remain future draft decisions.
