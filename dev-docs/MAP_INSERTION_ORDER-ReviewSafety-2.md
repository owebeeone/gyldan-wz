# MAP_INSERTION_ORDER — SAFETY-AXIS REVIEW

**Review object:** `MAP_INSERTION_ORDER_DESIGN.md`, revised draft at `c664e9d2f043a74b733e046cd537f651f5aa8f87`  
**Date:** 2026-11-30, Australia/Sydney  
**Axis:** Independent, adversarial, read-only review of publication, recovery, inheritance, and failure behavior.  
**Verdict: NO-GO.** Two P2 findings remain open. I pre-commit to GO on a revision that resolves P2-1 and P2-3 as specified and preserves the closed P2-2 invariant.

## Prior-finding closure

I replaced the round-one Safety reviewer and retraced each original counterexample from the filed report.

| Finding | Original counterexample retraced against the revised rules | Disposition |
| --- | --- | --- |
| P2-1 | A no-head root commits sparse list keys `0, 3, 8`, then sets the definition’s shape to map. In the pinned Engine, shape-only metadata writes leave the keyed values in place and the direct guard can return before requiring migration authorization. Draft lines 44–58 now require activation rows in the schema publication, preserve the old root for fixed captures, and initialize the built-in `properties` and `extends` maps at bootstrap. This closes the original missing-token sequence. An existing overlay with a separate activation can still pick up an inapplicable ancestor header. | **Open.** See P2-1 below. |
| P2-2 | A pinned cursor observes `a, b`. An ordinary same-value reinsert moves `a`, making the live target `b, a` with the same canonical key set, values, and owning layer. The pinned comparison would accept those as equal. The revised ordered witness differs in sequence and placement. If the old result needs a new attachment, the comparison now refuses before the candidate and dependencies attach. The final committed witness and patch digest include the admitted effects, including later writes in the attempt. Replay consumes recorded results. | **Closed at design level.** Acceptance case 4 remains an implementation gate. |
| P2-3 | The original receiver has `base` at rank 1 and local `p` at rank 2. A receiving converter over the older COW child emits `c`. Draft lines 84–94 promote `c` under receiving authority above captured high-water, preserve `p`, and reuse the recipe on an equivalent repeat. The child-only projection of `x` also receives a parent-owned token, so a later native `y` allocation on the child cannot reuse that complete token. Both original collision sequences are addressed. The revised recipe can still reuse part of a changed replacement and produce a traversal the converter never supplied. | **Open.** See P2-3 below. |

## Changed-range analysis

The comparison uses the original clauses and counterexamples quoted in the filed Safety report and the revised ranges below. The original draft SHA is absent from the revised checkpoint’s Git object store, so this is a clause-level comparison.

- Draft lines 30–58 separate raw incarnations from placement and add a pinned activation directory, scope headers, provisional views, and bootstrap metadata. These changes address the original missing-token defect. P2-1 concerns applicability between independently authored activation scopes within that same design.
- Lines 66–74 and 98–104 define ordered observations, finalized receipt witnesses, and record-driven replay. The old cursor case is addressed while raw key observation stays canonical.
- Lines 82–94 add receiving-only promotion, stable repeat identity, and durable provenance. The original allocation collision is addressed. P2-3 concerns the same promotion rule when placement identity is reused across different valid output sequences.
- Lines 106–129 identify the contract and provider touch points, keep decorator parity independent of the pinned baseline, and enumerate closure cases. Both remaining findings belong to the two existing Safety root causes. I found no third new architectural root cause.

## 0. Evidence base

`git -C <directory> rev-parse HEAD` matched every row at the start and end. I read the revised design, remediation plan, and prior Safety report via `git show c664e9d2:<file>`. Source traces used pinned Git objects. No files were written and no tests or builds were run. The sequences in this report are source-derived.

| Repository | Revision |
| --- | --- |
| Workspace | `0c559592fd3766bb25723f9ee91f994bf9ed547e` |
| gyldan-core | `a1ca59422f574e72182125ec5956d0b02300c73f` |
| gyldan-core-py | `3284868dbdfd0dca5100ca4bb36b9359e6240c9a` |
| gyldan-engine | `b25756cb5d991eaa3f3a186bf40036721caa4b0c` |
| gyldan-python | `357b759a8c03c2c11cc7baee5f2ce0e106a5a2f7` |
| gyldan-shared-py | `5b50b23ed06afb554d2849aeac3285865887ced3` |
| gyldan-test-py | `c96e420b793ff8ef8b03f2cc0eeaf8819a4439f1` |
| gyldan-shared | `e6a41aaedf018641202a3017feb35b0dba7c753a` |
| gyldan-journal | `0246714c7103c3e3aaf59915e49e802a935f2af2` |
| gyldan-store | `8feaba2c21ff45c1cc0172b23dd47711f1226af0` |
| Draft checkpoint | `c664e9d2f043a74b733e046cd537f651f5aa8f87` |

- Core child visibility and merge selection at requirements lines 310–347. Engine raw schema link resolution, descriptor reads, ordinary admission, frontier capture and holds, bootstrap, and publication at `schema.h` lines 144–159 and 207–227 and 526–623, `model_view.h` lines 350–401, `transaction.h` lines 486–499 and 626–679, and `database.h` lines 1095–1111 and 2134–2353 and 3231–3285. [Core visibility](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:310) · [Engine schema](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/schema.h:144) · [Frontier capture](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:2134)
- Migration contract lines 62–68, 274–321, 815–827, and 955–1066. Native evidence and capture comparison at `migration.h` lines 910–950 and `database.h` lines 1606–1717. Detached merge calculation and final selection at `migration_merge.h` lines 172–265 and 500–572. The existing stale-cursor and receiving-only merge examples are at `database_test.cpp` lines 1143–1166 and 852–939. [Migration contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:62) · [Ordered observation boundary](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:910) · [Receiving conversion](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_merge.h:249)
- Python collection decode and flush at `objects.py` lines 616–630 and 782–811. Shared ordinary and replay encoding checks at `journal_adapter.h` lines 361–375 and `native_replay.h` lines 106–119. [Python staging](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:782) · [Ordinary journal admission](/E:/projects/limbo/gyldan-wz/gyldan-shared/include/gyldan/shared/journal_adapter.h:361) · [Replay admission](/E:/projects/limbo/gyldan-wz/gyldan-shared/include/gyldan/shared/native_replay.h:106)

## Problem, requirement provenance, and scope

The operator requires insertion order across Python save and reload, position stability on updates, and a move to the end on same-value deletion and reinsertion. The operator accepts deterministic layered composition, approved preserving list positions when a schema activates a map, and requires order-sensitive migration freshness and receipts. Source work is conditional on design acceptance.

The draft records a fresh-catalog reproduction, and the pinned code explains it. Engine `keys()` sorts effective keys canonically, the Python map decodes entries in that order, and both Python staging and Engine publication can elide the same-value operation. A Python-only reader or historical scan cannot reconstruct the discarded effect. A handle-local store property has no existing layered visibility or merge behavior. The proposed per-slot metadata and atomic activation effects extend the publication machinery that already supplies value visibility and replay. [Draft evidence](/C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-2-60m90mgq/MAP_INSERTION_ORDER_DESIGN.md:11) · [Canonical traversal](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/model_view.h:376) · [Effect preparation](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:626) · [Store-property scope](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:645)

The required changes reach Core logical records, Engine storage and versioned reads, Python staging and both provider implementations, migration evidence, and Shared format admission. Journal framing and Store publication can carry the new data through existing mechanisms. The incompatible alpha boundary comes from the workspace release policy. The direct schema API supplies the baseline without the deferred decorator patch. Release packaging and task ontology remain outside the authorized work. The exact scope-resolution and promotion-identity algorithms are design choices. Neither can rely on new schema restrictions or converter determinism without authority. [Workspace release policy](/E:/projects/limbo/gyldan-wz/AGENTS.md:3) · [Draft implementation boundary](/C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-2-60m90mgq/MAP_INSERTION_ORDER_DESIGN.md:106)

## 1. Findings

### [P2-1] Ancestor activation can displace an unchanged overlay’s active order

**Location.** Draft lines 46–56 and 100–102. Activation emits ordered sequences for affected views. Headers identify the target binding UUID and the named scope’s before-vector. The resolver can take an ancestor scope from captured ancestry and orders different publications by coordinate coverage. The design gives no rule that excludes an ancestor header from an existing overlay whose own schema keeps its effective binding stable. Nearest named scope only resolves competition inside one publication.

**Reproduction.** In a fresh no-head root `R`, populate `X.items` under list definition `Q` with keys `0, 1, 2`, then detach `Q`. The raw keyed slots remain. Keep a map definition `P` for `items` visible through a separate concept. Create overlay `C`, attach `P` to `X` in `C`, and move `0` to the end. `C` has a committed activation and traverses `1, 2, 0`. Now attach the same `P` to `X` in `R`. `R` activates the same raw population, while `C` still resolves its own property link to `P`. This creates no newly incompatible live write path. Before attachment, `R` has no binding through which to write ordinary `X.items` values. Afterwards it uses the same `P` as `C`.

The pinned schema stores attachments as keyed references to property definitions. Removing an ordinary attachment has no value-slot deletion effect. Under layered precedence, `C`’s attachment continues to win. `R`’s new sequence and `C`’s existing sequence both name `P`. The new `R` header’s before-vector contains no `C` coordinate, and `C`’s earlier header cannot cover the later `R` publication. If both headers apply through ancestry, the prescribed resolver reports inconsistent state. Favoring the new root header could instead move `0` ahead of the surviving inherited keys, because its child-owned incarnation misses the root row while the root’s new placements displace the inherited keys’ previous positions. The version checks can all succeed because these are serialized commits. [Draft scope resolution](/C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-2-60m90mgq/MAP_INSERTION_ORDER_DESIGN.md:46) · [Property attachments](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/schema.h:144) · [Attachment admission](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/schema.h:545) · [Removal](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:501) · [Layer precedence](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:310)

**Required correction and closure test.** Define a replayable applicability rule per activation and collection that preserves the active scope of an existing unaffected overlay. Specify how a later child inherits that decision and how fixed or COW captures select it. Record the decision at publication if it cannot be derived from captured topology and schema provenance. Run the sequence above. Assert root order `0, 1, 2`, preserved live child order `1, 2, 0`, no child-local publication, and the same order for an overlay later created under `C`. Verify fixed and COW captures, warm reopen, and forced replay.

### [P2-3] Partial recipe reuse can scramble a valid transformed replacement

**Location.** Draft lines 51, 66, and 86–90. A generated map replacement uses the converter’s supplied order. For a provisional merge, an unchanged per-key recipe obliges reuse of the receiver’s existing placement. The recipe includes the key and its unfiltered placement-operation ordinal. It does not bind the placement to the replacement order around that key.

**Reproduction.** Use the pinned receiving-only conversion path. The receiver is already at the new schema with an empty output map. Its COW child has a selected old scalar input that authorizes the entire replacement map. An approved converter over that same old child capture produces `a, b, c` on the first merge. On a fresh invocation it produces `c, b, a`, with the same key values, upstream reads and transition chain. For example, a test runner can supply these two valid outputs on successive invocations and keep the second order thereafter. The migration contract permits fresh Python invocations to produce different valid results and requires revalidation.

The key `b` has placement-operation ordinal 2 in both unfiltered traces and therefore has the same recipe. The rule reuses `b`’s existing rank. The `c` and `a` recipes change and acquire new ranks above the receiving high-water, in that order. The committed traversal becomes `b, c, a`. All three keys were admitted for replacement, so the result violates the supplied sequence without any concurrent or destination-only insertion. A refusal solely because two fresh valid outputs differ would change the existing migration contract. The underlying source builds a fresh conversion capture for the merge and authorizes the declared outputs from a complete selected input. [Draft replacement rule](/C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-2-60m90mgq/MAP_INSERTION_ORDER_DESIGN.md:66) · [Draft recipe and allocation](/C:/Users/gianni/AppData/Local/Temp/gyldan-map-order-review-2-60m90mgq/MAP_INSERTION_ORDER_DESIGN.md:86) · [Fresh invocation contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:62) · [Selected input and detached conversion](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_merge.h:172)

**Required correction and closure test.** Make placement reuse preserve the ordering constraints of the admitted replacement. One option is to identify the unfiltered ordered replacement group in the recipe and allow older placements to survive only where compatible with the newly admitted order. Specify how the rule handles a partial selection, an equivalent selected/full repeat, and a value-only change. Run the sequence above through both selected and full merges. The second invocation must commit `c, b, a`. A subsequent equivalent result must elide, including after reopen and replay.

## 2. Invariant analysis

- The existing frontier capture walks live overlays and stops at COW boundaries in direct mode. Publication holds and the recheck cover descendant topology, versions, and storage generations. A child write or registration between capture and final publication cannot simply be treated as part of the old activation plan. P2-1 instead uses commits that pass those controls.
- Matching a winning raw slot’s incarnation preserves activated placement on a lower-layer value update. A committed deletion and later insertion change the raw incarnation and keep an old activation row from reviving. A fixed view keeps the older raw slot, binding, and root together.
- Making placement part of effective slot comparison covers same-value moves and preserves ordinary equal-value elision. The final plan supplies publication and replay with resolved tokens. The warm and replay admission paths have existing application encoding guards to extend before writes can proceed.
- Ordered observation and full output-map witnesses address the original stale-cursor and receipt defect. Publishing the receipt after final placement resolution binds unchanged survivors and later writes in the accepted attempt. Recovery can consume those records without re-running a converter.
- Receiving allocation resolves the original provisional-token collision. Durable source copies retain their placement, provisional placements acquire receiving ownership, and equal ranks from independent origins remain distinguishable. The remaining defect is the relative ordering of reused and newly allocated placements in a changed replacement.

## 3. Risks and next action

Revise the activation applicability and transformed replacement reuse rules before source work on `main` for the next GyldanDB alpha. Add the two counterexamples to the acceptance cases and preserve the ordered migration freshness and receipt rules through re-review.