# Native handles with mixed parent links

**Status — Draft for design review.** Prospective target `main`, GyldanDB
alpha. Release slot unassigned. This draft records proposed semantics and
qualification for a future implementation decision.

## Scope and contract

Creating a handle establishes an ordered, immutable list of direct parent
links. A root has an empty list. A child has one or more distinct direct
parents from the same runtime database. Use the existing parent eligibility
baseline of live, writable handles outside transactions. Reject duplicate or
foreign parents before creating any visible child. Preserve the receiver as
the first link in receiver-based creation. A fresh identity with edges only to
existing handles cannot create a cycle. Replay must validate that invariant
for stored definitions. Attaching, removing or reordering links on an existing
handle is a separate design question. It would require keeping older topology
addressable through snapshots, history and replay.

Each link has its own mode.

| Link mode | View supplied to the child |
| --- | --- |
| Overlay | The parent's complete visible committed view at each normal capture boundary, including ancestry that parent follows live and any ancestry it has already frozen. |
| Copy-on-write (COW) | The parent's complete visible committed view captured at child creation, including every captured ancestor under that parent. Use that same view at subsequent capture boundaries. |

The mode of the link from the child governs when that parent view is selected.
The modes inside the parent govern how its complete view was assembled at the
time it was selected. In particular, a COW link to an overlay parent freezes
its live ancestry as well as its own local state. An overlay link to a parent
with COW ancestry follows the parent's local commits and preserves its existing
ancestral pins. One child may use both modes.

The child's own write or tombstone wins. For competing inherited writes to
a logical slot, apply the [property winner rule](#resolving-an-inherited-property).
Depth-first link order defines MRO-style precedence. Each direct parent branch
precedes later branches, and each branch's local layer precedes its parents.
Use the first eligible path to break ties between inherited writes whose
order the records cannot establish.
Apply the property rule to point lookup, keyed enumeration and queries. Store
properties retain their own-layer semantics. [Ordered parent contract](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#ordered-parents-and-explicit-merge-destinations),
[Core store-property requirements](../gyldan-core/dev-docs/REQUIREMENTS.md#store-properties).

At transaction begin, pin the receiver's local publication and all selected
branch views. Reads, writes that consult inherited state and queries use the
same base until the attempt ends. Pending edits to the receiver layer take
precedence within the attempt. Outside an attempt, preserve the operation's
existing live or fixed capture boundary. Capture from committed publications.
Within one capture, live visits to a shared handle reuse its one selected live
publication and applicable ancestry, even if that handle commits while the
capture is being assembled. Visits through a frozen link retain their stored
selection. Capture and creation must use provider synchronization or an
equivalent validated read of the relevant committed frontiers. Release transient
coordination once the view has stable references. Parent commits can proceed
while a child transaction uses its pins.

## Present implementation

- Native `State::capture_unlocked` already produces an ordered view of local
  checkpoints. Before the transaction runs, `Begin` records its captured
  `(handle UUID, local change)` coordinates for the current single-parent
  topology. Preserve this starting-view evidence with branch provenance.
  The model view scans layers in order for slot values and keyed enumeration.
  Query candidate enumeration consumes the ordered model view. Reuse the local
  layer reads when applying the new inherited-write rule.
  [Capture](../gyldan-engine/include/gyldan/engine/database.h#L228),
  [Begin](../gyldan-engine/include/gyldan/engine/transaction.h#L497),
  [Model view](../gyldan-engine/include/gyldan/engine/model_view.h#L406),
  [Query candidates](../gyldan-engine/include/gyldan/engine/model_view.h#L1569).
- Native creation journals the child on one parent and derives that parent's
  child registry entry. Unit metadata holds one parent and one mode. Historical
  open and ancestor projection assume a chain. Merge selects the sole parent.
  The catalog rejects multiple parents and its header checks UUID order. Replay
  checks a single direct parent and uses it to identify the child record owner.
  [Creation](../gyldan-engine/include/gyldan/engine/database.h#L3700),
  [Unit metadata](../gyldan-engine/include/gyldan/engine/unit_metadata.h#L52),
  [Historical open](../gyldan-engine/include/gyldan/engine/database.h#L264),
  [Merge](../gyldan-engine/include/gyldan/engine/database.h#L3954),
  [Catalog validation](../gyldan-catalog/include/gyldan/catalog/catalog.h#L317),
  [Header](../gyldan-catalog/include/gyldan/catalog/header.h#L248),
  [Replay](../gyldan-engine/include/gyldan/engine/replay.h#L129).
- The Python reference already has ordered distinct direct parents and an
  explicit merge destination for a child with several parents. It applies one
  mode to the entire child. Its capture combines parents by unit, refusing
  different publications of the same ancestor as `inconsistent_parent_versions`,
  including on a later overlay capture. Both current Python and C++ `Version`
  types require unique handle IDs. Mixed links can create divergent shared-root
  views in an ordinary graph, so the refusal and unique-handle constraint need
  coordinated replacement for the proposed contract. [Reference capture](../gyldan-test-py/src/gyldan_testing/state.py#L117),
  [Python Version](../gyldan-core-py/src/gyldan_core/values.py#L216),
  [C++ Version](../gyldan-core/include/gyldan/core/identities.h#L18).

If adopted, this design replaces the one-parent limit in CORE-144 and the
chain-shaped version, base and journal fields in CORE-131–137 and CORE-64.
The inherited-write rule changes first-match resolution in CORE-134, PYC-40
and the Python catalogue API, while keeping depth-first traversal and the
explicit merge destination. The unique-ancestor restriction and child-wide
mode also change. Align the Engine and Catalog first-build constraints and
the public handles documentation with those changes. [Core requirements](../gyldan-core/dev-docs/REQUIREMENTS.md),
[Python requirements](../gyldan-core-py/dev-docs/REQUIREMENTS.md),
[Public handles guide](../gyldan-docs/docs/concepts/handles.md).

## Captures and read order

Represent a complete capture as a rooted, ordered graph of captured subviews.
A subview carries an immutable local publication reference and ordered links to
its captured parents. Each edge retains its link identity, mode and captured
boundary for path projection. Share references to equivalent whole subviews
during capture. Equivalence requires the same handle and local publication
with the same ordered captured ancestry and visibility semantics. Two captures
of one local publication with different parents or bounds stay distinct. Reuse
stored COW subviews and memoize resolved live subviews within the capture, so
the capture itself also avoids constructing a node for each full path.

To derive read precedence, visit each distinct captured subview once in
depth-first link order and record its precedence at first encounter. A later
reference to the same subview reuses that result, including its descendants.
Retain the direct links for projection. Work is bounded by the distinct
captured subviews and their direct links, rather than the number of paths.
For point lookups and queries, use indexed reads at the eligible local
publications and apply the property winner rule using the derived precedence.
Indexed reads can share local results across distinct subviews while keeping
their ancestry and bounds separate. Candidate enumeration retains logical-key
and instance deduplication. Ordinary lookups and queries can use these indexed
reads without scanning a history stream.

For temporal traversal, derive a local change list or iterator for each
distinct source handle over the union of its relevant visible ranges. Keep
the ranges and recorded anchors associated with the subviews that admit them.
One source stream can serve several captures of the same handle, including
different frozen and live cutoffs. Consume each relevant source change once
and apply it only where the event is eligible in the captured subview. This
bounds stream work by the distinct source changes instead of repeating a
scan per path. The graph and its recorded frontiers determine eligibility
and remain available for exact projection.

Query value reads and membership matching use the captured query view,
including pending writes. Ordinary typed object class descriptors use the
transaction's starting committed schema under the provider's existing schema
selection rules. If a pending match's concept is absent from the permitted
class schema, Core retains the instance and concept identity and marks class
metadata unavailable. High-level Python refuses to materialize that row.
[Core query metadata contract](../gyldan-core/dev-docs/REQUIREMENTS.md#L459).

### Resolving an inherited property

For each property slot, first apply the receiver's per-occurrence visibility
bounds, including every frozen cut along the path. A receiver-local write or
tombstone takes precedence as usual. Otherwise, select the newest eligible
local write to that slot at each occurrence. Keep its actual source handle
and change number, including for a tombstone. A value visible through `C`
that `C` inherited from `R` is still a write by `R`. Across occurrences of
the same source, retain that source's latest eligible write to the slot. A
higher captured revision can expose a later write to this slot. An unrelated
write at that revision leaves this slot's source change unchanged. For a write
admitted by more than one path, use the first occurrence that admits it when
comparing precedence.

Use local change order for writes within one source handle. Across handles, a
write follows another when its transaction's recorded starting capture includes
an occurrence of the other's source at or beyond the other's change, or when
the transitive closure of those observations and local change order proves the
relationship. Use the recorded destination base for a merge publication.
Compare raw change numbers only within their source handle. The absence of a
write from a frozen capture supplies no causal evidence. A captured coordinate
can witness an earlier write even when another branch masked its value.

Determine the causally maximal eligible writes for the slot as a set. If one
remains, use it. If several remain unordered, take the first in depth-first
link precedence. A winning tombstone gives absence and masks every losing
value. Resolve the full set before declaring a winner so candidate discovery
order and pairwise comparisons cannot change the result. The rule uses
recorded captures, local order and link precedence for a deterministic result
without introducing a global commit counter, wall-clock comparison or inferred
total commit chronology.

### A shared root at two revisions

`A` overlays `R`, `B` overlays `A`, and `C` freezes the complete view of `B`,
including `R@2`. Create `D` with a live overlay to `R` first and a COW link
to `C@3` second. Later `R` advances to `R@5`. A new transaction on `D` at
`D@1` captures the following branches in precedence order.

```text
D@1
  overlay R@5
  COW     C@3
            COW     B@1
                      overlay A@1
                                overlay R@2

Depth-first precedence  D@1, R@5, C@3, B@1, A@1, R@2
```

| Writes in the example | Effective read through `D` |
| --- | --- |
| `R@2` writes `x`. The transaction that publishes `C@3` starts with a capture of `R@2` and writes `x` locally. `R@5` writes only `z`. | `C@3` wins `x` even though `D` visits `R` first. The newer root publication exposes `z` and leaves `R@2` as root's competing write to `x`. |
| `C@4` writes `y` after `D` froze `C@3`. `R@2` supplies `y` and `C` has no eligible local write to it. | `D` reads `y` from `R`. The frozen cut excludes `C@4`. |
| In a variant, `R@5` also writes `x`. The recorded captures establish neither `C@3` after `R@5` nor `R@5` after `C@3`. | The direct `R` link wins for `D`. A receiver with the same captures and the COW link first would take `C@3`. |

The transaction pins both root revisions. A later live capture can advance
`D`'s direct root branch while its retained `C` branch, the frozen subview of
`B` inside `C`, and earlier fixed views retain their original captures.

### Worked example of temporal traversal

Let `B` be created with a COW link to `R@10`. Create `A` with two COW links
in order, first to `R@20` as its owner and then to `B@8`. Create `C` with COW
links to `B@8` as its owner and `A@3` second. Read `C` at its before-first
publication with no local writes to `rate` or `label`. The relevant writes
and their recorded inherited views are as follows.

| Local event | Write | Captured inherited view at Begin |
| --- | --- | --- |
| `R@10` | `rate = 10` | Root has no inherited view. |
| `R@20` | `rate = 20` | Root has no inherited view. Its local order places it after `R@10`. |
| `B@8` | `label = 'B'` | `R@10` through its frozen link. |
| `A@3` | `label = 'A'` | `R@20` through its first link and `B@8` through its second, with `B` still on `R@10`. |

```text
C (before first)
  COW to owner B@8
    COW to R@10
  COW to A@3
    COW to owner R@20
    COW to the same captured B@8
```

`C` has one visible-change list for `R` containing `R@10` and `R@20`, one
for `B` containing `B@8`, and one for `A` containing `A@3`, showing only
the changes relevant here. `R@10` precedes `B@8` because `B@8`'s Begin
captured it. Root local order places `R@10` before `R@20`. `A@3` follows both
`B@8` and `R@20` because its Begin captured both. The records leave those
two changes unordered. A transaction on frozen `B` can commit on either side of
`R@20` while recording the same `R@10` cutoff. The local numbers 3 and 8
describe separate handles and supply no cross-handle ordering evidence.

With `C`'s `B` link first, the deterministic order for these writes is
`R@10, B@8, R@20, A@3`. After `R@10`, both `B@8` and `R@20` are
eligible to advance. The direct `B` branch comes before the `A` branch
that admits `R@20`, so the tie rule takes `B@8` first. That choice orders
this traversal without establishing the commits' wall-clock order.

Consume `R@10` once. The shared `B@8` subview still shows `rate = 10` on
both paths to `B`. Its cutoff excludes `R@20`. The `A` branch admits
`R@20`, so the latest eligible root write gives `C` a `rate` of 20.
`C` also sees `label = 'A'` because the eligible `A@3` write follows
`B@8`, even though depth-first precedence reaches `B` first. Projecting
`B@8` from either path still gives `rate = 10` and `label = 'B'`.

### Worked example of migration on read

`A` publishes version 1 of the `Reading` concept. `B` freezes `A` at that
publication and writes the record `reading` with `duration_seconds = 2`.
`C` has an overlay link to its owner `A` first and a COW link to the
publication of `B` containing `reading` second. An earlier fixed view of
`C` captures version 1. Later `A` publishes version 2 with `duration_ms`
and a separately approved exact record-local conversion from version 1.
Assume `C`'s next live capture selects `A`'s version 2 as the effective
`Reading` definition. `C` has made no application edits.

Under the proposed mixed-parent rule, preserve the provenance of the source
record, including `B`'s captured publication and the historical definition at
`A`'s publication named in `B`'s recorded base. Resolve one exact target
definition from `C`'s capture and check the source representation against it first.
Compatible data uses the ordinary read path. Here the units and property
change, so require a unique approved exact path from the version 1 source
to `C`'s version 2 target. The converter reads the pinned record and its
version 1 definition and produces `duration_ms = 2000`. Validate the
converted receiver record before using its values for predicates or
materialization under version 2. Query matching and class descriptors still
use their respective captured views under the existing provider rules.
[Native query materialization](../gyldan-engine/include/gyldan/engine/query.h#L333).

If provenance or the applicable conversion is ambiguous, required evidence
or an applicable path is missing, or the captured target definitions are
incompatible, raise an existing migration or schema refusal. For example,
use `migration_dependency_missing` for a missing path and
`migration_conflict` for competing interpretations. Surface the refusal
when reading or evaluating the record so the caller can distinguish it from
a nonmatching row. Old fields retain their source definition until an
applicable conversion succeeds. [Native path and refusal handling](../gyldan-engine/include/gyldan/engine/migration_resolution.h#L276).

The current single-parent engine binds an attachable live read to the
reading endpoint. It can stage the conversion and receipt in that endpoint's
active writable transaction or start a migration transaction on an idle
writable endpoint. In this proposed example that endpoint is `C`, so
reading or querying can stage the conversion there even without application
edits. A live read that needs conversion on a read-only endpoint raises
`migration_requires_write`. Rollback discards the staged values and receipt.
Commit records them locally in `C`, and ordinary journal replay restores them
without calling the converter again. The frozen `B` view and the earlier
fixed `C` view continue reading `duration_seconds = 2` under version 1. A
durable write to `B` requires a separate operation through `B` or an
explicit merge with `B` as the receiver. [Live read and replay contract](../gyldan-docs/docs/reference/migrations.md#live-reads-history-and-direct-parent-merge),
[Native read admission](../gyldan-engine/include/gyldan/engine/database.h#L1729),
[Receiver materialization](../gyldan-engine/include/gyldan/engine/database.h#L1979).

The historical concept definition supplies the schema for reading the same
record's data. A conversion that needs another application record's data
falls outside the alpha record-local guarantee. Require explicit supported
repair, such as resolving the input in application code and committing the
chosen values onto the subject record before assessment. [Alpha converter scope](../gyldan-docs/docs/reference/migrations.md#L259).

## Snapshots, history and projection

A fixed view retains its exact captured graph. A snapshot of an active
attempt retains its captured base and the pending-layer visibility promised by
the snapshot API. A committed snapshot uses that base with committed receiver
state. Reopening a receiver by local change number uses the ancestry recorded
with that publication. For a child at its before-first publication, use the
creation captures of all links as the historical base, including the overlay
links. Live capture at the same local change can have different overlay
ancestry. An explicit full-version open must restore the named branch graph,
subject to the current receiver's visibility bounds. Check a fixed or active
reader's bounds per occurrence and forbid any substitution under a COW link.
For every selected local publication, enforce its recorded historical base as
the lower bound along the corresponding overlay paths. Take the birth pins
as exact bounds on COW paths. This preserves the current base floor when a
caller supplies an explicit version with alternative overlay coordinates.
Taking the maximum change for a repeated UUID cannot enforce those bounds.

Distinguish projecting a branch of the current capture from opening a
historical publication of that layer. `D` can project `R` through `C` at 2 or
through the direct `R` link at 5. A projection includes exactly the chosen
occurrence and its subtree. Explicitly selected-layer history uses that
occurrence as its upper bound and reports local events of the selected layer.
A selected-layer history event returned as a fixed handle uses the event
publication's own recorded ancestry. Keep local event identity `(handle UUID,
local change)` and within-layer order. The draft proposes accepting an ID-only
branch selection when it denotes one captured view, including equivalent
occurrences, and reporting ambiguity when the matches have different bounds or
subtrees.
Give callers a way to select a direct branch path in the latter case. Exact
selector and fault spelling are open. [Current native projection](../gyldan-engine/include/gyldan/engine/database.h#L2906),
[Python history contract](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#explicit-per-layer-history).

### Native effective item history

`instance_history` and `property_history` capture one committed receiver view.
The branch topology and the occurrence bounds of that capture define the
cursor's endpoint. Reconstruct the visibility sequence toward that endpoint
using the recorded creation views and every intervening committed publication's
starting view as frontier anchors, including publications that did not touch
the selected item. At a local publication, first advance its inherited
occurrences to the recorded starting view within the current bounds, then
apply the local publication. Apply the same rule inside a branch using that
branch's own recorded anchors. After the last local publication, advance the
remaining live overlay frontiers to the cursor's captured bounds. A COW link
is fixed to its complete birth capture once established. For history reaching
before a link's birth, reconstruct the inherited prefixes up to that birth
capture without introducing a reopenable version of the not-yet-created
receiver. Later ancestor commits cannot move an established frozen cut.

Within an interval between recorded anchors, merge the eligible source change
lists into a deterministic temporal sequence. Follow each handle's local
change order and the cross-handle before-relationships evidenced by persisted
transaction captures, including transitive relationships. When independent
source changes are ready, choose the one with the earliest depth-first path
that can advance under the current anchors and bounds. A source change
advances only the subview frontiers that admit it. If another frontier reaches
that change at a later anchor, reuse the consumed event at that frontier
without adding another source step. See the [worked traversal example](#worked-example-of-temporal-traversal).

The cursor starts at its newest entry and follows the same sequence in opposite
directions for next and previous. Only changes within the same source handle
are ordered by their numeric change numbers. A missing observation supplies no
wall-clock evidence, and the tie rule for ready events adds no causal evidence
to property resolution.

At each step, compare the receiver's committed before and after states for
the selected item or slot using the same [property winner rule](#resolving-an-inherited-property)
as an ordinary read. Skip writes outside the bounds, writes masked in the
receiver and writes that make no effective change. Preserve source
`LayerChange` identity and emit one entry at the first effective contribution
of each source change, even if several paths reach it. The entry owns an
immutable after-state snapshot bound to the receiver. The snapshot keeps
applicable receiver-local and other effective overrides, including when an
ancestor supplied the change. It reads through the receiver's reconstructed
view even when a fixed view of the source handle would show different values.
The retained snapshot keeps its captured state when the cursor moves or an
ancestor commits again. [Core effective history requirements](../gyldan-core/dev-docs/REQUIREMENTS.md#history),
[Core history API](../gyldan-core/dev-docs/HISTORY_API.md).

## Merge and child navigation

A multi-parent child requires an explicit direct destination for both full and
selected merge. Every eligible direct parent can receive a merge regardless of
which parent owns creation. A single-parent child retains its unambiguous
default. Refuse an omitted or invalid destination before mutation. Plan against
the child's captured source view and the selected destination's captured current
view.
Preserve the existing selection, dependency closure, tombstone, validation
and no-change rules. A full merge takes child-local effects. A selected merge
resolves the named slots from the captured source view under the existing
selection rules. Publish only to the destination. The operation leaves
the source's topology and COW birth pins intact. A later source capture may
see the write through live ancestry under the usual precedence rules. Record
the exact source and destination captures and the explicit IDs. Account for
live branches in merge and migration writer selection, including where the
same unit occurs through a frozen path and a live path. Acquire a unit's
authority once, in a deterministic lock order independent of read precedence.

The first direct parent is the lifecycle and naming owner. Its journal records
creation, and its registry alone lists the child and assigns it a position in
creation order. Use the current committed owner registry for navigation, even
from a fixed data view. Descendant traversal follows the owner registries in
depth-first creation order. Each secondary parent supplies ancestry through
its overlay or COW link, and opening that parent alone does not discover or
list this child. This intentionally narrows CORE-21's direct-child listing to
children owned by the handle. A child's ordered parent IDs still name every
direct parent. [Core child navigation contract](../gyldan-core/dev-docs/REQUIREMENTS.md#L272),
[Native child registry](../gyldan-engine/include/gyldan/engine/unit_metadata.h#L100).

The uncertain-publication case in Safety P2-1 on `999949c` assumed two owners
would share a secondary registry and allocate positions in it. Under owner-only
listing, those creations have separate registries and creation orders.

## Durable publication and recovery

- Persist ordered parent IDs with per-link modes and the exact creation
  captures. Store captures with branch provenance for historical bases,
  including transaction `Begin` and both merge sides. The wire schema has
  list-shaped fields today, but `Child` has one scalar mode, the codec checks
  one parent, and the flat `Version` representation has unique handles. Audit
  embedded captures and consumers such as map activation, restore boundaries,
  migration receipts, and capture fingerprints when choosing the encoding.
  [Record schema](../gyldan-core/schema/records.taut.py#L17),
  [Child record validation](../gyldan-core/include/gyldan/core/record_codec.h#L525).
- Validate every direct parent's eligibility and pin a coherent creation
  capture under provider coordination, acquiring any required locks in
  deterministic order. The owner uses its lifecycle authority to allocate the
  creation-order position and publish. Its committed journal record proves
  adoption and records all direct links and creation captures. A prepared child
  remains invisible until that record commits. Recover an uncertain outcome
  through the existing owner-journal path using the owner's attempt identity.
  Capture coordination creates no secondary child registry entry or ordinal.
  Preserve semantic link order in header and inventory checks. Update unit
  descriptors, historical bases, the owner registry, Shared child open, and
  mapped segment validation to agree with the authoritative definition. Rebuild
  derived metadata from journals.
  [Inventory](../gyldan-catalog/include/gyldan/catalog/inventory.h#L445),
  [Shared replay planning](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L324).
- Keep Shared's existing separation between adoption and storage initialization.
  Replaying the owner's journal can restore the child's registration in the
  owner registry without building the child's segments. Shared initializes the
  child's working storage when an open or replay dependency requires that unit.
  The mixed-parent extension supplies the recorded checkpoints from all required
  parent branches when initializing or replaying the known child.
  [Shared deferred open requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md#L554),
  [Shared adoption-only replay](../gyldan-shared/include/gyldan/shared/native_open.h#L1620),
  [Shared child initialization](../gyldan-shared/include/gyldan/shared/native_open.h#L1830).
- When opening or replaying a known child, verify adoption from the owner's
  committed creation. Build replay dependencies from all recorded branch
  occurrences, including secondary parents. Require the referenced committed
  versions and exact topology before replaying dependent events. Validate branch
  order, parent membership, matching modes, immutable COW subtrees, admissible
  revisions, and merge destination membership. Admit independent occurrences of
  the same handle at different revisions. Refuse missing or malformed dependencies
  before exposing dependent state. Recover the captured content from recorded
  publications even if today's overlay heads are newer. Preserve referenced
  revisions wherever retention or pruning can otherwise discard them.
- Evaluate the journal protocol revision after specifying the encoding and its
  decoder invariants. A changed journal format requires a tested conversion
  path from every shipped format, including alpha formats and earlier major
  lines, with the release's conversion step and user documentation. Convert a
  legal old single-parent chain to ordered single-link ancestry with the old
  mode and recorded coordinates. Preserve historical bases and merge results
  from source evidence. Normal open of a recognized older format reports
  upgrade required and points to the separate tool. The tool reads the source
  journals and writes a new current-format catalog. Ordinary recovery builds
  new segments from its journals. [Release compatibility policy](../AGENTS.md),
  [Upgrade design](JOURNAL_FORMAT_UPGRADE_DESIGN.md),
  [Upgrade implementation](../gyldan-shared-py/native/journal_upgrade.cpp#L111).

## Implementation and qualification plan

| Phase | Implementation and qualification |
| --- | --- |
| 1. Capture contract | Settle the exact version, projection and creation contracts, including owner-only child navigation. Extend the Python reference and native Memory capture model together. Exercise roots, one-link handles, all-overlay and all-COW children, mixed link orders, invalid or repeated direct parents, nested mixed parents, and diamonds with equal and distinct shared revisions. Include the same local publication with different captured ancestry. Check precedence, tombstone masking, and the bounded traversal cases below. |
| 2. Native read and write paths | Exercise native Core and Shared through the Python provider interfaces. Compare point reads, keyed and collection enumeration, queries and materialized results against the selected view. Commit overlay parents while a child attempt is open and check both ending paths and the next capture. Verify frozen parents and their ancestry never drift. Check pending and committed snapshots, historical integer and exact-version open, projection ambiguity, and the effective and selected-layer history cases below. Test full and selected merges to each direct destination, with invalid or omitted destinations, masking, dependencies, and atomic failure. |
| 3. Durable topology and replay | Qualify writer coordination and child visibility with two sessions. Inject failures before and after the authoritative creation and merge publications, including unresolved outcomes and partial derived metadata. Replay the owner and verify listing and creation order while the child's Shared segments remain uninitialized. Verify that the child is absent from secondary listings. Then open the child and verify initialization and replay from both pinned parent views, preserving link order and modes, historical captures and diverged shared roots after further commits. Exercise malformed topology, missing dependencies and frozen-capture drift. Test cold and cached read paths against the recovered views. |
| 4. Format and provider qualification | If the journal format changes, convert fixtures from every shipped format. Cover overlay and COW birth, old transaction history and merges, interrupted conversion, recognized-old refusal and ordinary recovery of the converted catalog. Land API, caller, derived-format, conformance and documentation changes together under the alpha policy. Run native Memory, Shared and provider conformance, plus Shared Python qualification on the supported platforms. |

### Bounded traversal qualification

- Reproduce Safety P2-2's repeated diamond with `R` and 30 pairs of handles.
  Both handles in the first pair overlay `R`. Each handle in every later
  pair overlays both handles in the previous pair. Capture a receiver over
  both handles in the last pair at unchanged heads. Count subview expansions,
  direct-link visits, local slot scans and source change admissions. For this
  capture, require at most 62 subview expansions and 120 direct-link visits,
  including the receiver and its two links. A single point lookup scans each
  eligible local publication at most once. A history traversal consumes each
  relevant source change at most once. Check work counts as the number of
  pairs increases.
- Exercise the worked graph with separate `R@10` and `R@20` cutoffs and
  verify its temporal order, one admission of `R@10`, and the retained
  `B` projection. Also capture the same local publication through two paths
  with different captured ancestry. Verify that sharing local reads leaves
  both subviews distinguishable and their projections accurate. On small
  fixtures, compare the compact read plan against the per-path semantics for
  point lookups, keyed enumeration and queries, including a tombstone and a
  surviving value at different root revisions.

### Effective-history qualification

- Use the [shared-root graph](#a-shared-root-at-two-revisions) with the COW link
  first. Let `R@2` write `y` and a separate property `shared`, `C@3` write a
  tombstone for `y` after capturing `R@2`, and `D` write a local `title` before
  seeing `R@5`. Have one
  `R@5` transaction write `y` and introduce `z`. Verify that `D` still sees
  `y` as absent, with no `R@5` entry in effective `property_history(y)`.
  Effective `property_history(z)` and item `instance_history` each include
  one `R@5` entry for the visible introduction. Its snapshot is bound to `D`,
  retains `title` and exposes `z` with `y` still absent. Selected-layer history
  through the direct root occurrence can report both local `R@5` effects.
- In the same fixture, commit a `C@4` write past `D`'s COW cut and verify that
  neither effective history nor explicitly selected-layer history bounded by
  `C@3` admits it. Verify `R@2` appears once for `shared` even though both
  root occurrences admit that source write. Traverse the same entries in both
  directions, including across a receiver publication that did not touch the
  selected property. Retain the `R@5` snapshot, advance the root again, and
  verify the retained `D` state and original cursor are stable.
- Exercise both parent orders, including the causal `C@3` overwrite, the
  unrelated `R@5` edit and the unordered same-slot conflict. Include three
  inherited candidates so a causally superseded write cannot win by appearing
  earlier than an unordered survivor. Check consistent answers from live
  lookup, a fixed view of the same capture and the reconstructed history state.

### Migration-read qualification

- Start from the same mixed capture for a point read and a query whose
  predicate uses `duration_ms`, with no previously staged conversion.
  Verify matching against 2000 and materialization under the permitted
  version 2 schema. Check a live read-only attempt needing conversion
  returns `migration_requires_write`.
- Retain the earlier version 1 view of `C` and the frozen view of `B`.
  Roll back one conversion attempt and verify it left no durable values or
  receipt. Commit a fresh attempt on `C` and verify its values and receipt
  after journal-only replay with converter execution disabled. Check both
  retained views still read `duration_seconds = 2`.
- Remove the required conversion evidence, supply ambiguous source
  provenance or competing conversion evidence, and exercise an incompatible
  target selection. Verify point reads and query evaluation report an explicit
  refusal and publish no converted state.

## Open decisions

- Settle the public shape for branch-qualified selection and exact versions,
  including equality and round-trip semantics for captured graphs.
- Decide separately whether an existing handle can gain, lose or reorder a
  link. Any such design must retain the topology used by earlier captures.
