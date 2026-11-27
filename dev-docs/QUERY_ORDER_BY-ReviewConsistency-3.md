# QUERY_ORDER_BY — Consistency review, round 3

**Date** 28 November 2026, Sydney  
**Axis** Independent, peer-blind Consistency re-verdict with Python Surface walkthrough  
**Target** `main` for GyldanDB alpha  
**Verdict** **GO** · P0 0 · P1 0 · P2 0 · P3 0

## Prior-finding closure

The dispositions below are design closures. The qualification cases are future implementation evidence.

| Finding | Disposition and retrace | Planned implementation evidence |
| --- | --- | --- |
| Round 2 P2-4 · Live-to-fixed continuation handoff | **Closed.** Every returned key carries its issuing version. An equivalent fixed query on the same owning handle accepts a live-issued key at that exact version. A different fixed version refuses it. A live query accepts the same key at an equal or forward compatible version and retains the original sort boundary. The test service selects fixed mode with `at_version` and defaults to live mode. Proposal 116–127 and 144–157, plan 105–117. | The Continuation handoff matrix repeats the original A/B witness on Reference, Native Shared and the test service. It also covers an older or incomparable live capture. Plan 216. |
| Round 2 P3-3 · ENG-69 metadata applicability | **Closed.** The checklist now scopes ENG-69 to ordinary listing and query cursor rows, including rows of derived concepts. A derived page entry follows the separate identity-and-key contract. Plan 51–70 and 88–97. | At G1, reconcile the Core and Engine requirements. The matrix checks owned class metadata for a derived cursor row and ID and key alone for a derived page entry. Plan 68–70 and 216. |
| Round 1 P2-1 · Transient migration changes a fixed page at the same version | **Remains closed.** Version handoff does not waive converter-free eligibility. A capture that cannot prove eligibility still refuses before invoking a converter, producing entries or issuing keys. Ordinary fixed queries retain their existing behavior. Proposal 128–143, plan 98–104. | Vary converter input at an unchanged version across fresh fixed handles, then repeat after materialization. Plan 215. |
| Round 1 P2-2 · Authorization occurs too late for exact selection | **Remains closed.** The admitted restriction still applies inside the capture before anchor, selection and lookahead. Fixed service reads additionally require current authorization for the requested historical view. Proposal 153–180, plan 115–128. | Verify A/C with false `has_more`, indistinguishable hidden and unknown anchors, and refusal of unsupported restrictions. Plan 218. |
| Round 1 P2-3 · Undefined page entries can expose live values alongside old keys | **Remains closed.** The new version binding adds provenance to the key. The entry still owns an ID and key, while service projections use the page capture and participate in replacement comparison. Proposal 103–127 and 182–195, plan 88–97. | Change sort and non-sort fields after capture, and check a projection-only replacement. Plan 214 and 217. |
| Round 1 P3-1 · Missing subscription lifecycle walkthrough | **Remains closed.** The service sketch still opens, reads and closes the watch, and reconnect uses the original boundary under a valid source registration and scope. A retired generation cannot restore display. Proposal 213–243. | Walk seek, watch, close and reconnect. Exercise late frames and a delayed renewal. Plan 217–219. |
| Round 1 P3-2 · Missing Engine and Query ordering reconciliation | **Remains closed.** The checklist preserves ordinary listing and predicate semantics, identifies the request and provider amendments, and keeps ordered index use conditional. Plan 51–71. | Compare Core, Query and Engine requirements at G1 and qualify exact scan pagination before any optional seek route. Plan 37–49 and 68–71. |

## Changed-range analysis

The two candidates changed by 69 insertions and 34 deletions against `51969f35f9558701f52e5a56d119b6d13d54bf0a`. I compared both with `git diff --no-index --no-ext-diff --unified=4` and read `remediation/QUERY_ORDER_BY-RemPlan-2.md`. `AUTHORITY.md`, `TUPLE.json`, the pinned reference tree and the original remediation plan matched the prior snapshot.

The revision defines which capture accepts a key, uses owning-handle UUID rather than live/fixed handle equality, and exposes the same handoff through the test-service request. It also specifies that quiet watch advances retain the previously delivered page and keys. An internal refresh at a newer version therefore does not silently change the issuing version associated with the page the client holds. The checklist now reconciles ENG-69. The two serving changes retire a client generation on lease expiry and apply a shared admission boundary to all external page jobs before expensive setup. These are explicit transitions within the same capture, token, lease and serving design.

## 0. Evidence base

The object is `candidate/dev-docs/QUERY_ORDER_BY_PROPOSAL.md` and `candidate/dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` in `C:/Users/gianni/AppData/Local/Temp/gyldan-order-by-review-fp7nw0s_` at `898992108b89337baedebd75ec9a0383977300d9`. The prior candidate is `C:/Users/gianni/AppData/Local/Temp/gyldan-order-by-review-ky2110_7` at `51969f35f9558701f52e5a56d119b6d13d54bf0a`.

At entry and exit, `git rev-parse HEAD` matched both snapshots and `git --no-optional-locks status --porcelain` returned no entries in either. I separately verified every named repository with `git -C <path> rev-parse HEAD` against `TUPLE.json`.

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

Evidence consists of read-only document and source inspection. No builds, runtime tests, edits or Git mutations were performed.

### Problem, requirement provenance, and scope

The user requested ordered pagination with a seek to a record, a continuation key and page size, and a live route that preserves foreground responsiveness. The authorized deliverables are the design, implementation plan and review. The captured Engine reader and ordinary Core `find` provide a feasible baseline for exact scan pages. The current worker-thread watch and Engine’s up-front candidate enumeration support the need for admission and execution limits at the serving gate. The remediation adds no persisted index, journal change or production Gyld dependency. `AUTHORITY.md` 3–7, `gyldan-python/src/gyldan/query.py` 372–395, `gyldan-engine/include/gyldan/engine/query.h` 265–316, `gyldan-core-py/src/gyldan_core/graph.py` 688–713.

## 1. Findings

No open findings. I found no new architectural or non-architectural root cause in the changed ranges.

## 2. Invariant analysis

- **Continuation handoff.** At V, A has key 10 and B has key 20. A size-one live page returns A and an exclusive key issued at V. At W, A moves to 30. The equivalent fixed query at V accepts the original key and returns B with false `has_more`. The fixed query at W refuses the V key. The live query at W accepts the original boundary at 10, returns B with true `has_more`, and can then return moved A. The version handoff therefore preserves a fixed walk and permits the movement the live semantics advertise. CORE-28 remains intact because key validation uses runtime database identity, the owning handle and the version rule rather than handle-object equality. Proposal 112–157, plan 105–117 and 216, Core requirements 317–325.
- **Service parity and quiet advances.** With a valid registration and scope, the same opaque continuation follows the fixed rule when sent with `at_version=V` and the live rule when `at_version` is omitted. Fixed mode requires current authorization for V. A quiet refresh preserves the delivered page and its keys, so `page.version` stays paired with the issuing version carried by those keys. A projection, boundary or continuation change still participates in replacement comparison. Proposal 144–157 and 182–195, plan 198–207.
- **Derived metadata.** The planned Core and ENG-69 amendments now describe the same boundary. Ordinary derived cursor rows retain their captured class metadata. Derived page entries expose the ID and key, with a separate fixed read available for field access. Plan 51–71 and 88–97, Engine requirements 416–433.
- **Serving transitions.** Once a local lease expires, a previously verified renewal and buffered frame cannot reopen the retired generation, even if the frame arrives before the expiry timer callback. Initial seeks and one-shot reads share the same finite admission envelope as resnapshots and refreshes. Excess work gets a busy outcome before provider setup, preserving the foreground capacity the user requested. Proposal 206–224 and 308, plan 176–197 and 219–221.

### Surface walkthrough — Python, no CLI

1. Build the query and its terms from `query(objects.get_class("Book"))`. Compose `where()` with `order_by()`. Missing values default to last, and an empty `order_by()` clears ordering.
2. Seek with `ordered.page(at_record=book_id, size=40)`. Use `start=page.start_key` for the inclusive position or `after=page.next_key` when `page.has_more`. To walk the original capture, retain `objects.at(page.version)`, rebuild the equivalent query and its terms on that handle, and pass the original `next_key`.
3. For a service read, use the same opaque key with `at_version=page.version` to continue at the issuing version. Omit `at_version` to continue live. Watch with the saved start key in the async context, consume the initial snapshot and replacements, then exit to retire the generation. Reconnect with the same boundary while its registration and scope remain valid.

## 3. Risks and next action

This **GO** covers the Consistency of the sealed design and implementation plan. The runtime witnesses remain due at the named gates, including continuation parity across both providers and the test service, lease expiry before timer delivery, and saturation by first-page jobs while normal reads and writes continue. Live activation depends on those results and the measured serving profile.
