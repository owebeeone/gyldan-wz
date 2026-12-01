# Bulk-write optimization implementation — State-AXIS REVIEW

**Review object:** Settled DRAFT `dev-docs/BulkWriteOptimization-Implementation.md` at workspace commit `9dc93b5495e83d746e62c8200f403583591c3fb6`, document blob `df49a91ccea95fe895c92483650ff1bc83326bc6`, and lock blob `a7dcb23ccc67ceb1e4e87aaa60c7c7eac6bdd6d9`. Target `main`, GyldanDB alpha.

**Baseline:** Member diffs were read against the revisions below. Root documents were read from committed Git objects. Member sources were read from the pinned checkouts.

| Member | Baseline | Reviewed HEAD |
| --- | --- | --- |
| Shared | `6ff1d14613813fbbe343e5dd6574c6b565493458` | `a8662ee1e109db0df357d46d43c0fc5292a6fb37` |
| Engine | `102cbf696398a18cac8a94033fef758d04ee88bb` | `a2331d524f44d75de48f0e396691bd3def8b1f01` |
| Shared Py | `a52cb0b100e0ac05ea91a7f85c4fa56c183efad7` | `3e1e33d8da99816a6c851ca3f69e8bbe42c519e2` |
| Python | `4440b18f0931f8fd9d305df41a63ea77191000d4` | `4ebb6d43161f3cd5ebfebde7e57be925d6c0fbe4` |
| Core | Reference | `d8fe8089eb310d4759125515b5642659294b40f9` |
| Core Py | Reference | `cffa41030d0f0f8b4ba768d108f9213d091744c7` |
| Mapped | Reference | `39be3d155f3758ea078d9e4f1976df09742f609a` |

**Date:** 2026-12-01

**Axis:** Durable state, retry, publication, transaction failure, and recovery. Independent, adversarial, and read-only. The parallel axis did not inform this report. Filed verbatim by the lane owner.

**Verdict: GO** — No P0–P3 findings.

---

## 0. Evidence base

- Ran `gwz status` and checked the root, lock, implementation document, and named member HEADs at entry and exit in `E:/projects/limbo/gyldan-fixed-view-impl`. Both status results showed the expected branches and no changes. At exit, all 32 materialized member HEADs matched the committed lock. The plan blob `ea6ca15ca655b6d272619d1bdfd822725e539bd0` matches the plan accepted at `28ee8f6c5fa559c04bd2081688f5d75731d290e2`.
- Read `AGENTS.md`, `AGENTS_GWZ.md`, `review-loop/SKILL.md`, the committed plan, plan verdict, remediation, prior plan reviews, and implementation checkpoint. The checkout has no `dev-docs/CurrentProgramCheckpoint.md`.
- Read the four member diffs. Traced Shared `include/gyldan/shared/native_store.h:193–428,493–619` and `tests/native_store_test.cpp:371–544`, Engine `include/gyldan/engine/storage.h:415–568` and `unit_metadata.h:106–330,354–444,547–747`, and Engine `tests/unit_metadata_test.cpp:246–345,470–600,668–705`. Checked the generation publication order in Generations `include/gyldan/generations/writer.h:225–315` and the key-part decoder in Key Encoding `include/gyldan/key_encoding/reader.h:16–71`.
- Traced typed admission and completion in Python `src/gyldan/objects.py:281–380,401–519,1241–1309`, Shared Py `native/core_provider.h:347–400,751–759,827–963,1080–1087,1274–1329`, `native/model_bridge.h:127–134`, `src/gyldan_shared/core_provider.py:247–270,539–560,894–927`, and `tests/test_typed_create_reuse.py:53–259`. Checked Engine `include/gyldan/engine/database.h:2150–2161,2230–2262,2617–2648,2947–2963,3204–3212` and `include/gyldan/engine/transaction.h:608–680`.
- Checked the commit, hydration, read-index, and replay paths in Engine `include/gyldan/engine/database.h:166–209,311–405,567–585,1468–1503,3428–3446,4883–4935`. Read the retained Release qualification script and logs in `C:/Users/gianni/scratch/bulk-write-implementation`. They report 151 typed Python passes and 283 Shared Py passes with 10 skips. The mixed-history fixture reports normal old-catalog admission, both histories after reopen, indexed catch-up, rollback, and rebuild from byte-identical journals. It also verifies exact records and history for 1,000 durable typed inserts at 4 MiB and 16 MiB. This review used source inspection and retained qualification evidence without executing builds, tests, or benchmarks.

## Problem, requirement provenance, and scope

The operator authorized three optimizations after dual plan GO. The approved plan records the observed repeated work in a durable 1,000-insert transaction. The separate probes eliminated 9,998 repeated intern resolutions, reduced repeated typed schema and point metadata work while retaining each native creation, and reduced 3,000 history writes to 17. The operator required preservation of typed behavior, durable outcomes, and journal format. Plan sections 1–3 and the accepted remediation map those requirements to the specific retry, fallback, and old-publication counterexamples.

The reviewed diffs cover the Shared writer, Engine derived history, and Python and Shared Py typed staging, with corresponding tests and design notes. Core, Core Py, and Mapped supply the existing authority and storage contracts. Exact-ID replay, ordinary point lookup by returned UUID, and pinned publication decoding supply localized continuations using the installed components. I found no extra dependency, capacity policy, or admission prerequisite. The retained mixed-format test exercises the existing writable-open and rebuild paths.

## 2. Invariant analysis

- **Writer replacement and lifetime.** Each cached key owns its exact bytes. Its first successful intern enters the operation log before the memo entry becomes usable. Model puts and erases address an index separate from the intern dictionaries. A replacement resolves logged intern operations directly against the new candidate and checks their IDs before it can serve a cache hit. The mismatch test forces replacement with two genuine snapshots, places a put carrying the original ID before the retry, and checks terminal closure, absence of publication, and a fresh writer acquiring the unit. The distinct-key and binary-key cases exercise exact matching and abort followed by a different allocation order.
- **Typed proof and completion.** Admission begins on an explicit, empty attempt with committed schema and absent migration vocabulary. Under the connection mutex, native staging checks the exact handle payload, attempt, base, and logical revision, then calls the regular Engine create. The alias test changes schema between the Python check and native staging. Native refuses the proof before mutation, and the ordinary builder runs once. Callback mutation is rejected at the Python boundary and again for the private native operation. For a successful create whose receipt is missing or overtaken, Python finishes the same UUID by point lookup. The focused tests cover canonical identity, a single committed creation, and wrapper invalidation on rollback. A staging append error follows the existing Engine failure path and Python transaction cleanup.
- **Packed and inherited history.** A lazy history reader takes the descriptor and rows from the same pinned publication. The version selects row-wise or packed keys, and the packed descriptor bounds both block sequences separately. I traced a shorter successor with a predecessor's trailing block still present. The declared block bound prevents the successor from reading it, and the focused test shows a damaged entry count fails rather than reaching the stale block. Empty consumed blocks, truncated selectors, count mismatches, and trailing bytes in oversized singleton blocks fail before a history result is returned. At the upper size boundary, a singleton stores the original selector bytes without extra framing. The v1 ID-only registry path preserves its existing birth-proof semantics through an ordinary rewrite and through adoption of a later child.
- **Publication and recovery.** Numbered commit stages model data, publication link, and history in one private writer before the durability hook. Capacity preparation and retained-view construction precede the hook. After the hook succeeds, Generation Store publishes the candidate root. This leaves a pre-hook failure without a visible new root and makes the current journal the recovery authority across the durable-journal-to-visible-root boundary. Engine replay derives history through the same metadata writer. Reopen walks pinned generations, and index catch-up loads each publication's own lists while retaining incomplete bootstrap and oldest-generation cases. The old-build fixture exercises normal admission, a packed append, both versions after reopen, and reconstruction using byte-identical journal input.

## 3. Risks and next action

The qualification evidence covers installed Windows Release behavior and the targeted state transitions. Physical power-loss behavior remains bounded by the existing journal and Mapped publication protocol. Merge this State GO with the independent Code verdict at the exact reviewed tuple.
