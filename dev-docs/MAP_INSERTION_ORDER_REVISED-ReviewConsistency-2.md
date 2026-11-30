# Map insertion order revised design — Consistency and Surface re-verdict

**Verdict — GO.** P2-8 closes at design level. The revised per-record gate prevents an ineffective selected merge from publishing a receiver-local conversion and preserves genuine order-only imports. The earlier P2-6 and P2-7 closures hold.

**Review object** `MAP_INSERTION_ORDER_REVISED_DESIGN.md` at `9c94dbcb39be4d9240486077b00da5cbc420171c`, targeting `main` for the next GyldanDB alpha. Independent, peer-blind, read-only design review on 30 November 2026, Australia/Sydney. Implementation qualification remains untested.

## Prior-finding closure table

| ID | Disposition claimed | Verified on the corrected design | Status |
| --- | --- | --- | --- |
| Consistency P2-8 | Compare authorized effects per record against the private logical receiver before composing or allocating durable placement. | An equal compatible scalar has no value, presence or placement difference. The gate closes before the receiver-local `a,b` conversion can attach a slot, rank, marker or receipt. A real selected order change still opens the gate. A different record's effective write cannot open this record's gate. | Closed at design level. |
| Consistency P2-6 | Retain the entire admitted movable sequence of a collection with an effective order request. | Reversing the first conversion step from `a,b,c` to `c,b,a` opens the gate. The later append `d` remains in the sequence even though its individual recipe matches. The allocator places it in the fresh suffix. An equivalent repeat elides. | Prior closure preserved. |
| Consistency P2-7 | Compare and attest the effective position and recipe from their single applicable owner. | An activation row supplies both fields during comparison. Its optional recipe survives the recorded commit and reaches the same receipt field on replay. An applicable row with absent recipe masks a dormant authored recipe. | Prior closure preserved. |

[Remediation plan](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED-RemPlan.md:5), [prior P2-8 finding](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED-ReviewConsistency.md), [focused qualification cases](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:57).

## Changed-range analysis

The diff from `fe6e4f51094950e02086e7ade23aae83128f87f3` adds the per-record logical comparison at lines 23–27, makes the fold conditional on that gate, and distinguishes comparison before attachment from final comparison against physical receiving state. Lines 45–55 specify retention of an existing authored pair under a non-map binding and reserve raw-incarnation fallback for the approved same-attempt shape roundtrip. The diff adds focused qualification cases for both corrections. The base document and the activation-row encoding and receipt clauses are unchanged. I found no new architectural root. [Merge gate and allocation](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:23), [authored metadata and roundtrip](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:45).

## 0. Evidence base

The initial temporary checkout was unavailable. I restarted against the persistent freeze and verified all heads at entry and exit with `git rev-parse`. I read committed objects with `git show`, inspected the changed range with `git diff`, and hashed the raw committed document bytes. The reviewed design SHA-256 is `8f254bbbdd9c8b4745213d5e8dffa08bc426cfb7ce5b5521bd2828224822f60c`. The base SHA-256 is `b80a544edc529d06b7b9bd01b0538a8e156c9b693522f3c4aad4ad47f3ab9d6f`. These are source and contract traces. I ran no tests or builds and wrote no files.

| Repository or object | Verified revision |
| --- | --- |
| Frozen review workspace | `9c94dbcb39be4d9240486077b00da5cbc420171c` |
| Prior amendment checkpoint | `fe6e4f51094950e02086e7ade23aae83128f87f3` |
| Base design checkpoint | `2310d97f8ee02eb3bde2bb66d746413b6f498d4f` |
| GyldanDB workspace | `0c559592fd3766bb25723f9ee91f994bf9ed547e` |
| gyldan-core | `a1ca59422f574e72182125ec5956d0b02300c73f` |
| gyldan-core-py | `3284868dbdfd0dca5100ca4bb36b9359e6240c9a` |
| gyldan-engine | `b25756cb5d991eaa3f3a186bf40036721caa4b0c` |
| gyldan-python | `357b759a8c03c2c11cc7baee5f2ce0e106a5a2f7` |
| gyldan-shared-py | `5b50b23ed06afb554d2849aeac3285865887ced3` |
| gyldan-test-py | `c96e420b793ff8ef8b03f2cc0eeaf8819a4439f1` |
| gyldan-shared | `e6a41aaedf018641202a3017feb35b0dba7c753a` |
| gyldan-journal | `0246714c7103c3e3aaf59915e49e802a935f2af2` |
| gyldan-store | `8feaba2c21ff45c1cc0172b23dd47711f1226af0` |

## Problem, requirement provenance, and scope

The operator requested persisted Python map insertion order, stable positions on update, append on same-value reinsertion, and deterministic best-effort composition across independent layers. The approved revision extends that result across an admitted migration path, records repeat provenance on its owning activation row, and relaxes exact order solely for the supported same-attempt list/map roundtrip. The original problem remains observable in the pinned source. Python flush elides equal values by key, and native commit preparation uses value-only folding. The P2-8 correction extends the existing private comparison in place. The non-map correction retains metadata already present on the raw slot of the same incarnation. Both fit the existing Core, Engine, provider and application codec boundaries. Decorator additions, application ontology, release work, and implementation stay outside this review. [Base authority](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_DESIGN.md:5), [operator scope decision](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER-ReviewVerdict.md:24), [Python flush](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:782), [Engine preparation](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:626).

## 2. Invariant analysis

**Original P2-8 case.** A COW child selects an unrelated compatible scalar on an existing record. The receiver's pending conversion would insert `a,b`, but the scalar agrees with the logical receiver. Native source projects the local patch, erases the equal selected write and exits before adding the local patch and receipt. Test Py likewise inspects the logical receiver, collects changed record IDs and attaches only that set. The amended text preserves this boundary with explicit checks for typed value, presence and authorized order. Its independent publication reasons are record-scoped, so an unrelated schema write or another record's change cannot cause this record to materialize. Physical receiving state becomes the application base after the gate opens. [Native comparison and exit](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_merge.h:513), [reference inspection and attachment](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_merge.py:512), [amended gate](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:23).

**Placement comparison and collection membership.** A standalone durable import compares the effective token and recipe. A transformed placement compares the member recipe and the baseline traversal projected onto the same selected keys. Those symbolic inputs are available before allocation, so an estimated rank or local candidate allocation cannot justify publication. A real equal-value move can open the gate through a different required token, recipe or selected subsequence. If a recipe and selected subsequence already agree, a separate effective value edit can publish while preserving placement. If the collection's selected order request differs, all of its admitted movable members reach the allocator, including individually matching members. This preserves the later `d` in the reversed two-edge case and the matching `d` in the narrow `c,d` control with an unselected `z`. Existing input completeness and conflict checks still apply. [Symbolic comparison and composition](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:25), [mapped-input admission](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_merge.h:172), [per-hop contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:1045).

**Durable ownership and the shape boundary.** An ordinary retained-incarnation update preserves the winning raw slot's authored pair. A list reader still traverses positions. A map reader that uses the raw pair continues to see it, and an applicable activation still supplies its whole pair. The committed list update introduces neither a placement request nor a receipt. The raw-incarnation fallback stays specific to the bounded same-attempt roundtrip. A genuinely committed list-to-map activation still initializes numeric order, and an ordinary stable-map reinsertion still appends. Final receipts continue to use the committed effective owner, so dormant authored metadata cannot replace activation provenance. [Raw slot resolution](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/model_view.h:350), [authored update and shape rules](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:45), [activation and receipt rules](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:37).

### Surface

The changed range adds no public operation, option or CLI surface. Explicit maps use the same guarded transaction and tagged-key API. Generated converter maps observe insertion order, and the raw migration view keeps canonical enumeration. The existing preparation, staging, commit and rollback workflow still applies. The correction changes whether an ineffective hop publishes, which restores the existing no-op behavior visible to the caller. [Python collections](/E:/projects/limbo/gyldan-wz/gyldan-python/dev-docs/REQUIREMENTS.md:575), [migration workflow](/E:/projects/limbo/gyldan-wz/gyldan-python/README.md:44), [base public behavior](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_DESIGN.md:17).

## 3. Risks and next action

Merge this re-verdict with the independent Safety verdict for the same checkpoint. The native, reference and forced-replay qualification in the design remains work for the implementation gate.