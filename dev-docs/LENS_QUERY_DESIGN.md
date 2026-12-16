# Lens query design: graph selections and deltas

Lane `lens-conformance`, 2026-11-22. This is step 3 of the
[lens conformance plan](LENS_CONFORMANCE_PLAN.md). The design was reviewed and
accepted on 2026-11-22. A reference evaluator exists in
`gyldan-core-py/src/gyldan_core/graph.py`, and a native evaluator in
`gyldan-core/include/gyldan/core/graph.h` (see [Native evaluator](#native-evaluator)).
The names and the Python and C++ shapes are not yet a committed public API.

## Goal

A lens delivers a role-specific selection of records to an agent and, after
each change, what entered the selection, what left it and which selected
records changed in the fields the lens delivers. The selection is defined by
reachability from a focus through application-declared relationships, with
detail falling off with distance. Gyldan knows no application concepts: the
client compiles its own lens records into the operator tree below, naming
concepts and properties that are resolved in the queried view.

## Operator tree

Every set expression yields a set of instance identities in one captured view.

| Operator | Meaning |
| --- | --- |
| `Ids(items)` | Explicit identities and `Param(name)` session parameters. |
| `Scan(concept, where)` | Every instance of a concept, derived concepts included, optionally filtered by a Core `Condition`. |
| `Follow(source, steps, min_repeat, max_repeat, include_source, fanout)` | Records reached from `source` by repeating a path. |
| `Union(parts)`, `Intersect(parts)`, `Except(left, right)` | Set algebra. |
| `Where(source, predicate)` | Records of `source` for which a predicate holds. |

A path is a tuple of `Step`s:

- `Step(property)` goes outward: read the reference `property` and move to its
  target.
- `Step(property, IN, concept)` goes inward: move to the records of `concept`
  whose reference `property` names a current record. The concept is required,
  because any concept may hold a reference to a record.
- A step may carry `where`, a predicate applied to the records it reaches. This
  is how a link record is filtered, for example `TaskComponent` with
  `effect == "changes"`.

`Follow` repeats its path between `min_repeat` and `max_repeat` times;
`max_repeat=None` repeats until nothing new is reached. `include_source` adds
the starting records, which gives hierarchy closures such as a task and all its
descendants. Hierarchy depth is therefore separate from relationship hops: a
hierarchy is one repeated step, and hops are the length of a path.

`fanout=N` keeps, for each source record, at most `N` reached records in
identity order (decision D2). It applies to the records at the end of the path.
Identity order is the byte order of the UUID, which is also the order of its
lowercase text form, so both evaluators order the same way.

Predicates:

| Predicate | Holds when |
| --- | --- |
| A Core `Condition` | The record's own values match, as in today's `find`. |
| `Exists(steps)` | Following the path from the record reaches at least one record. |
| `Exists(steps, negate=True)` | It reaches none: a test for a missing linked record. |
| `Compare(left, right, equal)` | The identities reached by two paths are equal (or differ). |

## Selections and detail

A `Selection` is a tuple of named `Rule(name, set, detail)` and a summary
field list for each concept name. Detail levels are:

- `FULL`: every property defined for the record's concept.
- `SUMMARY`: the fields named for its concept in the selection.
- `REF`: the identity only.

A record reached by several rules is delivered once at the highest level among
them (D2). A FULL projection depends on the record's concept, its property
definitions and the concepts it extends; it does not depend on the concepts
its references target, even though the schema descriptor graph reaches them.
`evaluate(handle, selection, params)` returns a `Record` for each selected
identity, plus the view's `Version`.

## Delivery

A `Record` is `(concept, detail, values, changes, rules)`:

- `concept`, `detail` and `values` as above.
- `changes`: the record's last change in each layer of the view that changed
  it, in the view's layer order (`LayerChange` values). This is the edit
  precondition a client hands back with an edit. Change numbers are
  layer-local, so a single number cannot order changes across layers. A list
  per layer lets an edit against a child fail when an ancestor moved the
  record. `gyld-gyldan-db` builds the same coordinates in `record_change`
  today, as a digest of the same list.
- `rules`: the names of the rules that reached the record, in selection order.

The latest change covers the whole record, not only the projected fields.
That is what an edit precondition needs. It means a SUMMARY or FULL record
also depends on the record as a whole, so a write to a field the projection
leaves out still shows up as an update, with the same values and new
`changes`. A REF record carries no values and no changes, and so does not
depend on writes to it. A client that wants to edit a REF record reads it
first.

Native Core groups the newly evaluated SUMMARY and FULL records for one
captured selection. It requests their local change coordinates once per
distinct subview in precedence order. Reused projections retain their edit
preconditions. The default provider uses the current entry of each
path-qualified instance history.

Engine answers each batch by walking the selected unit's publication metadata
backwards from that subview's cutoff. Each creation or touched property settles
the first matching unresolved identity. The walk stops once every requested
identity present in the subview has a coordinate or it reaches change zero.
This avoids rebuilding the merged history timeline for each row. The work can
still span the whole local history for an old or inherited record. No index is
persisted. The evaluator keeps distinct branch cutoffs and emits a repeated
handle/change pair only once per record.

`rules` answers the question of how a client marks its focus. It doesn't
have to: Gyldan knows no focus. The client names its rules, and reads
membership from each record. A record that leaves the focus rule but stays
selected through another rule is an update with a shorter `rules` list, and
usually a lower `detail`. A record no rule reaches any more is in `removed`.
"Changed" is an update whose `values` or `changes` differ. In native advance,
a reused projection takes the rule list of the new evaluation, so membership
is never stale.

## Deltas

`delta(handle, selection, from_version, to_version, params)` returns
`added`, `removed` and `updated` between two versions of one handle. A record is
updated when any field of its `Record` changed: detail, values, latest
changes or rules. Every revision stays queryable, so a session that records
the version it last acknowledged can resume from it after a restart and miss
nothing.

The reference implementation evaluates both versions in full and compares.
That defines the semantics; it is not the intended native cost.

### Native incremental plan

The engine already records, for each publication, the instances it created and
the property slots it touched, and exposes them through `changed_properties`.
A native delta between two versions:

1. Collects created instances and touched slots across every layer in the
   range, including parent layers visible through the handle.
2. Records, while evaluating at the starting version, the read set: every slot
   the evaluation read, including reference slots along walked paths and the
   slots read by conditions and projections.
3. Re-evaluates only where a touched slot meets the read set or a created
   instance belongs to a scanned concept: re-test those candidates, re-walk
   paths from affected records within their bounds, and re-project affected
   records.
4. Keeps the minimum distance and reaching rules per record, so a record that
   loses one path but keeps another stays selected, as scenario 3 requires.

Fanout and record limits make membership depend on neighbouring records; when a
touched slot meets a limited path, the whole limited group for that source
record is recomputed. Schema changes need no special handling: schema records
are ordinary data, and their slots join the read set when evaluation reads
them.

### Reference incremental advance

The first part of this plan is implemented in `gyldan_core.graph` as a guard:

- `evaluate_tracked(handle, selection, params)` evaluates and records the read
  set as `Dependencies`: slots read, records read as a whole (a concept and its
  property definitions, when a projection lists their fields), inward searches
  as (concept, property) pairs, and scanned concepts.
- `changes_between(handle, from, to)` collects the slots written and the
  instances created by every change in every layer between two versions, using
  `changed_properties` and `created_instances`.
- `advance(handle, tracked, to_version)` checks those changes against the
  dependencies. If nothing meets them, it returns an empty delta and the same
  result without evaluating again. If something does, it re-evaluates at the
  new version and compares.

A lens watch therefore costs only the dependency check for commits that do not
concern it, which is the common case. A conformance case checks `advance`
against a full delta over a sequence of related and unrelated commits on both
providers.

`created_instances(change)` is a new call on the handle seam, beside
`changed_properties`, in C++ (`HandleProvider`) and Core Py (`Handle`). It
exists because an instance created with no property set writes no slot, so a
check based on slots alone missed it joining a scanned concept. Engine reads
it from the publication's creation list, which it already kept; the Core Py
memory provider derives it from each instance's first change. A layer case
pins it on both providers, and a lens case checks that `advance` delivers such
a record.

### Native advance

`graph::advance` in `gyldan/core/graph.h` is the partial re-evaluation of the
plan above. `graph::evaluate_tracked` keeps, for each operator node (numbered
by a pre-order walk of the rules) its result and the read set of producing
it, including its inputs, and for each projected record the read set of its
projection. `advance` then:

1. collects the slots written and instances created between the tracked
   version and the handle's view (`graph::changes_between`); a view that is
   not at or after the tracked version in every layer reuses nothing;
2. returns the tracked result unchanged when no change meets the overall read
   set;
3. otherwise evaluates the rules again, reusing every node whose own read set
   no change meets (with the nodes under it) and every projection whose record
   keeps its detail level and whose read set no change meets;
4. compares the records with the tracked ones for the delta.

The result equals a fresh evaluation; the C++ cases and the lens `advance`
case check that, including the read sets. `graph::Advance` reports how many
nodes and projections were evaluated and reused. Native Shared Py keeps the
C++ tracked state in a capsule on Core Py's `Tracked.native`, and
`gyldan_core.graph.advance` uses it when the provider offers
`_advance_graph`; `Advance.work` carries the counts.

A reused node is reused whole. Within a node that must run again, the walk
starts over from its inputs; re-walking only from the touched records inside
one node, and maintaining per-record distances, would cut that further and is
not done.

### Waking a consumer

The change handle in [Change notifications](CHANGE_NOTIFICATIONS_PROPOSAL.md)
wakes a consumer when the committed view of a database handle advances. A lens
watch is a change handle plus a stored last-delivered version: each wake
computes `delta(last, newest)` and delivers it only when it is not empty.
`gyldan-fsmon` provides the native directory monitor the change handle uses.

This exists in reference form:

- `gyldan_core.changes` has `ChangeMonitor` (one polling thread per watched
  handle) and `ChangeHandle` (independent positions, `read()`, `read_sync()`,
  `poll()`, timeouts, cancellation that keeps the position, one pending read,
  `close()` ending a pending read).
- `gyldan_shared.Catalog.open_changes(database_id, handle=..., include_initial=...,
  interval=...)` shares one read-only observation session and monitor per
  catalog, database and handle in the process.
- `gyldan_core.graph.watch_selection(changes, reader, selection, params,
  since=...)` is an async generator of deltas. It runs `advance` in a worker
  thread on each change and yields only non-empty deltas. Without `since` the
  first item adds the whole selection; with a stored `since` the first item
  covers everything from that version to now.

Filesystem wakeups are the next stage: the Shared monitor calls `wake()` when
`gyldan-fsmon` reports activity, and the periodic check stays as the guarantee.

## Native evaluator

`gyldan-core/include/gyldan/core/graph.h` is the operator tree in C++
(`graph::Node`, `Step`, `Predicate`, `Rule`, `Selection`) and an evaluator,
`graph::evaluate(handle, selection, parameters)`, written as a header template
over Core's handle seam (`BasicHandle<Traits>`). That settles open question 5
for this stage: the evaluator sits above Engine and Query, at the seam every
provider implements, so the same code runs on Memory and on native Shared. It
captures one view for the whole evaluation (`ReadCapture`), memoises reads,
computes each condition's matching set once per concept, and returns the
records, the view's `Version` and the read set (`graph::Dependencies`).

Engine-specific acceleration stays possible behind the same entry point: an
inward step is one `find` with a `one_of` over references, which is where an
index on reference values would apply first, and `Engine`'s `find` is still the
first-build fallback that reads slots.

Bindings and checks:

- Shared Py exposes it as the `graph_track` and `graph_advance` operations.
  `gyldan_shared._graph` encodes a Core Py selection into tuples,
  `native/graph_bridge.h` decodes them, and `CoreHandle._evaluate_graph` is the
  provider hook.
- `gyldan_core.graph.evaluate`, `delta`, `evaluate_tracked` and therefore
  `advance` and `watch_selection` use the hook when a provider offers it, and
  the reference evaluator otherwise or with `reference=True`. `evaluate_set`
  stays on the reference evaluator.
- `gyldan-core/include/gyldan/core/conformance/graph_suite.h` is a typed
  GoogleTest suite of eight operator cases on a small chain, mirroring
  `test_graph_selection.py`. It is instantiated in Memory's and Shared's
  conformance tests and passes on both (Windows, MSVC, Debug).
- The lens case `test_native_and_reference_evaluators_agree` runs three
  selections that use every operator and requires the native and reference
  results, projected values and read sets to be equal. On native Shared it
  found one difference, which was a reference-evaluator over-approximation: a
  FULL projection recorded every concept in the schema descriptor graph,
  including reference targets. The reference evaluator now records the
  concept's lineage only, as the native one does.

## Why these operators

The five role lenses in the conformance cases (director, manager, reviewer,
adjudicator, executor) and ten focused scenarios are all expressible with this
set. Each operator is used by at least one case. Value joins between unrelated
records are not needed by any case and are left out, which keeps every result a
set of records rather than tuples.

## Reference implementation

`gyldan_core.graph` evaluates through the public provider interface:

- An outward step reads one property per record.
- An inward step issues one `find` on the stepping concept with a `one_of`
  condition over the current identities.
- A `Where` with a Core condition runs a `find` restricted to the record's
  concept and checks membership; this is correct but slow, and is the first
  thing a native evaluator replaces.
- Values are memoised per evaluation.

It runs unchanged on the in-memory reference provider and on native Shared.

## Measured behaviour

On the in-memory provider all 23 lens cases pass in about 40 seconds, and the
8 operator cases in `gyldan-test-py/tests/test_graph_selection.py` in under a
second.

On native Shared, the only local build is Debug (`core-provider-native`). With
it, committing the fixture (23 concepts, about 75 property definitions and 80
records) in one transaction takes about 350 seconds. Schema alone takes about
80 seconds to commit, ten records with their values about 4 seconds, and twenty
about 9 seconds, so commit cost grows faster than the transaction. The fixture
builder now commits the schema, then the record identities, then values in
batches of 20 records, which brings the build to about 160 seconds with the same
final state. This is worth a look independently of lenses. A Release build has
not been measured, because building the Release wheels needs package downloads.

With the native evaluator, all 24 lens cases pass on native Shared in 62
minutes on the same Debug build. Fixture setup accounts for about 52 of them,
because each case builds the fixture afresh (95 to 155 seconds each). The
longest case bodies are the `advance` case (211 seconds, including its
commits) and the agreement case (196 seconds, which also runs the reference
evaluator through Python). The five role lenses take 3 to 32 seconds each. A
class-scoped fixture with per-case rollback, or a Release build, would shorten
the run; neither is done yet.

## Open questions

1. Whether `Compare` should compare reached identity sets, as now, or also
   property values reached by two paths.
2. Whether a step should also accept a property-definition identity, so a lens
   stays valid across a property rename.
3. Counts per anchor for the director view (deferred by D2).
4. Settled: a client doesn't mark a focus. Each record carries the rules that
   reached it, so leaving the focus rule shows as a change in `rules` (see
   [Delivery](#delivery)).
5. Settled for the first native stage: the evaluator is a Core header over the
   handle seam (see [Native evaluator](#native-evaluator)). Partial
   re-evaluation and index use may later move parts of it into Engine.
