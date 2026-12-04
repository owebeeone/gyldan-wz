# Mixed parent handles implementation architecture — Safety-axis review, round 3

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` at gyldan-wz `46aac9cee52f152aa5bf657882e43f8ce73d3a89`, blob `f0cf07e37bf153614bdeec4f72444bfe5bbf3b82`. Revised after review rounds 1 and 2, 4 December 2026. Changed range `0850dc8..46aac9c`.
**Baseline:**
- **Design.** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md`, blob `a04fedb5eed6371116ab69665412ce701df222cb`, unchanged in the range.
- **Members.** Unchanged from rounds 1 and 2: core `f2305478…`, engine `53901d62…`, shared `29ecf672…`, shared-py `8987b889…`, and the rest as filed before.
- **Sources read.** `git diff 0850dc8 46aac9c` and `git show 46aac9c:<path>`.
- **Tuple.** It was the same at the start and the end of this review.

**Date:** 4 December 2026
**Axis:** Safety: what the text permits to go wrong, covering durable state, crash and replay, locking and races, landing order, and fail-closed direction. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it, and no `Review*-3.md` file was opened. Filed verbatim by the lane owner.

**Verdict: GO** — P2-4 is closed and there are no new findings: 0 P0, 0 P1, 0 P2, 0 P3.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-4 | Fix. §6 still runs the structural comparison for a single-parent overlay birth, against its coordinated creation capture, over the owner and the owner's overlay-only ancestry. It refuses with `migration_conflict` on a conflict or incomplete evidence. A single-parent COW birth skips the check. The fence argument now justifies only skipping the extra ancestor leases. Slice 4 gates the case. | §6 adds "The check still runs for a single overlay link". It names the pre-slice-0 and converted records-3 sources and says the publication invariant is not retroactive. The fence bullet now argues only that extra leases are unnecessary, covering both interleavings: the publication takes the owner lease first, or it commits first and the birth's capture under the lease sees it. Slice 3 contains "structural check … at every overlay birth (single- or multi-link)". The slice 4 gate holds the full closure test: a converted pre-slice-0 conflict, a single overlay child refused with no owner record, a COW child admitted, and a single-parent birth under a busy grandparent admitted. **Re-trace:** in the no-head gap state, `C` overlays `A`, `C` has text `sample`, and `A@3` has numeric `sample`. Creating `E` with a single overlay link to `C` runs the comparison. `E`'s text binding against `A`'s numeric binding fails `copy_compatible`, so the birth is refused before `C`'s creation record. This now matches design L513–529. | Closed |

## Changed-range analysis

- **What changed in the object** (diff of 40 lines):
  - The status line now cites RemPlan-2.
  - The §6 single-parent bullet is rewritten, and a new bullet keeps the check.
  - §6 Busy ancestor: Core `WriterBusy` gains a unit field, and core-py and shared-py carry it through. This closes my round-2 residual risk.
  - The gyldan-python owner-map row adds `migrations.py` and the `Version` and token consumers.
  - Landing table:
    - gyldan-python and the `WriterBusy` field move into slice 2.
    - Slice 3 names every overlay birth and the Engine and Catalog requirement updates.
    - The slice 4 gate gains the three birth cases.
    - The guides move into slice 5.
    - Slice 6 keeps only the release notes.
- **Other files in the commit.** The commit also adds RemPlan-2, the round-2 reports and an unrelated `.yaml` file. These are inputs or out of scope; they are not the object.
- **Attacks on the patch that failed:**
  - **`WriterBusy` field.** It is an in-process exception field with no journal or segment encoding, so it adds no format obligation. Placing it in the atomic set keeps Core, core-py and shared-py in lockstep.
  - **gyldan-python in both slice 1 and slice 2.** Slice 1 changes only the policy default on today's topology. Slice 2 changes the `Version` and token consumers inside the atomic set. Neither lets `main` see graph versions early.
  - **Guides in slice 5.** This is documentation inside the atomic set and has no effect on safety ordering.
  - **Single-parent check against the operator decision.** The added check needs no extra leases. Its inputs are the owner, which is leased, and the owner's overlay-only ancestry. That ancestry is read from a capture taken under the owner lease, and any concurrent schema publication on it is excluded by the fence argument. The protected lease scope is unchanged.
  - **Refusals of conflict-free births.** I checked whether "incomplete evidence" could newly refuse a conflict-free single-parent birth. The direct parent must be a live, open handle, so its ancestry is already initialized and its evidence is available. I found no new refusal path for conflict-free births.
- **New architectural root cause:** none.

## 0. Evidence base

- **Object.** The diff of the implementation doc over `0850dc8..46aac9c`, and the revised §6 and landing table at `46aac9c`.
- **RemPlan-2.** Its S-P2-4 and C-R2-P3-1 rows.
- **Design.** L513–531 (birth check), L548–556 (observed gap) and L779–799 (no retroactive rescan; the audit is diagnostic only).
- **Member sources.** As cited in rounds 1 and 2, at unchanged SHAs: `authority.h` L248–262, `native_factory.h` L440–478, and `migration.h` L504–545.

## Problem, requirement provenance, and scope

- **Requested outcome.** Re-trace P2-4 and confirm the patch introduces nothing new.
- **Authority.** The remedy restores the design's birth invariant (L513–529). It preserves the operator-protected lease scope and adds no dependency, lock kind or repository.
- **Scope of the other changes.** They are slice placement and error-carrier text. They are authorized by C-R2-P3-1 and by my round-2 residual risk. Nothing widens scope.

## 1. Findings

None.

## 2. Invariant analysis

- **Single-parent birth safety.**
  - The comparison runs for every overlay birth.
  - The extra-lease exemption rests on the fence. Any ancestor `X` that is overlay-only-reachable from the child is also reachable from the owner, so `X`'s schema publication fences the owner. Both interleavings resolve either to a refusal or to a capture that sees the publication.
  - A pre-existing conflict is now refused rather than inherited.
  - A COW birth has no live fallback.
- **Round-1 closures still hold on the revised text:**
  - P2-1: `last_write`.
  - P2-2: the atomic format items and the gate requiring that a Core-only bump fails a test.
  - P2-3: scan and fence in the atomic set on an integration branch, with no release cut inside it.
  - P3-1 through P3-4: unchanged text.
- **Earlier failed attacks, still unaffected:**
  - frontier definition and replay availability
  - crash atomicity of the frontier with unit metadata
  - no AB-BA deadlock, because leases never wait
  - maintenance exclusion order
  - derived-set keying
  - the "no new member repository" verdict

## 3. Risks and next action

- **Next action.** Implementation can begin from this mapping and landing sequence, starting with slices 0 and 1 on `main` and the atomic set (slices 2–5) on one integration branch.
- **Residual items** (nonblocking, already recorded in the doc):
  - the multi-link birth refusal rate, with the FILES-39 fence as fallback
  - per-field decisions on embedded flat captures in slice 2
  - the open design decisions: selector, equality and round trip, wire encoding, and audit shape
- **Target.** `main`, GyldanDB alpha, by way of the integration branch for the atomic set. No release slot is assigned.
