# Mixed-parent handles, Slice 2 — Code-axis review

**Verdict — NO-GO.** P0: 0. P1: 0. P2: 6. P3: 1. The tracked-query path can return an incorrect value under a new exact version. The C++ graph accessor can also expose dangling UUID storage through an ordinary value copy.

**Date and target.** 5 December 2026. Review branch `codex/mixed-parent-handles`, intended for `main`, GyldanDB alpha. No release slot or backport was assigned.

## Evidence and scope

I reviewed the following committed ranges read-only. `gwz status` reported a clean workspace and `git rev-parse HEAD` matched all five revisions at both ends of the review. The State reviewer ran peer-blind. I did not request or use its current report.

| Repository | Base | Reviewed HEAD |
|---|---|---|
| Workspace | `8568301` | `19e2b4ec5a501ad07aa40a815a36c79478f37460` |
| Core | `d1810ce` | `9ebc52ccb21d96a978cd6a85cb7f8f44b9155c7a` |
| Core Py | `81f1cf0` | `310e15fcadc19fef33fd291789fbbd8a2ef5ee41` |
| Test Py | `1726579` | `e1e6712b2c72313e3013ea65f4ac1a8406e4f0f0` |
| Python facade | `1ecd1d8` | `3fd9eaeb27db90626f22e6c6e12f321c808bd492` |

The operator accepted `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` and `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` and requested integrated implementation. A UUID-to-change map loses the distinction between branches observing the same publication with different ancestry. The graph value, wire schema, Reference resolver, caller updates and contract amendments address that concrete problem. The implementation plan assigns Shared requirements to Slice 2. Native provider integration, journal conversion and format activation have later slices in the atomic landing. The documented detached-definition race remains an open operator exception.

I used `git diff`, member-local `rg`, direct source reads and fixture hashes. I ran no builds or tests. The lane owner reported 68/68 native Core tests, 224 passing Core Py and facade tests, and an exact-tuple Reference run with 350 passed, one skipped and one failed. P2-3 traces the reported failure.

## Findings

### P2-1 — Tracked queries can reuse a stale value when an earlier occurrence advances

**Location.** Core Py `src/gyldan_core/graph.py:610`, `:630` and `:743`. `_layer_changes` takes one maximum per handle. `advance` reuses the old records when the resulting change set is empty.

**Reproduction.** At `R@1`, create `Q` with a COW link to `R`, and `P` with an overlay link to `R`. Before either writer advances, create `D` with direct overlay links ordered `[R,Q,P]`. Let `Q@1` and `R@2` write different values to the same existing slot `x`. The two writes are causally independent. Hold the local changes of `D`, `Q` and `P` constant. Open these exact `D` graphs:

| Graph | Direct `R` | Via `Q@1` | Via `P@0` | Winner of `x` |
|---|---|---|---|---|
| G1 | `R@1` | `R@1` | `R@2` | `Q@1` |
| G2 | `R@2` | `R@1` | `R@2` | `R@2` |

Both satisfy the birth and publication floors checked by Reference `state.py:_open_version`. In G1 the first occurrence admitting the competing `R@2` write comes after `Q`. In G2 it comes first. Evaluate a tracked selection projecting `x` at G1, then advance it to G2. The per-handle maxima are identical, so `advance` returns the G1 value tagged with G2.

**Remedy and closure.** Compare bounds along corresponding ordered edges, memoizing old/new node pairs. Include each newly admitted local change in dependency checking even if another path already admitted it. A conservative full reevaluation on an occurrence change the fast path cannot classify is also correct. Assert that `advance` produces the same G2 value and delta as fresh evaluation, and that the G1 result remains unchanged.

### P2-2 — Copying the generated graph from a temporary C++ Version leaves dangling UUIDs

**Location.** Core `include/gyldan/core/version.h:153` and `include/gyldan/core/generated/cpp/api.hpp:195`. `graph()` returns a reference even on temporaries. Copying the generated `CaptureGraph` copies its vectors but leaves each node’s `std::string_view handle` pointing into `Version::State::bytes`.

**Reproduction.** `auto graph = Version::from_bytes(raw).graph();` destroys the sole owning `Version` at the end of the statement. `Version restored(graph);` subsequently reads the freed UUID bytes. Keeping `raw` alive does not retain the separate state buffer. The adjacent `RecordDocument` already prevents this temporary-access pattern in `record_codec.h:727–736`.

**Remedy and closure.** Give exported graphs an owning lifetime or restrict the borrowed accessor to lvalues, delete temporary access, and document that copied generated records still borrow from a retained `Version`. Check the other reference-returning accessors on temporaries in the same API. Add either a compile-time regression rejecting the dangling expression or a runtime ownership test that destroys the original and still round-trips the export.

### P2-3 — The provider and shared conformance suite require different reasons for the same composed cycle

**Location.** Core Py `src/gyldan_core/conformance/layer_cases.py:126`, Reference `src/gyldan_testing/_migration_schema.py:367`, `_migration_publication.py:709`, and `tests/test_layers.py:125`.

A receiver commits `Left extends Right`. A publisher then proposes `Right extends Left`. Each local proposal is independently valid, but the live receiver would inherit a cycle. The shared case expects `migration_conflict`; the Reference raises `concept_cycle` and explicitly preserves that reason. The Reference-specific secondary-parent case requires `concept_cycle`. The full-suite failure has a source-level explanation. Both cases require refusal before publication.

**Remedy and closure.** Establish one reason for a composed concept-inheritance cycle and use it for primary and secondary live paths. `concept_cycle` fits the existing distinction from incompatible property definitions, whose `migration_conflict` diagnostic requires two bindings. Document the choice, assert the structured reason in both tests and retain the version and historical-schema assertions. Run both cases and the full Reference suite.

### P2-4 — Birth-conflict diagnostics omit the two property representations

**Location.** Reference `src/gyldan_testing/_migration_schema.py:427`, `_check_birth_bindings`. The accepted design’s *Structural live binding* rule requires the affected receiver, live path, concept/property, and **both definition identities and representations**.

For the design’s sibling case, let `P` define text `sample` and `A` define numeric `sample`, then attempt a child with live links `[P,A]`. The error includes the path, concept, slot and UUIDs. Its message ends with `selects {current.identity}; live fallback supplies {inherited.identity}`. It omits which UUID denotes text and which denotes numeric. The ordinary publication path already formats this information in `_migration_publication.py:_describe_fallback_binding`.

**Remedy and closure.** Share the binding formatter with birth admission. Extend the birth test to assert both identities and types and the full live path, together with absence of a child listing entry after refusal. Include a same-type, distinct-ID control.

### P2-5 — Building the public Reference Version repeatedly expands shared ancestry

**Location.** Reference `src/gyldan_testing/state.py:93`, Core Py `src/gyldan_core/version.py:123–145`, and Reference `tests/test_layers.py:110–122`. The design’s bounded-traversal case measures work performed to capture the 30-pair diamond.

Every `_View.version` first builds each parent’s complete public `Version`. `Version.compose` then iterates every node of every parent graph to import them. In the specified diamond, the receiver’s two direct parents each already have a 60-node graph. The outer compose alone visits 120 parent rows before constructing the 62-node result. Earlier recursive compositions add further work. The test counts unique nodes and links **in the result**, so it passes even when building that result repeatedly traverses the same ancestry.

**Remedy and closure.** Build the public version from the receiver’s captured view DAG in one memoized postorder traversal with structural interning. Count actual source-subview expansions and direct-edge visits during cold public `get_version()` construction. The 30-pair case should visit at most 62 subviews and 120 direct links at that stage. Repeat at a smaller depth and retain the canonical byte-order assertions. Native work counters remain in Slice 3.

### P2-6 — The Shared contract still forbids the topology this checkpoint freezes

**Location.** Workspace `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md:102` and `:587` explicitly assign the SHR-64 and SHR-101 requirements amendment to Slice 2. Shared `dev-docs/REQUIREMENTS.md:524–530` still says a child has one parent and defers multiple parents. SHR-64 at `:551` says the parent journal lists its children without distinguishing owner from secondary links. The first-build limitation is repeated around `:1177`.

A provider implementer following SHR-101 would reject every multi-link child permitted by Core. The contradiction is in the frozen requirements and can be corrected independently of the later Shared implementation.

**Remedy and closure.** Amend the assigned Shared requirements to describe ordered distinct parent IDs, immutable per-link modes in committed creation history, and first-parent-only ownership, journaling and listing. Distinguish the contract from current native implementation status. Check the first-build summary and the workspace dependency contract for agreement. This finding requires no early native activation.

### P3-1 — Public API sketches omit the new overloads and leave exact-open validity unresolved

**Location.** Core `dev-docs/REQUIREMENTS.md:897`, `:947`, and `dev-docs/HISTORY_API.md:109`. The Python sketch in Core Py `dev-docs/REQUIREMENTS.md:545–552` likewise omits `path` from selected history signatures.

Read cold, the Python catalog/history guide provided the creation and explicit-destination spellings. The C++ sketch showed only scalar-mode creation and implicit-parent merge. To complete the same walkthrough I had to inspect `include/gyldan/core/handle.h`. The C++ history guide also says caller-provided version validity is open, although the accepted design now specifies recorded-base floors, exact COW bounds and per-occurrence reader ceilings.

**Remedy and closure.** Update the public sketches and add a short example that creates a mixed child, selects a branch, reopens its exact capture and merges to a named destination. Verify the example against the actual signatures and name the documented rejection conditions.

## Invariant analysis and disposition

- Golden capture-graph files in Core and Core Py had identical SHA-256 hashes. The semantic TSV copies likewise matched. Both graph wrappers check backward edges, distinct direct-parent IDs, canonical postorder, reachability and unique subviews. Python exports a fresh generated graph and compares immutable canonical bytes.
- ID selection operates on distinct subviews. Equivalent paths resolve to one selection, while different subviews produce candidates with paths and local changes. Reference exact open validates topology and recorded floors per occurrence and checks COW subtrees against their birth captures.
- Reference creation appends only to the owner’s children. Both merge entry points validate a multi-parent destination before opening an attempt. The facade forwards that destination. Reference property-cache tokens include the complete `Version`, transaction identity and revision. P2-1 concerns the separate tracked-query reuse decision.
- The corpus covers differing root cutoffs, tombstones, an equal-value rewrite, three competing sources and selected-merge source observations. Those cases exercise effective resolution and history. They do not exercise the occurrence-only tracked advance in P2-1 or measure the construction work in P2-5.

**Next action.** Remediate P2-1 through P2-6 together and review the revised tuple. Retain the current journal format activation boundary and the operator’s recorded exception.