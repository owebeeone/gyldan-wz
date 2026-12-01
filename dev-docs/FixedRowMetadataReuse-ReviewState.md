# Fixed-view row metadata reuse — State-AXIS REVIEW

**Review object** — Fixed-view row metadata reuse, targeting `main`, GyldanDB alpha. DRAFT plan `dev-docs/FixedRowMetadataReuse-Plan.md` at workspace `3066666adb78d1360ec8dc86f0196eac577c28e8`, lock blob `2e23ac5627f3383447bafe98060d71b9b17d4b79`.

**Baseline** — Accepted fixed-view implementation at Python `d2b28b83283bddfc536f97dbc48a5e3f0300f228` and Shared Py `f2e3ef37d97d176c1f4afc6ce88191bf00ab8020`. Reviewed Python `4440b18f0931f8fd9d305df41a63ea77191000d4` and Shared Py `a52cb0b100e0ac05ea91a7f85c4fa56c183efad7`. Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7` and Engine `102cbf696398a18cac8a94033fef758d04ee88bb` were unchanged.

**Date** — 2026-12-01.

**Axis** — Durable-state semantics, snapshot and resource ownership, close and callback races, and recovery legality. Independent, adversarial, read-only. The other axis runs in parallel. This report relies on independent evidence and is filed verbatim by the lane owner.

**Verdict: GO** — Zero findings.

---

## 0. Evidence base

- `gwz status` showed a clean workspace at entry and exit. `git rev-parse` matched the root commit and lock blob on both checks. All 32 materialized member heads matched the lock at both checks.
- Read the lane instructions and review-loop skill. Read the DRAFT plan, accepted predecessor implementation and verdict, and predecessor proposal. Used `git show` for the controlling revision and `git diff` over both product commit ranges. Inspected source in the verified clean tree.
- Traced typed admission, context, wrapping and field access in `gyldan-python/src/gyldan/objects.py:39–68, 221–378, 599–703` and query creation and iteration in `gyldan-python/src/gyldan/query.py:413–447`.
- Traced provider admission, PID and session checks, and cursor conversion in `gyldan-shared-py/src/gyldan_shared/core_provider.py:129–144, 220–285, 453–459, 513–515, 892–943` and `gyldan-shared-py/src/gyldan_shared/provider.py:103–113, 173–184`. Traced native capture, advance, pinning, and retirement in `gyldan-shared-py/native/core_provider.h:309–422, 565–670, 781–829, 1288–1321, 1372–1395`, `native/model_bridge.h:127–230`, and `native/module.cpp:621–720, 1109–1121`.
- Cross-checked the Core Py metadata and cursor interfaces, Core `include/gyldan/core/cursor.h:57–239`, Engine `include/gyldan/engine/query.h:295–341, 452–524` and `include/gyldan/engine/database.h:767–791, 1653–1683, 2672–2676, 2935–2951, 3341–3353`, and the Shared session retention rules in `include/gyldan/shared/session.h:64–85`. Reviewed focused assertions in `gyldan-shared-py/tests/test_fixed_read_scope.py:75–175, 263–418, 441–669`. This review ran no builds, tests, or timings. The reported three focused Release passes and the independently running full qualification are separate evidence.

## Problem, requirement provenance, and scope

The operator authorized integrating both prototype optimizations while preserving observed behavior, particularly lazy reference traversal, and retaining existing fixed-view admission. The DRAFT records the observed warm cost in repeated point metadata and scan metadata conversion after indexed access was already warm. The accepted predecessor demonstrated a supported fixed-view scope with a short native admission lease, exact owner and context checks, and established ordinary-read fallbacks.

For point reuse, the candidate records provenance separately from the general wrapper registry. Reusing the registry alone would let a query or reference traversal certify an ordinary point lookup it never performed. For scan reuse, the candidate uses exact capture identity within the existing cursor. Core and Engine already supply the checked cursor and immutable metadata needed by that route. The optimization requires no new provider contract, storage infrastructure, or release prerequisite.

The two product diffs are confined to authorized Python and Shared Py changes. Engine, Core, Core Py, and Shared serve as reference dependencies. The changes leave public activation deferred and introduce no write-path work. The write timing and LMDB comparisons are outstanding independent qualification evidence for this review.

## 2. Invariant analysis

- **Exact point provenance and lifecycle.** A lookup must reach ordinary `describe_instance` and succeed in `_wrap` before it can seed reuse. Subsequent hits require an exact `str` key and the active proof for the same typed owner and backend. Ordinary UUID validation and errors still apply to uncached, malformed, and missing keys. An alias, copied context, retired entry, or migration callback cannot take the point fast path. Every hit checks the process before the connection mutex check. Closing the originating live handle does not change the pinned fixed view, and Engine rejects an independent close of a fixed handle. A new fixed view after publication has a separate typed registry.
- **Cursor capture and context.** Engine attaches one owned, guarded metadata object to its rows. Native compares addresses while retaining the first owner and sends a full row whenever it cannot establish that Python has the common capture. Per-row UUID, concrete concept, availability, and migration state still cross the bridge. Each typed query iteration creates a new native cursor. An iterator that escapes its scope retains its original cursor metadata while each step still chooses typed synchronization under the current context. Scalar and reference-field reads keep their existing paths, including lazy wrapping of the immediate target.
- **Advance, close, and retained resources.** The native helper takes a strong value copy of the cursor state under the connection mutex. The advance flag lives inside that pinned state and rejects recursive native advance while a callback has parked the first call. If close retires the payload while parked, the in-flight copy keeps the state and guard alive through unwind. Close removes storage under the mutex before retiring registered resources. Normal typed iteration retains its post-step process and session checks, including at EOF. Compact rows carry copied data across the unlocked Python conversion, and retained Python metadata holds value objects rather than the native cursor pin.
- **Fallback and restart legality.** Native admission declines pending revisions, transactions, and migration vocabulary. The typed guard declines migration callback contexts and leaves live queries and the pre-query transaction poll in place. The candidate adds process-local caches only. It does not stage data, add a persistent state, move publication, or change the ordering of journal, segment, or filesystem operations. There is no new durable write boundary between which a kill could create a different recovery state.

## 3. Risks and next action

The ownership and close interleavings above were assessed by source inspection. The focused tests cover close after a returned row and concurrent close during admission. The current Engine always emits one metadata owner per cursor, so those tests cannot exercise a transition between distinct legal metadata owners through the current provider. The full suites and Windows Release read, LMDB, and durable-write measurements remain independent of this State verdict. Record it against the verified tuple and merge it with the independent review and qualification evidence.
