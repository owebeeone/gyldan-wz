# Native handles with mixed parent links — Consistency-axis review

**Review object** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `2a109f70e0e6aae841e87756022b90ed865f7cc4`, blob `1f6d761a6151217f1935a002c5e3f0b9ba43d748`. Draft-stage round 4. Prospective target `main`, GyldanDB alpha, release slot unassigned.  
**Baseline** The immutable tuple in the evidence section.  
**Date** 4 December 2026.  
**Axis** Consistency across the draft, controlling contracts and qualification. Independent, adversarial and read-only.  
**Verdict: NO-GO.** The prior P2 closes at design level. Two independent P2 findings block this checkpoint. Two previously filed P3 notes remain nonblocking.

## Prior-finding closure table

| Round 3 ID | Disposition in revised draft | Verified on the revised checkpoint | Status |
| --- | --- | --- | --- |
| P2-1 | Check prospective structural bindings independently of record validation, including when the receiver's winning definition stays unchanged. | Retraced the original `A`, `P`, `C` case. `P` freezes `A`, and `C` takes a frozen first link to owner `P` and a secondary live link to `A`. `C` defines text `Instrument.sample` and leaves the slot empty. The definition scan reaches committed `C` by the secondary link even though the owner route is frozen. `A`'s proposed numeric binding conflicts with `C`'s text binding before `A` can publish it or write `7`. The same invariant covers direct edits with no migration head, guarded migration under either policy, and schema-changing merge. A COW-only route stays outside live fallback. Draft lines 341–401, 420–480 and 818–839. | Closed at design level for the original schema-publisher case. |
| P3-1 | Carry forward the contract inventory. | Draft lines 93–101 and 632–641 describe the changes. PYC-34's pair-based version equality and hashing, SHR-101's one-parent constraint and SHR-64's journal enumeration remain unnamed. | Open, nonblocking. |
| P3-2 | Carry forward the direct native effective-history qualification entry point. | Draft line 732 still groups the general history fixture under Python provider interfaces. Lines 757–780 require an ancestor-sourced entry with a snapshot bound to `D`, which the pinned Shared Python wrapper filters out when the selected layer is `D`. The selected-merge fixture already names direct native history at lines 851–859. | Partially addressed, nonblocking. |

## Changed-range analysis

`04d438e23adbec10ee93793c2eb245028e29fdc0..2a109f70e0e6aae841e87756022b90ed865f7cc4` modifies the design document alone. The revision separates structural admission from record validation, extends the coordinated recheck to structural bindings, and adds the replay boundary, optional audit and focused qualification. These changes follow the operator's decisions.

**NEW ARCHITECTURAL root cause — child admission.** The structural invariant is enforced when schema changes publish, but the creation boundary can introduce the same incompatible live fallback by combining two already-committed parent schemas. This is distinct from missing a committed receiver in a schema publisher's scan.

**NEW ARCHITECTURAL root cause — historical interpretation.** The draft applies the new inherited-write rule to historical reads and translates old chains without defining how to preserve the old results. A legal single-parent journal can already record the merge observation that makes the two rules disagree. This defect is in the preserved merge and upgrade clauses, outside the latest textual changes.

## 0. Evidence base

The root commit and draft blob and all member commit objects resolved to the assigned tuple at entry and exit. All draft and reference reads used commit-qualified `git show` or `git grep`. The checkpoint lists only the design file, and `git diff --check` returned 0. The assigned prior Consistency report matched SHA-256 `27D0437E91246A44035E60F2CE7448E9E1A308393EF17F3A7EF280D76465938B` at entry and exit. The counterexamples below are static state traces. No builds, tests, writes or moving-HEAD evidence were used.

| Repository | Pinned commit |
| --- | --- |
| `gyldan-wz` | `2a109f70e0e6aae841e87756022b90ed865f7cc4` |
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

Read the full draft and changed range, workspace and review rules, and assigned prior report. Cross-checked `MIGRATION_CONTRACT.md` lines 511–523, 894–925 and 948–1036, `JOURNAL_FORMAT_UPGRADE_DESIGN.md` lines 5–11 and 28–57, Core requirements and `HISTORY_API.md`, Core Python requirements and catalog/history API, the Engine Memory plan, Shared and Catalog requirements, and the public migrations and handles guides. The decisive native source checks were Engine `migration.h` lines 71–77 and 505–545, `migration_publication.h` lines 345–454, `tests/migration_test.cpp` lines 299–369, `model_view.h` lines 406–435, `database.h` lines 228–273, 2538–2554, 3700–3770, 3970–3990 and 4157–4164, `replay.h` lines 129–169, and Shared Python `native/core_provider.h` lines 1886–1919.

## Problem, requirement provenance, and scope

The operator requested native child creation with independently live or COW direct links, ordered precedence, pinned and distinguishable shared-root captures, and durable history. The latest direction explicitly requires refusal at the point a newly incompatible live binding is introduced, even with no stored value. The controlling migration contract gives the concrete failure to prevent. The workspace journal policy and upgrade design require a supported conversion that preserves recorded history and values, while the operator preserved exact historical capture semantics.

The draft's committed-definition scan and existing per-unit admission authority are viable foundations. The child case needs the proposed receiver checked at its existing owner publication boundary. It needs neither a second verifier nor a dependency index. The journal case needs an explicit rule for old historical results where the same observations produce different winners. The report does not select a storage or wire mechanism. The design is the only editable product in scope, and the member repositories and prior report are evidence.

## 1. Findings

### [P2-1] A new child can introduce incompatible live fallback without a schema commit

**Location** Draft lines 9–32, 391–401, 422–468 and 658–669. The structural publication gate names direct schema commits, explicit migrations and schema-changing merges. The child publication gate validates parent eligibility, captures and owner publication. Its coordination with an in-flight schema change does not specify checking the new combination when no schema change is in flight.

Let `R` define `Instrument` and create `i` with no `sample` binding. Two sibling overlays of `R` independently define optional `Instrument.sample`, text on `B` and numeric on `A`. With no common live receiver, either edit can pass the proposed guard. Create `C` with a first live link to owner `B` and a secondary live link to `A`. Both parents are eligible and the slots are empty. The birth combines the incompatible definitions in one receiver for the first time. No schema transaction occurs at birth. Later `A` can write valid numeric `i.sample = 7` through its live path, although the first branch supplies `C`'s text binding. A resolver that instead rejects the combined schema on read still allows a durably adopted child with a conflict that the operator required admission to refuse.

Engine child admission is responsible for checking the proposed receiver's competing live bindings before the owner's `Child` publication. Keep the catalog scan committed-only for other receivers. Apply the check to the candidate itself using the already coordinated creation capture, and refuse incomplete evidence or conflict before adoption. Qualify the sibling setup with no concurrent schema writer, verify that no owner child entry becomes visible on refusal, and use the same shared definition on both parents as a positive control. The current single-parent create path at Engine `database.h` lines 3700–3770 identifies the lifecycle boundary. The future-write invariant comes from the operator's decision and `MIGRATION_CONTRACT.md` lines 968–981.

### [P2-2] The upgrade rule changes an old fixed view despite preserving every recorded capture

**Location** Draft lines 159–181, 527–540, 593–602 and 714–725. The new winner rule applies to historical reads. The stated conversion preserves coordinates and effects but specifies no rule for preserving historical results determined by first-match resolution.

Use a legal native single-parent chain `R → B → D`, with each child overlaying its parent. Let `R` create a record with declared `x`, `z` and `title`. Let `B` write `x = 1` and `z = 1` at `B@b1`. Merge only `z` from `B` into `R@r2`, then write `x = 3` at `R@r3`. Commit an unrelated `title` write on `D` at `D@d1`, whose base captures `B@b1` and `R@r3`. The current native `D.at(d1)` returns `x = 1` under CORE-133/134 and the first-match scan in Engine `model_view.h` lines 406–435. The old journal already contains the two merge captures at Engine `database.h` lines 4157–4164, decoded at `replay.h` lines 149–153. Under the draft, that evidence proves `B@b1` before `R@r2` before `R@r3`. Both writes remain eligible, so `D.at(d1)` now returns `x = 3` from the same coordinates. Effective history can also gain a root update that was previously masked.

The conversion and historical-read design must resolve this before promising preserved old views. `JOURNAL_FORMAT_UPGRADE_DESIGN.md` lines 28–36 and 52–57 calls for preserving source history and values at their historical coordinates. There is no missing source information to reconstruct in this example. Specify how old results remain recoverable, or obtain an explicit decision to change that upgrade guarantee and amend the affected contracts and user documentation. Qualify an old-writer fixture with the sequence above by comparing fixed lookup and effective history before conversion and after journal-only recovery. Keep the separate fresh mixed-parent example proving the intended new winner. The finding requires a semantic decision and a fixture, without prescribing a compatibility shim.

## 2. Invariant analysis

- The round-3 empty-slot failure is covered at the schema publisher's boundary. `copy_compatible` compares the exact definition UUID, name, type, shape, element/value types and reference target. The draft keeps validators separate, distinguishes unrelated same-named fields, covers masked keyed slots, and preserves alternative live routes past a frozen route. The coordinated recheck covers secondary admission and changed transitive receivers before publisher commit.
- Ordinary replay validates required captured dependencies and applies recorded effects. Draft lines 681–713 are consistent with Core replay and `MIGRATION_CONTRACT.md` lines 1016–1025 on distinguishing scan evidence from causal dependencies. The opt-in audit requires readable pinned views, reports incomplete scope and leaves replayed state intact. No audited conflict retroactively changes admission.
- Owner-only public listings and committed-definition discovery serve different purposes. The adoption record proves the known child, and secondary parent versions remain replay dependencies when recorded. Deferred Shared child storage and the catalog's header-only role are consistent with Shared proving committed adoption from journals.
- The temporal example still gives `R@10, B@8, R@20, A@3` under first-path ties, with `A` winning `label`, `C` reading rate 20 and the frozen `B` projection retaining rate 10. The repeated-diamond bounds match the specified fixture's 62 distinct subviews and 120 links.
- The migration-on-read example retains the exact source schema, target validation and receiver-local attachment. The draft preserves the ordinary query split between captured values and the provider's permitted class-schema view. Neither the structural check nor the audit authorizes a converter to read arbitrary external records.

## 3. Risks and next action

File this report and end the round under the operator's stop rule. The findings require decisions on structural validation when a child joins existing live parents and on legacy fixed-view results when the new precedence applies. The P3 inventory and native effective-history qualification notes remain nonblocking. This review makes no implementation or release decision.
