# QUERY_ORDER_BY — Safety review, round 2

**Date** — 28 November 2026, Sydney  
**Axis** — Safety, independent and peer-blind  
**Verdict** — NO-GO  
**Open findings** — 0 P0, 0 P1, 2 P2, 0 P3  
**Target** — `main` for GyldanDB alpha

**Object** — `candidate/dev-docs/QUERY_ORDER_BY_PROPOSAL.md` and `candidate/dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` at isolated snapshot `51969f35f9558701f52e5a56d119b6d13d54bf0a`. The proposal and `AUTHORITY.md` at that commit govern this review. The prior sealed revision is `5fb151dfab4f86e646555d8d6f3a5ebbdd819d72`. The workspace baseline is `a2fabe7fa05d621102798e1f07f922333ae1fdfc`.

## Prior-finding closure

I replaced the earlier Safety reviewer and independently retraced each counterexample from the filed report. Closure below refers to the design text. The implementation witnesses remain future gate evidence.

| Prior finding | Disposition | Retrace against the revised candidate |
| --- | --- | --- |
| P2-1 — Transient migration makes fixed pages unstable | Closed in design | At the same Version V, the A=10/B=20 and A=30/B=5 transient results cannot enter either page. The provider must establish eligibility without calling the converter or refuse before issuing entries or a continuation. The rule includes projection, anchor and lookahead, and applies to scan and seek. Proposal 130–140, Plan 95–101 and 196. |
| P2-2 — Idle authorization revocation | Open in part | Lease renewal is now independent of commits. An idle client with no valid renewal must hide the page by its deadline. The candidate still permits an outstanding reply from the locally expired generation to restore visibility. The witness below delivers it before the reply's own deadline. Proposal 198–211, Plan 167–181 and 198. |
| P2-3 — Opaque tokens disclose private rank | Closed in design | A salary ordering request from a viewer without permission to learn the relative rank or boundary behavior must be refused before external page or watch execution. A rank-only grant can authorize the disclosed order while restricting predicates and raw boundaries. Proposal 165–175, Plan 109–119 and 198. |
| P2-4 — Copied databases alias continuation identity | Closed in design | Two divergent copies with equal persisted UUIDs and Version coordinates have distinct runtime identities and external registrations. Switching to another copy, reopening the source, or restarting the service retires the original namespace. Proposal 141–152, Plan 102–108 and 196. |
| P2-5 — Shared cache retains bytes after jobs complete | Closed in design | Individually small jobs completing over disjoint large keys cannot establish eligibility on their own. Qualification accounts for retained owner resources across jobs and measures the foreground cost of the actual cache policy. Proposal 295–297, Plan 145–157 and 199–206. |
| P3-1 — A stalled storage wait can defeat drain | Closed in design | The activation case now holds storage and transport while commits continue and a second job waits. It requires a measured deadline, stopped scheduling, capacity held until actual termination, and refusal to activate the stalled path. Plan 42 and 199–208. |

## Changed-range analysis

I compared both candidate files against the prior sealed revision with `git diff --no-index`. The revision adds a materialized-only page contract, immutable identity-and-key entries, source registrations for external tokens, captured row restrictions, observable rank and boundary authorization, and commit-independent leases. It also adds an explicit read, watch, close, and reconnect example and strengthens the cache and drain gates.

The scan-first execution strategy, ordinary query behavior, and optional index boundary are preserved. I attacked the revised service setup and authorization lifecycle as new decision surfaces. P2-2 remains open from round one. P2-6 is a new admission coverage defect. Both have localized remedies within the proposed service lifecycle and queue.

## 0. Evidence base

I verified the candidate with `git rev-parse HEAD` and `git --no-optional-locks status --porcelain` before and after review. The candidate remained at `51969f35f9558701f52e5a56d119b6d13d54bf0a` with empty porcelain status. The prior snapshot was also clean at the stated revision. I checked each named repository using `git -C <TUPLE.json path> rev-parse HEAD` at entry and exit.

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

I read the filed Safety report, remediation plan, pinned Core, Query and Engine requirements, migration contract, change notification and watch guidance, and relevant provider and read cache paths. This was a read-only design review. No runtime tests or builds were run.

### Problem, requirement provenance, and scope

`AUTHORITY.md` records a researched Order By design, pagination by order key and page size, a seek to an existing record, and live execution that preserves server responsiveness. The current Core delegates matching to the provider and keeps ordering outside the condition tree. Engine enumerates candidates and captures class descriptors before cursor consumption, then evaluates conditions during iteration. The graph watch delegates work to a thread. That existing route separates work from the event loop while leaving candidate cost and worker termination as open qualification issues. Pinned Core `REQUIREMENTS.md` 439–463, Engine `query.h` 217–234 and 265–316, and Core Py `graph.py` 688–711.

A complete scan over an existing fixed read with `size + 1` retained keys can establish an exact initial page baseline. Existing change handles can deliver observed committed Versions, and `at(change.version)` pins the exact retained view. These routes support an initial test service with a bounded scan qualification. A compatible ordered index remains workload-dependent. The supplied evidence establishes no prerequisite for new journal formats, notification infrastructure, or production client integration. `CHANGE_NOTIFICATIONS_PROPOSAL.md` 91–103, Proposal 263–270 and 302–306, and Plan 37–49.

The future Core, Engine, Reference, Python provider and facade, conformance, and isolated service work corresponds to the requested outcome. The component contract reconciliation preserves ordinary listing semantics and makes ordered-index use conditional. The present authorization covers the two design documents and their review. Gyld remains reference-only. Runtime implementation, persisted index work, deployment, and production integration require separate authority.

## 1. Findings

### P2-2 — Client expiry can be reversed by an in-flight renewal from the expired generation

**Location.** Proposal 198–211 and Plan 167–181 and 198. Pinned `graph-queries-and-watches.md` 361–366 requires retirement and buffered-frame discard when the scope is no longer verifiable.

**Invariant and witness.** Once the client's verification lease expires, display must remain suppressed until fresh authorization and a fresh snapshot establish a valid generation. With a ten-second window, let the current client lease expire at t=10. At t=9 the client sends a renewal challenge for the same generation. The server verifies it and queues its reply at t=9.1. Revoke the viewer at t=9.2, with no authorization push channel and no database commits. The client hides its page at t=10. At t=10.5 the transport delivers the buffered reply. It belongs to an outstanding challenge, its challenge deadline is t=19, and the server can still consider the generation active. The text explicitly requires the client to hide on local expiry and the server to retire its generation. It does not make local expiry terminal for the client's outstanding challenges. A receiver can accept the delayed reply and restore its cached rows, or accept a buffered page of that same generation. The viewer regains display without a post-expiry authorization check.

**Correction.** Make local expiry retire the client generation and invalidate its outstanding challenges, buffered frames, and display checkpoint. A later valid authorization check must establish a fresh generation with an initial snapshot, even at the same data Version. Carry the transition into the G5 state machine and qualification case.

**Closure test.** Hold a verified renewal reply until after the current client lease expires but before that reply's own deadline. Keep the server's generation active and the Version unchanged. Deliver the reply and an old-generation page frame in both orders. Neither may restore display. Restore the grant and verify that a fresh authorization check and same-Version snapshot can restore it.

### P2-6 — Pre-subscription page work can bypass the live admission limits

**Location.** Proposal 213–227 and 293–300. Plan 37–42, 145–149, 167–169 and 197–206.

**Invariant and witness.** The documented seek-to-watch workflow must preserve foreground capacity during setup as well as steady-state refresh. The example obtains `saved_start` via `service.read_page` before entering `watch_page`. Consider a burst of authorized users opening that screen or seeking a new record. Each initial request can start a valid scan within its individual budget while the active-watch count and refresh queue remain empty. The proposal scopes aggregate caps to subscriptions and reserves foreground capacity alongside the refresh queue. It leaves a conforming implementation free to run all pre-subscription scans on that foreground capacity. Enough individually eligible scans can occupy its workers or contend for storage and native locks, delaying unrelated foreground reads and writes. The G5 steady-state watch saturation test can pass on the same implementation.

**Correction.** Apply an aggregate service admission limit to externally initiated exact pages, including the initial seek and client-driven resnapshot. Count them in a common limit with refreshes or give them a bounded pool with an explicit share of the same process, database, and viewer resource envelope. Keep capacity for baseline reads and writes and return a defined overload outcome before starting excess page work. The existing proposal's admission queue and provider budget are sufficient building blocks. No storage or provider architecture change is required for this correction.

**Closure test.** With zero active watches, burst more authorized, individually admissible anchor seeks than the service can run. Repeat while watch refreshes are saturated. Verify bounded active and queued work and retained bytes, an explicit excess-request outcome, and foreground latency within the activation profile. Admitted requests must yield exact pages or whole-page failures.

## 2. Invariant analysis

- **Capture and concurrent writes.** One capture for row restriction, anchor, matching, order, lookahead, and projection closes the inconsistent-page routes exercised in round one. Owning page entries can remain stable after later writes. A fixed walk still requires an available Version and the same query semantics.
- **Forward live updates.** A saved key remains a static boundary when the original record moves or disappears. A watch can coalesce observations and publish a forward replacement for the active generation. Skipping refresh still requires proof covering off-page candidates, lookahead, and projected values.
- **Authorization.** An exact captured row restriction prevents hidden records from affecting the returned membership, anchor, and `has_more`. Rank and boundary authorization must precede evaluation. Revocation and local verification expiry can occur independently of the data Version, so display acceptance needs a generation transition at both ends.
- **Work and recovery.** Sparse predicates can consume a large scan even for size one. Exactness requires comparing against all relevant candidates or proving there is no further match. Exhaustion must yield a refusal, and cancellation must retain the permit until native work stops. The revised cache and contested-drain cases put concrete conditions on live activation. The admission envelope must also cover the work that precedes subscription creation.

## 3. Risks and next action

Revise the lease transition and G5 admission requirements together for `main` in GyldanDB alpha. Both fixes fit the existing test-service design and do not add a production integration prerequisite. Keep the renewed-lease interleaving and zero-active-watch admission burst as explicit implementation witnesses.

I pre-commit to GO on a revision that resolves P2-2 and P2-6 as specified and introduces no new blocking defect.
