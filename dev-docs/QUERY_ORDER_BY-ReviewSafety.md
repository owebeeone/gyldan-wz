# QUERY_ORDER_BY — Safety review

**Date:** 28 November 2026, Sydney  
**Axis:** Safety, independent and peer-blind  
**Verdict:** NO-GO  
**Findings:** 0 P0, 0 P1, 5 P2, 1 P3  
**Target:** `main` for GyldanDB alpha

**Object:** `candidate/dev-docs/QUERY_ORDER_BY_PROPOSAL.md` and `candidate/dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` at isolated snapshot `5fb151dfab4f86e646555d8d6f3a5ebbdd819d72`. The proposal and `AUTHORITY.md` at that commit control this review.

## 0. Evidence base

I verified the isolated snapshot with `git rev-parse HEAD` and `git --no-optional-locks status --porcelain` at entry and exit. It remained at the specified commit with empty porcelain status. I verified each repository with `git -C <TUPLE.json path> rev-parse HEAD` at both points.

| Repository | Verified HEAD |
| --- | --- |
| gyldan-wz | `a2fabe7fa05d621102798e1f07f922333ae1fdfc` |
| gyldan | `355bf9146965bd9dade35043ed7095028797fe86` |
| gyldan-core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| gyldan-core-py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| gyldan-engine | `ae256770567efad317964aee2c69011eadf9ebd2` |
| gyldan-query | `88161fc32c60a0a944f27cbdde1fef0d5344a919` |
| gyldan-shared | `83a2862e03fc913336276968fc8fe9f61f1f6477` |
| gyldan-shared-py | `e6687ce528915cad2fa6a0443af9387c54d279b5` |
| gyldan-test-py | `5f904e3b7d36f3cafd2086dd579a796b813290b7` |
| gyldan-python | `c4d4b7011d6da69b94c0d7a1ae7f1273ca25d8b4` |
| gyld-gyldan-db | `92644781504f91123b83b440155912c762241f43` |
| gyld-gyldan-ui | `61e649403586b0491335385446acdbb259763b6a` |

I inspected the pinned Core and Query requirements, migration contract, change notification and watch guidance, provider and object query paths, Engine candidate and read-cache paths, and Gyld watch and lens examples. The witnesses below are source-grounded state sequences for the proposed contract. The review was read-only and ran no builds or runtime tests.

### Problem, requirement provenance, and scope

`AUTHORITY.md` §§3–7 records the requested outcomes of query ordering, a page addressed by an order key or by seeking to a record, and live execution that preserves server responsiveness. The observed baseline delegates Core matching to providers and offers capture-aware query metadata, but lacks an ordered page request. Engine eagerly enumerates candidates and constructs class descriptors during cursor setup, then lazily evaluates predicates during iteration. The graph watch delegates work to a thread. Moving work there provides scheduling separation but does not supply a native termination bound or a storage budget. (`gyldan-core/dev-docs/REQUIREMENTS.md` 444–463, `gyldan-engine/include/gyldan/engine/query.h` 217–234 and 265–316, `gyldan-core-py/src/gyldan_core/graph.py` 688–711.)

A complete scan on an existing fixed read is a plausible first exact-page oracle. A retained heap of `size + 1` eligible keys can establish the ordered prefix and the continuation flag on that capture. Existing change handles with `include_initial=True` and pinned readers give the test service a route to observe commits and obtain consistent read coordinates. These routes warrant measurement before requiring an ordered index, a new storage format, changes to notifications, or client integration. The scan still has to qualify for each live workload, and findings P2-1 and P2-5 constrain when it can do so. (`gyldan-core-py/src/gyldan_core/changes.py` 131–155, `CHANGE_NOTIFICATIONS_PROPOSAL.md` 95–103.)

The proposed Core types, Engine and Reference evaluators, native Python binding, object API, and isolated service prototype correspond to the requested behavior. The current scope authorizes documentation and review. Future production integration, Gyld edits, persisted index work, deployment, and journal changes require their own authorization. The order defaults and workload-specific index decision remain draft choices.

## 1. Findings

### P2-1 — A fixed Version does not pin transient migration outputs across page calls

**Location.** Proposal 103–122, 168–188 and 224. Plan 40–41, 62–71 and 101–106. The migration contract permits reevaluation in a fresh fixed view and explicitly allows a Python invocation to produce different results (`MIGRATION_CONTRACT.md` 53–55 and 62–68). The pinned native binding separately classifies fixed or explicitly committed reads as transient before checking live read-only mode (`gyldan-shared-py/native/core_provider.h` 418–429).

**Violated invariant and witness.** An accepted fixed continuation must preserve one ordering and membership across the walk at the returned Version. At Version V, two records need a transient migration for their sort field. The first invocation produces A=10 and B=20, and a size-one page returns A with an exclusive key for `(10, A)`. Rebuild the query on a fresh `objects.at(V)` as instructed by the proposal. With changed external input, the converter produces A=30 and B=5 on the second capture. Seeking after the original key returns A a second time and omits B. Both pages can report V and succeed under the draft’s rules. Using a separate read-only session leaves this failure reachable because fixed mode permits transient execution. That execution may also call Python outside the provider’s cooperative cancellation regions.

**Required correction.** Define a committed-page eligibility rule that prevents unmemoized transient results from varying across accepted continuations. A bounded initial rule can refuse when membership, an anchor, an order key, or lookahead would require a fresh transient conversion. Any route that does allow it needs an explicitly retained, bounded immutable result identity covering continuation and delivery. Qualify live plans against the same transient-execution rule. Preserve ordinary fixed and live migration behavior.

**Closure test.** In Reference and Native, change a controlled migration input between two fresh handles at the same V and attempt to continue across the boundary above. Verify identical captured results if the route supports them, or a typed refusal without partial output. For the admitted live route, verify whether the callback can run and require a demonstrated work bound for any path on which it can.

### P2-2 — Idle watches can retain a revoked authorization scope indefinitely

**Location.** Proposal 123–129, 140–156 and 223. Plan 72–84, 125–141 and 149. Current notifications track numbered committed versions, while watch guidance requires clients to hide cached rows when authorization changes or is no longer verifiable (`CHANGE_NOTIFICATIONS_PROPOSAL.md` 53–62, `gyldan/docs/graph-queries-and-watches.md` 359–366).

**Violated invariant and witness.** Old rows can remain visible only while their scope is verifiably authorized. Deliver a page, stop all writes to its handle, and revoke the viewer through the application’s authorization authority. The database observer produces no new version. An implementation that checks authorization on acceptance and before refresh delivery, as specified, performs neither check again. The client can display the old page indefinitely even though the requirement says to clear it. The plan’s old-worker test begins after scope invalidation and can pass without exercising how an idle subscription learns of invalidation.

**Required correction.** Give live delivery an authorization lifecycle independent of database commits, with invalidation signals or an expiring verification lease and a bounded time to hide data. Define when the service retires the generation, invalidates its continuations, drops queued output, and clears the old page. Define client behavior when a blocked or disconnected transport prevents delivery of a clear signal. Newly verified scope starts with a fresh snapshot even at the same data Version.

**Closure test.** Revoke and then restore a scope without any database commit. Exercise both an idle stream and one with a blocked outbound frame. Verify that the page is hidden within the declared verification window, stale keys and queued frames are refused, and restoration requires a newly authorized snapshot.

### P2-3 — Opaque keys leave private rank observable

**Location.** Proposal 100–108 and 123–129. Plan 59–79. Both documents allow protected unprojected order values and prescribe token protection without defining authorization for the ranking itself.

**Violated invariant and witness.** Page contents must disclose only information authorized for the viewer. A viewer can read the names of two employee records but lacks permission to compare their salaries. If a service orders them by salary and issues opaque tokens, a size-one page still reveals which employee ranks first. Seeking to a readable record or walking the pages yields further ordering information without exposing a single token payload. The draft’s token and viewer checks can all pass.

**Required correction.** Define authorization for the observable ranking and boundary behavior before external admission. A service can require the viewer to be entitled to the sort values or an explicit policy permitting that ranking disclosure. Apply the same authorization across initial pages, anchor seeks, continuations and live refresh. Keep opaque tokens where raw normalized values also need protection.

**Closure test.** Use two otherwise readable rows with a restricted sort field. Vary their private values and ranks while keeping the authorized projection fixed. Under a scope without ranking permission, verify that initial pages, anchors, continuations and live delivery do not expose the ranking. Under an explicitly permitted ranking scope, verify that external keys still keep raw values confidential.

### P2-4 — Externally encoded continuation can alias a copied database

**Location.** Proposal 123–129. Plan 72–79 and 147–149. `CORE-28` distinguishes runtime databases even when their persisted UUIDs match, and the existing query metadata uses a runtime `DatabaseIdentity` (`gyldan-core/dev-docs/REQUIREMENTS.md` 317–325, `gyldan-core/include/gyldan/core/cursor.h` 12–28 and 37–44).

**Violated invariant and witness.** A continuation must identify the database instance on which its boundary was derived. Copy a database while it is closed. Make one different key edit in each copy, so their stored database and handle UUIDs, schema and Version coordinates still agree while their data differs. A server using its shared signing key and the persisted UUIDs as the external token’s database binding can accept an original-copy key in the second copy. Fixed-version verification can also pass. The copied database is independently authorized for the same viewer in this witness, so an authorization check alone cannot prevent the false continuation.

**Required correction.** Define database-instance binding separately for in-process keys and external tokens. Use runtime identity in process. An external namespace or server-owned key store must also distinguish independently opened copies. Specify when reopening or replacing a database retires the namespace, or precisely which supported lifetime the token covers. This does not require a new persisted identifier.

**Closure test.** Open two copies with matching persisted identities and equal Version coordinates but divergent sort values. Attempt to use each copy’s fixed and live keys against the other, with the same authorized viewer and query. Require rejection. Also verify the declared token behavior against the original database when the relevant session or service lifetime changes.

### P2-5 — Per-refresh memory admission omits bytes retained by the shared read cache

**Location.** Proposal 218–230, 255–267 and 269–274. Plan 40–42, 93–115 and 150–159. The existing read index is bounded by entry counts and lives on the database owner. A miss can put an owning result into the shared cache after a storage fetch (`gyldan/docs/read-index.md` 130–160, `gyldan-engine/include/gyldan/engine/read_index.h` 151–155 and 418–459 at the pinned Engine commit).

**Violated invariant and witness.** Admitted live work must fit the process memory envelope after jobs complete as well as while they run. Run sequential, individually eligible small refreshes over disjoint authorized records with large committed text keys. Each job can fit its temporary memory allowance and release its permits on termination. Each can also leave values in the read cache below its entry-count eviction threshold. After enough jobs, the process retains more bytes than the live memory envelope although active-worker, page-size and outbound limits have all held. A separate read-only session in the same database owner shares this cache.

**Required correction.** Put watch-attributable cache and other provider-retained memory inside G4’s persistent resource envelope. Qualify a byte-accounted path, a suitable existing cache-off configuration, or a scope with proven byte and cardinality ceilings. Reserve capacity for ownership that outlives the worker. If the available path cannot meet the envelope, keep that workload ineligible. The existing cache switch provides a feasibility probe without making a cache redesign mandatory.

**Closure test.** Use sequential completed or cancelled refreshes over distinct large-key records or captures, stopping before cache entry-count eviction. Measure retained process bytes after the workers settle. With the intended serving cache policy, demonstrate a stable bound or refusal, exact pages for admitted jobs, and foreground read and write latency inside the activation profile.

### P3-1 — Activation can miss a stuck drain during storage contention

**Location.** Proposal 220–224. Plan 42, 107–115 and 145–159. The matrix tests cancellation acknowledgement, slow consumers and forced exhaustion during enumeration and lookahead. It names a stop-and-drain control but supplies no check combining drain with a stalled worker or transport.

**Violated invariant and witness.** The promised runtime drain must be demonstrable with work in flight. Hold a nominated storage wait open while an active watch is refreshing, keep a second watch queued and a client transport blocked, and trigger drain during ongoing commits. A scheduler can pass the listed enumeration and lookahead tests, refuse new watches, and still wait indefinitely for the existing worker or client. Releasing the worker permit early would also violate the existing accounting rule.

**Required correction and closure test.** Add an activation case that drains during contention with queued work and a slow or disconnected consumer. Measure a declared drain deadline, suppress refresh scheduling after drain begins, and confirm that permits remain owned until work actually stops. Any admitted path for which drain requires isolation should demonstrate that recovery procedure and continued foreground availability.

## 2. Invariant analysis

- **Capture and lookahead.** Same-capture anchor lookup, membership, key comparison and `size + 1` lookahead form a sound exact-page structure if every eligible operation uses stable captured values. Failure during any of those stages must prevent a successful page result. Fixed Version stability and transient callback stability are separate properties, as P2-1 demonstrates.
- **Concurrent updates.** A static anchor key and a full replacement per delivered Version are compatible with moving or deleted anchors and off-page rows entering the window. Use the full ordered ancestry coordinates to detect forward movement. Conservative invalidation should cover the first qualifying row beyond the page and should remain the default until a skip proof covers it.
- **Authorization.** Effective scope must bind the authorized candidate set used for ranking, anchor eligibility and lookahead. A later projection cannot repair membership or continuation computed over a broader set. A scope change must be actionable even when the observed database Version stays fixed.
- **Sparse plans and storage.** Exact `has_more` can require scanning arbitrarily far through a sparse residual predicate. A provider must prove exhaustion or refuse on budget expiry. Reserved foreground workers help only within a measured CPU, storage, native-lock and retained-memory envelope. An optional ordered seek addresses work inside the matching plan and leaves those admission requirements in force.
- **Cancellation and recovery.** Coalescing to one desired refresh per watch bounds queued jobs by active watches. Forward-result and generation checks protect against obsolete worker completions. Cancellation counts as capacity recovery only once native work has stopped and its owned resources can be released. Terminal ineligibility prevents unbounded retries against a continually sparse or otherwise disqualified plan.

## 3. Risks and next action

Revise the proposal and implementation plan together. Apply P2-1 and P2-4 to the exact-page contract and G3. Carry P2-5 into G4’s qualification envelope and apply P2-2 and P2-3 to G5’s service admission and authorization lifecycle. Include the P3-1 drain scenario in activation evidence. These corrections fit the documentation scope and leave the existing provider routes available for an appropriately qualified prototype.

I pre-commit to GO on a revision that resolves P2-1 through P2-5 as specified and introduces no new blocking defect.
