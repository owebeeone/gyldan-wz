# LENS_ACTIVE_QUERY_DOCS — SAFETY-AXIS REVIEW

**Review object** `19dede975ec4cd904f88fdf3c2fb7cf69fbcfdeb`, graph and watch sections in `candidate/` against `baseline/`  
**Baseline** `gyldan` `572a862a408fecc6d9dc3f708e0c76089a5c5eef`, `gyldan-docs` `d2600a35b092eb0a0453dcaa731738bdd30ed861`, with the runtime and client revisions in `TUPLE.json`  
**Date** 25 November 2026, Sydney  
**Axis** Safety  
**Target** `main`, alpha  
**Verdict** NO-GO. 0 P0, 0 P1, 3 P2, 1 P3.

## 0. Evidence base

The isolated snapshot was clean at the stated commit before and after review. All nine repository HEADs matched `TUPLE.json` at both checks. I inspected the candidate sections, `DRAFT.md`, the workspace instructions, the committed Core and Native Shared code, and the Gyld UI and database copies pinned in the snapshot. I also inspected the native graph bridge and cancellation test at their pinned repository revisions.

This was a read-only source review. The 42 Native Shared passes, guide executions, and site checks are author-reported evidence in `candidate/gyldan-docs/VALIDATION.md:67–93`. I did not independently execute the examples, test suite, or site builds.

### Problem, requirement provenance, and scope

The user requested runnable examples, graph and watch corner cases, and coverage of how Gyld uses active queries. The baseline guide showed a live update and described resume in prose. It gave readers no complete procedure for retaining applied rows, resuming from a checkpoint, or handling an unfamiliar patch base. The candidate addresses these gaps using the installed Python APIs. The existing APIs also provide a route for documenting a startup-safe consumer through directly observed versions and exact reads, which the guide already demonstrates separately.

Graph guide, reference, discovery, and validation edits in `gyldan` and `gyldan-docs` are authorized. The candidate adds no dependency or infrastructure change as a prerequisite, and its reference-only use of provider and Gyld client code is within scope. The defects below can be corrected in the documentation and examples. Runtime corrections and application changes remain outside this review.

## 1. Findings

### P2-1 — A delayed startup notification can move the persisted checkpoint backward

**Location** `candidate/gyldan/docs/graph-queries-and-watches.md:131–166, 182–217, 228–237` and the corresponding patch advice at `:262`. The separate site repeats the rebase advice in `candidate/gyldan-docs/docs/reference/active-queries.md:15–22`.

**Invariant** Within one subscription scope, applied rows and their version move forward together. Matching the patch base alone cannot establish this.

**Reproduction** Open the change handle at V0. Commit V1 and let the monitor observe it without consuming it. Commit V2 with a selected title change and start or resume the watch before the monitor observes V2. The separate live reader can snapshot or catch up to V2. The next monitor read supplies V1. The Python iterator forwards that version to `advance` without comparing it against the tracked version. The documented native path falls back to full evaluation when advancing to an earlier view. A resulting V2→V1 patch has exactly the base that `apply_watch_delta` expects, so the example can apply and save V1. An implementation that refuses the backward advance instead terminates the watch, for which the example also has no recovery. The monitor and watch paths are visible in `reference/gyldan-core-py/src/gyldan_core/changes.py:128–156` and `reference/gyldan-core-py/src/gyldan_core/graph.py:688–742`. The native fallback is described in `reference/gyldan-wz/dev-docs/LENS_QUERY_DESIGN.md:182–205`.

**Impact** The consumer can render stale rows and record them as its latest applied checkpoint. The runnable example can consume the wrong patch in its one-shot assertions. An unfamiliar-base rebase can also regress the cache when its destination is older than the applied checkpoint.

**Required correction** Compare complete ordered versions before applying or rebasing. Treat equal destinations as duplicates, discard backwards notifications within the same ancestry, and require a fresh snapshot for incompatible ancestry or unusable history. Demonstrate recovery if the iterator refuses an advance, or use the direct change handle and exact reads to anchor startup and processing to observed versions.

**Closure check** Arrange V1 in the monitor and V2 in the live reader at startup and at resume. Deliver V1 after V2 was saved, followed by an unrelated commit and a selected V3 change. Check that displayed rows and the checkpoint never regress, and that V3 is applied or recovered through a fresh snapshot.

### P2-2 — Direct read cancellation is documented as an unconditional no-consume guarantee

**Location** `candidate/gyldan/docs/graph-queries-and-watches.md:295–299` and `candidate/gyldan/docs/python-reference.md:171–178`.

**Invariant** A consumer that cancels a read needs to know whether it can safely reuse that change handle to receive a result it never applied.

**Reproduction** Start a pending async `read()` at V0. Let the monitor wake its `_settle` callback for V1. `_settle` calls `_take`, which advances `_position` to V1, and then resolves the future. Schedule cancellation after `_settle` runs and before the awaiting task resumes. The task receives `CancelledError` without a `Change`. The next read can wait indefinitely for V2 even though the consumer has never seen V1. The position update is at `reference/gyldan-core-py/src/gyldan_core/changes.py:147–156`, future settlement at `:167–181`, and cancellation cleanup at `:218–244`. The pinned `gyldan-test-py/tests/test_change_handles.py:120–139` cancellation test cancels before publishing the next version, which leaves the settlement race untested.

**Impact** A refresh or cancelled wait can leave a UI stale through an idle period if the consumer reuses the handle expecting the discarded notification to remain available.

**Required correction** Qualify the guarantee to cancellation before settlement. Explain that cancellation racing delivery can leave the position advanced and show recovery from the last applied checkpoint or a fresh exact snapshot. Keep the existing guidance to close a cancelled query iterator.

**Closure check** Queue cancellation immediately after settlement and ahead of the awaiting task’s continuation. Verify that the documented recovery obtains V1 without requiring another commit.

### P2-3 — Checkpoint reuse and stale display lack an authorization invalidation rule

**Location** `candidate/gyldan/docs/graph-queries-and-watches.md:106–111, 228–237, 258–270` and `candidate/gyldan-docs/docs/reference/active-queries.md:15–22`.

**Invariant** Only rows authorized for the current viewer and selection may be displayed, replayed, or used as the base of a rebase. A complete data version orders database views but does not encode viewer authorization.

**Reproduction** A viewer receives rows and provenance, then switches authority or loses access while disconnected. The database UUID, resolved handle, query, and parameters can stay the same. The guide keys checkpoints by those values, recommends refreshing authorization before retrying, and permits keeping the prior view visible while reconnecting if it is marked stale. A consumer following those rules can still render the previous rows after an authorization refusal or reuse them when entitlement changes without a data commit. In the pinned Gyld client, active scope also tracks authority, desktop and selection revision. It aborts retired scope, guards each parsed frame, and drops the displayed items on a terminal refusal. See `reference/gyld-gyldan-ui/src/live-connection.tsx:155–184, 449–474` and `reference/gyld-gyldan-ui/src/concept-watch.ts:17–41, 74–104`.

**Impact** Previously authorized rows or provenance can remain visible to a viewer who is no longer entitled to see them. A stale indicator does not revoke access.

**Required correction** Make checkpoint reuse conditional on the same verified authority and effective visibility scope. Limit retained stale display to transient failures for a still-valid scope. On authorization loss or scope refusal, hide the prior view, invalidate its checkpoint for the replacement scope, and discard buffered frames using the old subscription identity even when their data versions match.

**Closure check** Buffer a delta and provenance frame, then switch viewer or revoke access without changing the database version. Check that the prior rows are hidden, both frames are discarded, and the replacement scope starts from an authorized snapshot. Contrast with a transient disconnect under the same valid scope, where marked stale rows can remain visible.

### P3-1 — The Native Shared watch example’s prerequisite was not qualified by the cited Windows run

**Location** `candidate/gyldan/docs/graph-queries-and-watches.md:98–111` and `candidate/gyldan-docs/VALIDATION.md:69–86`.

**Invariant** A reader following the example needs a supported way to reach the starting database, and qualification needs to identify which prerequisite it exercised.

**Reproduction** Follow the guide on a Windows alpha build that can open existing catalogs but refuses fresh creation. The linked `concepts.py` calls `Catalog.create("library")` before any watch code runs. The recorded Windows run used a catalog seeded by the native fixture, which deliberately bypasses `Catalog.create` and is not a replacement for its durability guarantees. See `reference/gyldan/docs/concepts-and-objects.md:7–10, 33–38`, `reference/gyldan-shared-py/tests/conftest.py:75–81, 159–165`, and `candidate/gyldan-docs/docs/reference/python.md:144–156`.

**Impact** The reader can be blocked at setup despite having a working watch provider, and the Windows watch qualification does not reproduce that route from a fresh directory.

**Required correction** State that the linked setup requires working native creation on the chosen filesystem. Identify the existing `library` database and schema needed by the example and preserve the distinction between the seeded verification and fresh creation.

**Closure check** Qualify the documented setup on a creation-capable build or explicitly demonstrate the existing-catalog route from its stated preconditions.

## 2. Invariant analysis

- **Empty results and forward coalescing.** A fresh snapshot uses `from_version=None`, and the helper clears prior rows even when it has no additions. A resumed watch can legitimately remain silent. For a strictly forward and compatible destination, recomputing from the applied checkpoint accounts for notification coalescing and filtered-out empty deltas.
- **Ownership and identity.** The example uses separate reader and writer sessions and closes the reader through its database session. This matches the native read-only lifetime. The reference correctly requires the same resolved handle. `watch_selection` itself assumes the pairing, so the complete database and handle scope is a consumer precondition.
- **Gyld framing.** The Concepts projection sends ordered layer coordinates as its data version and retains the last emitted base across skipped ticks. The browser checks that base, validates `selectionRevision`, rejects frames after scope retirement, and applies provenance only to the current data version. Refresh and reconnect establish a fresh stream and snapshot in the pinned app. The Concepts plugin uses the ordinary list when the mount does not advertise the watch capability. The saved-lens runner reuses tracker state only when ancestry and direction allow it. These are application behaviors.
- **Cleanup and recovery.** The guide correctly uses `aclosing` for the async iterator and avoids `CoreHandle.close()` on the read-only reader. Its warning against using a coalescing change handle for once-per-commit work is supported. Closing or cancelling the consumer does not substitute for a checkpoint tied to an applied result.

## 3. Risks and next action

Revise the guide, reference, and discovery summaries on `main` for alpha. Keep the provider’s startup ordering and cancellation limitations visible through consumer recovery guidance. The findings require no compatibility shim, runtime edit, or Gyld client change. Repeat qualification with the specified interleavings and report which database setup route was actually exercised.

I pre-commit to GO on a revision that resolves P2-1, P2-2, and P2-3 as specified without introducing a new blocker.
