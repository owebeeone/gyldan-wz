# QUERY_ORDER_BY — Safety review, round 3

**Date** — 28 November 2026, Sydney  
**Axis** — Safety, independent and peer-blind  
**Verdict** — GO  
**Open findings** — 0 P0, 0 P1, 0 P2, 0 P3  
**Target** — `main` for GyldanDB alpha

**Object** — `candidate/dev-docs/QUERY_ORDER_BY_PROPOSAL.md` and `candidate/dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` at isolated snapshot `898992108b89337baedebd75ec9a0383977300d9`. The proposal and `AUTHORITY.md` at that revision govern this review. The prior sealed snapshot is `51969f35f9558701f52e5a56d119b6d13d54bf0a`. The workspace baseline is `a2fabe7fa05d621102798e1f07f922333ae1fdfc`.

## Prior-finding closure

I retraced the two open Safety findings against the corrected design and checked that the earlier closures still hold. The implementation cases below remain future gate evidence.

| Finding | Disposition | Retrace against the sealed revision |
| --- | --- | --- |
| P2-2 — A late renewal can revive an expired client generation | Closed in design | Let the current client lease expire at t=10. Issue a renewal challenge at t=9, verify it at t=9.1, revoke the grant at t=9.2, and hold the reply until t=10.5. The server can still consider the generation active and the reply's challenge can remain valid until t=19. If the timer callback has run, the client has already retired the generation and cleared its checkpoint, challenges, and frames. If the timer is delayed, the first received message enforces expiry before it can extend the lease or display a page. Both delivery orders therefore reject the old reply and page. A fresh authorization check and an initial snapshot in a new generation can restore display at the same data Version. Proposal 206–224 and Plan 185–193 and 219. |
| P2-6 — Initial seeks can bypass live admission limits | Closed in design | With zero active watches, a burst of individually eligible `read_page(at_record=...)` calls must pass the same finite service admission boundary as active refreshes. Excess work gets busy before anchor lookup, capture setup, or other provider work. The cap continues to apply when the burst overlaps refreshes or resnapshots. Ordinary foreground reads and writes retain reserved capacity. Proposal 234–240 and 305–313 and Plan 176–181 and 220. |
| P2-1 — Transient migration makes fixed pages unstable | Prior closure stands | A live-issued key can enter a fixed walk at its issuing Version. The provider must still prove the full page domain can be evaluated without a fresh converter invocation. Varying a converter's inputs across two handles at the same Version therefore cannot change an accepted continuation. Proposal 119–143 and Plan 98–104 and 215–216. |
| P2-3 — Opaque tokens disclose private rank | Prior closure stands | The external service must authorize observable rank and boundary behavior before execution. Historical continuation additionally requires current permission to read the selected Version. Proposal 153–157 and 170–180 and Plan 114–127 and 218. |
| P2-4 — Copied databases alias continuation identity | Prior closure stands | Checking the owning handle UUID for live-to-fixed handoff operates inside verified runtime database identity or the registered open-source namespace. Matching stored UUIDs and Versions in another copy cannot establish that identity. Proposal 144–157 and Plan 105–117 and 215–216. |
| P2-5 — Shared cache retains bytes after jobs complete | Prior closure stands | The common admission cap includes retained bytes. Qualification still measures owner-level cache and other provider resources after jobs stop, under the actual serving configuration. Proposal 308–310 and Plan 162–166 and 221–229. |
| P3-1 — A stalled storage wait can defeat drain | Prior closure stands | The plan still requires contested drain with queued work and blocked delivery, a declared deadline, and permits held until work stops. An unresolved stall disqualifies the serving path. Plan 42 and 221–229. |

## Changed-range analysis

I compared both candidate files with their round-two versions using `git diff --no-index`. The patch adds permanent client-side generation retirement on expiry, including receipt-time deadline enforcement, and brings pre-subscription requests into the existing page-work admission envelope. It adds qualification cases for both interleavings.

The patch also gives every returned key an issuing Version and defines the same-Version handoff from a live request to a fixed continuation, including the external `at_version` route. Quiet live advances preserve the prior delivered page and ignore token re-encoding and new issuing Versions when comparing content. The plan reconciles Engine class metadata requirements with derived cursor rows and identity-and-key page entries. The changes fit the existing capture, token, lease, and scheduling design. I found no new root cause, architectural or otherwise.

## 0. Evidence base

I checked both isolated snapshots at entry and exit using `git rev-parse HEAD` and `git --no-optional-locks status --porcelain`. Both stayed at the stated commits with empty porcelain status. The two snapshots have identical `TUPLE.json` contents. I verified each live repository HEAD against that tuple at both points using `git -C <TUPLE.json path> rev-parse HEAD`.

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

I used `AUTHORITY.md`, `remediation/QUERY_ORDER_BY-RemPlan-2.md`, the earlier Safety reports, and the pinned watch, notification, migration, provider, identity, and read-index evidence. This was read-only inspection. No builds or runtime tests were run.

### Problem, requirement provenance, and scope

The user requested ordered queries, pagination by order key and page size, a seek to a record, and live execution that preserves server responsiveness. The pinned Engine enumerates candidates and constructs schema metadata at cursor setup, then evaluates predicates in the cursor. Existing graph watches move evaluation to a worker thread, which provides scheduling separation but leaves the cost and termination of native work to qualification. Pinned Engine `query.h` 217–234 and 265–316, Core Py `graph.py` 688–711, and `AUTHORITY.md`.

A complete scan on an existing fixed read with a `size + 1` key buffer can establish the exact page baseline. Current change observations and `at(change.version)` supply a route to observe committed Versions and pin retained captures. These routes can support the isolated service experiment subject to admission and measured qualification. The index stays conditional on the first admitted workload. Nothing in this revision makes a journal change, new notification infrastructure, or production integration a prerequisite. Pinned `CHANGE_NOTIFICATIONS_PROPOSAL.md` 95–103 and Plan 20–25 and 35–49.

The authorized deliverables at this gate are the two design documents and their review. The revised service lifecycle and resource rules describe the future test service. Gyld client code remains reference-only, and later runtime work remains subject to its gates and authorization.

## 1. Findings

No open Safety findings.

## 2. Invariant analysis

- **Capture and continuation.** A size-one live page at V can return A and a key that continues at fixed V to B once, even if a later commit moves A behind B. Fixed W refuses the V-issued key. Live W may reuse the original boundary when its ancestry and semantics are compatible. Quiet advances leave the delivered Version and keys paired.
- **Authorization.** An expired client generation cannot recover by accepting a message verified before expiry. Current historical authorization is checked separately before use of a fixed continuation. Source retirement and effective scope checks still apply to both modes.
- **Admission and cancellation.** The decision to admit external page work precedes expensive provider setup, even for a first request with no registered watch. Work admitted within the aggregate cap still has to qualify for bounded scan or seek execution. Permits remain owned until work stops.
- **Drain and retained resources.** Memory left in the database owner and a blocked transport or storage call remain part of the activation proof. The current design can refuse any serving path that fails those bounds.

## 3. Risks and next action

The Safety verdict accepts the sealed design for `main` in GyldanDB alpha. Provider parity, authorization timing, mixed setup and refresh load, retained memory, and contested drain still require the implementation evidence specified by the plan before live activation.
