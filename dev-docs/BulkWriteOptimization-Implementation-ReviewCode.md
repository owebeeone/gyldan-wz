# Bulk-write optimization implementation — Code-axis review

**Review object** — Settled DRAFT implementation at workspace `9dc93b5495e83d746e62c8200f403583591c3fb6`, documented in `dev-docs/BulkWriteOptimization-Implementation.md`. Implementation lane `codex/bulk-write-optimization`. Fix target `main`, GyldanDB alpha.

**Baseline** — Shared `6ff1d146`, Engine `102cbf69`, Shared Py `a52cb0b`, and Python `4440b18`. Reviewed committed member diffs, root documents at `HEAD`, and source in the clean member checkouts.

**Date** — 2026-12-01.

**Axis** — Code. Independent, adversarial, read-only review of interfaces, call paths, and compatibility. The verdict rests on the evidence below.

**Verdict: NO-GO** — One P2 typed-create parity defect blocks acceptance. One P3 qualification gap remains. I pre-commit to GO on a revision that resolves P2-1 as specified.

## 0. Evidence base

`gwz status` reported a clean workspace at the beginning and end. Root `HEAD`, the lock blob, and the implementation document blob matched the assignment on both checks. Every one of the 32 member heads matched the committed lock on both checks.

| Object | Verified revision |
| --- | --- |
| Workspace | `9dc93b5495e83d746e62c8200f403583591c3fb6` |
| Lock blob | `a7dcb23ccc67ceb1e4e87aaa60c7c7eac6bdd6d9` |
| Implementation document blob | `df49a91ccea95fe895c92483650ff1bc83326bc6` |
| Shared | `a8662ee1e109db0df357d46d43c0fc5292a6fb37` |
| Engine | `a2331d524f44d75de48f0e396691bd3def8b1f01` |
| Shared Py | `3e1e33d8da99816a6c851ca3f69e8bbe42c519e2` |
| Python | `4ebb6d43161f3cd5ebfebde7e57be925d6c0fbe4` |
| Core | `d8fe8089eb310d4759125515b5642659294b40f9` |
| Core Py | `cffa41030d0f0f8b4ba768d108f9213d091744c7` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |

- Read `AGENTS.md`, `AGENTS_GWZ.md`, the review-loop skill, and the committed Plan, PlanVerdict, RemPlan, and Implementation documents. The live plan blob `ea6ca15ca655b6d272619d1bdfd822725e539bd0` matched the blob approved at `28ee8f6c5fa559c04bd2081688f5d75731d290e2`. The skill’s named `CurrentProgramCheckpoint.md`, `AgentProcessRules.md`, and `GwzProcessOptimization.md` paths are absent from this lane’s root `HEAD`. The lane-specific assignment identifies the controlling checkpoint and process sources.
- Read all four member diffs and ran `git diff --check` against each baseline. Traced Shared `native_store.h:193–428,493–618`, Engine `unit_metadata.h:85–329,683–747` and its publication and history callers, Python `objects.py:152–172,281–519,1224–1308`, and Shared Py `native/core_provider.h:374–400,828–963,1274–1329` and `core_provider.py:93–143,247–270,539–560,894–927`. Read the corresponding focused test diffs and the referenced Core Py metadata and key decoder interfaces.
- Read the retained Windows Release build and installation outputs, the prequalification typed log reporting 10 passes, and `mixed-history.log` with its `validate_release.py` harness. The mixed log records preserved initial catalog files on open, mixed history and indexed reads after reopen, rollback, rebuild from byte-identical journals, and the 1,000-insert checks at 4 MiB and 16 MiB. I ran inspection commands only. The finding reproductions below are source traces.

## Problem, requirement provenance, and scope

The operator authorized the three measured write-path improvements after the plan’s two GO verdicts. The observed work was repeated resolution of existing intern keys, repeated typed schema and wrapper staging, and separate derived metadata writes for each history selector. The accepted plan reports paired savings of 8.2%, 8.5%, and 13.6% on the respective probes. It requires typed API parity, unchanged journal encoding and durable outcomes, and retained history across row-wise and packed commits.

The changed members and files fit the authorized component boundaries. Shared owns the writer-local memo and replay validation. Engine owns the derived history encoding and decoding. Python and Shared Py own admission, staging, and wrapper completion. Core, Core Py, Mapped, and the other member heads remained at their pinned reference revisions. The ordinary typed provider path, existing private-writer replay, and normal journal rebuild supply the needed routes. P2-1 is correctable in the Python admission predicate without changing an approved interface or requiring additional provider or infrastructure work.

## 1. Findings

### [P2-1] Typed-create admission invokes equality on user-defined classes

**Location** — `gyldan-python/src/gyldan/objects.py:420–432`, specifically the `type(value) in (...)` expression at lines 426–427. The ordinary collection validator is at lines 152–171.

**Invariant and owner** — The typed facade owns pre-mutation admission and must preserve the public typed create behavior for values it delegates to the ordinary path. The accepted plan’s typed staging section explicitly requires that fallback for collections and unsupported providers.

**Reproduction** — Define a concept with a bigint list field `items`. After committing the schema, open an explicit transaction and pass `Items([7, 9])` as the only property to `owner.create`.

```python
class ItemsMeta(type):
    def __eq__(cls, other):
        raise RuntimeError("compared input class")


class Items(list, metaclass=ItemsMeta):
    pass


row = owner.create(sample, items=Items([7, 9]))
```

The new tuple membership compares the class `Items` against the builtin scalar classes and can dispatch to `ItemsMeta.__eq__`. The raised exception escapes before capability discovery, ordinary schema validation, or staging. The baseline list encoder accepts the value through `isinstance(value, (list, tuple, ListView))` and encodes the two builtin integer elements. The regression also reaches providers without the optimization because the scalar predicate runs before the capability lookup.

**Required correction and closure** — Use identity comparisons for the exact builtin scalar type check so admission does not invoke a user-defined equality hook. Add a public `ObjectHandle.create` regression with this list subclass. Verify the ordinary path stages one instance, the returned wrapper reads `[7, 9]`, and the scalar reuse test still sees one preparation and two optimized creates.

### [P3-1] The real old-build fixture cannot detect reordered creations

**Location** — `C:/Users/gianni/scratch/bulk-write-implementation/validate_release.py`, `seed_old` and `assert_values`, as exercised by `mixed-history.log`.

**Invariant and owner** — The mixed-format qualification owns the plan’s real old-catalog check for ordered creations and keyed touches.

**Counterexample** — `seed_old` makes one creation in the old data commit and asserts `old_history[0] == [identity]`. Any reordering of two or more old creations would pass that real-catalog check. The focused Engine fixture uses two creations in a synthetic v2 publication, and the 1,000-record checks cover candidate output. Neither exercises two ordered creations produced by the old binary in the real mixed catalog.

**Correction and closure** — Seed two distinguishable creations in the same old-build commit, retain the raw ordered native UUID list, and compare its exact order after normal candidate open, packed append, reopen, and journal rebuild.

## 2. Invariant analysis

- **Writer-local intern identity.** Transparent lookup hashes and compares the full encoded bytes, including embedded NULs, while the cache owns its keys. Hits still require an open writer. A miss allocates its cache slot and reserves replay space before the native intern, so those allocations cannot strand a successful intern outside the replay log. A failed attempt erases the empty slot on a usable writer. Terminal replay failure closes the writer and releases the cache. The focused mismatch test exercises a logged put using the original ID before a replacement snapshot resolves a different ID, and verifies closure and absence of publication.
- **Native admission and completion.** The proof binds the exact native handle, concept, attempt, base, and logical revision. Native revalidation and create run under the same connection mutex. The ordinary native create still validates the properties. Alias mutations advance the revision, migration vocabulary declines admission, and callback mutation is rejected by the native operation guard. A pre-create miss returns to the ordinary builder. Following native success, a missing or overtaken receipt sends the returned UUID through the point lookup and the shared registration path. The focused tests exercise both receipt cases through commit and rollback. P2-1 is a separate failure before the native boundary.
- **History formats and limits.** The decoder selects the row-wise or packed representation from the retained publication’s own descriptor. Dedicated keys and block counts restrict hydration to its own lists. The key reader consumes one canonical part per touched row. Empty, truncated, oversized multi-entry, excess, and missing blocks are rejected before the list is returned. Larger selectors retain their existing encoded bytes as singleton blocks. The focused tests reach the native payload limit and exercise v1 preservation, v2/v3 retention, and stale trailing block isolation. Engine’s existing bootstrap and incomplete-list handling remains in the caller and retains the same input semantics.
- **Canonical recovery authority.** The change is confined to derived unit metadata. Recovery continues through the Engine publication path using the journal records. The mixed-catalog evidence corroborates normal old-catalog admission, indexed catch-up and reopen, and reconstruction from the same journal bytes.

## 3. Risks and next action

Cache-only allocation failure can still propagate before the first native intern. The reviewed path leaves the writer and its prior replay log intact at that point. No allocator-fault run was part of this read-only review.

Correct P2-1 on the implementation lane for `main`, GyldanDB alpha, run its public regression and the existing optimized scalar test, and submit the resulting settled tuple for a focused re-verdict.
