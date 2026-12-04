## Prior-finding closure table

| Round 1 ID | Disposition in revised draft | Verified on the revised checkpoint | Status |
| --- | --- | --- | --- |
| P2-1 | Define effective receiver-bound history separately from selected-layer history. | Retraced the root transaction with one masked write and one visible write. The original fixture relied on the earlier first-match rule. The revised fixture preserves the same observable split under the authorized winner rule using `C@3`’s tombstone and the COW branch first. `R@5` contributes `z` once, and its effective snapshot retains `D`’s `title` with `y` absent. A non-touching publication still supplies a frontier anchor. Draft lines 338–383 and 508–529. | Closed at design level. The qualification entry point has a separate P3 below. |
| P2-2 | Preserve captured pending matching and the permitted class-schema view. | A pending instance of a staged derived concept still matches a query of its committed base. Core supplies both identities and marks the class unavailable. Python refuses materialization. Pending values for an instance of a committed concept can match with its committed descriptor. Draft lines 137–143, Core `CORE-146`, Engine `query.h` lines 502–538, and Python `objects.py` lines 322–333. | Closed. |
| P3-1 | Carry the incomplete contract inventory forward as nonblocking. | The graph still supersedes `PYC-34`’s pair-based version equality and hash. Owner-only listing changes the reach of `SHR-64`, and multiple links supersede `SHR-101`’s one-parent limit. Draft lines 93–101 omit these clauses. | Still open, nonblocking. |

## Changed-range analysis

The range `999949cb0f0d19d8414e60c78f2ccf61ac8f9dce..7943d61c1b42078323f03dd916c13484021521b6` modifies one document. It adds causal inherited-write resolution, occurrence-aware effective history, shared-subview traversal, the query metadata correction, owner-only child navigation, deferred Shared initialization, and the temporal and migration worked examples. These changes fit the authorized design scope.

Two new architectural root causes are open. The schema publication participant graph can diverge from owner navigation, and the causal proof rule leaves the effect of a recorded merge source unresolved.

# Native handles with mixed parent links — Consistency-axis review

**Review object** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `7943d61c1b42078323f03dd916c13484021521b6`, blob `3d0ff8d930bce22d4fe221ea36787c38a456ad69`. Draft-stage review for prospective target `main`, GyldanDB alpha, with the release slot unassigned.  
**Baseline** The exact immutable tuple below.  
**Date** 4 December 2026  
**Axis** Consistency across the proposed behavior, controlling contracts, and qualification. Independent and read-only.  
**Verdict: NO-GO.** Two P2 findings block the draft. Two P3 findings are nonblocking.

## 0. Evidence base

At entry and exit, SHA-qualified `git cat-file` and `git rev-parse` verified the root commit, its draft blob, and each member commit object. The checks matched both times. All design and source reads used SHA-qualified `git show` or `git grep`. This completed verdict supersedes the withholding caused by live checkout movement, which the operator placed outside the follow-up scope. `git diff --check` returned cleanly. The original Consistency report matched its supplied SHA-256. Verification was static.

| Repository | Pinned commit |
| --- | --- |
| `gyldan-wz` | `7943d61c1b42078323f03dd916c13484021521b6` |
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

Read the full draft, changed range, workspace instructions, and assigned original report. Checked Core `REQUIREMENTS.md` and `HISTORY_API.md`, Python Core requirements and catalogue/history contract, the Engine Memory implementation plan, Shared and Catalog requirements, the public handles and migrations guides, and the journal-upgrade design. The decisive implementation traces are Engine `database.h`, `query.h`, `history.h`, `database_history.h`, `migration.h`, `migration_resolution.h` and `replay.h`, Shared `native_open.h` and `native_factory.h`, and Shared Python `native/core_provider.h`.

## Problem, requirement provenance, and scope

The operator requested native creation with ordered direct parents, independently live or frozen links, pinned full branch views, and ordinary shared-ancestor cases at distinct revisions. Native’s single chain and the unique-handle `Version` cannot represent both root cuts. The branch graph addresses that limitation while retaining indexed local reads. The operator also required effective history, evidence-based inherited conflict resolution, owner-only child listing and preservation of existing record-local migration guarantees. The corrections below concern the draft and its qualification. Member sources are reference evidence. Final API and storage encoding, later topology mutation, implementation and release work remain outside this review.

## 1. Findings

### [P2-1] Owner navigation can omit a live secondary dependent from migration assessment

**Location** Draft lines 253–282, 400–412, 430–449 and 531–546.

Engine’s migration assessment must cover affected live receiving views before issuing an eligible token under `CORE-150`. At the pinned Engine revision, `database.h` lines 2381–2414 discovers receivers through child registries and recurses through overlay links. Publication reservation and recheck derive from the resulting pins at lines 2445–2494 and 3146–3165. The draft addresses writer selection for live branches, while prescribing no dependency discovery for this operation once navigation becomes owner-only.

Let `B` freeze `A`. Create `C` with `B` as its first, owning parent and a live secondary link to `A`. Let `C` select `A`’s effective schema and hold the only record with an existing value that a proposed `require_repair` validator would reject. Assess on `A`. Following the owner registry finds frozen `B` and stops there. It misses affected `C`, so reservation and recheck can agree on the same incomplete set. An eligible report can then authorize a change that the existing validator policy should block before publication. A refusal on a subsequent read arrives after that boundary.

Specify how Engine and Shared establish and recheck affected live dependencies for migration assessment and publication. The provider can derive this from owner-proven definitions during assessment while keeping public child navigation owner-only. An unprovable participant set needs the existing incomplete-scan outcome. Qualify the fixture after cold reopen. Verify that `A`’s child list omits `C`, that assessment identifies `C`’s blocking record, and that changes to the assessed participant invalidate the token.

### [P2-2] Merge source capture is missing from the causal proof rule

**Location** Draft lines 159–175, 355–369 and 387–399.

The Engine resolver must use recorded ordering evidence for both effective reads and history. Line 163 directs it to use the destination base for a merge publication, while the history rule calls for relationships evidenced by persisted captures. Core `CORE-64` distinguishes the merge’s destination base from its separately recorded source version. Engine captures both before calculating effects and writes both in the Merge record. Replay decodes them independently. See `database.h` lines 3972–3989 and 4157–4164 and `replay.h` lines 149–153.

Let `B` freeze `R@0`. `B@1` writes `x = 1` and `z = 1`. A selected merge copies only `z` to `R@1`. A later local `R@2` writes `x = 3`. Receiver `D` pins `B@1` first and follows `R@2` second, with both writes eligible. The recorded source places `B@1` before `R@1`, and root-local order puts `R@1` before `R@2`. Using the destination base alone leaves the `x` writes unordered and returns `1`. Applying the recorded proof returns `3`.

Define how the source observation contributes causal evidence while the destination base continues to bound the destination’s own ancestry. Use the same relation for read resolution and temporal traversal. Qualify this selected merge, subsequent root write, and matching lookup and history before and after replay.

### [P3-1] The contract change inventory is incomplete

Draft lines 93–101 should name `PYC-34`, `SHR-64` and `SHR-101` and identify the affected version and owner-navigation clauses. Qualify an exact captured graph round trip and owner-only navigation against the eventual revised contracts.

### [P3-2] The stated Python qualification path omits the effective ancestor entry

Phase 2 at line 481 points to Python provider interfaces for the history cases at lines 512–524. The pinned wrapper calls Core, then filters results to the selected source layer at `gyldan-shared-py/native/core_provider.h` lines 1898–1918. Selected-layer coverage through that wrapper can pass without observing the `R@5` entry bound to `D`. Assign the effective snapshot and cursor assertions to a direct native Core/Engine test, and keep the Python fixture for selected-layer parity.

## 2. Invariant analysis

- The temporal example produces `R@10`, `B@8`, `R@20`, `A@3`. The middle events are unordered by the records, and `C`’s first branch supplies the tie-break. `A@3` sees both and wins `label`. The newer eligible root write wins `rate`, and the pinned `B` projection retains `rate = 10`. The repeated-diamond fixture’s bounds are 62 distinct subviews and 120 direct links.
- The migration worked example is consistent for its declared authority and exact record-local path. Existing Engine read admission attaches the conversion to the receiving writable endpoint. The proposed mixed capture selects version 2 and validates the conversion before evaluation or exposure. The pinned version 1 views remain readable, rollback discards staged effects, and journal replay restores the committed receipt and values.
- Owner publication suffices to prove adoption of a known child. Secondary branches remain required for its exact capture and replay. Shared can defer initialization until an open or replay dependency needs the child. The migration publication gap in P2-1 concerns a separate operation.
- The conditional journal upgrade requirement preserves the workspace policy of a tested conversion from every shipped format, with separate old-format refusal and ordinary recovery of the converted catalog.

## 3. Risks and next action

File this report and stop the review lane under the operator’s one-round rule. The two blocking decisions concern migration publication coverage and merge-source causal evidence. Exact public version encoding and branch selection remain draft decisions.
