# GyldanDB persisted map insertion order — Code and Surface final re-verdict

**Verdict: GO.** The three original Code and Surface findings remain closed. The refreshed candidate preserves the public schema refusal and closes the owner-scope replay omission found during this review. I found no remaining Code or Surface blocker.

**Review object:** Workspace checkpoint `6b790590891ee6ab4cd569247288b5f1c29d3a42`, following `425d5fe665e511425482f1742a7cd22fb2d03997`. Target `main` for the next GyldanDB alpha.  
**Axis:** Independent, peer-blind, read-only Code and Python/Core Py Surface review.

## Prior-finding closure

| Finding | Verified on the final tuple | Status |
| --- | --- | --- |
| Code P2-1 | Selected and full COW merges still transfer a same-value move when migration vocabulary is installed and the record has no applicable migration head. A value-only transfer matching the receiver's inherited fallback now preserves that exact position. Repeating either kind of merge reaches the existing no-op comparison. | Closed |
| Code P2-2 | The separate receiving trial still receives the child projection's values, producing steps and symbolic placements. The final round leaves that handoff unchanged. Complete selection, incomplete refusal, canonical raw enumeration, ordered callback traversal and replay repeat remain covered by the prior fixtures. | Closed |
| Code P3-1 | Both provider option checks still normalize `QueryKey(None)` and `None` to the same selector and keep order in cache identity. | Closed |

## Changed-range analysis

The second remediation shares fallback adoption between native Set and merge, reserves the live frontier for an existing detached definition changed to a map, and validates replayed placements before installation. Test Py adds the frontier guard and extends its parity fixtures. Shared Py extends native late-entry and detached-definition qualification. Core, Core Py, the Python object layer and Shared have no second-round changes.

The final refresh changes only Engine's publication code, requirements and replay fixtures. It restores the established migration-tail refusal ahead of the speculative map probe and requires a recorded owner activation when the live producer would have emitted one. The refresh adds no public API, wire field or compatibility boundary. [Second remediation plan](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/dev-docs/MAP_INSERTION_ORDER_IMPLEMENTATION-RemPlan-2.md)

## 0. Evidence base

I verified all eight HEADs and the manifest changed-file sets at entry and exit. After the Engine refresh, I verified both the three-file refresh and the full second-round file sets against their manifests. I inspected committed sources and regression fixtures. I did not build, run tests or open catalogs. [Final tuple manifest](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof-tuple.json)

| Repository | Final reviewed HEAD |
| --- | --- |
| Workspace | `6b790590891ee6ab4cd569247288b5f1c29d3a42` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `34abdb8a0ee6bf80e8114a113c7fd6a3f45726b3` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `2437275209fef0d7db402974ecf5e8b085acdfe4` |
| gyldan-shared-py | `9660dfc83bc53bd9da90f9dac88ea03b18b8dd7a` |

## Problem, necessity, and authorized scope

The operator requires persisted Python insertion order, stable placement on a value update, append on same-value reinsertion, tagged keys and canonical raw enumeration. The accepted design preserves those rules through ordinary merges, admitted migration outputs and schema activation, with bounded best-effort order during an explicit same-attempt shape roundtrip. The baseline could discard a same-value move before it reached durable storage. The remediation protects the existing placement and publication boundaries the design introduced. It adds no release, decorator, application ontology or infrastructure prerequisite. [Base design and operator authority](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/dev-docs/MAP_INSERTION_ORDER_DESIGN.md:5), [Accepted revised design verdict](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/dev-docs/MAP_INSERTION_ORDER_REVISED-ReviewVerdict.md:3)

## 2. Invariant analysis

**Value-only merge and repeat.** A root holds a list and a live overlay exposes it as a map. The root later inserts a list key, which the overlay reads at its raw-incarnation fallback. A COW child of the overlay updates that key. On selected or full merge, the child's transfer equals the overlay's effective position. The receiving plan retains the overlay's raw incarnation and now authors the verified fallback with absent recipe before taking ownership of the value. It allocates no new position. A different transfer still goes through placement-changing import, including the ordinary same-value move with migration vocabulary installed. With equal value and equal effective placement, the repeated plan elides. The native fixture covers direct, selected and full updates, a retained pre-update capture, warm open and forced replay. [Native merge placement](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:3940), [Fallback lookup](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/model_view.h:771), [Native fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-shared-py/tests/test_map_order_review.py:29)

**Prospective binding collision and reader immutability.** In the existing native fixture, a COW source adds `channel` to a migration-managed parent while a live overlay already defines an incompatible `channel` on a derived concept. The intermediate freeze let the map probe see that prospective collision first, exposing `conflicting_definition`. The final freeze calls the established migration-tail guard first. It reads the valid pinned graph, classifies the contradiction in the prospective graph as `migration_conflict`, and refuses before publication. The fixture checks all three versions, the overlay descriptor, the receiving receipt and warm reopen. For an actual detached-definition change to map, the committed shape change independently triggers frontier reservation even if the sampled graph has no binding. Ordinary application fields named `shape` never enter the native schema-effect set. The new check leaves the COW boundary and fixed captures intact. [Guard order](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:2440), [Existing public refusal mapping](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/migration_publication.h:369), [Public collision fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-shared-py/tests/test_migration_merge_integration.py:228), [Detached frontier fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-shared-py/tests/test_map_order_review.py:89)

**Replay checks the owner activation even without a keyed Set.** In the intermediate freeze, a canonical schema-only list-to-map commit with its activation vector omitted could install the map. The new keyed-write check had no write to inspect. In the final freeze, replay applies the producer's owner-scope predicate to the exact predecessor and prospective view, then requires a recorded owner header for the affected collection. This refuses the omission even when the raw list slots have dormant authored positions that could otherwise supply an incorrect traversal. The two synthetic tests remove the header from a genuine commit, once over unauthored list slots and once over dormant authored positions. Both require the preceding list version, shape and keys to survive refusal. The stable-map missing-position and duplicate-claim fixtures remain in place. The guard runs before applying effects or installing the root. It checks recorded headers using the available owner view and does not recompute ranks or require descendant journals. [Producer predicate](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:1301), [Replay guard](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/include/gyldan/engine/database.h:4751), [Raw and dormant controls](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-cwpptnof/gyldan-engine/tests/database_test.cpp:2507)

## 3. Risks and next action

The Code and Surface result applies to the exact final tuple. The lane owner can combine it with the independent State verdict and the qualification record for the implementation gate.