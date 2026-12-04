# Mixed parent handles: implementation architecture

**Status — accepted at gyldan-wz `46aac9c` (blob `f0cf07e`) after
[ReviewConsistency-3](MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewConsistency-3.md)
and [ReviewSafety-3](MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewSafety-3.md)
reported GO; this accepts the repository mapping and landing sequence as the
basis for implementation only, 4 December 2026.** The one nonblocking P3
(R3-P3-1) was applied afterwards, at the operator's direction, without a
further review round: the converted-conflict gate case moved from slice 4 to
slice 5, where the converter arrives. It is the companion to [the design](MIXED_PARENT_HANDLES_DESIGN.md),
which was accepted at `89c18b2` and corrected in text at `64f6ac7`. The
target is `main`, GyldanDB alpha, and no release slot is assigned. The
round-1 dispositions are in [the triage](MIXED_PARENT_HANDLES_IMPLEMENTATION-Triage.md)
and remediation plans for [round 1](MIXED_PARENT_HANDLES_IMPLEMENTATION-RemPlan.md)
and [round 2](MIXED_PARENT_HANDLES_IMPLEMENTATION-RemPlan-2.md).

The design already settles what a version means. A capture is a rooted,
ordered graph of captured subviews. Two subviews are equivalent only with the
same handle, local publication, ordered captured ancestry and visibility
semantics. An explicit full-version open restores the named graph exactly
(design: *Captures and read order*, and *Snapshots, history and projection*).

The design leaves open the public shape of `Version`, the capture wire
encoding, the branch selector syntax with its ambiguity fault, and the audit
command or API. For each one, this document names the owning repository and
proposes a starting point.

The operator has since chosen these starting points (§1):
- the encoding;
- the public `Version` shape;
- the branch selector syntax and its faults;
- the per-field decisions for stored captures, including the text encoding
  of migration metadata.

Record them in the design's open-decisions list before slice 2 freezes the
record encoding. Still open: the `Version` method names and the audit
command or API.

## Verdict: no new member repository

Every capability in the design already has a natural owner under
[the dependency contracts](DEPENDENCY_CONTRACTS.md). The work is a coordinated
change across existing members and adds no new layer. Four points decide it:

- **The byte layers keep their durability guarantees.** Journal frames opaque
  records. Files, Generations, Mapped and the data structures have no model
  knowledge. Every new persisted fact is either a Core logical record or
  Engine derived metadata. Durable topology is authoritative in the owner
  journal, which is the shape Shared recovery already has.
- **The new algorithms are model semantics over Core coordinates.** They
  cover the captured subview graph, precedence derivation, causal ordering
  and temporal merge. Their inputs are `LayerChange`, link modes and
  recorded captures, all owned by Core.
  - A repository below Core, like `gyldan-query`, would need its own
    coordinate vocabulary and an adapter back to Core. The Query split was
    designed to avoid exactly that duplication.
  - A repository above Core would have one production consumer, Engine.
- **Cross-checking does not need a shared library.** The Python reference
  (test-py) exists as a second, independent implementation, and shared code
  would defeat its purpose. The cross-check is a language-neutral fixture
  corpus in Core, like `fixtures/builtins.v1.json`, that both
  implementations run.
- **The coordination primitives exist.** Birth admission and the migration
  publication fence reuse Shared's per-unit `Authority`
  ([authority.h](../gyldan-shared/include/gyldan/shared/authority.h)) and
  Engine's deterministic writer reservation and recheck.

**Extraction criterion, recorded for later.** Keep the capture and causal
code in Engine as a self-contained header group. It depends only on Core
types and a narrow evidence interface, not on `Storage`, `ModelView` or
`database.h`. Extract it to its own repository only when a production
consumer appears that must not depend on Engine. Shared and Memory already
depend on Engine and can include the header group directly.

## Capability to owner map

| Capability (design section) | Owner | Nature of change |
| --- | --- | --- |
| Captured graph value type replacing flat `Version`; `LayerChange` kept | gyldan-core | New type, structural validation, encoding proposal |
| Record schema: per-link mode and creation capture in `Child`; graph-shaped `Begin` and both `Merge` captures; legacy no-source-evidence marker on `Merge` | gyldan-core (`schema/records.taut.py`, `record_codec.h`) | Journal format change: `record_encoding_version` 3 → 4 |
| Core requirements: CORE-21 (owned-only listing, structural creation refusal), CORE-64, CORE-131–137, CORE-144, migration policy default, ordinary-edit structural refusal | gyldan-core `dev-docs/REQUIREMENTS.md`, `HISTORY_API.md` | Rewrite |
| Semantic fixture corpus (winner rule, temporal order, worked examples, tombstone and equal-value-rewrite cases) | gyldan-core `fixtures/` | New, language-neutral |
| Python API: ordered links with per-link mode, graph `Version` wrapping the TAUT-generated `CaptureGraph` (generated runtime checked in), branch selection by ID or ID path with `branches()`, `ambiguous_branch` and `unknown_branch` errors, explicit merge destination | gyldan-core-py | API and conformance suites; generated record and regeneration tool |
| Core-py requirements: PYC-34 (graph `Version` equality and hashing), PYC-40 (inherited-write rule), `CATALOG_AND_HISTORY_API.md` | gyldan-core-py `dev-docs/` | Rewrite |
| `require_repair` default on `MigrationProposal`, deprecated `retain_existing` | gyldan-core-py (`gyldan_core/migrations.py`), gyldan-python (`migrations.py`), gyldan-test-py if it relies on the core-py default | Policy default, kept in step across both layers |
| Reference implementation | gyldan-test-py (`state.py`, `history.py`, `merge.py`, `_migration_*`) | Rewrite capture; drop the `inconsistent_parent_versions` refusal |
| Capture graph, precedence derivation, compact read plan | gyldan-engine (new `capture/` header group) | New |
| Derived causal frontier per publication | gyldan-engine (`unit_metadata.h`) | New derived metadata keyed by UUID or unit intern ID; `UnitMetadataVersion` bump |
| Latest local writing change per slot cell, for values and tombstones | gyldan-engine (`model_layout.h`) | New derived slot-cell field; derived format bump |
| Property winner rule for lookup, keyed enumeration and queries | gyldan-engine (`model_view.h`, `query.h`, `read_index*.h`) | Replace first-match scan |
| Effective and selected-layer history, temporal merge of source streams | gyldan-engine (`history.h`, `database_history.h`, `core_history.h`) | Rewrite traversal |
| Multi-link creation, historical open, projection, merge destination | gyldan-engine (`database.h`, `merge.h`, `transaction.h`) | Generalize from chain |
| Replay topology validation, including converted-merge source dependencies | gyldan-engine (`replay.h`) | Generalize |
| Committed-definition scan over secondary and transitive live links; structural binding check at every publication kind; strict assessment | gyldan-engine (`migration*.h`, `database.h` `capture_migration_views`) | Replace the owner-registry-only descendant walk; extend `copy_compatible` and `check_structural_fallback` |
| Structural check of a prospective child at owner creation admission | gyldan-engine (owner-creation path in `database.h`), coordination from gyldan-shared | Reuse the existing structural comparison at a new call site |
| Migration on read across mixed provenance | gyldan-engine (`migration_read.h`, `migration_resolution.h`) | Provenance from source occurrence |
| Engine first-build constraints | gyldan-engine `dev-docs/REQUIREMENTS.md` | Remove the single-parent constraint |
| Header and inventory parent lists keep semantic order | gyldan-catalog (`header.h` `invalid_parent_order`; `catalog.h` and `inventory.h` `unsupported_parent_count`; `inventory.h` `noncanonical_parent_order`; `detail::normalized` comparisons in `catalog.h` and `inventory.h`), Catalog `dev-docs/REQUIREMENTS.md` first-build constraints | Distinct-membership check, order-preserving equality, several parents admitted |
| Birth admission and publication fence across processes | gyldan-shared (`authority.h`, `native_factory.h`, `publication_work.h`) | Compose existing unit leases |
| Replay planning from all occurrences, deferred child initialization with several parents, revision retention, single-parent checks removed | gyldan-shared (`native_replay_plan.h`, `native_open.h`, `recovery.h`, `discovery.h`, `native_factory.h`) | Generalize |
| Recognized-old journal refusal for records 3 | gyldan-shared (`unit_files.h` `is_previous_journal_encoding`) | Add records 3 → `journal_upgrade_required` |
| Shared requirements: SHR-64 (owner journal, owned-only enumeration), SHR-101 (ordered link list with modes) | gyldan-shared `dev-docs/REQUIREMENTS.md` | Rewrite |
| In-process assembly | gyldan-memory | Assembly only; Engine supplies semantics |
| Object facade parents and destination API; graph `Version` and read-version token consumers | gyldan-python (`objects.py`, `migrations.py`) | Surface the core-py API; adapt `get_version()` and `layers` consumers |
| Bindings, journal upgrade step (`SourceEncoding::v3` reader, conversion, marker, reported policy), structural audit command | gyldan-shared-py (`native/`, `journal_upgrade.*`, `cli.py`) | Extend |
| Workspace contracts: DEPENDENCY_CONTRACTS header-ancestry row (multiple parents no longer deferred), read-view identity row (token is the captured graph, not an ancestry vector), S-05; JOURNAL_FORMAT_UPGRADE_DESIGN conversion matrix | gyldan-wz `dev-docs/` | Amend |
| Handles concept, migrations reference, upgrade notes | gyldan-docs, gyldan (release notes) | Docs |
| Journal, Files, Generations, Mapped, Store, Grow-list, Radix-map, B+ tree, Object-table, Query, Validator, Fsmon, COWAR | — | No change expected. Mapped already compares parent lists exactly and in order. |

## Key implementation decisions

### 1. Core: the captured graph is the version

Replace the flat unique-handle vector in `core::Version`
([identities.h](../gyldan-core/include/gyldan/core/identities.h)) with an
immutable captured graph. Under the alpha policy, keep the name `Version`
and change its shape; do not add a parallel type.

- **Nodes.** Each node is an interned subview: `(handle, local change,
  ordered out-edges)`.
- **Edges.** Each edge carries a link ordinal, a mode and the captured
  boundary.
- **Sharing.** Equivalent subviews are shared by construction, using
  hash-consing on handle, change and ordered edge identities. Two captures
  of one publication with different ancestry are distinct nodes.
- **Validation.** Construction validates acyclicity, distinct direct parents
  per node, and that a COW edge's subtree is complete.
- **Equality.** `Version` equality and hashing are the design's structural
  subview equivalence. That is settled, not open.
- **Encoding proposal (the public shape is open in the design).** A flat node
  list in canonical depth-first post-order, with links as indices of earlier
  nodes (TAUT layout below). One
  canonical encoding could then serve the journal record, the Python round
  trip and the read-version token.
- **Round trip.** Any serialized form must decode to the same graph, or be
  refused.
- **Timing.** Settle the public shape and the encoding in the design before
  slice 2 freezes the record encoding.
- **`layers()`.** It becomes the derived first-encounter precedence list of
  `LayerChange`, and can repeat a handle at different changes. Callers that
  need ancestry walk the graph.

**Proposed journal encoding: TAUT, as today.** Core's records are already
defined in TAUT's schema language
([records.taut.py](../gyldan-core/schema/records.taut.py)). TAUT generates the
C++ codec, and the wire format is CBOR. Keep both. The decision is only the
layout of the graph inside the TAUT schema. Use a flat node list with index
references, not a recursive message:

```python
CaptureLink=Msg(mode=F(1,INT), target=F(2,INT))           # target: node index
CaptureNode=Msg(handle=F(1,BYTES), change=F(2,BIGINT),
                links=F(3,List(Ref('CaptureLink'))))        # list order = link order
CaptureGraph=Msg(nodes=F(1,List(Ref('CaptureNode'))))       # last node = root
```

- **Canonical form.** Nodes are written in depth-first link-order
  post-order: a node's parents in link order, then the node itself. Each
  equivalent subview is written once, at its first completion. Each graph
  then has exactly one byte form, so byte equality agrees with the design's
  structural equality. Every link points to an earlier node, including a
  shared subview that a later path reaches again. The root is last.
- **Sharing.** A subview reached by several paths, such as one captured
  `B@8`, appears once. A recursive layout would repeat the whole subtree on
  every path.
- **Captured boundary.** A link's captured boundary is its target node's
  local change, so the link carries no separate bound field. Two
  occurrences with different bounds are already distinct nodes.
- **Decoder invariants.** Refuse the record when:
  - the node list is empty;
  - a `target` is not the index of an earlier node (the backward-only
    rule also rules out cycles);
  - a node lists the same parent handle twice;
  - a node is unreachable from the root;
  - two nodes are equivalent, which would make the form non-canonical;
  - the nodes are not in canonical post-order.
- **No recursive types.** The layout does not depend on the vendored
  recursive-type patch (`taut-cbor-recursive-type.patch`).

**Public `Version` shape (operator decision, 5 December 2026).** The same
TAUT definition supplies the public `Version` in both languages.
- **Generated records.** `tautc gen` generates `CaptureGraph` for C++
  (`--lang cpp`, as Core does today) and for Python (`--lang python`, with
  stdlib records).
- **Python packaging.** core-py checks in the generated Python with
  `--runtime source`, so it stays free of runtime dependencies. A
  regeneration tool like Core's `tools/regenerate_records.py` keeps the
  checked-in copy in step with the schema.
- **Wrapper.** A thin `Version` class wraps the generated record on each
  side: `core::Version` in C++ and `gyldan_core.Version` in Python. It
  provides:
  - a validating constructor that applies the decoder invariants above;
  - equality and hashing over the canonical bytes, which match the design's
    structural equivalence;
  - `layers()`, the first-encounter precedence list;
  - graph walking for ancestry and projection;
  - canonical bytes as the round-trip form and the read-version token.
- **Text form.** Any text form encodes those bytes, for example as
  base64url, and decodes them through the same validation.
- **Parity.** The Core fixture corpus gains golden `CaptureGraph` vectors.
  Both languages must encode them to identical bytes and refuse the same
  malformed inputs.

The method names are an API detail settled in slice 2.

**Branch selection (operator decision, 5 December 2026).** Projection
(`ancestor`) and selected-layer history name one occurrence in the
receiver's captured graph. Today Engine's `ancestor()` takes the first layer
with the UUID, which is only unambiguous in a chain.

- **ID-only selection.** `ancestor(id)` is kept. It succeeds when every
  occurrence of `id` is the same captured view: the same publication with
  the same subtree, such as a shared `B@8` reached through a diamond.
  Otherwise it refuses with an ambiguity fault, as the design requires.
- **Path selection.** `ancestor(path=[...])` takes a list of handle IDs,
  walking from the receiver through one direct link per step. For `D`, with
  an overlay link to `R@5` and a COW link to `C@3 → B@1 → A@1 → R@2`,
  `path=[C, B, A, R]` selects `R@2`, and `path=[R]` selects `R@5`. Every
  node's direct parents are distinct, so an ID path always names exactly
  one occurrence. Selected-layer history accepts the same two forms.
- **Listing.** `branches()` returns every occurrence in the capture with its
  ID path, local change and link mode. A caller can then see the choices
  after an ambiguity fault.
- **Faults.** These are new `KeyFault` values in Core, with matching
  core-py errors:
  - **`ambiguous_branch`.** The ID matches occurrences that are not the
    same captured view. The fault carries the candidate paths with their
    changes.
  - **`unknown_branch`.** The ID or path is not in the capture. This
    replaces today's reuse of `unknown_change` for a missing ancestor, so
    "not in this view" is distinct from "no such change number".

The record schema follows the same shape:

- `Child` gets `links=List(Link{parent, mode, capture})`, where each
  `capture` is a `CaptureGraph`. The scalar `mode` and the flat `version`
  go away.
- `Begin.version` and both `Merge` captures become `CaptureGraph`.
- `Merge` gains the legacy no-source-evidence marker (§7).
- Embedded flat captures are decided field by field below.

#### Per-field decisions for stored captures

A field-by-field audit of every stored capture produced these decisions.
Each call was checked by a second reviewer. The operator approved them on
5 December 2026.

**The rule.** A field becomes a `CaptureGraph` when it records a whole
view: everything a handle could see at a moment, with its ancestry. A field
stays a single `Layer` (handle and change) when it names one publication or
one write. A write keeps its identity whichever path reaches it, so it needs
no path.

**Journal record fields** (`records.taut.py`, converted by the upgrade tool):

| Field | Decision | Notes |
| --- | --- | --- |
| `Child` creation capture | `CaptureGraph`, one per link | `Child.links[].capture`. Parents are derived from the links. |
| `Begin.version` | `CaptureGraph` | |
| `Merge.source_version`, `Merge.destination_version` | `CaptureGraph` | |
| `MapActivation.before` | `CaptureGraph` | The whole view a map's key order was planned against. Readers rebuild that view from it, and a flat list cannot be rebuilt at a join. Checks that today find coordinates in `before` by handle UUID instead use the graph-local highest change per handle. They also require exactly one owner occurrence, at `owner.change - 1`. The converter writes a linear graph whose modes come from the `Child` records. |
| `MapActivation.owner` | `Layer` | The receiver at its own commit. |
| `BindingSource.supplied_by` | `Layer` | Names the write, as `(handle, run_start)`, that supplied a schema binding. Lookups choose the admitting occurrence. |
| `CommitBody` fields | Unchanged | |

**Migration metadata text slots.** These captures are not TAUT fields. They
are JSON text, `[[handle, change], ...]` from `encoding::version`
(`migration_encoding.h`), stored inside ordinary data writes in the journal.
The record version bump does not reach them, so the converter rewrites them
explicitly (§7).

| Slot | Decision | Format change |
| --- | --- | --- |
| Migration schema snapshot `view` (the anchor; property `5c71f863-fabe-5b2b-95f2-4da1ac2378a5`) | `CaptureGraph` | `gyldan.migration_schema.v2` |
| Migration binding `source_version` | `CaptureGraph` | binding format `v2` |
| Applied receipt `source_version` (property `81a2d9c3-5879-5813-aad6-7ec6489f01dc`) | `CaptureGraph` | `gyldan.migration_applied.v2` |
| Receipt `read_set` and `retained` rows (`MigrationReadEvidence.version`) | `CaptureGraph`; `handle` stays as a root check | Same receipt format; the `gyldan.migration.read_set` digest domain is bumped |
| Binding `topology_digest`, `scan_digest` (the design's capture fingerprints) | Still 32 bytes; their hash input becomes graph-shaped | New `topology.v2` and `scan.v2` hash tags |
| `assessment_digest` | Unchanged | A hash; nothing reads a view from it |

- **Text encoding.** Each slot that held a flat capture holds the canonical
  `CaptureGraph` bytes as base64url, the same form as `Version`'s text form.
  Every capture in the system then has one encoding.
- **Topology entries.** `TopologyEntry` allows one parent and a scalar mode
  today. It becomes a graph. Pins stay one per distinct live handle.
  Repeated or frozen occurrences of a handle appear only inside a pin's
  `CaptureGraph`, never as separate pins. Discovery enforces that, and a
  test covers a shared root at two revisions.
- **Graph-aware matching.** `version_contains`, `pinned_version`,
  `advances_layer` and `publication_anchor` match by occurrence, not by
  positional suffix. Advancement moves only the publisher occurrences that
  are reachable from the anchor root by overlay-only paths, at the
  pre-publication revision.

**Derived storage** (rebuilt by recovery; nothing is converted):

| Field | Decision | Notes |
| --- | --- | --- |
| `UnitDescriptor.base` | `CaptureGraph` | |
| `UnitDefinition.creation_version` | `CaptureGraph`, one per link | Mirrors `Child.links`. |
| Slot `run_start`, `continued_binding` | `Layer` | Joined by the new `last_write` (§2). |
| Derived `map_activation` rows (`model_layout.h`) | Follow the record | The model `format_version` is bumped, so recovery rebuilds these rows instead of reporting them as damaged. |
| Caches keyed by the flat layer list (e.g. `OrderedMapAddress`) | Re-keyed | Keyed by the canonical graph bytes. |

**Restore boundaries.** Append-only restore exists only as a design
([APPEND_ONLY_RESTORE_DESIGN.md](APPEND_ONLY_RESTORE_DESIGN.md)); there is
nothing to convert. Its live pre-restore capture and its restored
`source_version` become `CaptureGraph`. The logical predecessor stays a
single change. One choice stays open until restore is implemented: whether
the live-ancestry lower bound is a graph or a per-handle highest-change map.
The map is enough if the bound covers only ancestors reachable by overlay
links. The restore design is amended when that is decided.

**History APIs.** `history`, `last_change_number`, `previous` and the other
per-layer results stay single `(handle, change)` events. Their inputs take
the branch selector.

**Callers the audit found still chain-shaped.** Each changes with its
owner's slice:

- Core `Records::child`, `begin` and `merge` (`records.h`) take one parent
  and a flat version (slice 2).
- The record decoder rejects a repeated handle in a version
  (`record_codec.h`) (slice 2).
- test-py's migration binding views overwrite by handle. That is wrong once
  a handle appears both pinned and live, including through COW occurrences
  (`migrations.py`). test-py's unit state keeps a single `parents`/`mode`
  (`state.py`) (slice 2).
- `layers_unlocked()` and `coordinates()` are removed or derived from the
  graph. Engine's merge-source handle reads `layers().front()`, which is
  still the root (slice 3).
- shared-py's `journal_upgrade.py` hardcodes records 3 as current (slice 5).

### 2. Engine: causal frontiers as derived metadata

The winner rule and the temporal traversal both ask one question: does write
`b` causally follow write `a`? Answer it with a **derived causal frontier**
per committed publication. The frontier maps each handle to the highest
local change in that publication's causal past.

- **No global counter needed.** Local order is total within a handle, so a
  causal past is downward-closed per handle and one maximum represents it.
- **Computing it.** At commit, take the pointwise maximum of three inputs:
  - the previous local publication's frontier;
  - for each occurrence `(h, c)` in the recorded `Begin` capture, `{h: c}`
    plus `frontier(h@c)`;
  - for a merge, both the source and destination captures.

  This is exactly the design's transitive observation closure. A coordinate
  witnessed only through a masked branch still counts. Absence from a frozen
  capture adds nothing.
- **Converted merges.** A merge converted from a pre-mixed-parent journal
  carries the no-source-evidence marker. It contributes only its
  destination base, which keeps converted views at their first-match
  results (design: *Legacy merge evidence*).
- **The test.** `b` follows `a` iff `frontier(pub(b))[a.handle] >= a.change`,
  or both are on the same handle and local order says so. `a.change` is the
  slot's latest local writing change (§3), never `run_start`.
- **Storage.** Keep it in the publishing unit's metadata as a persistent
  structure that shares structure with the previous publication's frontier.
  - The key must be durable within the storage that holds it: the handle
    UUID, or the publishing unit's own intern IDs. Engine has no durable
    database-wide unit ordinal, so a runtime-assigned ordinal would be read
    differently by another process.
  - Bump `UnitMetadataVersion`.
  - It is derived: replay rebuilds it from journals, it is not part of the
    journal format, and under the alpha policy it can change freely.
- **Size.** It is bounded by the handles in the transitive capture and merge
  closure. In the 30-pair diamond qualification that is at most 61 entries,
  with shared structure.

This is the main piece of genuinely new machinery. Its correctness check is
the Core fixture corpus. Test-py computes the same relation independently by
walking recorded captures without a frontier.

### 3. Engine: read path

- **Read plan.** `ModelView::layers_` becomes a compact read plan derived
  from the graph. The plan holds distinct subviews in first-encounter
  precedence. For each source handle, it records the set of eligible bounds
  and which occurrences admit each one. Pending edits keep receiver
  precedence.
- **Latest writing change.** Every slot cell, values and tombstones alike,
  records its latest local writing change in a new derived field
  (`last_write`). The derived format is bumped.
  - Today's `run_start` cannot serve. It marks the start of a run of equal
    values (`encode_slot` reuses the prior run on an equal rewrite), and
    tombstone cells carry no metadata at all.
  - `run_start` stays binding provenance (`ResolvedSlot::binding_source`).
  - A per-slot lookup through the `read_index` history source is the
    fallback if the field's size cost proves unacceptable. It needs a stated
    cost bound.
- **Slot resolution.**
  1. Use the receiver or pending write if there is one.
  2. Otherwise, for each distinct source handle, take that handle's latest
     eligible write at its maximum admitted bound, with its `last_write`.
  3. Keep the causally maximal writes, using the frontiers.
  4. Among those, the write with the earliest first occurrence wins. A
     winning tombstone gives absence.

  This preserves "each eligible local publication scanned at most once."
  The corpus includes the equal-value rewrite case: `R@2 x=1`; `C@3` writes
  `x=2` after capturing `R@2`; `R@5 x=1`; `D` has an overlay link to `R`
  and a COW link to `C@3`, so `D` reads `x=1`. It also includes a `C@3`
  tombstone against a later `R@5` write.
- **Keyed enumeration and queries.** Candidates are collected across the
  distinct sources and deduplicated by logical key and instance. Each
  surviving slot is resolved by the same rule. Query indexes in
  `read_index*.h` stay per unit; only the combination step changes.
- **Capture.** `capture_unlocked` becomes memoized graph construction under
  the existing `metadata` lock. Within one capture, each live handle
  resolves to one publication. COW edges reuse the stored creation subgraph.

### 4. Engine: history

Effective history merges per-source change streams, one per distinct handle
over the union of its admitted ranges.

- **Anchors.** Recorded `Begin` captures and creation captures serve as
  frontiers.
- **Readiness.** The causal frontier decides which source change can be
  applied next.
- **Ties.** The earliest depth-first path wins.
- **Comparison.** Each step compares before and after states with the winner
  rule, so history and lookup share one resolver.

Selected-layer history is occurrence-bounded local history of one subview.
Both go in `database_history.h` and reuse the `capture/` resolver.

### 5. Engine: migration and structural checks

**Discovery.** Today, `capture_migration_views` finds descendants only by
walking each owner's child registry. Under owner-only listing, that walk
cannot see a child that follows the publisher through a secondary link.
Replace it with the committed-definition scan:

- It enumerates committed definitions, including secondary links, and
  follows live edges only.
- It produces the set of affected receivers.
- The ordinary-edit guard, strict assessment, the structural binding check
  and the publication fence all consume that set. They share subview checks
  per schema and reachability context.

**Binding comparison.** The comparison is today's `copy_compatible`
([migration.h](../gyldan-engine/include/gyldan/engine/migration.h)). Apply
it as a publication invariant on ordinary direct schema commits, explicit
migrations, schema-changing merges and child creation.

- **Ordinary edits.** These currently pass through the gate near
  `database.h` line 2545 and skip the check. Applying the check there with
  today's registry walk closes the observed single-parent gap, and that
  change can land first (slice 0).
- **Secondary links.** Coverage through secondary links needs the new scan,
  and it lands in the same atomic set as multi-link creation (slices 2–5).

**Child-creation check.** It reuses an existing comparison.
`check_structural_fallback`
([migration.h:505](../gyldan-engine/include/gyldan/engine/migration.h#L505))
already compares a live child's bindings against each ancestor's whole
effective schema (`target->graph`). That schema includes definitions the
ancestor inherited through its own COW links. The walk stops after the
first COW ancestor, which is the rule the design's birth check needs. What
changes:

- **New call site.** Run the comparison at owner creation admission, under
  creation coordination, as well as at schema publication.
- **Every live link.** Walk the overlay-only closure through each of the
  prospective child's live direct links, not one `layers()` chain.
- **Every binding.** At birth, compare all of the child's effective
  bindings, not only a migration's `changed_names`.

Factor the per-ancestor comparison out of `check_structural_fallback` so
that publication and birth share one implementation. A refused birth raises
`migration_conflict` and names the prospective child.

### 6. Shared: coordination and recovery

- **Birth admission.** Unit-writer leases never wait (FILES-33), and a
  writer holds one for its whole transaction. This follows the operator
  decision in the triage.
  - **Multi-link child.** The owner acquires leases, in sorted unit order,
    on itself and on every ancestor reached by overlay-only paths through
    each live direct link, secondary links included.
  - **Single-parent child.** It keeps today's leases: the owner's writer
    plus the child unit. Extra ancestor leases are unnecessary because a
    schema publication on any live ancestor already fences the owner as an
    affected receiver. That publication either takes the owner lease first,
    and the birth is refused, or commits first and is seen by the birth's
    capture under the lease.
  - **The check still runs for a single overlay link.** The owner's
    overlay-only ancestry can already hold an incompatible live binding.
    For example, it can come from history written before slice 0 or
    converted from records 3, and the publication invariant is not
    retroactive. So a single-parent overlay birth runs the same structural
    comparison against its coordinated creation capture, over the owner and
    the owner's overlay-only ancestry. It refuses with `migration_conflict`
    on conflict or incomplete evidence. A single-parent COW birth
    contributes no live fallback and skips the check.
  - **Admission lease.** The owner lease taken for admission is the same
    proof handed to the owner's creation writer. A second `Authority::unit`
    call on the owner from the same session would refuse itself.
  - **Check and outcome.** The Engine structural check runs while the leases
    are held, and they are held until the owner's creation record commits or
    admission refuses. A refusal leaves no owner record or ordinal.
  - **Busy ancestor.** Admission refuses with `WriterBusy` when a needed
    lease is held anywhere. The diagnostic names the busy unit, and the
    caller can retry once that unit's transaction ends. Today
    `core::WriterBusy` carries no unit, so Core gains the field. core-py and
    the shared-py error mapping carry it through.
  - **Measurement.** Phase 3 measures the refusal rate. If it proves
    unacceptable, a shared/exclusive schema fence in Files (FILES-39) is the
    fallback. That would be a separate design change.
- **Publication fence.** Migration publication and structural publication
  hold leases over the fenced set from the final recheck through commit,
  using the same sorted acquisition rule. No new lock kind is needed.
  Maintenance exclusion order is unchanged, because neither path takes a
  seal or maintenance lease.
- **Replay plan.** Dependencies come from every occurrence in the recorded
  graph, not from one parent chain. That includes a converted merge's
  source capture: the marker withholds causal evidence, not the dependency.
  Refuse missing or malformed dependencies before exposing state.
- **Single-parent checks.** The checks in `discovery.h` and
  `native_factory.h` (and the corresponding open and replay-plan paths)
  admit ordered multi-link ancestry.
- **Retention.** Any revision referenced by a recorded capture is pinned
  against pruning. Overlay heads newer than the capture do not release it.

### 7. Format change and upgrade

The record schema changes, so the journal format changes. Under the release
compatibility policy, all of the following land together in the atomic set:

- **Core.** `record_encoding_version` goes from 3 to 4, with the new
  `Child`, `Begin` and `Merge` shapes and the `Merge` marker.
- **Shared.** `is_previous_journal_encoding` (`unit_files.h`) recognizes
  records 3. Normal open of a records-3 journal then reports
  `journal_upgrade_required` and points to the tool, instead of reporting
  `unsupported_format`.
- **Upgrade tool** ([journal_upgrade.cpp](../gyldan-shared-py/native/journal_upgrade.cpp),
  `gyldan-journal-upgrade`):
  - It gains `SourceEncoding::v3` with its reader.
  - It converts a single-parent chain to single-link ancestry carrying the
    old mode and recorded coordinates.
  - It rewrites `Begin` and `Merge` captures as linear graphs, keeping both
    merge captures.
  - It marks every converted `Merge`.
  - Its reported reconstruction policy states that converted merges supply
    no source ordering evidence.
  - It rewrites the migration metadata text slots (§1, *Per-field
    decisions*). It finds them by instance concept and property ID, not by
    record type. Each flat chain becomes a linear graph whose link modes
    come from the converted `Child` records. Each slot is re-encoded as
    base64url canonical bytes, and the format tags are moved to `v2`.
  - It copies `topology_digest`, `scan_digest` and `assessment_digest`
    byte for byte. They cannot be recomputed, because the read sets behind
    them were never stored, and nothing re-verifies them after conversion.
- **Upgrade design.** The conversion matrix in
  [JOURNAL_FORMAT_UPGRADE_DESIGN.md](JOURNAL_FORMAT_UPGRADE_DESIGN.md) gains
  the records-3 → records-4 row and the converted-merge interpretation rule.
- **User upgrade documentation.** It explains how the converted-merge rule
  affects views formed after conversion.

**Marker invariants:**

- Only the upgrade tool sets the marker.
- Engine, test-py and every runtime merge writer always write it false, and
  no public API exposes it.
- In records 4, an absent field means false.
- The converter sets it on every merge read from records 1–3.

After conversion, segments are rebuilt by ordinary recovery. The audit is a
read-only `gyldan-shared` CLI subcommand over a Shared API. Its spelling
stays open, as the design says.

## Landing sequence

The alpha policy requires APIs, callers, derived formats, conformance and
docs to land together. The landing set is chosen for safety as well as
journal convertibility. Multi-link creation must never reach `main` without
the discovery and fences that keep it from committing structural conflicts.
Replay never revisits a committed conflict, so one such commit would persist.

| Slice | Repositories | Content | Gate |
| --- | --- | --- | --- |
| 0. Ordinary-edit structural guard | engine, test-py, core-py conformance, core requirements, gyldan-docs | Structural binding check on ordinary direct schema commits, using today's registry walk (single-parent topology) | Design's no-head fixture; lands on `main` independently |
| 1. Migration policy default | core-py, gyldan-python, test-py, core requirements, gyldan-docs | `require_repair` default in both Python layers; `retain_existing` as explicit deprecated opt-in | Omitted-policy `A`/`P`/`C` case gives the same blocking record through core-py and gyldan-python; lands on `main` independently |
| 2. Contract and reference *(atomic set)* | core, core-py, test-py, gyldan-python, gyldan-wz contracts, Shared/core-py requirements | Graph `Version`, records-4 schema and marker, link modes, owner-only listing, `WriterBusy` unit field, fixture corpus, reference winner rule and history, gyldan-python facade and `Version`/token consumers, contract and requirement amendments | Design phase 1; corpus passes in test-py; gyldan-python suite on test-py |
| 3. Native semantics *(atomic set)* | engine, memory, catalog | Capture graph, frontiers, `last_write`, read path, history, merge destination, replay validation, committed-definition scan over secondary and transitive links, structural check at every publication kind and at every overlay birth (single- or multi-link), migration on read across mixed provenance, Catalog parent-order checks, Engine and Catalog requirement updates (first-build constraints) | Corpus and phase 2 cases on Memory; bounded-traversal counters; secondary-receiver structural fixture on Memory |
| 4. Durable topology and fences *(atomic set)* | shared, shared-py, engine | Birth admission, publication fence over the scan's affected set, replay plan from all occurrences, deferred init, retention, single-parent checks removed | Design phase 3; secondary-receiver structural fixture and strict-approval `A`/`P`/`C` through Shared with two sessions; busy-ancestor refusal outcome naming the unit; single-parent overlay birth under a busy grandparent admitted |
| 5. Format and upgrade *(atomic set)* | core, shared, shared-py, gyldan-wz upgrade design, gyldan-docs | Records 4, records-3 recognized-old refusal, `v3` reader and conversion with marker and reported policy, conversion matrix, audit command, upgrade docs, public handles and migrations guides | Records-3 fixture refused with `journal_upgrade_required` and left unchanged; converted and opened; legacy-merge results identical; migration schema, binding and receipt slots converted to `v2` with digests unchanged, and the converted migrations still validate; Core-only bump fails a test; single overlay child of a converted pre-slice-0 structural conflict refused with `migration_conflict` and no owner record, while a COW child of it is admitted (needs this slice's converter) |
| 6. Release | gyldan | Release notes | Design phase 4 plus Pi Shared Python qualification |

**The atomic set (slices 2–5)** is developed on one integration branch.
Each slice is a review gate on that branch, not a separate green landing on
`main`. The set reaches `main` as one workspace commit set only when every
gate in it passes, and no release is cut inside it. Slices 0 and 1 change no
topology or format and can land on `main` first. Slice 6 follows the set.

## Risks and items for the implementation reviews

- **Frontier cost.** Measure frontier construction per commit and its stored
  size on wide graphs, alongside the bounded-traversal counters. If it is
  too large, fall back to lazy computation with a per-session memo. That
  keeps the same semantics only if merge-source captures are persisted in
  derived metadata (or read from journals) and the source-inclusive
  dependency set is used. Today's `UnitDescriptor` persists only the `Begin`
  base.
- **Winner-rule read cost.** A lookup now consults every distinct eligible
  source, where first-match stopped at the first hit. Single-parent chains
  keep a fast path: one candidate per handle, with the frontier proving the
  chain order. Benchmark against today's `read_index` numbers, including the
  size of the `last_write` field.
- **Lockstep changes.** The Python `Version` round trip and the read-version
  token must change together across core-py, test-py, gyldan-python's cache
  and the shared-py bindings.
- **Birth refusal rate.** Multi-link births under busy ancestors need a
  measured refusal rate before alpha qualification (§6).
- **Embedded flat captures.** Decided field by field (§1). The remaining
  risk is the migration metadata slots: they are text inside data writes, so
  only the converter's explicit rewrite and a records-3 fixture with
  migrations, schema snapshots and receipts prove they are converted.
