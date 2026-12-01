# Fixed-view row metadata reuse — Code-AXIS REVIEW

**Review object:** Fixed-view row metadata reuse at workspace `3066666adb78d1360ec8dc86f0196eac577c28e8`, with controlling DRAFT `dev-docs/FixedRowMetadataReuse-Plan.md` at blob `3183f8b8e035e990f25c01c3afa3be258d7fcdec`. Target `main`, GyldanDB alpha.

**Baseline:** Accepted fixed-view predecessors `d2b28b83283bddfc536f97dbc48a5e3f0300f228` in Python and `f2e3ef37d97d176c1f4afc6ce88191bf00ab8020` in Shared Py. Reviewed Python `4440b18f0931f8fd9d305df41a63ea77191000d4` and Shared Py `a52cb0b100e0ac05ea91a7f85c4fa56c183efad7`. Reference contracts came from Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7`, Engine `102cbf696398a18acac8a94033fef758d04ee88bb`, and Core `d8fe8089eb310d4759125515b5642659294b40f9`.

**Date:** 2026-12-01

**Axis:** Code, covering call graphs, provider contracts, compatibility, and failure handling. Independent, adversarial, read-only. The other axis runs in parallel. This report uses independent evidence and is filed verbatim by the lane owner.

**Verdict: GO** — one P3 coverage finding.

---

## 0. Evidence base

- Read `AGENTS.md`, `AGENTS_GWZ.md`, the review-loop skill, the controlling plan, and the accepted predecessor implementation, proposal, and verdict.
- Verified the root HEAD, lock blob `2e23ac5627f3383447bafe98060d71b9b17d4b79`, and each member HEAD against the lock at entry and exit. `gwz status` reported only branch summaries at entry, and `gwz status --porcelain` was empty at exit.
- Read the exact product diffs from the accepted predecessors. Traced typed `objects.py` lines 221–378, 547–703 and 849–879 and `query.py` lines 413–451. Reviewed Shared Py `core_provider.py` lines 73–144, 220–285, 453–459, 513–574 and 892–943, native `core_provider.h` lines 309–423, 565–668, 781–829 and 1372–1395, and `native/model_bridge.h` lines 187–230.
- Checked the Core cursor contract at `include/gyldan/core/cursor.h` lines 57–239, the Engine query provider and capture construction at `include/gyldan/engine/query.h` lines 270–524, and the Core Py interfaces for query metadata and cursors. Read the focused cases in `tests/test_fixed_read_scope.py` lines 263–318 and 441–700.
- This verdict is based on source inspection. Windows Release correctness and timing qualification are separate evidence.

## Problem, requirement provenance, and scope

The operator requested integration of both measured warm-read optimizations while preserving observed behavior, particularly lazy references, under the accepted fixed-view admission. The plan identifies repeated point descriptions and repeated scan metadata conversion as the remaining work after a warm read-index lookup. It reports scratch reductions of 79% for repeated points and 54% for 1,000-row scans. Those figures motivated the change and are distinct from integration qualification.

The two changes fit the authorized Python and Shared Py components. The point path records a successful ordinary lookup on the typed owner. Using the existing wrapper registry alone would admit wrappers encountered through scans or links before any point validation. The scan path uses the exact native metadata identity already available in the cursor. Interning only the converted Python graph would still copy and serialize the bundle at every native step. The existing provider route suffices for both changes. Core, Core Py and Engine supplied reference contracts for the review.

The product changes are confined to point and cursor reads, their in-process metadata, and focused tests. Write dispatch, public activation and storage formats are outside this checkpoint. The requested comparison of durable write timings remains part of independent qualification.

## 1. Findings

### [P3-1] Cursor conversion failure lacks a regression check for renegotiating shared metadata

Shared Py `src/gyldan_shared/core_provider.py` lines 909–933 and `native/core_provider.h` lines 593–610.

Shared Py owns the invariant that a compact row can use only a capture already converted and retained by the consuming iterator. The plausible fault sequence is a native step that retains its first capture and returns full metadata, followed by an exception from Python `_metadata` before `common` is assigned. The failing step has advanced the native cursor. A fresh iterator on the same `NativeQueryCursor` starts with `common = None` and must request another full row. The next successful conversion permits compact rows again.

The implementation follows this sequence on inspection. The tests exercise successful conversion, compact rows, iteration outside the admitting scope, and closure. They leave the failed conversion sequence uncovered. If a future change moves readiness to the cursor or acknowledges it before conversion, the next iterator could receive a compact row with no converted bundle and fail on a valid successor row.

Close the coverage gap with a three-row fixture and a one-shot conversion failure on the first full row. Retry through a fresh iterator on the same Shared Py cursor. Assert that the second row arrives with full metadata, the third arrives compact, and the surviving rows retain correct metadata and order. Target `main`, GyldanDB alpha.

## 2. Invariant analysis

- **Point provenance and errors.** The fast path requires an exact `str`, a valid proof for the typed owner, and a cached successful point result. The entry is written after provider description and successful `_wrap`, with canonical UUID equality and both migration checks. A query- or link-created wrapper can become the canonical result of a later validated point lookup. A miss, rejected ID, provider failure, or wrapping failure leaves no point entry. A hit runs the process and session checks. Pending views, migration vocabulary, copied contexts, and unsupported providers take the accepted fallback.
- **Per-row metadata.** The Engine cursor constructs one shared bundle and retains row-specific actual concept, schema availability and migration awareness. Core still validates the cursor step and each result before Shared Py considers compaction. Native compares metadata addresses while retaining the first owner, and sends a full row for a different capture. The mixed inherited test exercises child-to-parent ordering with distinct row identities and concept IDs under one shared bundle.
- **Ownership and lifecycle.** Native capture ownership is inside the same connection-managed payload as the cursor. The optional wire argument leaves the one-argument cursor operation on its full-row path. Typed query creation keeps the transaction poll and flush. Each step still passes through `_read_from_provider`, and `metadata(instance)` still checks the session. An escaped iterator retains its capture while synchronization and field reads use the currently active typed context.
- **Lazy references.** The reused graph holds concept and property descriptors. Typed wrapping binds the actual class and descriptors, and the existing field-read path resolves instance links. The inherited scan test checks that the first and second rows are initially the only wrapped instances, following the first link wraps its immediate target, and following the subsequent link wraps the endpoint.

## 3. Risks and next action

The conversion-failure gap is bounded to regression coverage. The pinned Engine supplies one native metadata object per cursor, so the distinct-capture fallback was checked by source inspection. Proceed to the combined verdict for this exact tuple with the independent Windows Release qualification evidence.
