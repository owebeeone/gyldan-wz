# Order By and live keyset pages implementation plan

Status is draft. Target `main` for GyldanDB alpha. The research baseline is
workspace `a2fabe7fa05d621102798e1f07f922333ae1fdfc`. The user requested an
Order By design, then specified a seek to a record using an order key and
page size, with a live query that preserves server responsiveness. This
plan and the [proposal](QUERY_ORDER_BY_PROPOSAL.md) are one review package.
Acceptance of the package records a design verdict.

## Deliverables and ownership

| Deliverable | Implementation owner and likely files |
| --- | --- |
| Typed order and page request, result and diagnostic contract | Core `include/gyldan/core/{handle,cursor}.h` and `dev-docs/REQUIREMENTS.md`, plus Core Py `src/gyldan_core/interfaces.py` and the conformance suite. |
| Captured native ordered cursor and exact scan page | Engine `include/gyldan/engine/{query,database,model_view}.h`. Reference parity in `gyldan-test-py/src/gyldan_testing/{queries,storage}.py`. |
| Native Python transport and ordinary object API | Shared Py `native/core_provider.h` and `src/gyldan_shared/core_provider.py`. Object layer `gyldan-python/src/gyldan/query.py`. |
| Budgeted eligible page and live consumer | Engine and provider bindings for budget propagation and interruption. Prototype and qualify the watch scheduler against a Gyldan test service using current change observations and a managed read-only session. If a real serving integration is separately authorized, it owns scheduling, authorization, backpressure and external tokens. |
| User guidance and evidence | Component product docs, conformance, installed-provider fixtures, local and Pi scores, plus the workspace review ledger. |

The Gyld Concepts view and saved-lens runner are reference-only for this
plan. They demonstrate current authorization and sorting needs. The alpha 5
query path has no ordered property index that can deliver the requested
sort order. The existing read index caches committed reads and schema facts.
A future ordered seek can reuse `gyldan-query` key and traversal building
blocks once it provides the required order and coverage. The baseline page
path needs no persisted format, new journal operation or compatibility
layer for earlier alpha revisions.

## Checkpoints and gates

Every checkpoint records the exact workspace and member revisions, commands,
case counts, skips, errors, and the results relevant to its exit criteria.
Use the workspace review process before freezing the API and before
activating live serving. A failed later gate keeps the feature at its
last accepted scope. Checkpoints below describe future work.

| Gate | Work and verification required to pass |
| --- | --- |
| G0. Contract review | Independently review the proposal and plan together on consistency and safety, with a cold public API walkthrough. Settle comparator, cursor and page semantics, committed-view scope, watch overload behavior and distinction between correctness and activation. Reconcile the component contracts listed below alongside the eventual API. |
| G1. Reference oracle | Implement an exact in-memory oracle on one capture, with typed sort terms, compare and seek. Independently compare pages to slices of a full ordered result. Use the shared provider conformance suite to pin public behavior, including failures and pagination through ties. |
| G2. Native ordered cursor | Extend the provider boundary and binding. Keep unrequested order on the existing path. Pass Reference, C++ Engine and installed Shared parity for ordering and ordinary query behavior. Check that lazy native matching, retained metadata, derived rows, pending writes and migration attachment are preserved. Record the first-result cost of ordinary and ordered `first()`. |
| G3. Exact committed pages | Add the page request and result end to end using a complete scan with bounded retained page keys. Resolve anchors in the same capture as membership and keys. Reuse the conformance oracle in both providers. Verify pinned traversal, resume key scope, exact lookahead and error atomicity for page output. Measure response memory separately from the existing candidate and schema allocations. |
| G4. Bounded execution and optional index | Instrument the full provider call and implement cooperative cancellation from enumeration to delivery. Qualify any bounded scan route with measured workload and resource limits. If the target workload exceeds the scan envelope, qualify a compatible ordered seek in supported views before making live pages available for it. Every admitted path must have a truthful resource bound including anchor lookup and lookahead. |
| G5. Live page integration and activation | Exercise a single-handle subscription using the exact page endpoint and versioned replacement frames. Qualify scheduler fairness, intake caps, cancellation and load against a first target workload. Expose live service only after meeting explicit foreground latency and resource targets, with a runtime way to stop accepting new watches and drain existing ones. |

G1 and G2 establish the reference sequence. In G3, each exact page evaluation
walks the complete candidate set for its captured query. The start or
continuation key acts as a predicate on the complete sort key, including the
UUID tie-breaker. A provider access path may push down an equivalent predicate
or key range to narrow the candidate set. In the baseline scan, skipping rows
before the boundary reduces what enters selection. Page size caps retained
keys at `size + 1`, with separate accounting for candidate visits and provider
allocations. G4 decides which plans can support the first live workload. G5
makes responsiveness a release condition of live serving. Synchronous
qualification of an ordered cursor or exact page is separate from qualifying
live scans under load.

### Contract reconciliation

- Amend CORE-122 to specify typed order and page request options outside
  the predicate, and CORE-146 to cover provider ownership and the owning
  identity-and-key page result. Retain CORE-28 identity, CORE-42 and
  CORE-131 capture, CORE-47 validation and CORE-121 ordinary listing
  semantics. Clarify that schema and predicate validation occur before
  returning an ordered answer.
- Update the Query requirements' out-of-scope reference to CORE-122 and
  Engine's ENG-44/112 presentation decision to distinguish existing
  listing order from explicit query ordering. Preserve the QRY-10 through
  QRY-15 predicate rules. Scope ENG-69's class metadata to ordinary
  listing and query cursor rows. Give identity-and-key page entries
  their separate contract even for derived concepts. QRY-20 and ENG-62
  still describe how an applicable property index can accelerate a
  predicate. The baseline page
  uses a scan. The optional G4 seek also needs proof of order and coverage.
  Read all three contracts side by side at G1 before implementing the
  provider bridge. [Core requirements](../gyldan-core/dev-docs/REQUIREMENTS.md#queries),
  [Query requirements](../gyldan-query/dev-docs/REQUIREMENTS.md#out-of-scope),
  [Engine requirements](../gyldan-engine/dev-docs/REQUIREMENTS.md)

## Public contract to implement

- Ordinary Python surface uses immutable terms produced by `asc()` and
  `desc()`, with `missing="last"` by default. Keep `where()` composable
  with `order_by(*terms)`. Keep name collisions addressable through item
  lookup. Retain UUID ascending as the final term. Share comparator
  fixtures across Reference and native, including mixed numeric
  representations, missing values, NaN and infinity.
- Start paging with `page(size=..., start=..., after=..., at_record=...)`
  on an explicitly ordered query. Require a positive integer size and at most
  one boundary. Omission starts at the beginning. Resolve an anchor only
  in the authorized query and read its page in the same capture. Use the
  existing committed and fixed read facilities. A query with pending work
  must use an explicit committed view to page. Keep pending-view semantics
  for ordinary ordered cursors.
- Treat a response as a single successful capture with version, immutable
  identity-and-key entries, resolved inclusive start where applicable, and exact
  continuation information. Use the last returned key as the exclusive next
  boundary when lookahead finds a further match. If membership, keys or
  lookahead cannot be determined, fail the page without returning an
  apparently complete result. An empty page in a complete capture is normal.
  Page entries neither expose live object wrappers nor retain the reader.
  A test-service projection uses values read from the exact capture under
  the same eligibility and budget. Include those values in replacement
  comparison.
- Establish eligibility without running converters across the authorized
  page domain, including any projection used in the test service. Support
  an empty applicable migration set or a proven materialized capture
  first. Where the proof is unavailable, fail with
  `page_requires_materialized_view` before producing entries or keys.
  Treat this requirement identically for the oracle, scan and seek
  implementations. It leaves ordinary query migration rules intact.
- Verify in-process runtime database identity, resolved handle, query
  shape and typed parameters, and order and schema compatibility. External
  tokens use an opaque, server-owned namespace for the registered open
  source and verified authorization scope. Source close, reopen,
  replacement and server restart retire the namespace. Attach the issuing
  version to every returned key. A fixed read accepts it only at exactly
  that version on the same owning handle, whether the key came from a
  live or fixed query. An equivalent rebuilt query uses the same
  structural scope. A live read accepts an equal or forward compatible
  version and keeps the original boundary. For service reads
  `at_version` selects the fixed mode and requires current authorization
  for that view. Omission selects the live mode. Neither route rebases
  or resolves the original anchor again.
- Admit whole-handle authority or a server-owned exact typed row
  restriction that is evaluated inside the capture before anchor, ranking,
  truncation and lookahead. Refuse other authorization shapes in the first
  service. Authorize predicates, projections, observable rank and
  boundary behavior together, including restrictions on filters over a
  rank-only field. Accept only service-issued opaque external keys.
  Recheck authority before delivery and on use of keys.
- Return distinguishable diagnostics for invalid requests, an unavailable
  anchor within scope, stale or incompatible continuation, and work budget
  exhaustion. Authorization refusal takes precedence over data-dependent
  diagnostics in the external service. Choose exact platform error names
  with the provider contract, then test their binding translations.

## Implementation steps and risk checks

1. Add contract types and conformance fixtures before provider changes.
   Validate the queried concept and all visible derived sort bindings in
   the capture before emitting ordered results. Reuse Core's exact
   scalar comparison after classifying missing values. Keep comparison
   side-effect free and sort using owning key values.
2. Route the ordinary ordered request through Core `find`, with a default
   empty order. For the unfiltered ordered case use the empty all-of
   condition. Capture candidate values and separate class metadata as in
   the existing query design. Implement the scan page through the same
   predicate and comparator. Reuse `size + 1` heap slots and compare
   complete results against the oracle. An existing cursor can still
   retain the whole candidate list, so include that allocation in the
   budget rather than charging only the heap.
3. Exercise migration behaviour in ordinary ordered reads. Preparation may
   visit more records before the first row and stage conversions using the
   existing owner transaction rules. Verify rollback discards staged
   conversions and that retained rows or metadata see their valid capture.
   Page workers use separate read-only committed sessions and a capture
   policy that refuses unapplied conversions without invoking callbacks,
   including through fixed views. Validate eligibility before issuing a
   page key. Historical cursor reads keep their ordinary behavior.
4. Place work checks at provider entry and in candidate and schema
   enumeration, anchor resolution, predicates, slot reads, comparator or
   sort batches, seeks, and lookahead. Propagate a cancellation request
   to native work and keep worker and memory capacity reserved until it
   acknowledges termination. For a long uninterruptible region, either
   change that execution path, constrain it to admitted inputs with
   evidence, or reject it from live serving. A process-isolation
   experiment needs to show foreground latency under contested storage
   before it counts as a mitigation. Measure retained provider memory in
   addition to in-flight allocations. Qualify a byte-accounted cache,
   a proven byte/cardinality ceiling or the existing cache-off mode with
   its actual owner scope. Test foreground effects if the serving path
   shares that owner.
5. If G4 calls for a seek index, first prove parity for a narrow committed
   scope. Require exact order, coverage across authorized eligible rows
   and equivalence to the captured view before stopping at `size + 1`
   qualifying rows. Charge residual predicates and sparse scans against
   the budget. Prove UUID tie order and missing placement in both
   directions, including mixed directions and equality
   prefixes. A mismatch or unknown overlay, schema or migration state
   returns to an independently eligible bounded plan or a clear refusal.
   Index storage and maintenance need a separate design if the prototype
   cannot satisfy the covered scope without a format change.
6. Implement one running job and one latest desired version per watch.
   Keep one queue position per waiting watch. Apply a common finite page
   envelope to initial seeks, one-shot pages, resnapshots and refreshes.
   Enforce process, database and viewer caps before expensive page setup
   or provider work. Return busy on excess requests and reserve foreground
   capacity for normal reads and writes. Coalesce
   observations, save the exact delivered version, and accept only
   forward results for the active generation. A new scope or
   incompatible ancestry retires the old generation and requires a
   fresh snapshot. Verify authorization independently of commits with
   renewal leases and invalidation when available. Start the client's
   expiry clock at renewal challenge dispatch and bind replies to that
   challenge and subscription generation. At local expiry or revocation
   the client permanently retires the generation, hides rows and drops
   outstanding challenges, buffered frames and the display checkpoint.
   Enforce the expiry check on receipt as well as by timer. Only fresh
   authorization and a new generation's initial snapshot restore
   display. Retire the server scope keys and queued outputs on scope loss.
   Under transient overload, show
   the last verified authorized exact page as delayed. Use bounded retry
   with backoff and a terminal
   unavailable state when the plan remains ineligible.
7. Use conservative invalidation first. Skip a refresh only when the
   observed range proves the entire page envelope is unaffected, including
   changes to off-page candidates and the next qualifying row.
   Until that proof exists for a query shape, coalesce and schedule its
   bounded refresh. On the scan path, each such refresh evaluates the
   candidates for the watched boundary in the new capture. Send versioned
   full-page replacements so order, membership and continuation move
   together. Compare the contents and
   sort positions rather than issued-token encodings for quiet advances.
   Retain the previous delivered envelope on a quiet commit. Limit
   buffered bytes per connection. Resnapshot a slow consumer when
   delivery cannot keep up.

## Qualification matrix

| Area | Required case and evidence |
| --- | --- |
| Order and page parity | Compare both providers on every boundary of a fixture with ties, missing keys and mixed directions. Test boundary before and after the result, no match, exact end, one extra row, invalid keys, non-ASCII text and real/bigint edges. An index result must match the exact scan under covered scopes. |
| Views and entries | Commit while a cursor waits, retain an older view, follow an overlay, verify frozen copy-on-write lineage, and exercise pending writes and rollback. Try stale tokens and incompatible schema. Inject invalid derived definitions with no matching rows. Capture a page, edit a sort field and a non-sort field, and compare immutable entries and explicit fixed-view reads. |
| Migration and identity | Vary a converter's external input between fresh fixed handles at the same version. Reference and Native Shared pages refuse without callback or key issuance, while ordinary fixed queries still run. Materialize results through the existing workflow and qualify continuation at the new version. Use physically copied databases with equal persisted IDs and version coordinates but different values to verify both fixed and live tokens reject cross-copy use. Reopen a registered source and reject its previous tokens. |
| Continuation handoff | Read A in a size-one live page at V, then move A behind B at W. Rebuild an equivalent fixed query at V with the live-issued key and return B once. Reject the key at fixed W. Check live W against the original boundary and reject an older or incomparable live capture. Repeat through both providers and the test service's `at_version` and live paths. Verify an ordinary derived cursor still owns its class metadata and a derived page entry needs only its ID and key. |
| Live correctness | Compare each delivered replacement with a full-sort page at that version. Cover anchor and off-page moves, deletion, insertion, and projection-only or `has_more` changes. For the scan path, cover a small page with a known key where the last candidate examined changes the result. Walk seek, watch, close and reconnect with the original boundary. Simulate stale and incomparable observations and a retired worker's late completion. |
| Row and rank authorization | Hide B in an ordered A/B/C fixture. Size two must return A/C with false `has_more`. Hidden B and an unknown ID both give an unavailable anchor. Exercise all eligible plans and refusal for unrepresentable scope. Refuse ordering on a restricted field without rank permission. Under a rank-only grant, verify raw values remain private. Revoke and restore on an idle version with blocked delivery and a delayed renewal reply. Require expiry-driven clearing and a fresh same-version snapshot under the new scope. |
| Expiry race | Queue a verified renewal, revoke the grant without writes, and let the current local lease expire while the server still treats the generation as active. Deliver the renewal before its own challenge deadline along with an old page frame, in both orders. Neither restores display. Inject delivery before the expired timer callback runs. A fresh authorized generation and same-version snapshot can restore it. |
| Setup saturation | Burst individually eligible initial seeks with zero watches, then repeat during a refresh burst and include resnapshots. Bound admitted and queued work and retained bytes at the common cap. Excess requests get busy before provider work. Measure foreground latency and require exact pages or whole-page errors for admitted work. |
| Responsiveness and drain | Benchmark foreground alone, then with commit bursts, sparse filters, large sort keys and slow consumers. Measure foreground p95/p99, event-loop lag, queue depth, retained bytes, refresh lag, cancellation acknowledgement and lock-hold time. Exercise repeated visits to distinct large keys, below cache entry-count eviction, and inspect retained bytes after jobs stop. Force budget exhaustion in enumeration and lookahead. Drain during ongoing commits, with a stalled storage wait, queued work and blocked delivery. Stop scheduling and hold permits until work stops. Measure the declared drain deadline and foreground availability. An unresolved stall disqualifies the tested serving path. |
| Release evidence | Run relevant C++ Engine/Core and provider conformance tests, installed Native Shared Python and docs. For native activation, use Windows plus the workspace's Raspberry Pi Release build on external XFS and its four-process Shared Python qualification. Keep the load experiment separate from the functional suite so measured concurrency is explicit. |

Before G5, publish an activation profile with the first query and expected
cardinalities, foreground targets, allowed snapshot age, maximum
authorization verification window and drain deadline, plus measured page,
worker, storage and retained-memory limits. Validate the profile on the serving
hardware with the same data and concurrency envelope. A healthy foreground
under saturated watch load is the acceptance condition. A slower or failed
live refresh is an explicit service outcome. No latency or capacity numbers
are claimed by this draft.
