# QUERY_ORDER_BY — Consistency review, round 2

**Date** 28 November 2026, Sydney  
**Axis** Independent, peer-blind Consistency review with Python Surface walkthrough  
**Target** `main` for GyldanDB alpha  
**Verdict** **NO-GO** · P0 0 · P1 0 · P2 1 · P3 1

## Prior-finding closure

I retraced all five witnesses from the filed round-one Consistency report as the replacement reviewer for this axis. Closure below is at the design-review level. The runtime checks remain future qualification evidence.

| Prior finding | Design disposition and retrace | Planned implementation evidence |
| --- | --- | --- |
| P2-1 · Transient migration changes a fixed page at the same version | **Closed.** With A still requiring a converter at V, changing its host input between fresh fixed handles cannot produce the original duplicate-A sequence. The page must refuse before invoking the converter or issuing any keys. The oracle, scan, seek and service projection share that rule. Ordinary fixed queries retain transient evaluation. Proposal 125–140, plan 95–101 and 137–144. | G3 and the Migration and identity matrix require both providers to refuse without a callback, then qualify continuation after materialization. Plan 196. |
| P2-2 · Authorization occurs too late to select an exact page | **Closed.** With A/B/C and only A/C visible, the server restriction participates before anchor, selection and lookahead. Size two therefore gives A/C with false `has_more`. Hidden B and an unknown UUID both give an unavailable anchor. A scope without a qualified restriction is ineligible. Proposal 165–175, plan 109–119. | The Row and rank authorization matrix repeats the witness across all admitted plans and checks refusal of unsupported scopes. Plan 198. |
| P2-3 · Undefined page entries can expose live values alongside old keys | **Closed.** If a caller edits A after V, the old page still owns only the immutable ID and key from V. Values obtained through a subsequent explicit fixed read follow that read’s rules. A test-service projection is evaluated against the page capture and participates in replacement comparison. Proposal 103–111 and 177–184, plan 85–94. | The Views and entries and Live correctness matrices cover post-capture edits and projection-only replacements. Plan 195 and 197. |
| P3-1 · Missing subscription lifecycle walkthrough | **Closed.** The sketch uses the saved start key, receives a snapshot and replacement, and closes the async context. Reconnect uses that same boundary under a valid source registration and scope. A moved anchor or a late frame from the old generation cannot change the new subscription. Proposal 177–187 and 213–230. | The Live correctness matrix covers the lifecycle, anchor movement and late worker completion. Plan 197. |
| P3-2 · Missing Engine and Query ordering reconciliation | **Closed for the original witness.** G0/G1 now identify Core request and provider ownership, the Query out-of-scope cross-reference and the Engine listing presentation decision. The scan remains the baseline and the ordered index remains conditional. Plan 37–42 and 51–68. | Compare the three amended requirement sets at G1. The new page-entry contract separately implicates ENG-69, recorded below as P3-3. |

## Changed-range analysis

The two candidate files changed by 162 insertions and 36 deletions against `5fb151dfab4f86e646555d8d6f3a5ebbdd819d72`. I compared both files with `git diff --no-index --no-ext-diff --unified=2` and traced the dispositions in the sealed remediation plan.

The proposal now defines the page payload, excludes transient conversion from pagination, requires authorization before ranking and lookahead, and adds source registration, leases and a subscription lifecycle. The plan adds the contract reconciliation checklist and qualification cases for migration reproducibility, runtime identity, visible rows, projections, retained memory and drain. The ordinary cursor comparator and capture rules remain in place, and production Gyld remains reference-only. The revised continuation section separates live and fixed keys without settling their handoff. The stricter page payload also exposes an Engine contract clause outside the new checklist.

## 0. Evidence base

The object is `candidate/dev-docs/QUERY_ORDER_BY_PROPOSAL.md` and `candidate/dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` in `C:/Users/gianni/AppData/Local/Temp/gyldan-order-by-review-ky2110_7` at `51969f35f9558701f52e5a56d119b6d13d54bf0a`. The proposal and `AUTHORITY.md` control the draft. I read the Python sketches before the implementation plan and provider sources.

At entry and exit I verified both snapshot revisions, clean snapshot status with `git --no-optional-locks status --porcelain`, and the following repository HEADs with `git -C <path> rev-parse HEAD` against `TUPLE.json`. The tuple held throughout.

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

Evidence consists of pinned-document inspection and source tracing. No builds, runtime tests, edits or Git mutations were performed.

### Problem, requirement provenance, and scope

The user requested an ordered page that can seek to a record, continue by key and page size, and support live queries while preserving server responsiveness. This turn authorizes design and review. Typed options in Core and Core Py, evaluation in Engine and Reference, transport through Shared Py, and composition in the Python object API follow existing ownership. The proposed test service can qualify authorization and scheduling without changing production Gyld. `AUTHORITY.md` 3–7.

The existing Python route delegates to Core, and Engine owns the candidates, matching reader and separate class-schema reader. A scan can apply the predicate and boundary to that capture and select the best `size + 1` keys. That bounds retained page keys while still charging the up-front candidate allocation and scan. The existing watch moves evaluation to a thread, which supplies an off-loop route but leaves a running evaluation to finish. These paths support the proposed order of work. The exact scan can qualify before any ordered index, and a measured serving workload determines whether a bounded scan is sufficient for live use. No prerequisite for a new journal format, persisted index or production integration was established. `gyldan-python/src/gyldan/query.py` 372–395, `gyldan-engine/include/gyldan/engine/query.h` 265–316, `gyldan-core-py/src/gyldan_core/graph.py` 688–713.

## 1. Findings

### P2-4 — Continuation keys lack a live-to-fixed handoff rule

**Location.** Proposal 88–94, 118–124 and 141–152. Plan 78–88 and 102–108. Core `CORE-28`, `REQUIREMENTS.md` 317–325.

**Invariant and witness.** The documented fixed walk must accept the boundary from its first page on an equivalent query rebuilt at that page’s exact version. The ordinary example starts on the live query. At V, let A sort before B and request a size-one live page. It returns A and `next_key`. Commit an edit that moves A behind B. Follow the documented fixed walk by rebuilding on `objects.at(page.version)`, then pass the original `next_key` as `after`. The expected result from V is B. The draft says keys bind the resolved handle, fixed continuations bind the exact version, and live boundaries can cross compatible newer views. It never states how a key produced by the live request becomes usable as a fixed continuation. Under existing CORE-28 handle equality, the live handle and its fixed counterpart compare unequal. A binding that reuses that equality, or treats keys issued from live queries as live-only, rejects the documented walk. A binding that checks the owning layer and matches the key’s issuing version on the fixed recipient can accept it. There is no public operation in the sketch to bridge the difference.

**Impact.** Reference and Native Shared can implement different continuation acceptance rules, and the first page from a normal live handle can be unusable for the advertised fixed walk after edits.

**Required correction.** Specify how a live page’s issuing version and owning handle bind its returned keys, and how an equivalent rebuilt fixed query at that version uses them. Give a rule for the same key on a different fixed version and for reuse on a compatible live view. If the service distinguishes fixed and live external tokens, specify their corresponding selection or handoff. This is a newly identified public contract gap. It can be resolved within the selected capture and token architecture.

**Closure test.** Take a size-one page on a live query, commit the move above, and rebuild the query on a separately obtained fixed handle at the issuing version. Verify B is returned once. Exercise the same key on the live query after the commit and on a fixed query at a different version. Assert the documented behavior across both providers and across both modes of any admitted external API.

### P3-3 — The amendment checklist leaves ENG-69’s page applicability open

**Location.** Plan 51–68 and 85–94. Proposal 103–111 and 234–241. Engine `ENG-69`, `REQUIREMENTS.md` 416–433.

**Invariant and witness.** Core and Engine must give the new identity-and-key page the same metadata obligations. The plan will amend CORE-122 and CORE-146 for an owning page result without object wrappers or a retained reader. ENG-69 currently says the C++ “listing/query API” provides actual concept identity and all class/schema metadata for each result. The checklist changes only Engine’s listing presentation decision. Follow it literally, then expose a native page containing a derived record. Its ID and key satisfy the new page contract, while the unqualified Engine text can still be read to require a class-construction descriptor. This ambiguity matters for both provider conformance and the resource envelope.

**Required correction.** Add ENG-69 to the reconciliation checklist and scope its class-metadata requirement to ordinary listing and query cursors. Specify the page result separately. This is a non-architectural amendment omission.

**Closure test.** Read the amended Core and Engine requirements together. Confirm that an ordinary derived cursor row still supplies its owned class metadata, and that the derived page entry satisfies both contracts with its ID and key alone.

## 2. Invariant analysis

- **Comparator and provider ownership.** QRY-10, QRY-11 and QRY-13 support exact numeric comparison, raw-slot predicates, code-point text and boolean ordering. The candidate adds a missing group and ascending UUID ties without changing predicate meaning. QRY-12 supplies the empty all-of for an unfiltered ordered `find`. CORE-47 and ENG-65 still require whole-tree predicate validation before any instance read. The proposed derived binding checks apply even for empty results. Query requirements 70–93, Core requirements 439–496, Engine requirements 401–406.
- **Capture and migration.** The ordered cursor uses the captured logical view and retains the existing separate class-schema view. A late candidate failure can leave earlier successful conversions staged in the owner transaction. The page evaluator requires converter-free eligibility before output. This preserves the established semantics of ordinary fixed reads and avoids their fresh-converter variability in a page walk. Migration contract 53–55 and 794–838, Core requirements 455–470.
- **Scan and seek equivalence.** An exact bounded-key scan is a valid oracle on an authorized, reproducible capture. An index must preserve the same eligibility, key comparison, coverage and lookahead. QRY-20 governs available predicate indexes, and QRY-21 and the Query open decisions expose the missing-value, numeric and effective-view differences that require qualification before an ordered seek is admitted. Query requirements 97–125 and 244–271, plan 158–166.
- **Watch and serving gates.** Coalesced observations, a forward version check, a distinct subscription generation and a fresh snapshot on scope change agree with existing watch guidance. The proposed work charges address candidate visits, anchor lookup, sparse lookahead and retained provider resources. G5 ties serving to an observed foreground and resource envelope. Product graph queries and watches 326–366, plan 167–208.

### Surface walkthrough — Python, no CLI

1. Construct `books = query(objects.get_class("Book"))`, then use `books.where(books.title.exists()).order_by(books.pages.desc(), books.title.asc())`. Missing values default to last for either direction. `where()` composes in either order, `order_by()` clears ordering, and item lookup reaches colliding property names. `first()` and iteration start separate captures.
2. Call `ordered.page(at_record=book_id, size=40)`. The default boundary with no selector is the start of the result. Repeat the window with `start=page.start_key`, or advance with `after=page.next_key` when `page.has_more`. Read `entry.record_id` and `entry.key` directly. For independent field reads, retain `fixed = objects.at(page.version)` and call `fixed.get(entry.record_id)`.
3. For a fixed walk, use the retained fixed handle’s generated class to rebuild the same query and its terms, including any view-bound reference operands. The current sketch leaves the key’s handoff across those two query views open, as covered by P2-4.
4. In the test service, call `read_page(..., at_record=book_id, size=40)` and save `start_key`. Enter `watch_page(..., start=saved_start, size=40)` as an async context, consume the initial snapshot and await a replacement. Exiting the context retires its generation and signals the worker. Reconnect with the saved key while registration and scope are valid and consume a fresh snapshot in the new generation.

## 3. Risks and next action

Keep G0 open on P2-4. State the continuation handoff in the proposal and plan, add its future qualification witness, and include ENG-69 in the amendment checklist. The original five Consistency witnesses are addressed in the revised design. Implementation evidence remains due at the named future gates.

I pre-commit to GO on a revision that resolves P2-4 as specified and preserves the reviewed contract.
