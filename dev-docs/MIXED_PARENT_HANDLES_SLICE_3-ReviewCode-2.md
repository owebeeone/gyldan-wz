# Slice 3 — Code re-verdict

**NO-GO: Code P2-1 remains open.** Target: `main`, GyldanDB alpha.

## Object and boundaries

Start/end tuple matched, with clean `gwz status`:

- Workspace: `82a91042d75d8609d07852844fd63fd9301a11f6`
- Engine: `789d19bd8c128eae113c6551915ffeefada32904`
- Catalog: `ab67190a647ac982dc4aa973a2f81451e2c06372`
- Memory: `6c82b116c880b643f92472436249176a9ad2c72c`

Read the remediation plan and inspected the corrected ranges and regressions. No writes, builds, tests, landing operations, or peer-report reads.

## Prior-finding disposition

| Finding | Disposition |
|---|---|
| P2-1 — branch-local history anchors | **Open.** Original R/Q/B/D sequence is addressed, but the repair applies branch constraints globally and fails reversed precedence. |
| P2-2 — change metadata occurrence admission | Correction verified by inspection: lookup now accepts any admitting occurrence. Regression covers both metadata methods and frozen-only rejection. Formal closure awaits the reported pending database qualification. |
| P2-3 — birth diagnostic representations | **Closed**, using inspected correction/regression and owner-reported passing migration suite. Both descriptions include identity, type and shape; refusal checks allocation, journal, registry and version preservation. |

## P2-1 — A branch anchor now constrains earlier sibling occurrences

**Location:** Engine `capture/temporal.h:43–51`, especially the insertion into handle-global `requirements` at line 51. `prefix()` still reconstructs every occurrence from one bound per handle.

The added prerequisite forces an intermediate publication before the next ancestor publication globally. A Begin anchor constrains advancement through that branch; it must not prevent an earlier sibling occurrence from advancing.

**Concrete counterexample:**

1. `R@old` has `x=0`.
2. Create `B` as an overlay of `R`.
3. `B@1` writes `x=2`, capturing `R@old`.
4. `R@new` writes `x=1`.
5. Create `D` with ordered links `[R overlay, B overlay]`.
6. Read `D.property_history(x)`.

The Reference branch scheduler advances the direct, first-precedence `R` branch to `R@new` before applying `B@1` through the second branch. `B@1` is then masked by the unordered, higher-precedence `R@new` write. Expected effective values are `0 → 1`; **no `B@1` entry**.

The corrected native scheduler adds `B@1` as a prerequisite of `R@new`. Its sequence becomes `0 → 2 → 1`, emitting a false `B@1` transition and snapshot.

This follows directly from line 51: `B@1`’s captured live ancestor bound is `R@old`, so `requirements[{R,new}]` gains `B@1`, regardless of `D`’s earlier direct `R` occurrence.

**Required correction:** schedule eligibility and advancement per captured occurrence and branch anchor, while sharing consumed source events. Preserve the earlier occurrence’s ability to advance and reuse that event when a later branch reaches it. Handle-global precedence constraints cannot represent this distinction.

**Regression:** retain the original R/Q/B/D case, add this direct-R-first case, and assert source membership/order, snapshot values, retained snapshots, and bidirectional navigation.

This is the **same open occurrence-anchor root cause**, not a new architectural finding.

## Other changed-range checks

The equal-rewrite correction retains original local ownership and the final assignment’s publication stamp, including repeated/restored assignments, while preserving wholly net-no-op and inherited-equal controls. No additional concrete defect established.

The multiple-parent birth acyclicity gate is unchanged. First-attachment race remains deferred. Shared durability and activation remain later gates.

Owner-reported history and migration passes were not independently rerun; full database qualification was still pending in the brief.