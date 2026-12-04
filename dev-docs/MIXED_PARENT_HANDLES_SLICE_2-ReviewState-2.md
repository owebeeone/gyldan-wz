# Mixed parent handles Slice 2 — State re-review

**Verdict: GO for Slice 2 contract/reference remediation.** No open P0–P2 finding or new blocker found. Target: `main`, GyldanDB **alpha**; release slot unassigned.

This replacement State reviewer independently retraced the original counterexamples supplied by the lane owner. No current Code review report was read.

## Reviewed object and integrity

Workspace: `E:/projects/limbo/gyldan-mixed-parent-verification`.

| Component | Exact revision |
| --- | --- |
| Root | `bb5952dde4e9c923bc0e5c90fbf59d9d7ab03330` |
| Core | `a4dfa4afb4fae7a4145c485c4bc65ea1012785dc` |
| Core Py | `184c2ab854464da1567b2c47648780593370c980` |
| Test Py | `72a01b92a1c9a33bc0935313915e180c033cb854` |
| Python facade | `3fd9eaeb27db90626f22e6c6e12f321c808bd492` |
| Shared requirements | `0e18a56a4ae6c9d5a5de7c538fec4b5fc12a9e0d` |

`gwz status` reported a clean workspace at start and end. `gwz --target '@all' forall -- git rev-parse HEAD` verified the tuple at both boundaries.

Read `AGENTS_GWZ.md`, `AGENTS.md`, the review-loop skill, accepted design, implementation plan, and Slice 2 remediation plan. `CurrentProgramCheckpoint.md` and `AgentProcessRules.md` are absent here.

## Problem, necessity and authorized scope

The correction addresses concrete failures of composed schema admission, retained history bounds, provider refusal parity, diagnostics and normative ancestry documentation. The operator explicitly requires effective concept acyclicity at **multiple-parent** birth, including all-COW links.

The changes remain within the Slice 2 contract/reference set. Native semantics, durable fences, journal conversion and release qualification remain later gates. Their absence does not independently block this checkpoint.

## Prior-finding closure

Paths below are relative to the reviewed workspace.

| Finding | Disposition and evidence |
| --- | --- |
| **State P2-1: cyclic all-COW birth** | **Closed.** `gyldan-test-py/src/gyldan_testing/schema.py:217` traverses effective concept ancestry with active/completed sets. `storage.py:1061–1064` invokes it only for multiple parents, before registry construction and installation at `1065–1075`. The opposite-edge sibling counterexample now refuses before owner/session registry or child-list mutation. `tests/test_layers.py:149` covers every pair of link modes, unchanged versions/registries/listings, acyclic admission and released guards. The single-parent control follows at `:196`. |
| **State P2-2: pre-birth history escapes cutoff** | **Closed.** `storage.py:778–798` applies `_within(fixed, captured)` to integer reopening as well as exact Version reopening. The occurrence comparison in `state.py:303` enforces corresponding ancestry bounds and frozen-subview equality. `tests/test_layers.py:204` covers both birth modes: retained history reads the first value, refuses actual newer birth via integer and exact open, preserves ancestor cutoff and retained state after another root commit, while ordinary child `.at(0)` reads the actual birth. |
| **State P2-3: composition-cycle refusal parity** | **Closed.** `_migration_publication.py:557–566` converts a prospective receiver’s `concept_cycle` into `migration_conflict`, naming the affected concept and receiver. The secondary-live composition regression at `tests/test_layers.py:232` checks reason, receiver diagnostic and unchanged committed views. Existing single-schema topology validation retains `concept_cycle`. |
| **State P2-4: missing binding representations** | **Closed.** `_migration_schema.py:67` supplies the shared identity/type/shape description; birth refusal uses it for both selected and inherited bindings at `:450–455`, retaining the path. `tests/test_layers.py:43–52` asserts both identities, `type=string`, `type=number`, relevant ancestor identity and unchanged listing. |
| **State P2-5: Shared one-parent requirements** | **Closed.** `gyldan-shared/dev-docs/REQUIREMENTS.md:524–539` specifies ordered direct ancestry with individual modes/birth captures. SHR-64 at `:551–560` specifies first-parent ownership, owner-only registry/listing, coordination and replay evidence. The obsolete first-build multiple-parent deferral is removed; qualification text at `:1056` includes ordered live/frozen links. |

## Remaining nonblocking finding

**P3 — stale record encoding guide remains open.** `gyldan-core/dev-docs/RECORD_ENCODING.md:69–75` still describes unrepeated layer chains, exactly one parent and refusal of multi-parent input. This can mislead implementers of the new codec. Replace that paragraph with the captured-DAG representation and current validation boundary. Documentation verification should compare it with the records-4 schema and Version corpus.

The first-attachment race remains explicitly open and operator-deferred in `dev-docs/DETACHED_DEFINITION_ATTACHMENT_RACE.md`; this review does not close it.

## Verification limits

Read-only inspection only: no builds, tests, writes or landing performed.

Lane-owner-supplied evidence reports **225 Core Py/facade tests passed** at the exact committed tuple and **41/41 focused Reference tests passed** before checkpoint. Those results are attributed evidence, not reviewer-executed tests. Full Reference qualification was still running when supplied and remains a separate lane-owner gate.