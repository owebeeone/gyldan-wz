# Mixed parent handles implementation architecture: remediation plan for round 2

Lane owner, 4 December 2026. This is remediation round 2 of at most two.

**Inputs.**
- [ReviewConsistency-2](MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewConsistency-2.md):
  GO, with one P3.
- [ReviewSafety-2](MIXED_PARENT_HANDLES_IMPLEMENTATION-ReviewSafety-2.md):
  NO-GO, with one new P2. The reviewer classified it as **not** a new
  architectural root cause and pre-commits to GO once it is resolved as
  specified.

**Triage.** Both findings are **fix**.
- S-P2-4 restores a check the accepted design requires. It leaves the
  operator's lease decision unchanged.
- R2-P3-1 is text and slice placement only.

The revision is a single patch. The same two reviewers re-verdict it, so both
axes judge the same revision.

| ID | Revision | Closure test |
| --- | --- | --- |
| S-P2-4 | §6: a single-parent overlay birth still runs the structural comparison against its coordinated creation capture, over the owner and the owner's overlay-only ancestry. It refuses with `migration_conflict` on conflict or incomplete evidence. A single-parent COW birth contributes no live fallback, so it skips the check. The fence argument now justifies only skipping the extra ancestor leases, not skipping the check. Slice 4 gates the case. | Write the no-head gap fixture with the pre-slice-0 writer, convert and recover it, then create a single overlay child of `C`. Expect a refusal that names the child, with no owner record, registry entry or ordinal. A COW child of `C` is admitted. A single overlay child of a conflict-free parent is admitted while another process holds a grandparent transaction. |
| C-R2-P3-1 | Put gyldan-python (`objects.py`, and its `Version` and token consumers) in the atomic set. Name the Engine and Catalog requirement updates in slice 3. Move the handles and migrations guides into the atomic set, leaving slice 6 with release notes and qualification. Add the busy-root single-parent case to the slice 4 gate. Also add a carrier for the busy unit in `WriterBusy` (S residual). | Every capability row appears in some slice's content. gyldan-python is in the atomic set. Slice 6 holds only release notes and qualification. |
