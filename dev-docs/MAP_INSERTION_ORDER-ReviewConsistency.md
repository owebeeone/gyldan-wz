# MAP_INSERTION_ORDER_DESIGN.md — CONSISTENCY-AXIS REVIEW

**Review object** — `MAP_INSERTION_ORDER_DESIGN.md` at checkpoint `620f3d59144bd7a1f35304f8c180d94d039ac28a`. Draft targeting `main` for the next GyldanDB alpha.

**Date** — 30 November 2026, Australia/Sydney.

**Axis** — Consistency and Python API surface. Independent, adversarial and read-only. The findings rely solely on this axis’s evidence.

**Verdict: NO-GO** — Four P2 findings block acceptance. I pre-commit to GO on a revision that resolves P2-1 through P2-4 as specified.

## 0. Evidence base

All eleven heads matched at review start and finish. The draft and cited source were read from committed Git objects. The Python README and map requirements were read before the draft or source. No tests or builds were run. The reproduction sequences below are source traces and design counterexamples.

| Repository | Baseline |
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
| Review checkpoint | `620f3d59144bd7a1f35304f8c180d94d039ac28a` |

The controlling clauses include Core CORE-55, CORE-54, CORE-100–103, CORE-61, CORE-64 and CORE-112, Engine ENG-20–28, ENG-40, ENG-80 and ENG-90–95, Python PY-12, PY-72–75, PY-83–84 and PY-99, Test Py TPY-15, Journal JRN-18, Shared SHR-73 and SHR-90–91, Core Py `OBJECT_LAYER_API.md` lines 7–43, and the workspace migration contract §§3.3, 7.1–7.3. Findings cite the implementation sites that determine each outcome.

## Problem, requirement provenance, and scope

The operator requested Python insertion order across save and reload, agreed that deleting and reinserting the same value should move the key to the end, and made implementation conditional on design review. Branch placement and merge policy are proposals for this gate. Workspace `AGENTS.md` governs the `main` alpha target and earlier-alpha compatibility boundary.

The draft reports a native scratch probe in which the Python layer displayed a move while editing but the commit retained the prior version and key order. The pinned source corroborates that sequence. `gyldan-python/src/gyldan/objects.py` lines 782–811 compares values by key, Engine `transaction.h` lines 626–665 drops a restored value, and Engine `model_view.h` lines 376–400 returns sorted keys. The Shared Python bridge consumes those keys at `native/core_provider.h` lines 1189–1220. A Python iteration change alone cannot recover the discarded operation, and a journal scan cannot recover an effect absent from a committed change. CORE-112 also rules out using an ordinary store property as an inherited and merged order sidecar.

A versioned slot effect, an ordered provider read and a placement write are in scope. Changes needed to preserve existing migration views and native recovery are also in scope. The pinned Core journal encoding, Shared format checks and Engine publication machinery provide the supported route. JRN-18 lets Shared select a new application record encoding without changing the Journal frame format. The separate decorator work, release packaging and task ontology remain outside this review. P2-4 identifies the acceptance dependency this creates.

## 1. Findings

### [P2-1] Ordinary schema edits can expose live map entries without tokens

Draft lines 30–36, 42 and 46 define tokens for slots written as maps, leave other slots tokenless, and preserve existing shape-change policy. On a fresh catalog with no migration transition, define a string list through the explicit schema surface, populate its integer-key slots and commit. In a later transaction, set the definition’s `shape` to `"map"` and commit with the same element type. Python takes the new declared shape from metadata. The ordinary Engine setter admits this shape-only edit without rewriting the instance slots. The new ordered reader then classifies the still-live integer-key entries as map slots and reports missing order data. This sequence uses data created entirely in the new format. [Python `generation.py` lines 63–114](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/generation.py:63), [Engine `schema.h` lines 526–605 and 633–641](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/schema.h:526).

Specify how supported schema publication establishes valid tokens for newly map-visible slots, including inherited bindings and old fixed views. Account for bootstrap in the same invariant. Core’s built-ins already expose the `properties` map, and Engine builds its change-one records outside ordinary `Txn::set`. Closure requires a fresh-catalog list-to-map case and a built-in map read, including fixed reads and forced replay. [Core `builtins.h` lines 54–113](/E:/projects/limbo/gyldan-wz/gyldan-core/include/gyldan/core/builtins.h:54), [Engine `database.h` lines 3239–3277](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:3239).

### [P2-2] A selected merge can export a rank the child can allocate again

Draft lines 32–36, 46 and 52 combine three rules. A virtual conversion publishes no counter, a selected merge copies the effective source token, and only final published live effects advance the writing layer’s high-water. Engine explicitly evaluates a child’s detached conversion for a selected output, reads the selected result from that projection, and publishes only to the parent. [Engine `migration_merge.h` lines 340–348 and 500–559](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_merge.h:500), [Engine `database.h` lines 3716–3747](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:3716).

Start with an empty map and an approved transition that fills key `x`. Create a COW child after schema publication, while the record is still unmaterialized. Select `x` for merge. The projected child supplies `(1, child)` and the parent’s detached baseline supplies `(1, parent)`, so the draft’s comparison treats the selection as a change and the parent retains `(1, child)`. The COW child does not see that parent commit. Materialize the child conversion and delete `x` before the child’s first commit. That publication has no final live allocation for the map. In the next transaction, insert `y`. The specified child allocator assigns `(1, child)` again. Selecting only `y` for merge leaves the parent’s `x` present, giving two live keys the same complete token.

Define when a projected token can cross a publication boundary. For example, promote provisional positions through the receiving merge’s allocator and preserve source tokens that already have durable provenance. Keep ordinary same-handle projection and materialization consistent. Closure requires this deterministic two-merge case, including repeated selection, order after reopen and forced replay.

### [P2-3] Migration receipts and capture validation omit order effects

Draft lines 46 and 58 carry tokens through slot and publication effects, but leave a separate value-only verification contract in force. Migration contract §3.3 defines full-key evidence in canonical order and specifies a patch digest over key, value and output owner. Engine builds that digest from the same fields, and receipt finalization refreshes only each patch entry’s value. Its capture comparison checks key sets, values and supplying layers. [Migration contract lines 274–321 and 815–825](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:274), [Engine `migration_metadata.h` lines 1185–1208](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_metadata.h:1185), [Engine `database.h` lines 1425–1442 and 1606–1684](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1425).

Materialize a converter-written map and move an output entry without changing its value before committing that same attempt. The final ordered patch differs, yet the specified receipt preimage stays identical. Likewise, two captures with the same values and slot origins can present different first keys to a converter, while the existing key and value observations consider them equivalent. Amend both providers’ evidence and receipt contracts to encode ordered observations and final placement effects, while raw migration `keys()` retains its canonical evidence. Closure requires an order-dependent converter and a final same-value reorder before commit. Verify that relevant capture comparisons distinguish the order change and that the finalized receipt attests the committed placement after replay.

### [P2-4] Mandatory decorator cases depend on excluded work

Draft lines 9 and 28 describe `dict[QueryKey, T]` as the existing decorator contract, and line 79 requires decorated scalar and reference map qualification. At the pinned Python commit, `_property_definition` accepts scalar types and decorated reference targets. It raises `unsupported_annotation` for `dict[QueryKey, str]`. The separate uncommitted decorator extension is outside this review. Explicit schema definitions already support both map types and exercise the same generated object layer. [Python `concepts.py` lines 81–110 and 134–140](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/concepts.py:81), [Python `generation.py` lines 76–114](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/generation.py:76).

Qualify the pinned design through explicit schema definitions and make decorator parity conditional on the separate change, or repin after that change is accepted. Closure requires the map acceptance cases to run from the declared baseline without any uncommitted dependency.

### [P3-1] The contract amendment list omits clauses tied to value-only effects

Draft lines 64–73 name implementation locations and generic Core/Python edits. They leave no exact list for reviewing the changes to CORE-55 and CORE-64, ENG-25 and ENG-90, PY-83, or TPY-15. In particular, TPY-15 explicitly says nothing ranks entries. This leaves the provider parity requirement and the old Engine no-op rule applicable to order-only writes. List the affected clauses and state the map-specific exception in the amendment set. Preserve CORE-54 and value equality for their existing callers. Closure is a clause-by-clause cross-check against ordinary equal-value updates and order-only moves. [Core requirements lines 503–519](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:503), [Engine requirements lines 101–133](/E:/projects/limbo/gyldan-wz/gyldan-engine/dev-docs/REQUIREMENTS.md:101), [Test Py requirements lines 79–99](/E:/projects/limbo/gyldan-wz/gyldan-test-py/dev-docs/REQUIREMENTS.md:79).

## 2. Invariant analysis

The proposed longest-prefix plan produces the requested sequence in the ordinary case. After removing absent keys, it leaves a subsequence in place and emits the suffix in input order. An ordinary equal-value update can remain a no-op, and an explicit same-value reinsertion can emit a placement effect even when the key was already last. The Core record can carry the resolved token and leave replay to apply the commit’s existing effective-operation decisions.

The proposed rank ordering gives deterministic ties for independent, durably allocated origins. Overlay precedence can resolve the value and token from one slot, and a COW child can retain its captured ancestry. The counterexample in P2-2 requires a projected origin that escapes its allocation boundary.

### Surface

The public flow remains `ObjectHandle.create`, guarded item assignment and deletion in `handle.transaction()`, map iteration, and catalog reopen. For input `b, a, c`, update `a` in place and then delete and restore it. The specification gives `b, a, c` after the update and `b, c, a` after reinsertion. Fixed historical views retain their captured values and order. The public Core Py `snapshot()` captures provider-pending state. A buffered object edit must first reach the provider, for example through query flush. `current(obj)` serves the committed read. `MemoryCatalog` can close and open a fresh session over the same in-memory database, while Shared supplies the actual file reload.

PY-99 and `KeyMap` preserve raw indexing, `QueryKey` iteration, separate `True`, `1` and `1.0` entries, zero normalization and NaN refusal. A caller can supply tagged dictionary keys or wrap a sequence of pairs in `KeyMap`. The proposed `Handle.reading` selector defaults to canonical and includes its selection in cache matching. Raw Core and migration enumeration can therefore keep canonical semantics while generated Python maps use insertion order. There is no CLI addition.

## 3. Risks and next action

Revise the pinned design to close P2-1 through P2-4 before source implementation. Add closure cases for schema activation, projected merge token ownership and migration evidence alongside the existing ordinary-map and replay cases.