# Query ordering proposal

Status is draft for discussion. Target `main` for GyldanDB alpha. Research
baseline is the alpha 5 workspace at `a2fabe7`. The proposal covers ordered
queries, keyset pagination and the execution controls needed for live pages.
The [implementation plan](QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md) defines
the checkpoints and qualification evidence.

## Recommendation

Design `order_by` and keyset pagination together. The page request supplies
an order key and a page size. The provider filters and orders rows from one
captured view, using UUID to break ties. A caller can seek to a record once
and use the resulting key as the stable boundary of a live window.

Implement a scan-based ordered cursor and exact page evaluator first as the
correctness baseline. Qualify bounded, cancellable execution for live pages.
A compatible ordered index is a future optimization for workloads that exceed
the scan budget. A separate `limit(n)` remains useful for top results.

## What exists today

| Area | Evidence and implication |
| --- | --- |
| Ordinary queries | Python `Query` builds a condition and delegates to Core `find` or `instances_of`. Core passes matching ownership to the provider and keeps ordering and limiting out of the condition tree. The ordered request can be an option alongside the condition. [Python query](../gyldan-python/src/gyldan/query.py#L340), [Core requirements](../gyldan-core/dev-docs/REQUIREMENTS.md#queries) |
| Captures | Engine owns the candidate list, matching reader, class-schema reader and cursor guard. The matching reader already sees the logical pending revision. A sort can reuse it and preserve the existing row metadata. Reference has its own query and migration cursor. [Engine query cursor](../gyldan-engine/include/gyldan/engine/query.h#L210), [Reference queries](../gyldan-test-py/src/gyldan_testing/queries.py#L147) |
| Indexes | The alpha 5 read index is a process-local cache for committed reads and derived schema facts. The current query path has no ordered property index that can supply the requested sort order. The separate query component has ordered key and traversal building blocks. The Engine cursor enumerates candidates and evaluates predicates using the captured reader. [Product read-index guide](../gyldan/docs/read-index.md), [Query index requirements](../gyldan-query/dev-docs/REQUIREMENTS.md#searching-an-index), [Engine query cursor](../gyldan-engine/include/gyldan/engine/query.h#L265) |
| Gyld consumers | The Concepts UI sorts display names using browser locale comparison and then UUIDs. The saved-lens runner sorts authorized rows after traversal and filtering, puts unavailable values last, breaks ties by source order and UUID, and then applies its row cap. It can combine sources. [Concepts UI](https://github.com/owebeeone/gyld-gyldan-ui/blob/61e649403586b0491335385446acdbb259763b6a/src/plugins/concepts.tsx#L42), [saved-lens runner](https://github.com/owebeeone/gyld-gyldan-db/blob/92644781504f91123b83b440155912c762241f43/lens_runner.py#L455) |

PostgreSQL documents multi-term ordering, independent direction and null
placement, and the choice between sorting and a matching B-tree scan.
SQLite documents sorting a filtered result, using an index to deliver that
order, and sorting within index-ordered groups. These are precedents for
separating the output contract from the execution plan. Gyldan can choose
different missing-value and tie rules. [PostgreSQL ordering](https://www.postgresql.org/docs/19/queries-order.html),
[PostgreSQL index ordering](https://www.postgresql.org/docs/19/indexes-ordering.html),
[SQLite query planning](https://www.sqlite.org/queryplanner.html#sorting)

## Public behavior

Python sketch using the existing generated-class query DSL.

```python
from gyldan import query

books = query(objects.get_class("Book"))
ordered = books.where(books.title.exists()).order_by(
    books.pages.desc(),
    books.title.asc(),
)

largest = ordered.first()
for book in ordered:
    print(book.title)
```

Each iteration captures the view when it starts, as ordinary queries do.
Within one view a book with more pages comes first. Books with the same page
count sort by title. A book with no page value comes after books with a page
value. If both terms tie, the smaller UUID comes first. A change between
`first()` and the separate iteration can give the two executions different
views. Use a fixed view when both must read one version.

| Aspect | Proposed rule |
| --- | --- |
| Composition | Terms compare left to right. `asc()` and `desc()` each accept `missing="first"` or `missing="last"`. Last is the default in both directions. `order_by(*terms)` returns a new query and replaces its previous ordering. An empty call clears ordering. `where()` retains it regardless of call order. |
| Field binding | Terms belong to the same query class and view identity as its predicate terms. Resolve the stored property name from the declared field. Offer `q["order_by"]` as a way to reach a property whose name collides with a query method. |
| Supported values | Scalar text uses code-point order. Booleans use false before true. Numbers and big integers compare exactly by value, including comparisons across stored integer and float representations where the schema permits them. Infinities sort numerically and signed zeros tie. A missing slot, stored null or NaN is in the same missing-value group. Later terms can break ties within that group. |
| Source values | Ordinary ordered cursors read the keyless value from the captured logical record after any applicable migration. Pages require reproducible committed inputs under the rules below. An absent slot stays absent even when the object facade shows a schema default, following existing predicate semantics. Values materialized in the captured view participate normally. |
| Validation | Validate against the captured queried concept and its visible derived concepts before emitting results, including when no rows match. Support scalar fields with concrete ordered types. Refuse collection fields, keyed entries, references, unknown types and terms from another query class or view. Every visible effective binding must have a compatible order family and shape. This gives scans and early-stopping seeks the same eligibility. |
| Stable ties | Append record UUID in ascending byte order regardless of the last term's direction or missing placement. The same input view produces the same order across providers. Queries with no requested order retain their existing cursor behavior. |
| Ordering before truncation | `first()` on an ordered query returns the top match and `None` when empty. Initial execution can examine every candidate before it returns. A page applies its seek boundary in the requested order and returns at most the requested size. |

The comparator can reuse Core's exact numeric and text comparison once
schema validation and missing-value classification establish a total order.
Reference already relies on Python's exact integer-to-float comparison.
The UUID tie-breaker completes the order for equal keys. [Core comparison](../gyldan-core/include/gyldan/core/query_binding.h#L17),
[Reference comparisons](../gyldan-test-py/src/gyldan_testing/queries.py#L40),
[QRY-10 to QRY-15](../gyldan-query/dev-docs/REQUIREMENTS.md#what-a-condition-means)

## Seek to a record and read a page

Proposed API sketch. `page(at_record=...)` resolves the record and reads the
page in one capture. The provider returns that exact order key as the page's
`start_key`. The same key can then be used without resolving the record
again.

A page key specifies a logical boundary in the result order. For page two,
the provider combines the original filter with an exclusive full-key
comparison. For a required title sorted ascending, with record ID as the
tie-breaker, a row is after `("Dune", anchor_id)` if its title sorts after
`"Dune"` or its title equals `"Dune"` and its ID sorts after `anchor_id`.
The `after` argument expresses this comparison. The provider uses the
actual comparator, including all sort terms, directions and missing-value
rules.

On the baseline scan, the boundary discards preceding rows from page
selection. The provider still has to visit every candidate in its access
path to determine which rows are past the boundary. A candidate near the
end of enumeration can still rank first on the page. A safe filter or
key-range pushdown can reduce visits if the provider has an access path
that can exclude those candidates. Stopping after `size + 1` qualifying
rows requires an access path that guarantees the requested order.

```python
page = ordered.page(at_record=book_id, size=40)
same_window = ordered.page(start=page.start_key, size=40)

if page.has_more:
    next_page = ordered.page(after=page.next_key, size=40)
```

- Omit the boundary to start at the beginning. `start` is inclusive and
  `after` is exclusive. The directions and missing-value rules of the
  query define both comparisons. Supply at most one boundary selector.
  The caller supplies a positive integer `size`. Service callers are
  subject to the configured maximum.
  `at_record` reports an unavailable anchor if the record is missing or
  does not match within the authorized query scope.
- An order key contains the normalized tuple of sort terms and the UUID
  tie-breaker. A page owns its capture `version` and a tuple of immutable
  entries with `record_id` and `key`. It also carries `start_key`,
  `has_more` and `next_key`. Entries contain no object instances,
  property values for display or retained read handles. A consumer that
  wants record fields at the page version can use
  `objects.at(page.version).get(entry.record_id)`. The page guarantees
  membership, order and keys. Any independent field read follows its own
  provider rules, including the lifetime of the fixed view.
- Use one extra qualifying result to distinguish a complete last page.
  When more rows exist, `next_key` is the key of the last returned row.
  The next page uses that key as its exclusive boundary. A successful
  page is exact for its capture, including its `has_more` flag.
  `start_key` represents the same sort position as an inclusive start or
  the resolved record. It is issued at the returned page's version and is
  empty for the beginning and exclusive-after forms.
- Every returned key carries its page's issuing version. To continue a
  fixed walk, rebuild the same query and its terms on
  `objects.at(page.version)` and use the original key. That fixed query
  accepts keys issued at exactly its version, including keys made by a
  live query. Another fixed version refuses the key. A live query can
  reuse it at an equal or forward compatible version on the same ordered
  ancestry. It reapplies the original boundary as data moves. A fixed
  view is the route for a complete walk with no duplicates or omissions
  due to edits.
- Start with committed pages. If a caller has pending changes, require an
  explicit committed view for pagination. The ordinary ordered cursor can
  still read the caller's captured transaction. A pending-view page would
  need a continuation bound to that transaction attempt and logical
  revision as well as its committed coordinates.
- A committed version alone cannot reproduce a fresh transient migration.
  For initial paging, require that the provider can establish the page
  domain from captured data without invoking a converter. Apply this rule
  to the authorized domain, including membership, anchor, order, lookahead
  and any requested service projection. If it cannot prove eligibility,
  return `page_requires_materialized_view` before producing entries or keys.
  Proving that the visible schema has no applicable migrations is the
  simplest path. A proof that the domain is already materialized is also
  eligible. An indexed plan needs the same proof before early termination.
  Historical and ordinary ordered reads retain their existing migration
  semantics. [Migration execution and capture](MIGRATION_CONTRACT.md#71-logical-capture-versus-internal-materialization)
- Bind in-process keys to the runtime database identity, resolved handle,
  query and parameters, ordering and schema semantics. For external keys,
  use a server-owned token namespace tied to one registered open database
  source and viewer scope. Private worker sessions must be bound to that
  registration, with runtime identity or source ownership verified before
  use. Matching persisted UUIDs or version numbers alone never establish
  identity. Closing, reopening or replacing the registered source, or
  restarting the server, retires the registration and its keys. Check the
  owning handle UUID rather than equality of live and fixed handle
  objects. The test service accepts the same opaque key with an explicit
  `at_version=page.version` for a fixed read, subject to current historical
  read authorization. Omission requests a live read under the version
  rule above. An incompatible schema, unavailable fixed version or
  expired scope requires a new authorized page.

For a page starting at key `(20, B)` with size two, suppose the first page
contains `B:20` and `C:30`. Adding a row with key 15 leaves it unchanged.
Adding one with key 25 changes the page to `B:20` and the new row. If B
moves to 35, the page starts with the new row at 25 and then C at 30.
Deleting B also leaves the stored boundary at `(20, B)`. Following B as
it moves would be a separate, explicit UI behavior.

## Live page delivery

### Scope and setup

The test service admits whole-handle visibility or a qualified exact typed
row restriction compiled by the server. Combine that restriction with the
query in the captured evaluation, before resolving the anchor, ordering,
truncation or checking for another row. An unrepresentable scope is
ineligible. An inaccessible record and an unknown record both give an
unavailable anchor. Authorize the predicate, projection, rank and
boundary information as one observable request before any external page
or watch. A rank-only grant can permit ordering on an undisclosed field
while forbidding a client-supplied predicate over that field or a guessed
raw boundary. Accept only server-issued opaque external keys and keep
their underlying values confidential.

Watch a single authorized query, boundary and size per subscription. Start
with a full page snapshot and use strictly forward, versioned page
replacements for changes. A replacement is bounded by the page size and
covers order, membership, returned keys and continuation information. The
test service constructs any requested projection from the same captured
view under the same page eligibility and work budget. A change limited to
projected values can require a replacement. An unchanged page can stay
quiet while the server advances its observation checkpoint. Compare
the sort positions and returned data, without treating a new issuing
version or an opaque token encoding as a row change. A quiet advance
keeps the last delivered page and keys intact. Reset on a change of scope
or incompatible ancestry. A new
generation rejects buffered work from the old subscription, even if its
data version matches.

Observe committed versions and coalesce multiple commits into one refresh.
For an eligible simple query, skip refreshes when dependency information
proves that the page cannot change. Include sort keys, predicates and new
members outside the current page in that proof. An off-page row can enter
the window, and changes immediately after the page can affect `has_more`.
If the proof is incomplete, schedule a bounded reevaluation using the
same boundary against the new committed capture. The baseline has the
same candidate-scan cost for that reevaluation as for a one-shot page.
Coalescing reduces how often that work runs. Keep the last complete page
visible during a transient delay only while its scope remains authorized.
[Existing watch recovery guidance](../gyldan/docs/graph-queries-and-watches.md#apply-updates-in-an-active-ui)

Authorization is checked independently of database commits. Maintain short,
renewable verification leases on both server and client, and revalidate
on authorization-change notifications when available. The
activation profile sets a maximum verification window. A renewal is issued
after checking current scope and is bound to the active generation and one
client challenge. The client starts its monotonic timer at challenge
dispatch. Even a delayed reply expires within that window from dispatch.
An unsolicited or retired-generation frame cannot extend it. The server
retires the affected subscriptions, invalidates the authorization scope's
keys and discards buffered output on revocation or scope expiry. On
revocation or local expiry, the client also permanently retires that
subscription generation. It hides the page, discards its display
checkpoint and invalidates all outstanding challenges and buffered
frames. Expiry is enforced on receipt even if its timer callback has not
run. A reply or page from the retired generation can never restore
display, even if the server still considers it active or the challenge
deadline has time remaining. A fresh authorization check and initial
snapshot start a new client generation, including when the database
version is unchanged.

The test service owns the observer and worker lifecycle. Its first-day
workflow is sketched below. `service` and `request` are application-owned
objects. Closing the context retires that subscription generation and
signals any worker. A reconnect gets a new subscription generation and
can reuse the order boundary while the source registration and
authorization scope still validate the token. It starts with an initial
snapshot under a current verification lease.

```python
async def show_book_window(service, request, book_id):
    initial = await service.read_page(request, at_record=book_id, size=40)
    saved_start = initial.start_key
    async with service.watch_page(request, start=saved_start, size=40) as watch:
        snapshot = await anext(watch)
        replacement = await anext(watch)  # Waits for a relevant commit.
    # Reuse saved_start on reconnect while source and scope are valid.
    return snapshot, replacement, saved_start
```

## Provider implementation

1. **Carry typed options.** Add immutable sort terms outside `Condition`
   and carry an optional seek and page size to the provider. Keep the
   existing row cursor for ordinary ordered reads. The page result also
   needs capture and continuation metadata. For an ordered query without
   a filter, use an empty all-of condition. Keep `instances_of` and the
   identity-only graph helpers on their existing paths. Amend CORE-122 to
   put ordering and paging on the request above the predicate, with
   provider execution under CORE-146.
2. **Reuse one capture.** The object layer carries the terms through
   `where` and flushes buffered edits by its existing rules. Native Shared
   encodes the terms and Engine validates and uses them under its captured
   matching reader. Reference uses one equivalent capture for enumeration,
   predicates, sort keys and metadata. Keep the separate committed
   class-schema reader and stale-view checks used by ordinary cursors.
3. **Collect and sort once.** On the first ordered read, run the existing
   predicate once per candidate. For each match, read the requested keys
   once and retain the owned keys alongside the existing candidate identity,
   actual concept and metadata. Sort that buffer and emit ordinary cursor
   rows. Comparison performs no storage or user-code calls. If preparation
   fails, emit zero ordered rows and require the caller to rerun the query
   after resolving the failure. The unordered cursor keeps its current
   streaming path.
4. **Preserve migration read ownership.** Sorting can make the first read
   visit more records than an unordered `first()`. Normal migration-aware
   evaluation may stage successful conversions in the caller's transaction
   before a later candidate fails. The existing attachment, rollback,
   retained-view and read-only refusal rules apply. An ordered query creates
   no commit or query-level savepoint. Reads in an overlay and a copy-on-write
   view use that handle's captured effective state. [Migration capture contract](MIGRATION_CONTRACT.md#71-logical-capture-versus-internal-materialization)
5. **Evaluate the exact page by scanning.** For each candidate, apply the
   predicate and then the page boundary. Retain the best `size + 1`
   qualifying keys in a heap. This bounds the retained page-key count.
   Account separately for candidate visits, key byte sizes, and the
   provider's candidate and schema allocations. A future compatible ordered
   index could jump to the boundary and stop once it has found `size + 1`
   qualifying rows. Either path must return the same exact page over the
   authorized domain.

For `N` candidates and `M` matches, the ordered cursor pays for the
candidate scan and predicate plus up to `M` reads per sort term. It adds
`O(M log M)` comparisons and storage proportional to the matched keys and
identities, including the bytes of text keys. First-row latency includes
the scan and sort. Benchmark selective and broad filters, repeated and unique
keys, and cold and warm read-index runs before committing to a memory or
latency envelope.

## Server responsiveness

The current watch moves evaluation to a worker thread. That keeps the
async event loop free while it awaits the result, but cancelling the
await does not stop a running worker. Engine also builds a candidate
vector and gathers class metadata at cursor setup. Its query executor's
step setting controls when to seek within an index. It is not a total
work budget. These paths need explicit budget and cancellation support
before they can back a general live-page service. [Current watch implementation](../gyldan-core-py/src/gyldan_core/graph.py#L688),
[Engine cursor setup](../gyldan-engine/include/gyldan/engine/query.h#L265),
[Index executor](../gyldan-query/include/gyldan/query/executor.h#L48),
[Python future cancellation](https://docs.python.org/3/library/concurrent.futures.html#concurrent.futures.Future.cancel)

| Control | Proposed behavior |
| --- | --- |
| Admission | Use one bounded page-work envelope across all externally served pages, including initial seeks, one-shot reads, reconnect snapshots and live refreshes. Enforce process, database and viewer limits for queued jobs, workers and retained bytes, as well as page size and active-watch caps. Admit work before an anchor lookup, capture setup or scan. Reserve capacity for ordinary foreground reads and writes outside page work. Excess page requests get a busy outcome before provider work starts. Live refreshes can report delay and back off. |
| Work per refresh | Use a provider-side deadline and counters for candidate and index visits, value reads, and memory. Check cancellation during candidate enumeration, schema expansion, filtering, key reads, index walks and selection or sorting. Break long scans into resumable work where practical, yield capacity between slices, and stay on the same capture across slices. Hold worker and memory permits until the computation actually stops. Keep private sessions and pinned views short-lived. |
| Retained memory | Account for every provider resource retained across jobs, including the owner read cache, shared value or descriptor storage and retained views. A per-job allowance does not cover bytes left in shared state. Qualify a byte-bounded path, a proven byte/cardinality ceiling, or the existing cache-off mode under a watch-specific serving configuration. If the switch also affects foreground use, include that effect in the measurements or isolate the owner. [Read-index controls](../gyldan/docs/read-index.md) |
| Plan eligibility | Admit a compatible indexed seek, or a small scan whose total work can fit a measured budget. A sparse predicate can make even an indexed page scan far past its requested size, so enforce budgets on both plans. Avoid repeated large scan-and-sort refreshes. If a foreground page exhausts its budget, report a retryable error without presenting a partial page as complete. If a live refresh exhausts it, keep the last authorized complete page and signal that refresh is delayed or unavailable. |
| Commit bursts | Keep at most one running refresh and one latest desired version per subscription. On completion, publish a valid forward result for the active generation, then schedule at most one catch-up job if needed. This makes progress during a continuous write stream without restarting work on every commit. Drop obsolete work when the viewer changes pages, disconnects or loses authorization. Bound outbound buffers too. A slow client can resnapshot instead of accumulating patches. |
| Isolation and limits | Use a separate read-only session for a watch and keep long work off the request loop and out of writer critical sections. If the capture requires a conversion that cannot run read-only, surface the existing refusal. Measure native lock hold time, foreground latency and event-loop delay under load. A cooperative deadline cannot interrupt an arbitrary blocking call. If that case threatens the foreground latency target, isolate CPU and memory with a separately capped worker process or restrict the plan. A separate process still shares storage and can contend, so validate it under load too. |

A future indexed page would pay for a seek and the entries it examines.
Residual filters may require visiting many more entries than the page size.
On the scan path, use admission and execution budgets to bound the service's
exposure to expensive work. Choose concrete limits from load tests on the
target hardware.
[Index ordering and bounded reads](https://www.postgresql.org/docs/19/indexes-ordering.html),
[Handling overload](https://sre.google/sre-book/handling-overload/)

## Follow-on options

| Increment | Design and dependency |
| --- | --- |
| Top results | A caller can request the first page without a boundary. Add `limit(n)` later if callers need a truncated cursor without continuation metadata. |
| Ordered index execution | Reuse the query component's key and traversal work once it can prove the same scalar comparison, coverage, per-term direction, missing placement and ascending UUID tie-break. A fixed equality prefix may permit an index to supply the requested suffix order. The current prototype's absence encoding and numeric key kinds need parity checks. Simple reverse scans reverse UUID ties as well, so they need a compatible index order or tie-group handling. Keep the complete scan-and-sort fallback for overlays, pending changes and any index whose effective view or coverage cannot be proven. |
| Ordered graph selections | Start live paging with single-handle concept queries. For graph queries, rank the completed authorized selection. Tracking must include sort fields outside the projection, including under REF rules, and changes in traversal membership. Qualify an incremental or otherwise bounded graph plan before enabling its live pages. |
| Gyld adoption | A single-concept, single-handle view can use the database order when the comparator matches its needs. Gyld's Concepts view uses locale-sensitive display order, and the saved-lens runner has mixed concepts, multiple handles, application-defined source precedence and authorization. Those views need their own ordering policy or a separate adoption design. |

## Qualification and change scope

- **Provider conformance.** Run the same cases on Reference and Native Shared
  and cover the Engine-backed C++ entry point. Assert exact UUID order with
  multiple directions, secondary keys, equal keys, missing values, explicit
  missing-first placement, non-ASCII text, booleans, large integers and floats,
  signed zero, infinities and NaN. Include empty queries, differently bound
  inherited fields and invalid terms that must fail before returning rows.
- **Captured reads.** Check property edits, pending creates, buffered
  object-layer writes, committed and rolled-back migrations, historical
  views, overlays and copy-on-write. Change a sort key between cursor
  creation and consumption and confirm both filtering and order use the
  captured view. Compare read-index-on to read-index-off UUID sequences and
  row metadata. Exercise sort-time reader failure and caller rollback.
- **Pages and watches.** Compare every seek page with a slice of the full
  sorted result at that version. Cover ties across boundaries, inclusive
  and exclusive seeks, empty pages, inserts on either side of a boundary,
  moved and deleted anchors, off-page records entering the window,
  continuation-only changes and authorization loss. Compare indexed and
  scan paths on sparse predicates as well as dense matches.
- **Public behavior and performance.** Verify ordinary and ordered entry
  points, composition in both call orders, method-name field lookup, and
  `first()` semantics. Measure time to first row, completion time and peak
  memory at representative interactive and broad-scan cardinalities on
  Windows and the qualified Raspberry Pi Release setup. Measure before
  selecting index acceleration or an external sort.
- **Overload.** Exercise many watchers, a burst of commits, sparse filters
  and slow or disconnected clients while normal reads and writes run.
  Measure foreground p95 and p99 latency, event-loop lag, refresh lag,
  cancellation latency, peak memory and queue depth. Pick explicit
  acceptance thresholds before enabling live pages. Verify a work-budget
  failure preserves the last authorized exact page and releases capacity.
- **Expected implementation locations.** Core, Core Py, Engine, Reference,
  Shared Py and the object API. Update provider conformance and published
  docs with the API. The scan-based ordered cursor and page evaluator need
  no new persisted index, data format, journal operation or earlier-alpha
  compatibility layer. Concurrent scheduling and backpressure belong to
  the serving application. Work measurement and cooperative cancellation
  need provider support.

The first implementation decision is whether to accept raw-slot ordering,
missing-last in both directions and ascending UUID ties as the public
defaults. These choices make a fallback sort and any future ordered index
answer interchangeable. For the first live screen, identify the query,
expected cardinality and foreground responsiveness target. Those inputs
determine whether the bounded scan is sufficient or the ordered index
has to ship with it.
