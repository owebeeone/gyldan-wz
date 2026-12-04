# Mixed parent handles: implementation architecture

**Status — First implementation pass, 4 December 2026; aligned with design round 5 (`89c18b2`).** Companion to
[the design](MIXED_PARENT_HANDLES_DESIGN.md), written while its final
consistency and safety reviews run. Target `main`, GyldanDB alpha; release
slot unassigned. Where the design is still open (branch selector spelling,
exact-version equality), this pass names the owning repository and the
decision boundary. It does not settle the open questions.

## Verdict: no new member repository

Every capability in the design already has a natural owner under
[the dependency contracts](DEPENDENCY_CONTRACTS.md). The work is a coordinated
change across existing members. It adds no new layer. The deciding points:

- **Durability is unchanged at the byte layers.** Journal frames opaque
  records. Files, Generations, Mapped and the data structures have no model
  knowledge. Every new persisted fact is a Core logical record or Engine
  derived metadata. Durable topology is owner-journal-authoritative, which
  is today's Shared recovery shape.
- **The new algorithms are model semantics over Core coordinates.** They
  cover the captured subview graph, precedence derivation, causal ordering
  and temporal merge. Their inputs are `LayerChange`, link modes and
  recorded captures, which Core owns. A repository below Core in the style of
  `gyldan-query` would need its own coordinate vocabulary and an adapter back
  to Core. That is the duplication the Query split was designed to avoid.
  A repository above Core would have one production consumer, Engine.
- **Cross-checking does not need a shared library.** The Python reference
  (test-py) exists to give a second, independent implementation. Shared code
  would defeat it. The cross-check is a language-neutral fixture corpus in
  Core, like `fixtures/builtins.v1.json`, executed by both implementations.
- **Coordination primitives exist.** Birth admission and the migration
  publication fence reuse Shared's per-unit `Authority`
  ([authority.h](../gyldan-shared/include/gyldan/shared/authority.h)) and
  Engine's deterministic writer reservation and recheck.

**Extraction criterion, recorded for later.** Keep the capture and causal
code in Engine as a self-contained header group. It depends only on Core
types and a narrow evidence interface, not on `Storage`, `ModelView` or
`database.h`. Extract it to its own repository only if a second production
C++ consumer appears. One candidate is Shared replay planning if it ever
needs the winner rule rather than graph walking alone. Another is an
offline analysis tool.

## Capability to owner map

| Capability (design section) | Owner | Nature of change |
| --- | --- | --- |
| Captured graph value type replacing flat `Version`; `LayerChange` kept | gyldan-core | New type, structural validation, canonical equality and encoding |
| Record schema: per-link mode and creation capture in `Child`; graph-shaped `Begin` and both `Merge` captures | gyldan-core (`schema/records.taut.py`, `record_codec.h`) | Journal format change |
| Requirements: CORE-21, 64, 131–137, 144 | gyldan-core `dev-docs/REQUIREMENTS.md` | Rewrite |
| Semantic fixture corpus (winner rule, temporal order, worked examples) | gyldan-core `fixtures/` | New, language-neutral |
| Python API: ordered links with per-link mode, graph `Version`, branch selection, explicit merge destination | gyldan-core-py | API and conformance suites |
| Reference implementation | gyldan-test-py (`state.py`, `history.py`, `merge.py`, `_migration_*`) | Rewrite capture; drop the `inconsistent_parent_versions` refusal |
| Capture graph, precedence derivation, compact read plan | gyldan-engine (new `capture/` header group) | New |
| Derived causal frontier per publication | gyldan-engine (`unit_metadata.h`, storage via existing radix-map or B+ tree) | New derived metadata, rebuilt by replay |
| Property winner rule for lookup, keyed enumeration and queries | gyldan-engine (`model_view.h`, `query.h`, `read_index*.h`) | Replace first-match scan |
| Effective and selected-layer history, temporal merge of source streams | gyldan-engine (`history.h`, `database_history.h`, `core_history.h`) | Rewrite traversal |
| Multi-link creation, historical open, projection, merge destination | gyldan-engine (`database.h`, `merge.h`, `transaction.h`) | Generalize from chain |
| Replay topology validation | gyldan-engine (`replay.h`) | Generalize |
| Committed-definition scan, structural binding check, strict assessment | gyldan-engine (`migration*.h`) | Extend the existing `copy_compatible` and structural fallback check |
| Structural check of a prospective child at owner creation admission | gyldan-engine (owner-creation path in `database.h`), coordination from gyldan-shared | Reuse the existing structural comparison at a new call site |
| Migration on read across mixed provenance | gyldan-engine (`migration_read.h`, `migration_resolution.h`) | Provenance from source occurrence |
| Header parent order is semantic, not UUID-sorted | gyldan-catalog (`header.h`, `inventory.h`) | Replace the `invalid_parent_order` check with a distinct-membership check |
| Birth admission and publication fence across processes | gyldan-shared (`authority.h`, `publication_work.h`) | Compose existing unit leases |
| Replay planning from all occurrences, deferred child initialization with several parents, revision retention | gyldan-shared (`native_replay_plan.h`, `native_open.h`, `recovery.h`) | Generalize |
| In-process assembly | gyldan-memory | Assembly only; Engine supplies semantics |
| `require_repair` default, deprecated `retain_existing` | gyldan-python (`migrations.py`) | Policy default |
| Object facade parents and destination API | gyldan-python (`objects.py`) | Surface the core-py API |
| Bindings, journal upgrade step, structural audit command | gyldan-shared-py (`native/`, `journal_upgrade.*`, `cli.py`) | Extend |
| Handles concept, migrations reference, upgrade notes | gyldan-docs, gyldan (release notes) | Docs |
| Journal, Files, Generations, Mapped, Store, Grow-list, Radix-map, B+ tree, Object-table, Query, Validator, Fsmon, COWAR | — | No change expected. Mapped segment validation follows Catalog headers. |

## Key implementation decisions

### 1. Core: the captured graph is the version

Replace `core::Version`'s flat unique-handle vector
([identities.h](../gyldan-core/include/gyldan/core/identities.h)) with an
immutable captured graph. Under the alpha policy, keep the name `Version`
and change its shape. Do not add a parallel type.

- Nodes are interned subviews: `(handle, local change, ordered out-edges)`.
  Edges carry link ordinal, mode and the captured boundary. Equivalent
  subviews are shared by construction, using hash-consing on handle, change
  and ordered edge identities. Two captures of one publication with different
  ancestry are distinct nodes.
- Construction validates acyclicity, distinct direct parents per node, and
  that a COW edge's subtree is complete.
- Canonical encoding: nodes in first-encounter depth-first order, edges as
  node indices. Equality is structural over this encoding. The same encoding
  serves the journal record, the Python round trip and the read-version token
  in the read-view identity contract. The open decision on equality and round
  trip is settled here.
- `layers()` becomes the derived first-encounter precedence list of
  `LayerChange`. It can repeat a handle at different changes. Callers that
  need ancestry walk the graph.

The record schema follows the same encoding. `Child` gets
`links=List(Link{parent, mode, capture})`. The scalar `mode` and the flat
`version` go away. `Begin.version` and both `Merge` captures become graph
encodings. Embedded flat captures need the same treatment where the design's
audit list calls for it: `MapActivation.before`, `BindingSource.supplied_by`,
restore boundaries, migration receipts and capture fingerprints. Decide each
one individually, because some name a single layer and stay `Layer`.

### 2. Engine: causal frontiers as derived metadata

The winner rule and the temporal traversal both ask one question: does write
`b` causally follow write `a`? Answer it with a **derived causal frontier**
per committed publication. The frontier is a map from handle to the highest
local change in that publication's causal past.

- A merge converted from a pre-mixed-parent journal carries a recorded
  no-source-evidence marker. Its frontier contribution is the destination
  base only, which keeps converted views at their first-match results
  (design: *Legacy merge evidence*). Current-format merges contribute both
  captures.
- It is well defined without a global counter. Local order is total within a
  handle, so a causal past is downward-closed per handle and one maximum
  represents it.
- Compute it at commit as the pointwise maximum of three inputs: the
  previous local publication's frontier, each occurrence `(h, c)` in the
  recorded `Begin` capture contributing `{h: c}` plus `frontier(h@c)`, and,
  for a merge, both the source and destination captures. This is exactly the
  transitive observation closure in the design. A coordinate witnessed only
  through a masked branch still counts. Absence from a frozen capture adds
  nothing.
- The test is `b` follows `a` iff `frontier(pub(b))[a.handle] >= a.change`,
  or both share a handle and local order says so.
- Store it in the publishing unit's metadata as a persistent structure that
  shares structure with the previous publication's frontier. Use the existing
  radix-map over a database-local unit ordinal, or a B+ tree keyed by UUID.
  It is derived: replay rebuilds it from journals, it is not in the journal
  format, and under the alpha policy it can change freely.
- Size is bounded by the handles in the transitive capture and merge closure.
  In the 30-pair diamond qualification that is at most 61 entries, with
  shared structure.

This is the main piece of genuinely new machinery. Its correctness check is
the Core fixture corpus. Test-py computes the same relation independently by
walking recorded captures with no frontier.

### 3. Engine: read path

- `ModelView::layers_` becomes a compact read plan derived from the graph.
  The plan holds distinct subviews with first-encounter precedence. Per source
  handle, it records the set of eligible bounds and which occurrences admit
  each one. Pending edits stay at receiver precedence.
- Slot resolution becomes: receiver or pending hit, otherwise for each
  distinct source handle take the latest eligible write at that handle's
  maximum admitted bound. The existing `layer_slot(...).run_start` already
  supplies the writing change. Then take the causally maximal set via
  frontiers, then the earliest first occurrence. A tombstone in the winner
  gives absence. This keeps "each eligible local publication scanned at most
  once."
- Keyed enumeration and query candidates collect candidates across the
  distinct sources. Deduplicate by logical key and instance, then resolve
  each surviving slot by the same rule. Query indexes in `read_index*.h` stay
  per unit. Only the combination step changes.
- `capture_unlocked` becomes memoized graph construction under the existing
  `metadata` lock. Within one capture, each live handle resolves to one
  publication. COW edges reuse the stored creation subgraph.

### 4. Engine: history

Effective history merges per-source change streams, one per distinct handle
over the union of its admitted ranges. It uses recorded anchors (`Begin`
captures and creation captures) as frontiers and the causal frontier for
readiness. The tie rule is earliest depth-first path. Each step compares
before and after states with the winner rule, so history and lookup share
one resolver. Selected-layer history is occurrence-bounded local history of
one subview. Both go in `database_history.h` and reuse the `capture/`
resolver.

### 5. Engine: migration and structural checks

The committed-definition scan enumerates owner-registry definitions,
including secondary links, and follows live edges only. It produces the
affected-receiver set. Both strict assessment and the structural binding
check consume it, sharing subview checks per schema and reachability
context. The binding comparison is today's `copy_compatible`
([migration.h](../gyldan-engine/include/gyldan/engine/migration.h)). It is
applied as a publication invariant on child creation and on ordinary direct schema commits, a path
that today goes through the gate at `database.h` around line 2545 and skips
the check. That closes the observed single-parent gap independently of
mixed parents. It can land first.

The child-creation check is not a new comparison. Today's
`check_structural_fallback`
([migration.h:505](../gyldan-engine/include/gyldan/engine/migration.h#L505))
already compares a live child's bindings against each ancestor's whole
effective schema (`target->graph`). That schema includes definitions the
ancestor inherited through its own COW links. The walk stops after the
first COW ancestor, which is the rule the design's birth check needs. What
changes:

- **New call site.** Run the comparison at owner creation admission, under
  creation coordination, as well as at schema publication.
- **Every live link.** Walk each of the prospective child's live links, not
  one `layers()` chain.
- **Every binding.** At birth, compare all of the child's effective
  bindings, not only a migration's `changed_names`.

Factor the per-ancestor comparison out of `check_structural_fallback` so
publication and birth share one implementation.

### 6. Shared: coordination and recovery

- **Birth admission.** The child's owner acquires unit-writer leases, in
  sorted unit order, on itself and on every ancestor reached by overlay-only
  paths through each live direct link. Secondary links are included. The
  leases are held until the owner's creation record commits. The Engine
  structural check of the prospective child runs while they are held. A
  refusal releases them with no owner record or ordinal. Migration
  publication holds the same leases over the fenced set from final recheck
  through commit. These are existing cross-process `Authority::unit` leases,
  composed under the existing sorted acquisition rule. No new lock kind is
  needed. Cost: a birth briefly serializes against commits on its live
  ancestors. Measure this in phase 3.
- **Replay plan.** Dependencies come from every occurrence in the recorded
  graph, not one parent chain. Refuse missing or malformed dependencies
  before exposing state.
- **Retention.** Any revision referenced by a recorded capture is pinned
  against pruning. Overlay heads newer than the capture do not release it.

### 7. Format change and upgrade

The record schema changes, so the journal format changes. Following the
release compatibility policy, the conversion step goes into the existing
upgrade tool, alongside its user documentation
([journal_upgrade.cpp](../gyldan-shared-py/native/journal_upgrade.cpp),
`gyldan-journal-upgrade`). The step converts a single-parent chain to
single-link ancestry carrying the old mode and recorded coordinates, and
rewrites `Begin` and `Merge` captures as linear graphs. It sets the
no-source-evidence marker on every converted `Merge`, so Core's `Merge`
record needs that field. Normal open of the
old format reports that upgrade is required. Segments are rebuilt by
ordinary recovery. The audit is a read-only `gyldan-shared` CLI subcommand
over a Shared API. Its spelling stays open, as the design says.

## Landing sequence

The alpha policy requires API, callers, derived formats, conformance and docs
to land together. Separate landings are still useful as review gates where
each one leaves `main` green.

| Slice | Repositories | Content | Gate |
| --- | --- | --- | --- |
| 0. Structural guard | engine, test-py, core-py conformance | Ordinary-edit structural binding check (single-parent gap) | Independent of topology; design's no-head fixture |
| 1. Contract and reference | core, core-py, test-py, docs (draft) | Graph `Version`, link modes, owner-only listing, fixture corpus, reference winner rule and history | Design phase 1; corpus passes in test-py |
| 2. Native semantics on Memory | engine, memory, core (records), catalog | Capture graph, frontiers, read path, history, merge destination, replay validation, header order | Corpus and phase 2 cases on Memory; bounded-traversal counters |
| 3. Durable topology | shared, shared-py, engine | Birth admission, replay plan, deferred init, retention, two-session races, fault injection | Design phase 3 |
| 4. Migration policy and audit | engine, python, shared-py, docs | `require_repair` default, strict assessment across live views, publication fence, audit command | Strict approval and recovery qualification |
| 5. Format and release | core, shared-py (upgrade), docs, gyldan | Conversion step, recognized-old refusal, release notes | Phase 4 plus Pi Shared Python qualification |

Slices 1 and 2 change the journal records. In practice slices 1–3 and 5's
conversion step must reach `main` as one workspace commit set, or behind a
branch, because an intermediate `main` cannot write a format the upgrade
tool does not convert. Slice 0, and the migration policy default in slice 4
apart from its live-view scan, can land on `main` independently.

## Risks and items for the implementation reviews

- **Frontier cost.** Measure frontier construction per commit and its stored
  size on wide graphs, alongside the bounded-traversal counters. If it is
  too large, the fallback is lazy computation with a per-session memo. That
  keeps the same semantics at a higher read cost.
- **Winner-rule read cost.** A lookup now consults every distinct eligible
  source, where first-match stopped at the first hit. Single-parent chains
  keep a fast path: one candidate per handle, and the frontier proves the
  chain order. Benchmark against today's `read_index` numbers.
- **Python `Version` round trip and the read-version token** must change in
  lockstep across core-py, test-py, gyldan-python's cache and shared-py
  bindings.
- **Birth admission contention** with long ancestor commits needs a measured
  bound before alpha qualification.
- **Embedded flat captures** (`MapActivation.before`, receipts, fingerprints)
  each need an explicit per-field decision in slice 1. Otherwise they
  silently stay chain-shaped.
