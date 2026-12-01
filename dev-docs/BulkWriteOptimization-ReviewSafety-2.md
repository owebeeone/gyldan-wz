# Bulk-write optimization plan — Safety re-review 2

**Review object:** Revised DRAFT `dev-docs/BulkWriteOptimization-Plan.md` at workspace commit `28ee8f6c5fa559c04bd2081688f5d75731d290e2`, plan blob `ea6ca15ca655b6d272619d1bdfd822725e539bd0`. Target `main`, GyldanDB alpha.

**Baseline:** `E:/projects/limbo/gyldan-fixed-view-impl`, lock blob `ec791e3fdc71fbaf8aeb71c3e9a5286fcec2f660`. All 32 member HEADs matched the lock at both review boundaries. The write-path members remained Engine `102cbf696398a18cac8a94033fef758d04ee88bb`, Shared `6ff1d14613813fbbe343e5dd6574c6b565493458`, Shared Py `a52cb0b100e0ac05ea91a7f85c4fa56c183efad7`, and Python `4440b18f0931f8fd9d305df41a63ea77191000d4`. 

**Date:** 2026-12-01

**Axis:** Safety of typed staging, publication, and recovery. Focused, read-only re-review by the originating Safety reviewer.

**Verdict: GO** — Both prior Safety findings are closed at the plan gate. No new findings.

## 0. Evidence base

Read the committed plan and `BulkWriteOptimization-RemPlan.md` using `git show HEAD:`. Compared the revised plan with the first-reviewed plan using `git diff b8b96ae HEAD -- dev-docs/BulkWriteOptimization-Plan.md`. Rechecked the workspace rules, release policy, baseline probe logs, and the member source ranges cited below. Verified the root and both blobs using `git rev-parse`, all member revisions using `git -C <member> rev-parse HEAD`, and clean workspace state using `gwz status` at both boundaries. This re-review exercised the original counterexamples by source trace. Implementation, builds, and runtime tests remain pending.

## Problem, requirement provenance, and scope

The operator requested three optimizations for 1,000 typed inserts in one durable transaction, with the same typed results, durable outcomes, history, and journal format. The independent probes measured 9,998 repeated intern resolutions avoided, retained all 1,000 native creates while reducing repeated typed metadata work, and reduced per-commit history puts from 3,000 to 17. That evidence supports local changes in the Shared writer, Python and Shared Py staging, and Engine derived history. The operator authorized implementation after both plan reviewers give GO.

Existing Core and Core Py contracts supply the builder semantics. Current Shared and Mapped contracts supply the recovery and allocation bounds. The plan's choice to read admitted row-wise and packed publications through the existing Engine metadata path is a bounded way to preserve catalog behavior. The alpha policy permits derived-format changes. This plan adopts mixed history readers for admitted publications and retains the existing journal rebuild path. Fixing typed fallback uses the existing UUID and point lookup. Neither remedy depends on new public APIs, a journal conversion, larger segments, or further benchmark work.

## 1. Prior finding closure

| Finding | Original counterexample re-traced | Revised requirement and closure |
| --- | --- | --- |
| **P2-1 — Old derived history could enter an unreadable working set** | Shared can accept a working set at its represented journal tail before the later Engine adoption step (`native_open.h` lines 995–1003 and 1929–1938). Engine visits retained descriptors during adoption and defers list reads to the pinned publication (`database.h` lines 319–331, 363–375, 190–208, and 3429–3446). A decoder switched globally to packed rows would fail at adoption or on a later historical read of an old publication. | **Closed.** Plan line 33 requires Engine to decode each admitted retained publication in its own format, including row-wise history in a lineage that later receives packed history. Line 37 requires normal open of a real old-build catalog with ordered creations and keyed touches, addition of a packed commit, reopen, both historical reads, indexed reads, and rebuild using the same journal bytes. This exercises the formerly permitted failure sequence through the existing admission and lazy-read paths. |
| **P2-2 — Missing typed proof could repeat an already successful create** | Shared Py's native create returns UUID A before the separate point metadata lookup (`native/core_provider.h` lines 1140–1155 and 1403–1407). The ordinary Python path wraps A and registers it for rollback (`objects.py` lines 440–452 and 1229–1238). Restarting from the builder after losing optional proof could stage UUID B. Treating the miss as a builder refusal could leave A staged behind a failed call. | **Closed.** Plan lines 27–29 distinguish the stages. Before mutation, the ordinary create may run. After successful native create, an optional proof miss carries the returned UUID into ordinary point lookup and registers the wrapper once. Existing errors and transaction handling still govern genuine failures. The required injected miss checks canonical identity, exactly one committed creation, and wrapper invalidation on rollback. |

## 2. Changed-range analysis

- **Writer replacement, lines 21–23.** The ordinary checked lookup is limited to a usable writer. A replay mismatch or terminal error abandons the candidate and closes the writer through the existing failure path. This preserves the check in `native_store.h` lines 346–377 and adds a regression case with a logged write carrying the original ID. The supported capacity-preparation retry remains part of the existing replay path.
- **Typed staging, lines 27–29.** The new continuation for a returned UUID preserves native validation, ordinary errors, and the existing wrapper authority. The plan also retains the provider proof requirement and alias, callback, collection, and migration-aware checks. The post-create continuation does not weaken the proof needed to reuse a resolved schema.
- **Packed history, lines 33–37.** Per-publication decoding is consistent with `UnitMetadata::history_metadata` reading the descriptor from the publication's own pinned storage. The revision retains malformed-block checks, native selector limits, bootstrap and incomplete-list behavior, and lazy hydration. The additional mixed-lineage test exercises the failure surface without requiring a change to Mapped admission or the journal wire format.
- **Evidence and qualification, lines 9, 17, and 41–45.** The document distinguishes retry measurements from the typed probe's configured capacity and labels the compounded estimate as unmeasured. Functional qualification still covers ordinary typed calls, reopen, history, indexes, abort, retry, and replay, followed by settled Code and State review. Removing combined timing from the gate leaves those safety tests in place.

## 3. Risks and next action

The actual mixed-format decoder, proof admission, and injected-failure tests still require implementation qualification. The originating counterexamples are explicit required cases in the revised plan. File this GO against the exact tuple and proceed to implementation once both axes have reported GO.
