# Native handles with mixed parent links — Consistency-axis review

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at workspace commit `999949cb0f0d19d8414e60c78f2ccf61ac8f9dce`, blob `41970b4518477ec2776bf247fba7312130c6dec5`. Draft-stage design review. Prospective target `main`, GyldanDB alpha. Release slot unassigned.  
**Baseline:** The immutable reference tuple appears in the evidence section.  
**Date:** 4 December 2026  
**Axis:** Consistency across the proposed behavior, controlling contracts, provider paths, and qualification plan. Independent, adversarial, read-only review.

**Verdict: NO-GO** — Two P2 findings block the draft. One P3 finding concerns the inventory of contracts that would change.

---

## 0. Evidence base

At entry and exit, `git cat-file -t` confirmed the root commit, `git rev-parse <commit>:<path>` returned the expected blob, and `git rev-parse <sha>^{commit}` confirmed each member revision. Every repository’s `HEAD` matched its corresponding pinned commit on both checks. `git show --format=fuller --name-status` showed one addition, the draft. `git diff --check` returned no diagnostics. Source and contract evidence came from `git show <sha>:<path>` and `git grep` at the pinned commits. Verification was static.

| Repository | Reviewed commit |
| --- | --- |
| `gyldan-wz` | `999949cb0f0d19d8414e60c78f2ccf61ac8f9dce` |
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

- Read the full draft, root `AGENTS.md` and `AGENTS_GWZ.md`, and the member guidance found in `gyldan/AGENTS.md`.
- Checked Core requirements for versions and topology (lines 223–297), merges (331–373), history (375–433), query metadata (435–478), store properties and records (645–709), and exact-version alternatives (1255–1259). Checked Python requirements for versions, history, handles, and query metadata (lines 162–248 and 665–675), and the Python catalogue and history contract (75–135).
- Traced the Engine plan’s topology, capture, creation, history, merge, and query rules, along with the native paths in `database.h` for capture, historical open, snapshots, projection, child enumeration, creation, and merge. Checked `model_view.h` for ordered slot resolution and instance enumeration, `transaction.h` for `Begin`, `history.h` and `database_history.h` for item history, and `query.h` for carried schema metadata.
- Checked Core and Python `Version` constructors, Python reference capture in `gyldan-test-py/src/gyldan_testing/state.py`, Catalog requirements and header/inventory validation, the Core schema and child decoder, Engine replay, Shared adoption and prefix planning, Shared requirements `SHR-63`, `SHR-64`, and `SHR-101`, the public handles guide, and the workspace journal-upgrade design and pinned native converter.

## Problem, requirement provenance, and scope

The operator requested a design for creating native handles with ordered, distinct direct parents and independently chosen live overlay or frozen copy-on-write links. A COW link freezes the complete selected parent view. Transactions pin all occurrences, and ordered depth-first lookup preserves masking by a higher-precedence tombstone. These requirements apply when two paths reach different immutable revisions of the same unit.

The need for a representation change is demonstrated. Native Engine captures one parent chain. Both `Version` constructors reject repeated handle identities, and the Python reference refuses different publications of a shared ancestor. A single coordinate per UUID loses one occurrence and changes the specified read or projection. Flattened read traversal can still reuse Engine’s local lookup and enumeration. Effective history and query class materialization have additional established semantics, giving rise to P2-1 and P2-2.

Authorization covers the draft and the original review documents in workspace-root `dev-docs`. Member repositories supply read-only reference evidence. The identified corrections concern design text and qualification criteria. Both have localized routes using the proposed capture graph and existing provider responsibilities. The release, post-creation topology changes, final interface spelling, and storage encoding decisions are outside this draft-stage verdict.

## 1. Findings

### [P2-1] The history design covers selected-layer events but leaves native effective item history undefined

**Location:** Draft lines 158–169 and phase 2 at line 255.  
**Invariant and owner:** Core `CORE-34`, `CORE-36`, `CORE-37`, and `CORE-148` require Engine to produce effective recorded-visibility history across the receiver’s capture. It suppresses masked and ineffective events, emits a source change once, and owns a readable snapshot through the receiver’s effective view. Python’s explicitly selected-layer APIs separately return that layer’s local changes and historical fixed handles.

The draft defines selected-occurrence bounds and fixed handles for selected-layer history. It supplies neither the effective history rule for a graph nor qualification for the effective cursor. This gap reaches an existing native entry point. `gyldan-engine/include/gyldan/engine/database_history.h` lines 187–213 flatten the frontier and bases to coordinates. `gyldan-engine/include/gyldan/engine/history.h` lines 168–186 reject any frontier that contains the same layer twice. Lines 271–305 also assume every checkpoint’s ancestors occupy the remaining linear suffix. The draft’s own `C, A, R@2, B, R@5` capture thus fails at construction if passed to the existing cursor. Removing the repeated-layer check still leaves the suffix assumption and cannot preserve both cuts.

For a concrete case, let `R@2` supply `x`, let `C` commit `title`, and let `R@5` both update `x` and introduce `z`. Through the draft’s mixed capture, the `R@5` update of `x` is hidden by `R@2`, while the addition of `z` is visible. An `R@5` item-history entry for the visible effect must retain the receiver’s `title` and the `x` supplied through the frozen branch. Opening an `R@5` fixed handle alone loses those values.

**Required correction and closure:** Keep the selected-layer and effective history contracts explicit. State how the effective cursor uses occurrence-aware recorded frontiers to retain receiver state and derive contributing events, with each local source event returned once. Exact API spelling and traversal data structures can remain open. Qualify the mixed example with native instance and property cursors, including a hidden later root write, a visible later root write with the receiver override retained, and a shared event reachable through both paths.

### [P2-2] The query rule gives class materialization the pending value view

**Location:** Draft lines 111–114 and phase 2 at line 255.  
**Invariant and owner:** Under Core `CORE-146` and Python `PYC-42`, the provider carries the captured matching view and the permitted class-schema view separately. Pending values participate in matching. For the ordinary transaction path, object class metadata comes from the starting committed schema. A match for an uncommitted concept carries explicit class unavailability.

The draft directs predicates and materialization to use the same capture and pending state. Preserving the same captured ancestry is consistent with the contract. Applying the same pending state to class materialization changes it. Begin a transaction on a mixed child, stage a derived concept and an instance of that concept, then query an already committed base concept with a predicate satisfied by the pending instance. The match must include the pending instance and report that its class is unavailable. Following the draft’s common pending-state rule would allow construction from the pending schema. Dropping the match would also change the contract. Native Engine already implements the required split through `database.h` lines 2667–2679 and 3358–3369, and `query.h` lines 502–538 carries both view identities and per-concept availability.

**Required correction and closure:** Distinguish the captured value view used for matching and value reads from the class-schema view used to produce descriptors, preserving existing schema selection rules. Qualify both views on a mixed child while an overlay ancestor advances, including the pending-only derived match with class unavailability and a pending value on a previously committed concept that remains materializable.

### [P3-1] The contract change inventory omits direct Python and Shared clauses

**Location:** Draft lines 90–97 and phase 4 at line 257.  
**Invariant and owner:** The draft’s contract inventory should identify the normative requirements that would contradict the proposed behavior if carried forward verbatim.

`PYC-34` defines a `Version` by one pair per layer and specifies comparison and hashing by the pairs. The draft’s inventory mentions the shared-coordinate constraint in `PYC-40`, while leaving `PYC-34` unlisted even though the proposed graph must distinguish complete subviews. Likewise, `SHR-101` specifies a one-parent first build, and `SHR-64` says a parent’s journal names its children. The draft’s owner-only publication intentionally means a non-owner parent can acquire a child without receiving a journal record. Its Shared implementation paragraph recognizes the discovery work, but the contract inventory omits both affected Shared clauses.

**Required correction and closure:** Identify `PYC-34`, `SHR-64`, and `SHR-101` in the inventory and describe which guarantees change. Check that a version round trip and an owner-only creation visible from a non-owner parent can both satisfy the revised normative text.

## 2. Invariant analysis

- The worked example yields `C@1, A@1, R@2, B@4, R@5`. Lookup retains the older `R@2` value or tombstone when present, and falls through to `R@5` for a slot with no earlier event. A parent commit after Begin leaves that capture intact.
- The graph also handles equal local coordinates with different subtrees. Let `C` freeze `A@1` as it sees `R@2`, and let `C` follow `B@4` live, where `B` overlays `A@1` as it now sees `R@5`. The two `A@1` occurrences require separate branch projections. The draft’s cache and projection rules distinguish their subtrees. An optimization that skips the repeated local scan still descends to `R@5`.
- Historical integer open and full-view open have distinct meanings. The former uses the publication’s recorded base, including the creation capture before the first local change. The latter restores the named graph with per-occurrence visibility bounds and exact frozen cuts. A maximum-by-UUID rule would lose the bound on the frozen path.
- The proposed merge behavior preserves destination ownership. A full merge uses child-local effects, and a selected merge can copy the value supplied by an earlier frozen branch into another direct parent. The destination receives the numbered change. The child’s frozen views and topology persist, and subsequent live captures can see the destination’s new publication under the established precedence. This is consistent with the Core selection rules and the Python explicit-destination contract.
- The draft preserves semantic link order independently of lock order. It identifies the authoritative creation and derives all reverse edges from it. Catalog headers already have a list field, while header validation, inventory, journal records, and replay enforce current single-parent or UUID-order assumptions. The draft calls for changing those assumptions and preserving all required prefixes. Its conditional journal upgrade plan matches the root release policy.

## 3. Risks and next action

The branch selector, exact-version encoding, and Shared discovery mechanism are explicitly open. The draft can settle the two blocking behavioral contracts without selecting those mechanisms or assigning a release slot. The authorized next action is to file this original review and report the round for operator disposition.
