# QUERY_ORDER_BY — Consistency review

**Date** 28 November 2026, Sydney  
**Axis** Independent, peer-blind Consistency review with Python Surface walkthrough  
**Target** `main` for GyldanDB alpha  
**Verdict** **NO-GO** · P0 0 · P1 0 · P2 3 · P3 2

## 0. Evidence base

The object was `candidate/dev-docs/QUERY_ORDER_BY_PROPOSAL.md` and `candidate/dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` in `C:/Users/gianni/AppData/Local/Temp/gyldan-order-by-review-adzrngqc` at `5fb151dfab4f86e646555d8d6f3a5ebbdd819d72`. `AUTHORITY.md` and the proposal controlled the draft. I read the public Python sketches before the implementation plan and provider sources.

I checked `git rev-parse HEAD`, `git --no-optional-locks status --porcelain`, and `git -C <path> rev-parse HEAD` against `TUPLE.json` at entry and exit. The snapshot was clean and all revisions matched both times.

| Repository | Pinned revision |
| --- | --- |
| `gyldan-wz` | `a2fabe7fa05d621102798e1f07f922333ae1fdfc` |
| `gyldan` | `355bf9146965bd9dade35043ed7095028797fe86` |
| `gyldan-core` | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| `gyldan-core-py` | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| `gyldan-engine` | `ae256770567efad317964aee2c69011eadf9ebd2` |
| `gyldan-query` | `88161fc32c60a0a944f27cbdde1fef0d5344a919` |
| `gyldan-shared` | `83a2862e03fc913336276968fc8fe9f61f1f6477` |
| `gyldan-shared-py` | `e6687ce528915cad2fa6a0443af9387c54d279b5` |
| `gyldan-test-py` | `5f904e3b7d36f3cafd2086dd579a796b813290b7` |
| `gyldan-python` | `c4d4b7011d6da69b94c0d7a1ae7f1273ca25d8b4` |
| `gyld-gyldan-db` | `92644781504f91123b83b440155912c762241f43` |
| `gyld-gyldan-ui` | `61e649403586b0491335385446acdbb259763b6a` |

Evidence consists of read-only inspection of the pinned documents and source. The witnesses below are design counterexamples. No builds or tests were run.

### Problem, requirement provenance, and scope

`AUTHORITY.md:3–7` records the requested outcome. A live query should seek to a record, return an ordered page by key and size, and preserve server responsiveness. The current work authorizes documentation and review. Core, Engine, Reference, Shared Py, the Python object API and their conformance suites are credible future implementation owners. The Gyld client and server are reference evidence. Production integration, journal changes and index storage implementation are outside the current request.

The existing Python query delegates to `instances_of` or `find`, and Engine already has a captured matching reader and a separate class-schema reader. Those are a feasible route for an exact scan page. Evaluate the condition and boundary for each candidate and retain the best `size + 1` keys. This bounds retained page keys while leaving candidate visitation unbounded. The current watch uses `asyncio.to_thread`, and the Engine cursor creates its candidate vector up front. These facts support measurable admission and provider work controls for live service. They establish no need for a new persisted index, journal format or production integration before the ordered cursor and exact page can be qualified. G4 correctly makes an index conditional on the measured live workload. (`gyldan-python/src/gyldan/query.py:372–395`, `gyldan-engine/include/gyldan/engine/query.h:247–316`, `gyldan-core-py/src/gyldan_core/graph.py:688–713`.)

## 1. Findings

### P2-1 — A committed version can yield different transient migration keys

**Location.** Proposal `:69–71`, `:111–129`, `:221–224`. Plan `:40`, `:63–79`, `:101–106`, `:147–149`. Migration contract `:53–55`, `:62–68`, `:794–813`.

**Invariant and witness.** A fixed continuation must compare against the same effective sequence as the page that issued it. Publish a migration that gives an existing Book its `rank` from a controlled host input. It reads no other records. Leave the record unmaterialized and open the committed target version through `objects.at(V)`. On the first evaluation the converter assigns A rank `10`, while B has rank `20`. A size-one page returns A and its exclusive continuation. Change the host input so a fresh transient invocation assigns A rank `30`. Rebuild the query through `objects.at(V)` as directed by the draft. Its next pages return B, then A again. There was no database commit and the version, query, schema and stored migration source are identical. The migration contract explicitly permits different fresh invocations and only promises memoization within the relevant capture. The refusal for a live read-only endpoint does not cover transient evaluation on a fixed handle.

**Impact.** The documented fixed walk can duplicate or miss records, even with a valid continuation and no database edits. A separately evaluated full-sort oracle at `V` also need not produce the same page as the evaluator under test.

**Required correction.** Define the paging eligibility or continuation rule for transient migrations in both documents. A version-only continuation can require a reproducible effective page domain, with a clear refusal where that cannot be established. An owned immutable evaluation is another valid design if its identity, lifetime, admission and expiry are part of the contract. Apply the same rule to any indexed path and to the exact-page oracle. Preserve ordinary historical query behavior.

**Closure test.** Run the witness across separately constructed fixed handles on Reference and Native Shared. Change the host input between calls without changing `V`. Verify that a successful continuation returns B exactly once and omits A, or that the documented refusal prevents issuance or use of that continuation. Verify ordinary fixed queries retain their transient behavior.

### P2-2 — The service has no admission rule for row authorization before seek and lookahead

**Location.** Proposal `:96–108`, `:123–129`, `:189–195`. Plan `:17`, `:59–83`, `:116–122`. Core `CORE-146`, `gyldan-core/dev-docs/REQUIREMENTS.md:455–470`. Reference example `gyld-gyldan-db/lens_runner.py:690–729`.

**Invariant and witness.** The anchor, page membership and lookahead must use one authorized domain before truncation. Consider a single handle containing rows A, B and C in that order. The query predicate matches all three, and the viewer may see A and C. A size-two provider page over the ordinary predicate yields A and B with `has_more=True`. Removing B after the call yields A with the wrong continuation information. The exact authorized page is A and C with `has_more=False`. Likewise, resolving B through only the provider predicate can turn an unavailable anchor into a successful result. The pinned project query demonstrates real row authorization distinct from the typed query condition. It applies `reader.visible(row)` before `nsmallest`, even though its view is already fixed and authorized. The candidate assigns authorization to the serving application and specifies provider matching, but leaves the membership boundary between them undefined.

**Impact.** Session admission and delivery-time authorization checks alone cannot repair a wrongly selected page. A service can disclose that an unavailable row exists or return incorrect rows and `has_more`.

**Required correction.** State what authorization domain the initial service admits. Whole-handle authorization or a verified exact restriction carried into the captured evaluation can satisfy this without a general application callback in Core. Refuse scopes that cannot be represented by the qualified route, or qualify a route that applies the complete authorization restriction before anchor, selection and lookahead. Keep the production Gyld integration outside this package.

**Closure test.** Use A/B/C in the test service. Require A and C and an exact false `has_more`. An `at_record` request for B must give the same authorized outcome as an unknown UUID. Repeat for every admitted plan or assert rejection at admission for the unsupported authorization shape.

### P2-3 — The public page does not define what an entry carries or which view owns its values

**Location.** Proposal `:88–117`, `:140–153`, `:160–173`. Plan `:40`, `:66–71`, `:96–104`, `:149`. `gyldan-python/src/gyldan/query.py:372–391`, `gyldan-python/src/gyldan/objects.py:223–240`, `:524–534`, migration contract `:856–866`.

**Invariant and witness.** A page consumer needs a defined entry contract to distinguish captured results from subsequent property reads. The draft promises an exact snapshot and says entries have keys, while leaving possible payloads such as identities, live objects, fixed objects or projections unspecified. On the existing ordinary Python route, wrapping captured metadata can return the existing live object. Suppose A has `pages=20` at version `V` and the page returns its key for `20`. Commit `pages=10` before the consumer reads the returned object. If the implementation reuses the live wrapper, the consumer sees `10` alongside the `V` key and version. With a fixed object it sees `20`. With an identity entry, it has to perform a separate read. Each implementation could pass the plan's UUID, key and lookahead tests.

**Impact.** The first caller cannot reliably consume a page or build a versioned replacement payload. Provider parity could pass while Python callers observe different field values for the same advertised snapshot.

**Required correction.** Specify the entry type and lifetime, how the caller gets the row identity and key, and the scope of the snapshot guarantee. An identity-and-key page can document an explicit fixed-view read for values. A page carrying values must define their capture and ownership. Define the same boundary for the test service so that any values advertised at `V` come from `V`. Preserve ordinary live-object behavior for cursor iteration.

**Closure test.** Capture a page, commit edits to a sort field and a non-sort field, then consume the original result. Assert the chosen entry API and its version behavior on Reference and Native Shared. If replacements include projected values, verify that a change limited to a projected field produces the correct replacement even when order and continuation stay unchanged.

### P3-1 — The test-service subscription surface has no cold lifecycle example

**Location.** Proposal `:81–93`, `:138–156`, `:223`. Plan `:17`, `:42`, `:125–141`.

**Invariant and witness.** A reader should be able to start and stop the proposed live workflow and tell which resource owns the boundary. The Python sketch ends after synchronous `page()` calls. The scheduler prose describes a subscription and its retirement, but there is no test-service call or protocol example that starts a watch using `page.start_key`, receives its initial frame, and closes or replaces it. A first-day reader can implement either a distinct subscription anchored to the key or a new operation that resolves the original record again after reconnect. The latter can follow the record after it moves, contrary to the stored-boundary example.

**Impact.** G5 can qualify an internal scheduler while leaving the intended client lifecycle ambiguous.

**Required correction.** Give a minimal Python or protocol sketch for the test service showing how to subscribe with a stable boundary, read the snapshot and a replacement, and close or replace it. Identify the resource owner after cancellation and what reconnect does with the boundary. This can stay application-owned.

**Closure test.** Walk the documented calls from initial seek through cancellation and replacement. Move or delete the anchor between deliveries and submit a late old-generation frame. Confirm that the original boundary stays stable and the retired frame is rejected.

### P3-2 — The contract amendment checklist omits the Engine and Query ownership cross-references

**Location.** Proposal `:160–167`, `:275–281`. Plan `:14`, `:37`, `:88–99`. Pinned `gyldan-query/dev-docs/REQUIREMENTS.md:236–242` and `gyldan-engine/dev-docs/REQUIREMENTS.md:1178–1184`.

**Invariant and witness.** A gate that settles ordering ownership should identify which controlling clauses change and which remain applicable. The draft names only CORE-122 for amendment. Query requirements still place ordering and limiting in the layer above and refer to CORE-122. Engine's resolved presentation decision still leaves ordering beyond listing as a separate question. Following the current checklist can leave those passages pointing at an unspecified layer or unresolved question even after typed provider ordering is accepted. QRY-20 also refers to a property index that the plan deliberately makes optional.

**Impact.** The next implementer can infer different ownership for typed requests and index planning from the component contracts.

**Required correction.** Add a clause-level amendment and retention checklist to G0. Record the provider request ownership in Core, reconcile or annotate the Query and Engine cross-references, and state how the optional ordered seek relates to existing QRY-20 and ENG-62. Preserve predicate semantics, the captured-view guarantees and ordinary listing order.

**Closure test.** Read the resulting Core, Engine and Query requirements side by side. Confirm that an unfiltered ordered `find` and a scan-only page each have one stated owner, that the plain listing retains its contract, and that none of the clauses requires an ordered index for the baseline.

## 2. Invariant analysis

- **Predicate composition.** A typed order option alongside the shared condition tree fits CORE-41 and CORE-120. QRY-12 supplies the empty all-of needed for an unfiltered ordered `find`. The proposal keeps `instances_of` and identity-only graph helpers on their established paths. The Core amendment should preserve CORE-47's before-read validation for existing predicates and specify the timing for derived sort-binding validation.
- **Comparison and ties.** QRY-10 and QRY-13 support exact numeric comparison, code-point text and boolean ordering. QRY-11 supports reading raw slots without substituting a schema default. Grouping absent, null and NaN and appending an ascending UUID are new order rules. Classifying that group before using Core's partial scalar comparator makes the proposed total order coherent. Reverse index traversal needs an explicit UUID tie strategy. The plan already addresses this.
- **Capture and class metadata.** Separate matching and class-schema views agree with CORE-146 and the pinned Engine cursor. Retaining the source read context and gathering keys before sorting avoid a second live read during comparison. The migration contract permits successful ordinary query conversions to remain staged after a later candidate fails, with the caller controlling commit and rollback. The proposal respects that contract. P2-1 concerns fresh page evaluations, while P2-3 concerns the public payload after a successful evaluation.
- **Exact scan and optional seek.** For a reproducible and authorized capture, the best `size + 1` qualifying keys are equivalent to slicing the full ordered answer after the boundary. A seek path additionally needs proof of coverage, comparator equivalence, boundary handling and lookahead under residual filters. Query requirements explicitly leave index meaning for fixed views, child layers and migrations open. The conditional G4 scope is consistent with that baseline. (`gyldan-query/dev-docs/REQUIREMENTS.md:97–125`, `:253–271`.)
- **Watch observation.** Full replacements permit coalesced observations and quiet advances. Generation checks and forward delivery align with the existing watch guidance for scope changes, ancestry and late frames. Capacity held through cancellation acknowledgement and end-to-end work charging address the demonstrated `to_thread` and candidate-vector limitations. The design correctly leaves numerical activation limits to a measured workload profile. (`gyldan/docs/graph-queries-and-watches.md:326–379`.)

### Surface walkthrough — Python, no CLI

1. With an existing `ObjectHandle`, construct `books = query(objects.get_class("Book"))`. Build the predicate and order from that query's terms. `books.where(books.title.exists()).order_by(books.pages.desc(), books.title.asc())` has missing values last and UUID ties ascending. The documented reverse call order preserves the same composition. `order_by()` clears ordering, and item lookup provides an escape for method-name collisions.
2. Run `ordered.first()` or iterate `ordered`. Each starts its own capture. Run `ordered.page(at_record=book_id, size=40)` to seek and get the inclusive boundary from `page.start_key`. `ordered.page(start=page.start_key, size=40)` reruns that window, while `ordered.page(after=page.next_key, size=40)` advances when `page.has_more` is true. The draft requires a positive size and permits zero or one boundary. It leaves the first row-reading operation unspecified at P2-3.
3. For a fixed walk, construct a new `ObjectHandle` through `objects.at(page.version)`. Use that handle's generated class to rebuild all predicate and ordering terms. Existing reference-valued predicate parameters must also be rebuilt against that view when applicable. The draft intends continuation across this equivalent query reconstruction. P2-1 prevents the documented version alone from guaranteeing that walk in the presence of transient conversions.
4. The synchronous page API yields the boundary needed to describe a live window. The draft supplies no corresponding subscription and close calls to complete the first-day live workflow. P3-1 covers the missing lifecycle example.

## 3. Risks and next action

Keep G0 open. Resolve fixed-page reproducibility, authorized membership before truncation and the page entry contract in one revision of the proposal and plan. Carry each original witness into its named future qualification gate. File the lifecycle example and the cross-reference checklist with that revision. The scan-based baseline can proceed after the revised contract passes independent review. Live activation remains contingent on a qualified route for the selected workload.
