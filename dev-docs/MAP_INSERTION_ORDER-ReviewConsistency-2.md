# MAP_INSERTION_ORDER_DESIGN.md — CONSISTENCY AND SURFACE REVIEW

**Review object** — Revised draft at `c664e9d2f043a74b733e046cd537f651f5aa8f87`, targeting `main` for the next GyldanDB alpha.

**Date** — 30 November 2026, Australia/Sydney.

**Axis** — Consistency across the controlling contracts and the public Python surface. Independent, peer-blind, and read-only.

**Verdict: NO-GO** — Two P2 findings block design acceptance. The new activation lookup can reject a valid multiple-parent view in Test Py. Ordered migration evidence is specified for cursor attachment and receipts, but the schema admission and final-seal rules remain incomplete. One P3 contract reconciliation remains.

## Prior-finding closure

This is a fresh same-axis review. I reread the filed original Consistency report and retraced each counterexample. Closure here concerns the design text. Its proposed implementation tests remain outstanding.

| Prior finding | Original counterexample and retrace | Status |
| --- | --- | --- |
| P2-1 — Schema edits expose live map slots without placement | A populated list becomes a map through a direct shape edit with no migration head. The revised draft requires a publisher-owned activation for every affected existing live overlay, sparse positional initialization, pinned prior views, and no child slot rewrite. It also gives bootstrap placements for populated built-in maps and allows empty maps to have no rows. Cases 3 and 7 cover the original sequence and replay. | **Closed for the original sequence.** P2-5 is a new problem introduced by activation lookup across joined ancestry. |
| P2-2 — Selected merge can export an unreserved source rank | In the original sequence, an unmaterialized COW child projects `x` and merges just `x`, privately materializes and deletes `x`, then inserts and merges `y`. The revised parent allocates the imported `x` under its own identity and persists the repeat recipe. The child can reuse the numeric rank for `y` under its separate identity. Repeating the same selected effect finds the existing recipe and placement. Case 6 covers the sequence, including reopen and replay. | **Closed.** |
| P2-3 — Migration receipts and capture validation omit order | A pinned cursor observes `a, b`, and a later same-value reinsert yields `b, a`. The new ordered evidence distinguishes those captures. The finalized receipt witnesses the committed traversal and placement even when the final edit changes only the terminal key’s placement. Raw `keys()` keeps its original encoding and canonical sequence. The distinct schema staging and final-seal path still lacks an ordered rule. | **Partly closed.** The original cursor and receipt paths are specified. Migration freshness still blocks on P2-3 below. |
| P2-4 — Mandatory decorator tests depend on excluded work | The pinned decorator rejects `dict[QueryKey, T]`. Existing explicit metadata fixtures define both scalar and reference-valued maps, and the same generator consumes them. Lines 7–9 and case 1 now use that independent route. Decorator parity is conditional. | **Closed.** |
| P3-1 — Incomplete amendment list for value-only effects | Lines 108–115 now identify the originally named Core, Engine, Python, and Test Py clauses. Ordinary equal-value updates and same-value moves have distinct specified effects. The migration contract still imports a per-hop rule that only describes value comparison. | **Partly closed.** See P3-1 below. |

## Changed-range analysis

I compared the original design blob at `620f3d59144bd7a1f35304f8c180d94d039ac28a` with the revised blob. The revision removes the decorator prerequisite, separates raw keyed incarnation from effective map placement, adds a publisher-owned activation directory, replaces export of speculative ranks with receiving-writer promotion, and defines new migration observation and receipt preimages. It also expands the amendment and acceptance tables. The ordinary Python replacement algorithm and rank/UUID comparison survive the revision.

P2-5 is a new architectural finding about how activation records resolve in a supported view topology. P2-3 is a remaining defect in the original migration freshness root. I did not identify a third new architectural root.

## 0. Evidence base

All eleven `git rev-parse HEAD` results matched before and after review. I read the Python README and collection contracts cold, then read the two committed draft versions, the round-one Consistency report, the remediation plan, and pinned source and requirement files with `git show` and targeted searches. The sequences below are design and source traces. I ran no tests or builds and wrote no files.

| Repository | Verified HEAD |
| --- | --- |
| Gyldan workspace | `0c559592fd3766bb25723f9ee91f994bf9ed547e` |
| gyldan-core | `a1ca59422f574e72182125ec5956d0b02300c73f` |
| gyldan-core-py | `3284868dbdfd0dca5100ca4bb36b9359e6240c9a` |
| gyldan-engine | `b25756cb5d991eaa3f3a186bf40036721caa4b0c` |
| gyldan-python | `357b759a8c03c2c11cc7baee5f2ce0e106a5a2f7` |
| gyldan-shared-py | `5b50b23ed06afb554d2849aeac3285865887ced3` |
| gyldan-test-py | `c96e420b793ff8ef8b03f2cc0eeaf8819a4439f1` |
| gyldan-shared | `e6a41aaedf018641202a3017feb35b0dba7c753a` |
| gyldan-journal | `0246714c7103c3e3aaf59915e49e802a935f2af2` |
| gyldan-store | `8feaba2c21ff45c1cc0172b23dd47711f1226af0` |
| Revised design checkpoint | `c664e9d2f043a74b733e046cd537f651f5aa8f87` |

## Problem, requirement provenance, and scope

The operator requires persisted Python insertion order within a handle, stable positions on updates, and a deleted and reinserted key moving to the end even when the value is unchanged. The operator permits a documented deterministic composition policy for independently edited layers and requires design review before implementation. The workspace release policy applies the change to the next alpha. [Workspace release policy](/E:/projects/limbo/gyldan-wz/AGENTS.md:3).

The recorded Shared probe agrees with the pinned sources. Python compares staged values by key, Engine elides a restored value, and Shared Py reads collection entries from canonical Core keys. Python-only iteration changes cannot recover the discarded move. Journal history also lacks the move when the attempt produces no effective commit. An ordinary store property is local to its handle and does not merge under CORE-112. A versioned slot effect and captured ordered provider read address those constraints. [Python flush](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:782), [Engine preparation](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:626), [Shared Py bridge](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:1209), [CORE-112](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:645).

Core and Engine need the effect, read, replay, and schema changes. Python, Core Py, Shared Py, and Test Py need corresponding provider and mapping changes. Shared must consume the changed application and model epochs. The existing Journal application-version field and Store publication route support those changes. Journal framing, Store primitives, and Query behavior can continue under their existing contracts. The explicit schema route is already in use in native and reference fixtures. I found no justification for a dependency upgrade, decorator prerequisite, or compatibility shim. [Reference map declarations](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/conftest.py:21), [Native map declaration](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_native_contract_edges.py:25), [SHR-73](/E:/projects/limbo/gyldan-wz/gyldan-shared/dev-docs/REQUIREMENTS.md:632), [JRN-18](/E:/projects/limbo/gyldan-wz/gyldan-journal/dev-docs/REQUIREMENTS.md:114).

## 1. Findings

### [P2-3] Ordered observations lack a schema admission and final-seal rule

Draft lines 70–74 add `ordered_keys` to assessment digests and specify comparison at live attachment, accepted-projection reuse, and dependent materialization. The amendment table at line 114 broadly names migration guards, but the operative rules omit schema staging’s comparison of an open attempt with the preflight token and the subsequent final seal. These are distinct from stale cursor attachment. The governing §7.2 rule explicitly requires both checks. The pinned implementations in both providers reject an unknown evidence kind at admission. Treating it as existing `keys` instead would compare membership and origin without placement. [Migration contract §7.2](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:970), [Engine admission comparator](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_publication.h:77), [Test Py admission comparator](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_publication.py:205).

Preflight a converter that reads the first key from an existing publisher-owned input map `a, b` and writes an unrelated scalar result. In the same-base caller attempt, delete and reinsert `a` with its old value before staging. The committed Version, key set, typed values, and supplying layer are identical, but the assessed answer has changed. Reusing the `keys` comparator admits stale evidence. Leaving the unknown-kind behavior in place rejects the clean same-base control too.

Specify ordered comparison at admission and final seal against the assessed effective source views, including overlay shadowing. Preserve the existing distinction between mutations of sealed old inputs and permitted target-epoch edits. Extend case 4 on both providers with clean admission, a pending same-value reorder before staging, and a seal control that distinguishes a relevant old-input change from a permitted target edit. A refused attempt must leave earlier caller work intact.

### [P2-5] Activation resolution treats independent sibling publications as inconsistent

Draft lines 46 and 54–56 resolve competing activation headers by causal coverage in their recorded before-vectors. They explicitly classify incomparable applicable publications as inconsistent. PYC-40 allows a child to join two ordered parents with a shared compatible root publication. The activation rule needs a result for this valid topology. [PYC-40](/E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/REQUIREMENTS.md:188), [Ordered-parent API](/E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md:107), [Test Py capture](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/state.py:110).

In Test Py, populate a list on the root. Create sibling overlays `left` and `right`, and independently change the same inherited definition UUID from list to map in each sibling. Then call `left.create_handle(OVERLAY, parents=(right,))`. Both branches saw the same root publication. Both activation directories name the same effective binding and both can match the original inherited slot incarnation. Neither branch’s before-vector can contain the sibling’s activation. The draft therefore rejects the ordered read as inconsistent after an otherwise valid handle creation. The existing conformance suite exercises this joined topology and its fixed views. Reusing the reference migration reservation path directly would also import its deliberate single-parent restriction into ordinary schema activation. [Joined-view conformance](/E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/conformance/layer_cases.py:100), [Reference migration topology restriction](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:246).

Specify how activation scopes compose with first-parent-first resolution, including placements for surviving keys unique to a lower-precedence branch. Keep the migration topology restriction limited to migration. Add reference-provider cases for joining after independent activations and activating with an existing shared descendant. Check overlay and COW views, retained snapshots, raw keys, and an ordinary append in the joined view.

### [P3-1] The imported per-hop merge rule still describes value-only no-op detection

Draft lines 84–90 specify that a transformed placement can be effective with an identical typed value. The amendment list names migration contract §7.3, which incorporates the per-hop rules from `MIGRATION_IMPLEMENTATION_PLAN.md`. Its no-op paragraph still directs the reader to compare converted candidate values. A caller following that paragraph can elide a transformed same-value move before recipe comparison. Add that paragraph to the amendment list or state its exact replacement in §7.3. Cross-check it against the selected move and repeat in case 6. [Migration contract §7.3](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:1045), [Per-hop no-op rule](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:811).

## 2. Invariant analysis

The ordinary mapping edit algorithm can preserve the longest feasible prefix and append the remaining keys in intended order. Tracking explicit reinsertion separately accounts for a same-value operation on a key already at the tail. The revised native commit rule carries the resulting placement effect through ordinary history and replay while retaining typed-value equality for updates.

A publisher-owned activation sequence and raw incarnation match address the original single-parent overlay failure. A lower-layer value update preserves the raw incarnation. A committed removal masks it. A subsequent insertion receives a fresh incarnation and falls back to current durable placement data. Captured older roots keep their prior sequence. The failure in P2-5 requires joining branches with independently published activation history.

### Surface

The cold public walkthrough begins with `ObjectHandle`, an explicit map property definition, and a normal transaction. Create a mapping with `b, a, c`. Updating `a` keeps `b, a, c`. Deleting and reinserting `a` produces `b, c, a`, including after a Shared catalog reopen. A fixed view keeps its earlier order. A provider snapshot taken after a buffered edit reaches the provider retains that pending order through rollback. `current(obj)` reads committed state, and a fresh Test Py session demonstrates logical reopen over the same in-memory database. The ordered `reading` request has a canonical default and distinct cache identity. No CLI changes are required. [Python README](/E:/projects/limbo/gyldan-wz/gyldan-python/README.md:8), [Python collection contract](/E:/projects/limbo/gyldan-wz/gyldan-python/dev-docs/REQUIREMENTS.md:575), [Core Py snapshots and readings](/E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/OBJECT_LAYER_API.md:16).

`KeyMap` accepts raw keys for lookup and returns `QueryKey` from iteration. A sequence of pairs wrapped in `KeyMap` can supply separate boolean, integer, real, and text keys, in the specified input order. The design retains existing key identity, negative-zero normalization, and NaN refusal. Canonical Core and raw migration enumeration retain their existing order. [KeyMap implementation](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/keys.py:8), [PY-99](/E:/projects/limbo/gyldan-wz/gyldan-python/dev-docs/REQUIREMENTS.md:587), [CORE-54](/E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:516).

## 3. Risks and next action

Revise the pinned design to specify activation composition for supported joined views and ordered evidence at schema admission and final sealing. Reconcile the incorporated per-hop merge clause and add the focused closure cases before implementation.