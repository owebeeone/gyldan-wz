# Bulk-write optimization implementation — State-axis re-review

**Review object** — Settled DRAFT `dev-docs/BulkWriteOptimization-Implementation.md` in `E:/projects/limbo/gyldan-fixed-view-impl`. Fix target `main`, GyldanDB alpha.

**Baseline** — Round-one workspace `9dc93b5495e83d746e62c8200f403583591c3fb6`. Reviewed committed root documents and member diffs from the round-one revisions.

**Date** — 2026-12-01.

**Axis** — Durable state, transaction failure, publication, and recovery. Independent, adversarial, read-only. The current parallel review did not inform this report. Filed verbatim as `BulkWriteOptimization-Implementation-ReviewState-2.md`.

**Verdict: GO** — No new P0–P3 findings. Round-one State GO carries forward to this tuple.

## 0. Evidence base

`gwz status` showed clean checkouts at entry and exit. All 32 materialized member HEADs matched the committed lock on both checks.

| Object | Verified revision |
| --- | --- |
| Workspace | `34b85939a353868d5f335526fef158dfcec95018` |
| Lock blob | `335c8f5428bde1a408df3dde1dd627cf8ab73add` |
| Implementation document blob | `e002addd88935ac486d66a3822ba89c3c109c781` |
| Implementation remediation blob | `261711df183cb5b9f3b574a5d249d8964bd5db6f` |
| Shared | `a8662ee1e109db0df357d46d43c0fc5292a6fb37` |
| Engine | `a2331d524f44d75de48f0e396691bd3def8b1f01` |
| Shared Py | `6667d6391e485ea04d67fd96f4a04543cfc28dec` |
| Python | `99a377e3e0cb369d2b089bf4db76be75b881b39a` |
| Core | `d8fe8089eb310d4759125515b5642659294b40f9` |
| Core Py | `cffa41030d0f0f8b4ba768d108f9213d091744c7` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |

- Read `AGENTS_GWZ.md`, the refreshed State assignment, both filed round-one reports, the implementation checkpoint, and `dev-docs/BulkWriteOptimization-Implementation-RemPlan.md`. The approved plan blob is `ea6ca15ca655b6d272619d1bdfd822725e539bd0`.
- Read the root delta and both changed member diffs. Traced Python `src/gyldan/objects.py:152–177,425–523`, Shared Py `tests/test_typed_create_reuse.py:53–81,144–195,262–287`, and the native and public history ordering in Shared Py `native/core_provider.h:1863–1873` and `src/gyldan_shared/core_provider.py:718–728`.
- Read `validate_release.py:38–212` and the retained scratch outputs `r1-repro-metaclass.log`, `r2-metaclass.log`, `r2-typed-proof.log`, `r2-mixed-history.log`, and `r2-install.log`. The round-one reproduction records the metaclass exception. The standalone round-two log is empty. The focused installed-wheel suite supplies positive evidence with 11 passes, and the full typed Python suite reports 151 passes. The revised full Shared Py suite was still in progress at the exit check. I performed source and log inspection only.

## Problem, requirement provenance, and scope

The authorized work removes repeated intern resolution, typed staging, and per-selector metadata writes while preserving the typed API, durable behavior, and journal format. The round-one metaclass reproduction blocked a supported collection value before it could reach the ordinary builder. Python owns that admission decision. The real old-catalog fixture also needed multiple creations in one old commit to detect a change in their relative order. The remediation is confined to the Python predicate, its Shared Py regression, and qualification evidence. It introduces no dependency or storage prerequisite.

## 1. Prior-finding closure

| Prior finding | State check and disposition |
| --- | --- |
| State round one | No findings were open. The reviewed Shared, Engine, Core, Core Py, and Mapped heads match round one. The Shared Py delta adds a regression test only. |
| Code P2-1 | **Verified on State.** The original tuple membership can invoke `ItemsMeta.__eq__` before staging. The revised predicate uses identity checks, so the list subclass reaches ordinary validation. The focused native-provider regression checks the returned list, exactly one builder call, one rollback registration, and one committed UUID. The focused suite also exercises the admitted scalar path. |
| Code P3-1 | **Verified on State.** The old binary commits two distinguishable rows together, and the fixture records their exact native creation order and 16 ordered touches. It compares both lists on initial candidate open, after packed append, on read-only reopen, and after rebuild from byte-identical journal input. Enabled index catch-up records an absorbed change, and reopen and rebuild each verify values with the index enabled and disabled. |

## 2. Invariant analysis

The scalar predicate runs before native proof preparation. Its identity checks cannot dispatch the user-defined metaclass comparison that interrupted the original call. A rejected value proceeds to the existing validation and builder path. For admitted values, the exact-handle and logical-revision check, the connection mutex, and the returned-UUID fallback still govern mutation and completion.

The mixed-history fixture uses raw native creation order because the public Python API sorts creation UUIDs. The public touched-property method forwards native order, and the fixture compares those selectors with typed key equality. The Release log reports distinct baseline and candidate binary hashes, preservation of the old catalog on ordinary open, both histories after reopen, rollback, index catch-up, byte-identical journal rebuild, and exact 1,000-record history at 4 MiB and 16 MiB.

## 3. Risks and next action

The revised full Shared Py result remains part of the lane owner's qualification record. Merge this State GO with the originating Code re-verdict at the verified tuple.
