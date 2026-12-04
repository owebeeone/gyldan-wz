# Slice 3 — State Re-verdict

**NO-GO.** Open findings: **P0: 0 · P1: 0 · P2: 3 · P3: 0**.

Target: **`main`, GyldanDB alpha**, release slot unassigned.

## Revision and review boundaries

The following tuple matched at both boundaries:

| Repository | Reviewed revision |
|---|---|
| Workspace | `82a91042d75d8609d07852844fd63fd9301a11f6` |
| Engine | `789d19bd8c128eae113c6551915ffeefada32904` |
| Catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| Memory | `6c82b116c880b643f92472436249176a9ad2c72c` |

Both `gwz status --json` checks reported a clean workspace, zero errors, and no member dirt or lock mismatches. Independent read-only inspection; no builds, tests, writes, or landing operations. No current peer report consulted.

## Prior finding closure

| Finding | Disposition |
|---|---|
| State P2-1: repeated equal assignments lose their writing coordinate | **Closed by static retrace.** Final-assignment promotion no longer depends on `first_assignment`. Cached original ownership survives subsequent pending assignments. Added tests cover single/repeated/restored assignments, final replay decisions, `last_write`, inherited equal-write controls, and wholly unchanged transactions. |
| State P3-1: superseded Engine requirements | **Closed.** ENG-48 and ENG-131–133 now describe causal resolution and captured graphs. |

Reported transaction, migration, and history test passes were supplied evidence, not independently rerun here. The complete database build remained outstanding.

## P2-2 — Temporal ordering still omits creation anchors

**Location:** [temporal.h](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-engine/include/gyldan/engine/capture/temporal.h:30).

The anchor pass visits publications **1 through `limit`**. A child at local change zero contributes no anchor, so its recorded creation capture cannot constrain later ancestor events.

**Counterexample:**

1. `R@1` writes `x=0`.
2. `F` freezes `R@1`; `F@1` writes `x=1`.
3. Create `B` with overlay `R@1` first and overlay `F@1` second. Leave `B` at local change zero.
4. `R@2` writes `x=2`.
5. Traverse effective `B.property_history(x)`.

Expected chronological history: `R@1`, `F@1`, `R@2`, with values `0,1,2`. The Reference traversal satisfies `B`’s creation anchors before advancing its live root beyond that boundary.

The native scheduler has no numbered `B` publication to inspect. `F`’s COW edge contributes no live-root reverse boundary. It therefore ranks `R@1`, `R@2`, `F@1`; the last event is hidden by the earlier-precedence `R@2`, losing the intermediate value.

**Invariant and ownership:** Engine history must honor recorded Begin **and creation** anchors. This is an incomplete implementation of the existing temporal-anchor remedy.

**Correction/test:** Include creation-anchor constraints independently of numbered child publications. Add native/reference regressions for both a zero-change receiver and a zero-change intermediate child, checking event order, retained states, backward traversal, and replay.

## P2-3 — Memory traversal test no longer compiles against the changed helper

**Locations:** [Memory database_test.cpp](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-memory/tests/database_test.cpp:341) and [temporal.h](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-engine/include/gyldan/engine/capture/temporal.h:10).

Memory still calls:

```cpp
temporal_ranks(graph, evidence, &work);
```

The revised signature requires `(version, evidence, anchor, work)`. Consequently `&work` becomes the `Anchor` template argument, and `anchor(publication)` attempts to call a `TraversalWork*`.

**Impact:** The exact settled tuple cannot compile the Memory database test target. Earlier Memory results do not qualify this revision.

**Correction/test:** Update the caller with suitable anchor evidence, retain the counter argument, then rebuild and run Memory’s corpus and bounded-traversal gate.

## P2-4 — Cached transaction originals still use first-match inheritance

**Location:** [transaction.h](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-engine/include/gyldan/engine/transaction.h:112).

`committed_slot()` captures the first physical slot in `base_.layers()`. It does not obtain the effective value selected by the causal resolver. `SchemaReader::raw_slot()` feeds this value into ordinary assignment/no-op classification.

**Counterexample:** Use the accepted equal-write fixture before its final root rewrite:

- `R` owns `x=1`.
- `C` freezes that root and writes `x=2`.
- `D` overlays `R` first and freezes `C` second.
- `D` correctly reads `x=2`, because `C` supersedes the old root write.
- In a `D` transaction, call `set(x,1)` and commit.

The cached original is incorrectly `1` from the first root layer. Preparation classifies the assignment as unchanged and drops it, leaving `D.x == 2`.

Conversely, assigning the already-effective inherited value `2` is incorrectly treated as a content change and establishes local ownership. A later root update then remains masked.

**Invariant and ownership:** Transaction originals and final-effect decisions must use the same effective committed state as reads. This gap existed in the preceding Slice 3 implementation and was discovered while checking cached ownership.

**Correction/test:** Capture effective originals through the causal resolver while preserving caching and local-ownership information. Test assigning both the losing ancestor’s value and the current winner’s value, including subsequent ancestor updates, replay, and no-op numbering.

## Additional checked scope and residual gates

The changed metadata selector now admits a coordinate through any captured occurrence. Birth-conflict witnesses retain both binding representations, UUIDs, and the live path; refusal remains before allocation and owner recording. No additional blocker established in those corrections.

The first-attachment race remains explicitly deferred. Shared file durability, cross-process fences, deferred initialization, retention, recognized-old refusal, and journal conversion remain Slice 4–5 gates. They are not discharged by these native changes.

**The prior State findings close, but Slice 3 remains NO-GO pending the three findings above and qualification of the corrected tuple.**