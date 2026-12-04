# Native handles with mixed parent links — Safety-axis review

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `999949cb0f0d19d8414e60c78f2ccf61ac8f9dce`, blob `41970b4518477ec2776bf247fba7312130c6dec5`. Draft-stage design review, 4 December 2026. Prospective target `main`, GyldanDB alpha, release slot unassigned.  
**Baseline:** The workspace commit and member revisions listed below. Member sources were read by SHA.  
**Date:** 4 December 2026  
**Axis:** Safety. Independent, adversarial, read-only review of capture, history, publication, and recovery. The other axis runs in parallel and this report draws solely on the evidence below.

**Verdict: NO-GO** — Three P2 findings block. Non-owner child creation lacks a recoverable handoff after an uncertain publication, full read-order expansion can exhaust the provider on a small valid graph, and native effective-history traversal has no occurrence-aware contract.

---

## 0. Evidence base

I read the root `AGENTS.md`, `AGENTS_GWZ.md`, the canonical Safety prompt, and the entire committed draft. At the start and end, `git cat-file -t`, `git rev-parse`, and per-member `git rev-parse '<sha>^{commit}'` confirmed the exact object, blob, and reference revisions. The root and all member `HEAD`s matched the following tuple at both checks. `git show --format=fuller --name-status` showed only the draft addition. `git diff --check` for the draft commit returned no diagnostics. No builds or tests ran.

| Repository | Revision |
| --- | --- |
| gyldan-wz | `999949cb0f0d19d8414e60c78f2ccf61ac8f9dce` |
| gyldan | `0bd5385e1ddb3c7c78eb1f7ce23fc3eb467587ad` |
| gyldan-core | `f2305478717f8b80f56d044b4c008fffe1cda5cc` |
| gyldan-engine | `53901d62a03238bb02251edd756f87abb7d5b1b9` |
| gyldan-core-py | `8cdaf7d8b91072db6669c52f324e1dd74172fbaf` |
| gyldan-python | `777b2dc065629bf35355bea0a6c5d92370eb2221` |
| gyldan-test-py | `45e2b1489fe632aa4da58b79869718f162b0166a` |
| gyldan-shared | `29ecf672eed00660b03a4e6dfc80a367a3cb1741` |
| gyldan-shared-py | `8987b8896de26cddc2164c44b89704229290ad5d` |
| gyldan-catalog | `006c256a12771c791600989a469281354ffaaaf0` |
| gyldan-journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| gyldan-mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| gyldan-store | `955a6540818ab89589de968464f86e2ce41c99b6` |
| gyldan-query | `2acc9a6e1a669c3f8dd064178b1037b021b65cc2` |
| gyldan-docs | `38cba30e4c4fe1537c2864efc2fa307e8cd31376` |

I checked the following evidence with revision-qualified `git show` and `git grep`. Line references in this report refer to those revisions.

- Core requirements CORE-13, CORE-140–143, CORE-131–138, CORE-21, CORE-144–145, CORE-148, CORE-64 and CORE-61. Python requirements PYC-35, PYC-36 and PYC-40, plus the Python catalogue and history API’s sections on per-layer history and ordered parents. The Python reference capture in `gyldan-test-py/src/gyldan_testing/state.py:113–146` confirms the unique-handle refusal. I also checked the public handles guide and the Engine Memory plan’s creation, merge, and history decisions.
- Engine `database.h:228–295`, `:1167–1207`, `:2906–2948`, `:3417–3430`, `:3700–3795` and `:3954–4004`. These cover capture, historical open, uncertain outcomes, projection, child navigation and creation, effective-history entry points, and merge coordination. `transaction.h:494–498` writes the captured version at Begin. `model_view.h:197–219`, `:406–432` and `:1569–1589` show the current layer vector, ordered reads, and candidate deduplication. `history.h:108–134` and `:168–188` and `database_history.h:146–208`, `:276–304` and `:408–422` expose the effective-history assumptions.
- `unit_metadata.h:54–84` and `:103–113`, Engine `replay.h:127–169`, Shared `native_replay_plan.h:310–382` and `:456–481`, and Shared `native_open.h:1825–1859` establish what adoption, dependency progress, and ordinal evidence currently mean. Shared requirements SHR-32, SHR-99, SHR-61–69 and SHR-72 and Catalog requirements CAT-21, CAT-26 and CAT-65–67 constrain recovery, naming, and locking.
- Core `identities.h:12–40`, `schema/records.taut.py:17–27`, and `record_codec.h:520–538` confirm the limits of the existing list-shaped encoding. I checked the root journal conversion policy, `dev-docs/JOURNAL_FORMAT_UPGRADE_DESIGN.md:5–20` and `:28–57`, Shared `unit_files.h:20–43`, and `gyldan-shared-py/native/journal_upgrade.cpp:111–125`, `:517–537` and `:562–646`.

## Problem, requirement provenance, and scope

The operator requested a draft for creating native handles with ordered, distinct direct parents, each independently overlay or COW. A COW link freezes the whole selected parent view. The child and transactions preserve the captured branch views, including different immutable revisions of a shared ancestor. Reads remain child-first and ordered depth-first, with tombstones masking lower layers. The requested draft also covers qualification of the native and durable paths.

Native C++ uses one direct parent. The Python reference supports multiple parents with one child-wide mode and refuses a shared ancestor at different revisions. The proposed split between branch provenance and a read order addresses that concrete representational limit. The existing ordered model scan remains a viable consumer if the derived order avoids expansion of equivalent repeated subviews. Existing owner-journal adoption and prepared child headers provide a route for investigating reverse-edge discovery without requiring a new catalogue-wide durable authority. The native effective-history contract comes from CORE-148 and the Engine Memory plan and applies alongside Python’s explicit per-layer history.

The authorized changes are the workspace-root draft and the original reviews. All members are reference-only. The findings identify obligations for this design and its qualification plan. Later attachment, removal and reorder, the final API and wire encoding, and release assignment remain deferred. The Gearu alpha 13 release is outside this review.

## 1. Findings

### [P2-1] Uncertain owner publication has no recoverable handoff to other parents

**Location and invariant.** Draft lines 188–196, 212–225 and 263–265. Shared lifecycle and discovery must preserve exactly one adopted child, one ordering position per direct parent, and provable recovery after uncertain publication. CORE-21 requires direct children in creation order. CORE-13, CORE-141, CORE-143 and SHR-32 require a fresh session to recover when publication is uncertain, with stale objects retaining reads and releasing writers.

**State sequence and impact.** Process 1 creates `X` on `[A, P]`, with `A` as lifecycle owner and `P` as a non-owner. It allocates the next ordinal on `P`. The owner journal may have committed the creation when publication reports an uncertain outcome, before `P` has a derived reverse edge. Process 2 then tries to create `Y` on `[B, P]`. Both creations can share the same numbered frontier on `P`. The draft says to hold every parent authority through reconciliation, but the original session must release its locks for fresh recovery and cannot repair itself. Once the authorities are released, the draft supplies no complete evidence boundary by which process 2 can distinguish an adopted `X` from a merely prepared candidate or prove that no earlier publication to `P` remains undiscovered. Keeping the locks blocks recovery. Allocating on the strength of `P`’s journal or current registry can omit `X` or reuse its place. Current `children()` refreshes the selected unit’s registry, and the current Shared replay path proves adoption through the sole owner. These mechanisms cannot establish completeness across `A` and `B`. [Engine `database.h:2933–2942`, `:3723–3789`](../gyldan-engine/include/gyldan/engine/database.h#L2933), [Shared `native_replay_plan.h:320–345`](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L320).

**Required correction and closure.** Define what survives release of the original authorities, which fresh caller proves that prior committed owner publications affecting `P` have been found, and how that caller can proceed or return a named refusal when the evidence is incomplete. The committed source must preserve each non-owner’s creation order across different owner journals, whether by recording its ordinal or preserving an equivalent durable order. A candidate from the prepared-child inventory can lead to an owner proof if discovery completeness can be established. The draft can leave the choice of representation open. Qualify `[A, P]` followed by `[B, P]` across a second process and restart. Inject failure before owner commit and after owner commit but before reverse-edge repair, and keep the stale session alive. Verify no duplicate adoption, no ordinal reuse after a committed attempt, no child when non-commit is proved, and identical order from live discovery and journal-only rebuild.

### [P2-2] Full traversal expands a small valid graph into over a billion read layers

**Location and invariant.** Draft lines 101–114 and phase 1 at line 254. Engine capture and read-order derivation must support ordinary legal shared ancestry without imposing work proportional to every path when those paths carry the same immutable subview. The draft makes subgraph sharing optional, mandates full traversal first, and requires descending through every repeated occurrence even if its local scan is elided. The existing model uses a materialized layer vector. [Engine `model_view.h:197–219`](../gyldan-engine/include/gyldan/engine/model_view.h#L197).

**State sequence and impact.** Start with root `R`. Create `A₁` and `B₁` each overlaying `R`. At every next level, create two handles each overlaying both ordered handles from the previous level. With 30 pairs plus `R`, the graph contains 61 handles. All links are legal and the live occurrences of each shared subview use the same publication and ancestry. A full pre-order expansion of `A₃₀` has `3 × 2²⁹ − 1` layer occurrences. A child selecting two such branches with one COW and one overlay link inherits the same problem. Sharing subgraph storage alone leaves the prescribed traversal and its derived vector with more than a billion entries. Adding a valid child or capturing a view can exhaust the provider with no unusual local data, commits, or malformed input.

**Required correction and closure.** Keep the edge structure for branch projection and qualify a read-order derivation that skips an already processed equivalent captured subview, or provides equivalent bounded work for shared subgraphs. A distinct revision or a distinct captured subtree must remain independently observable. Under first-event rules, a second scan of a completely identical captured subtree cannot change a slot result. This also allows a local solution while preserving the existing ordered point and query scans. Qualify a repeated-diamond graph with an assertion on traversal or scan size, plus smaller fixtures where a repeated local revision has different descendants and where different root revisions supply a tombstone and a surviving value. Compare point lookups, keyed enumeration and query results with the full traversal on those small fixtures.

### [P2-3] Native effective history has no occurrence-aware progression rule

**Location and invariant.** Draft lines 140–169 and phase 2 at line 255. The Engine history provider must preserve CORE-148’s effective item-history behavior from the selected handle’s view. It must reconstruct committed item states subject to each occurrence’s bounds, omit hidden writes, and retain source `LayerChange` identity. The draft covers branch projection and explicit per-layer history. It leaves the separate native effective-history traversal unspecified.

**State sequence and impact.** Use the draft’s `C → A → R@2` frozen branch followed by `C → B → R@5` live branch. At `R@2`, a tombstone masks `y`. A later `R@5` transaction writes `y` and introduces visible `z`. `C.property_history(y)` must exclude the hidden `R@5` write, while `C.property_history(z)` must include its visible event. The native entry points call the effective cursor with the current view. That cursor refuses two occurrences with the same handle UUID, and state comparison matches the first coordinate with that UUID. Feeding both occurrences to the current cursor fails. Collapsing them to one coordinate either loses the visible introduction or risks reporting a write hidden by the frozen branch. [Core CORE-148](../gyldan-core/dev-docs/REQUIREMENTS.md#history), [Engine `database.h:3417–3427`](../gyldan-engine/include/gyldan/engine/database.h#L3417), [Engine `history.h:168–188`](../gyldan-engine/include/gyldan/engine/history.h#L168), [Engine `database_history.h:276–304`](../gyldan-engine/include/gyldan/engine/database_history.h#L276).

**Required correction and closure.** Specify which captured occurrences each effective-history step advances, how recorded bases and frozen cutoffs constrain those steps, and how the reconstructed child view determines whether an event contributes. Retain local event identity independently of branch provenance. This leaves the precise selector API open. Qualify both native item-history cursors and their convenience projections on the same mixed diamond. Traverse both directions and confirm that a retained snapshot still shows the effective state after newer ancestor commits. Cover an ancestor update reached by two equivalent live branches and verify that it does not create duplicate visible history.

## 2. Invariant analysis

- **Begin, COW birth and recapture.** The synchronization or validated-read requirement provides a defensible capture boundary. A writer that commits during capture cannot move an already selected live occurrence independently of another live visit in that capture. A frozen occurrence retains its stored selection. Once an attempt owns the referenced states, a later ancestor commit affects a new live capture. The draft requires preservation of referenced revisions and Shared’s existing journal retention supplies durable reconstruction evidence.
- **Read precedence and projection.** In the draft’s example, a frozen `R@2` event wins over later branches, its tombstone stops fallback, and a key with no higher-precedence event can reach `R@5`. Retaining both occurrences is sufficient to enforce those cases. Per-occurrence upper and lower bounds and exact COW subtrees give fixed reads a defined visibility boundary. Branch-qualified projection also recovers the selected subtree without including a later sibling.
- **Explicit merge and replay.** Refusing omitted or invalid destinations before mutation, capturing both source and destination, and publishing only to the chosen unit give a defined merge boundary. If a live ancestor advances after selection, replay still has the recorded source and destination versions. An implementation can use the newest required prefix of a shared unit to schedule replay provided it resolves each occurrence to its exact checkpoint. Exact topology, edge modes, COW subtrees and admissible revisions remain required even if a newer prefix is available.
- **Upgrade.** The draft requires a separate destination, preservation of the historical bases and merge results that can be recovered from the source, a tested path from every shipped format, a recognized-old diagnostic, and ordinary recovery of the converted catalog. The existing upgrade implementation supplies a concrete route through separate source reading, staging, and destination publication. The choice of next encoding remains a draft decision.

## 3. Risks and next action

The encoding still has to define validation for a purported normal capture containing two incompatible live visits to the same handle, and qualification needs to cover embedded capture evidence such as migration receipts. The draft already identifies admissible revisions and embedded consumers. The evidence does not establish another blocker independently of the three findings.

The authorized review round ends with the original reports. The lane owner should file this verdict and return the blockers to the operator for a decision.
