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

The child's own layer wins. Traverse each direct parent branch depth first in
declared order, visiting its local layer before its branches. The first event
for a logical slot wins, including a tombstone that makes the slot absent and
stops fallback. Absence of an event allows the next layer to supply it. Apply
the same precedence to point lookup, keyed enumeration and queries. This
extends the documented Python rule over complete parent views. Store properties
retain their own-layer semantics. [Ordered parent contract](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#ordered-parents-and-explicit-merge-destinations),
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
  checkpoints. A transaction writes its captured `(handle UUID, local change)`
  coordinates in `Begin`. The model view scans layers in order for slot values
  and keyed enumeration. Query candidate enumeration consumes the ordered
  model view. This is the read path to retain after deriving a new layer order.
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
It replaces the unique-ancestor restriction and child-wide mode in PYC-40
and the Python catalogue API, while keeping their traversal and explicit
merge destination. Align the Engine and Catalog first-build constraints and
the public handles documentation with those changes. [Core requirements](../gyldan-core/dev-docs/REQUIREMENTS.md),
[Python requirements](../gyldan-core-py/dev-docs/REQUIREMENTS.md),
[Public handles guide](../gyldan-docs/docs/concepts/handles.md).

## Captures and read order

Represent a complete captured view as a rooted, ordered graph of branch
occurrences. Each occurrence carries an immutable local publication reference
and its ordered captured outgoing links or references to those subviews. The
edge retains its direct link identity within the parent's definition and mode.
Two occurrences may refer to one local publication yet carry different
ancestry. Share storage for identical subgraphs if useful while retaining each
incoming edge for projection. Derive the flattened read order by pre-order
traversal of these occurrences. Keep both revisions of a handle in that order.
Implement and qualify the full traversal first. Any later elision of a repeated
local scan must preserve first-event semantics and still visit that occurrence's
descendants. Candidate enumeration should retain existing logical-key and
instance deduplication, with predicates and materialization reading the same
capture and pending state. Cache keys for complete views must distinguish
branch order and subviews. Each local read must use its referenced publication.

### A shared root at two revisions

`A` and `B` both overlay `R`. Create `C` with a COW link to `A` first and an
overlay link to `B` second. At creation `A@1` sees `R@2`. Later `R` advances
to `R@5` and `B` to `B@4`. A new transaction on `C` at `C@1` reads in this
order.

```text
C@1
  COW     A@1
            overlay captured at creation → R@2
  overlay B@4
            overlay captured at Begin    → R@5

Read order  C@1, A@1, R@2, B@4, R@5
```

If `R@2` holds a value for `x`, it wins over an edit to `x` in `B@4` when
`C@1` and `A@1` have no event for `x`. If `R@2` has a tombstone for `y`, it
masks a `y` value at `B@4` or `R@5`. A slot first introduced at `R@5` can
fall through to that revision when no earlier layer has a matching event. The
transaction keeps both root revisions if `R` commits again. The next live
capture can see the new root revision under `B` while `A` retains `R@2`.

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
historical publication of that layer. `C` can project `R` through `A` at 2 or
through `B` at 5. A projection includes exactly the chosen occurrence and its
subtree. An explicit history selection uses the chosen occurrence as its upper
bound. A history event returned as a fixed handle uses the event publication's
own recorded ancestry. Keep local event identity `(handle UUID, local change)`
and within-layer order. The draft proposes accepting an ID-only branch
selection when it denotes one captured view, including equivalent occurrences,
and reporting ambiguity when the matches have different bounds or subtrees.
Give callers a way to select a direct branch path in the latter case. Exact
selector and fault spelling are open. [Current native projection](../gyldan-engine/include/gyldan/engine/database.h#L2906),
[Python history contract](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#explicit-per-layer-history).

## Merge and child navigation

A multi-parent child requires an explicit direct destination for both full and
selected merge. A single-parent child retains its unambiguous default. Refuse
an omitted or invalid destination before mutation. Plan against the child's
captured source view and the selected destination's own captured current view.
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

For child discovery, propose a lifecycle owner at the first direct link to
retain one authoritative publication and the current naming owner. The
creation publication records all direct links and each parent's creation-time
anchor. Derive reverse edges for all direct parents from that one publication.
A reverse edge has no authority to adopt a partial child. Allocate each direct
parent's creation ordinal under that parent's lifecycle authority, after
reconciling prior committed creations that name it. A numbered change alone
cannot order two unnumbered creations. Enumerate children using the current
committed registry even when navigating from a fixed data view, as today.
Depth-first descendant traversal emits a shared descendant once. [Native child enumeration](../gyldan-engine/include/gyldan/engine/database.h#L2933),
[Native child registry](../gyldan-engine/include/gyldan/engine/unit_metadata.h#L100),
[Ordered child navigation](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#ordered-parents-and-explicit-merge-destinations).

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
- Use the lifecycle owner's committed creation as the authority for the child
  definition and all its reverse edges. Resolve each direct parent's eligibility
  and selected committed view under creation coordination. Acquire all direct
  parent lifecycle authorities in one deterministic order and hold them through
  owner publication or reconciliation of an uncertain outcome before another
  creation may allocate an ordinal on those parents. Expose the complete child
  only after the owner publication commits. On uncertain outcome, use the
  owner's attempt identity to recover or query the result. Derived indexes must
  be repairable from the authoritative publication without writing lifecycle
  commits to the other parent journals. Preserve semantic link order in header
  and inventory checks. A sorted identity set or lock order can serve other
  purposes independently. Update unit descriptors, historical bases, reverse
  child registry, Shared open and discovery, and mapped segment validation to
  agree with the authoritative definition. Rebuild derived metadata from journals.
  [Inventory](../gyldan-catalog/include/gyldan/catalog/inventory.h#L445),
  [Shared replay planning](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L324).
- Build replay dependencies from the actual recorded branch occurrences and
  explicit lifecycle owner. Require the referenced committed prefixes and exact
  topology before replaying dependent events. Validate branch order, parent
  membership, matching modes, immutable COW subtrees, admissible revisions,
  and merge destination membership. Admit independent occurrences of the same
  handle at different revisions. Refuse missing or malformed dependencies before
  exposing dependent state. Recover the captured content from recorded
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
| 1. Capture contract | Settle the exact version, projection and creation contracts, including cross-parent child navigation. Extend the Python reference and native Memory capture model together. Exercise roots, one-link handles, all-overlay and all-COW children, mixed link orders, invalid or repeated direct parents, nested mixed parents, and diamonds with equal and distinct shared revisions. Include the same local publication with different captured ancestry. Check precedence, tombstone masking, and agreement between the branch model and the flattened scan. |
| 2. Native read and write paths | Exercise native Core and Shared through the Python provider interfaces. Compare point reads, keyed and collection enumeration, queries and materialized results against the selected view. Commit overlay parents while a child attempt is open and check both ending paths and the next capture. Verify frozen parents and their ancestry never drift. Check pending and committed snapshots, historical integer and exact-version open, projection ambiguity, and history bounds through both branches. Test full and selected merges to each direct destination, with invalid or omitted destinations, masking, dependencies, and atomic failure. |
| 3. Durable topology and replay | Qualify writer coordination and child visibility with two sessions. Inject failures before and after the authoritative creation and merge publications, including unresolved outcomes and partial derived metadata. Verify reopen and journal-only rebuild, reverse child edges, order and modes, historical captures and replay of diverged shared roots after further commits. Exercise malformed topology, missing dependencies and frozen-capture drift. Test cold and cached read paths against the recovered views. |
| 4. Format and provider qualification | If the journal format changes, convert fixtures from every shipped format. Cover overlay and COW birth, old transaction history and merges, interrupted conversion, recognized-old refusal and ordinary recovery of the converted catalog. Land API, caller, derived-format, conformance and documentation changes together under the alpha policy. Run native Memory, Shared and provider conformance, plus Shared Python qualification on the supported platforms. |

## Open decisions

- Settle the public shape for branch-qualified selection and exact versions,
  including equality and round-trip semantics for captured graphs.
- Specify how Shared discovers and reconciles committed reverse-child edges
  for non-owner parents before the next creation. Qualify that path at the
  publication boundary before making a compatibility promise.
- Decide separately whether an existing handle can gain, lose or reorder a
  link. Any such design must retain the topology used by earlier captures.
