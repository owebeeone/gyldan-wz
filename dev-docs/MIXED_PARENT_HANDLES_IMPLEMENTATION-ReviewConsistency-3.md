# Mixed parent handles implementation architecture — Consistency-axis review, round 3

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` at gyldan-wz `46aac9cee52f152aa5bf657882e43f8ce73d3a89`, blob `f0cf07e37bf153614bdeec4f72444bfe5bbf3b82`. Revised after review rounds 1 and 2. Changed range: `0850dc8..46aac9c`. The controlling design is unchanged (blob `a04fedb5eed6371116ab69665412ce701df222cb`).
**Baseline:** The member repositories are unchanged from round 1: core `f2305478`, engine `53901d62`, core-py `8cdaf7d8`, python `777b2dc0`, test-py `45e2b148`, shared `29ecf672`, shared-py `8987b889`, catalog `006c256a`, journal `6ba51a0a`, mapped `39be3d15`, memory `13085fcf`, radix-map `5c0fd3a6`, bplus-tree `06cf68fc`, docs `38cba30e`. Sources were read with `git diff`, `git show` and `git grep`. RemPlan-2 was read as input. No `Review*-3.md` file was opened. I verified the tuple at the start and again at the end, and it had not moved.
**Date:** 4 December 2026
**Axis:** Consistency with the accepted design, the protected lease decision and the rest of the document. The review is independent, adversarial and read-only, and is filed verbatim by the lane owner.

**Verdict: GO.** 0 P0, 0 P1, 0 P2, 1 P3 (new, not blocking). R2-P3-1 is closed.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| R2-P3-1 | Fix, per RemPlan-2. Put gyldan-python into the atomic set. Name the Engine and Catalog requirement updates in slice 3. Move the guides into the atomic set. Leave slice 6 holding release notes only. Add the busy-root single-parent case to the slice 4 gate. | **gyldan-python.** Row 80 now covers `objects.py` and `migrations.py`, including the `get_version()` and `layers` consumers. Slice 2 lists gyldan-python and has a gyldan-python suite gate. **Requirements.** Slice 3 names the Engine and Catalog first-build requirement updates. **Guides.** Slice 5 carries the public handles and migrations guides, and slice 6 is now "gyldan / Release notes". **Gate.** Slice 4's gate includes "single-parent overlay birth under a busy grandparent admitted". **Row coverage.** Every capability row now appears in the content of some slice. | Closed |

## Changed-range analysis

`git diff 0850dc8 46aac9c` changes the object in four places. Each one traces to RemPlan-2.

1. **Status and the gyldan-python row.** These are text updates for R2-P3-1.
2. **§6, single-parent birth.**
   - *Leases (protected decision).* Today's owner-plus-child leases are kept, so the operator's lease decision is unchanged. The text now justifies only the absence of extra ancestor leases. A schema publication on any live ancestor fences the owner. Either it takes the owner lease first and the birth is refused, or it commits first and the birth's capture sees it.
   - *Structural check.* It now runs for a single overlay link, over the owner and the owner's overlay-only ancestry. A single COW link skips it.
   - *Design agreement (lines 513–531).* The check covers "every handle reachable from the child by overlay-only paths". A reachable handle's effective bindings include those it inherits through COW links. A COW link of the child contributes no future fallback. The refusal happens before any owner record or ordinal, raises `migration_conflict` and names the child.
   - *Single COW link.* Such a child reaches no handle by an overlay-only path, so skipping the check is exactly the design's rule.
   - *Stale claim removed.* The old statement that the check "passes trivially" was false for a pre-existing ancestor conflict. A grep finds no other copy of it.
3. **The busy unit in `WriterBusy`.** Today `core::WriterBusy` carries no unit (`core/errors.h:319–322`). The patch adds that field, places it in slice 2, and carries it through core-py and the shared-py error mapping. This is consistent with the operator's diagnostic requirement.
4. **Landing table.** The slice moves listed above, plus two new slice 4 gate cases.

**New architectural root cause:** none. The patch restores a check the design requires and does not change the lease protocol.

## 0. Evidence base

- **The patch.** `git diff 0850dc8 46aac9c -- dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md`.
- **The design.** `MIXED_PARENT_HANDLES_DESIGN.md` lines 446–456 (coordination) and 509–531 (the publication invariant and child creation).
- **`WriterBusy`.** `gyldan-core/include/gyldan/core/errors.h:319`.
- **Round-1 seams for the fence argument.** `capture_migration_views` and its registry walk in `database.h` 2340–2400. The writer lease taken at `begin()` in Shared `native_factory.h` 440–460, which never waits (FILES-33).
- **Stale-claim sweep.** A grep of the revised object for "trivial", "single-parent" and "records 3".

## Problem, requirement provenance, and scope

- **Requested outcome.** Unchanged. The "no new member repository" verdict stands.
- **Authority for the new check.** It comes from the accepted design (lines 509–511 and 513–531), not from preference.
- **Effect on today's behaviour.** A single-parent overlay birth beneath a conflicted ancestry is now refused, which is a behaviour change from today. It is design-mandated, it is not retroactive to existing receivers, and it needs no catalog-wide scan.
- **Operator decision.** The lease decision is respected.
- **Component authorization.** No component is added beyond those already authorized. Core gains one error field, which falls under the alpha policy.

## 1. Findings

### [R3-P3-1] The new slice 4 gate depends on a converter that only exists in slice 5

- **Location.** The slice 4 gate (landing table, object line 373): "single overlay child of a converted pre-slice-0 conflict refused with `migration_conflict` …, while a COW child of it is admitted". RemPlan-2's closure test asks for the fixture to be written with the pre-slice-0 writer, then converted and recovered.
- **Violated invariant.** "Each slice is a review gate on that branch". On the integration branch, slices are ordered 2 to 5. A gate can only use capabilities from its own slice or an earlier one.
- **Reproduction.**
  1. At the slice 4 gate, the branch already carries the records-4 schema from slice 2.
  2. The `SourceEncoding::v3` reader, the conversion, and recognition of records 3 as an older format all arrive in slice 5.
  3. A records-3 fixture from the pre-slice-0 writer therefore cannot be converted or opened at slice 4.
  4. Slice 0's guard also prevents a native writer on the branch from creating the conflict.
  5. The gate cannot be satisfied at the point where it is placed.
- **Impact.** The slice 4 review gate cannot pass as written. The safety property itself is still covered once slice 5 lands, so this is not blocking.
- **Remedy.** Move the converted-conflict case to the slice 5 gate. At slice 4, either keep a native case built with a test-only hook that bypasses the publication invariant, or state that the case is deferred to slice 5.
- **Closure test.** Every gate case in slices 2 to 5 uses only capabilities delivered in its own slice or an earlier one.

## 2. Invariant analysis

These attacks failed and are part of the result:

- **Fence argument for a single-parent birth without ancestor leases.**
  - Any schema publication that can change an ancestor binding visible to the owner runs the committed-definition scan (§5).
  - That scan includes the owner as a live descendant, and the publication fence leases it.
  - The birth holds the owner lease from the check through the commit of the creation record.
  - Leases are exclusive and never wait. So the two operations either serialize or one is refused, and the birth check never runs against a binding that is changing.
- **COW skip.** A child with a single COW link reaches nothing by an overlay-only path, so the design's comparison set is empty.
- **Multi-link path.** It is unchanged and still matches design lines 449–452.
- **Effect on the rest of the document.**
  - §5 "Every live link" and the slice 3 wording ("every overlay birth, single- or multi-link") agree with the new §6 text.
  - Row 71 is unchanged and consistent.
  - The atomic-set paragraph and slices 0 and 1 are unaffected.
- **R2-P3-1 closure test.** It holds for every row. Row 83 (docs) is covered by slices 5 and 6, and row 81 (shared-py) by slices 4 and 5.

## 3. Risks and next action

- **Residual risks.** These are unchanged: the cost of the frontier, the read cost of the winner rule including `last_write`, the lockstep changes to the Python `Version`, and the measured refusal rate for births. The new single-parent check adds one structural comparison per overlay birth, over the owner's overlay-only ancestry. Include it in the phase 3 measurement.
- **Next action.** Implementation may begin from this mapping and landing order. Move the converted-conflict gate case to slice 5 (R3-P3-1) at the next text touch, before the slice 4 gate is run.
