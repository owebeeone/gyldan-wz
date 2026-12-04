# Mixed parent handles implementation architecture — Safety-axis review, round 2

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md` at gyldan-wz `0850dc867b7b069c8ceb4cd5fd32b2f3cd31d740`, blob `fec1ee8671e3074daf6e241e7eb6ef2be0a3f9c7`. This is the revision after review round 1, dated 4 December 2026. The changed range is `c691e73..0850dc8`.
**Baseline:**
- **Controlling design.** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md`, blob `a04fedb5eed6371116ab69665412ce701df222cb`. It is unchanged in the range.
- **Member repositories.** Unchanged from round 1. I checked:
  - gyldan-core `f2305478…`
  - gyldan-engine `53901d62…`
  - gyldan-shared `29ecf672…`
  - gyldan-shared-py `8987b889…`
  - gyldan-catalog `006c256a…`
  - gyldan-files `65e76a04…`
  - gyldan-core-py `8cdaf7d8…`
  - gyldan-python `777b2dc0…`
  - gyldan-test-py `45e2b148…`
- **Round-2 inputs.** The triage and the RemPlan at `0850dc8`.
- **How I read the sources.** Workspace files with `git show <sha>:<path>`. Member sources and their line citations come from round 1, at the same SHAs.
- **Tuple checks.** The tuple was the same at the start and at the end of this review.

**Date:** 4 December 2026
**Axis:** Safety: what the text permits to go wrong, covering durable state, crash and replay, locking and races, landing order, and fail-closed direction. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it, and no `Review*-2.md` file was opened. Filed verbatim by the lane owner.

**Verdict: NO-GO** — 0 P0, 0 P1, 1 P2 (new), 0 P3. All seven round-1 Safety findings are closed. I pre-commit to GO on a revision that resolves P2-4 as specified. That fix changes no lease scope, so it leaves the operator's decision intact.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Fix: a new derived slot-cell field `last_write` for values and tombstones. `run_start` stays binding provenance. The format is bumped. Both counterexamples go into the corpus. | §3, L174–196. The field covers tombstones, and the doc explains why `run_start` cannot serve. The equal-value rewrite case (`D` reads `x=1`) and the `C@3` tombstone against `R@5` are both corpus requirements. §2, L147–149 binds the frontier test to `last_write` and never to `run_start`. The owner-map row is at L65. I re-traced both counterexamples: each now has a defined change number and gives the design's result. | Closed |
| P2-2 | Fix: the records-4 bump, Shared's records-3 refusal, the tool's `v3` reader and the matrix rows, all in the atomic set. gyldan-shared added. | §7, L308–331 names all four changes. Owner-map rows L56, L77 and L81. Slices 2 and 5 sit inside the atomic set (L357, L360), and slice 5 lists `shared`. The gate requires that "Core-only bump fails a test". Re-traced: interleaving A (Core not bumped) and interleaving B (Shared not updated) can no longer reach `main`. | Closed |
| P2-3 | Fix: the atomic set is defined by safety. The scan, the fence and mixed-provenance migration on read ship with multi-link creation. Slices are branch gates. No release is cut inside the set. | §5, L223–245 replaces the registry-only walk with the committed-definition scan. Slice 3 has the scan and the structural check at every publication kind. Slice 4 has the fence, plus the two-session `A`/`P`/`C` and secondary-receiver gates. L363–367 puts slices 2–5 on one integration branch, merged only when every gate passes, with no release inside the set. Re-traced: secondary-link births cannot reach `main` before discovery and the fence do. | Closed |
| P3-1 | Fix, per the operator decision. Multi-link births only take ancestor leases. `WriterBusy` names the busy unit and comes with retry guidance. The admission lease is handed to the creation writer. Phase 3 measures the refusal rate. | §6, L269–290 states the never-wait and whole-transaction semantics, the refusal, the diagnostic, the lease handoff and the FILES-39 fallback. The measured quantity is now the refusal rate. The lease scope is protected. The safety argument for the single-parent exemption is attacked under P2-4 below. | Closed (see P2-4) |
| P3-2 | Fix: key the frontier by UUID or by the unit's own intern IDs, and bump `UnitMetadataVersion`. | §2, L150–156 and owner-map row L64. | Closed |
| P3-3 | Fix: the lazy fallback needs persisted merge-source captures and the dependency set that includes sources. | Risks, L371–377, which also notes that today's `UnitDescriptor` persists only the `Begin` base. | Closed |
| P3-4 | Fix: the marker invariants. | §7, L333–339. Only the tool sets the marker. Runtime writers write false, and no API exposes it. An absent marker means false. Every merge from records 1–3 is marked. §6, L296–298 keeps the converted source capture as a replay dependency. | Closed |

## Changed-range analysis

- **What changed.** `git diff c691e73 0850dc8` shows the implementation doc rewritten, plus four new input documents: the two round-1 reports, the triage and the RemPlan. The commit also carries an unrelated `.yaml` file, which I did not review because it is outside the object. The doc changes, by section:
  - **Status.** The status line and §1's encoding paragraph are recast so the doc proposes a starting point and settles no open decision.
  - **Extraction trigger.** Reworded.
  - **Owner map.** Gains rows for:
    - core-py and Shared requirements
    - `last_write`
    - the replaced discovery
    - the Catalog parent-order checks
    - the recognized-old refusal
    - the workspace contracts
  - **§3.** `last_write`.
  - **§5.** Discovery rewrite.
  - **§6.** Lease semantics, the single-parent exemption, the structural-publication fence and the single-parent checks.
  - **§7.** Format items and marker invariants.
  - **Landing table.** Restructured into slices 0–6, with an atomic set of 2–5.
  - **Risks.** Updated.
- **Edits outside the dispositions.** I found none that widens scope. Splitting the migration-policy default into slice 1 so it can land on `main` independently is safe. It changes neither topology nor format, and it uses today's discovery on single-parent topologies, which is complete for them.
- **New finding.** P2-4 comes from the text that implements the operator's lease decision (§6, L275–278). It is **not a new architectural root cause**. The lease scope and the repository mapping stay as they are. The defect is in the stated rationale, which licenses skipping a check the design requires.

## 0. Evidence base

- **Revised doc.** Read in full (390 lines), together with its diff against `c691e73`.
- **Triage.** "Decision needed: birth admission contention", operator-approved.
- **RemPlan.** Read all rows.
- **Design passages relied on for the new finding:**
  - L513–531: the child-creation check covers "every handle reachable from the child by overlay-only paths", and refuses "before the owner's committed record". It exempts no single-parent birth.
  - L548–556: the observed single-parent gap. The current ordinary-edit path admitted an incompatible live binding.
  - L779–799: replay does not rescan. The audit is diagnostic, and "a diagnostic conflict does not turn an earlier publication into a refusal".
  - L800–819: every shipped format is converted with its history preserved.
- **Engine sources, cited from round 1 at the same SHA:**
  - `database.h` L2496–2590: the ordinary-edit gate returns early in the no-head case without checking or reserving.
  - `migration.h` L504–545: `check_structural_fallback` flags `new_local` against `new_parent` with `!copy_compatible`.
- **Shared and Files sources, cited from round 1:**
  - `authority.h` L248–262: `LockBusy` becomes `WriterBusy` immediately.
  - `native_factory.h` L440–478: the writer lease is held from `begin()` to the end of the transaction.
  - FILES-33: a lock never waits.

## Problem, requirement provenance, and scope

- **Requested outcome.** Re-verdict the revised architecture and specifically attack the safety argument for the single-parent exemption.
- **Protected outcome.** The operator decided the lease scope: ancestor leases only for multi-link children, and today's owner-plus-child leases for single-parent births. I do not challenge that outcome.
- **What is in scope.** Whether the doc's statement of the exemption is safe.
- **Authority for the remedy.** The accepted design's child-creation invariant (L513–531) is the controlling authority. The remedy below keeps the protected lease scope and only restores a check the design requires. It adds no dependency, lock kind or repository. Nothing else is expanded.

## 1. Findings

### [P2-4] The single-parent exemption assumes the birth check "passes trivially", but a pre-existing live conflict makes the design refuse that birth

- **Location.** §6, Birth admission, "Single-parent child" bullet (L275–278): "A single link cannot combine bindings, so the birth check passes trivially. A concurrent schema publication on any ancestor already fences the owner as an affected receiver."
- **Violated invariant.** Design L513–529 says that before the owner publishes the creation record, the doc must "compare the prospective child's effective bindings with the effective bindings of every handle reachable from the child by overlay-only paths … Refuse a conflict or incomplete evidence before the owner's committed record". The design has no exemption for single-parent births.
- **Why the premise fails.** "Cannot combine bindings" is true of the child's own link list. It does not make the comparison vacuous. A single overlay link reaches the parent's whole overlay-only ancestry. That ancestry can already hold an incompatible live binding, because the publication invariant is not retroactive:
  - The design records that the current ordinary-edit path admits exactly such a conflict (L548–556).
  - Replay and conversion preserve committed history without a rescan (L779–788, L800–819).
  - The audit only reports such conflicts and never turns them into refusals (L795–799).
- **Reproduction.**
  1. On a catalog written before slice 0, either a records-3 catalog converted by the tool or a `main` build before slice 0:
     - `C` overlays `A`.
     - `C` defines optional text `sample`.
     - `A@3` adds optional numeric `sample` through the ordinary-edit gap. This is the design's own fixture.
  2. After the atomic set lands, create `E` with a single overlay link to owner `C`.
  3. `E`'s effective binding is `C`'s text binding. `A` is reachable from `E` by an overlay-only path and has the numeric binding, so `copy_compatible` fails.
  4. The design therefore requires `migration_conflict` before `C`'s creation record.
  5. The doc's rationale says the check "passes trivially". An implementer following it skips the comparison for single-parent births and admits `E`. `E` is then a new live receiver whose fallback returns numeric `7` under a text binding, the defect the design names.
- **Impact.**
  - A birth the design refuses is committed durably.
  - Replay never revisits it.
  - It creates new receivers of a known structural conflict without any diagnostic.
  - There is a parity gap between single-link and multi-link creation on the same ancestry: multi-link creation refuses, single-link creation admits.
- **Remedy.**
  - Keep the protected lease scope.
  - Replace "passes trivially" with a requirement that a single-parent overlay birth still runs the same comparison against its coordinated creation capture, over the owner and the owner's overlay-only ancestry, and refuses with `migration_conflict` on conflict or incomplete evidence.
  - A single-parent COW birth contributes no live fallback, so its check may be skipped.
  - Restate the fence argument as the reason the extra ancestor leases are unnecessary, not as the reason the check is unnecessary. The fence argument itself is sound; see §2.
  - The same correction applies to any test or requirement text derived from L276.
- **Closure test.**
  1. Write the no-head gap fixture (`A@2`, `C@1`, `A@3` numeric `sample`) with the pre-slice-0 writer, or produce it as a records-3 fixture.
  2. Convert it and recover.
  3. Create a single overlay child of `C`.
  4. Verify refusal with `migration_conflict`, naming the prospective child, with no owner record, registry entry or ordinal.
  5. Verify that the same creation as a COW child of `C` is admitted.
  6. Verify that a single overlay child of a conflict-free parent is admitted under today's owner-plus-child leases, while a different process holds an open transaction on a grandparent.

## 2. Invariant analysis

### Attacks on the single-parent exemption that failed

- **Fence completeness.** Every handle `X` that is overlay-only-reachable from a single-overlay child `E` of owner `P` is also overlay-only-reachable from `P`. So `P` is a live receiver of `X`. Under the revision, the committed-definition scan follows all live edges (§5, L228–233). `X`'s schema publication of any kind (migration or structural; §6, L291–293) therefore puts `P` in its fenced set and needs `P`'s writer lease from final recheck through commit.
- **Both interleavings with that fence.** Leases never wait, so there are two cases:
  - **Birth holds `P` first.** `X`'s publication is refused at recheck.
  - **`X` commits first.** The birth acquires `P` afterwards and captures `X`'s new schema, provided the capture is taken under the lease. The doc says so: "the Engine structural check runs while the leases are held".
  - **Birth commits between `X`'s assessment and its final recheck.** The final rescan includes `E`.

  No ancestor schema change can escape a single-parent birth. The exemption from extra leases is safe. Only the skipped check (P2-4) is not.
- **A parent that is itself multi-link.** A single child of a mixed parent `P` reaches `P`'s secondary ancestors only through `P`. Those ancestors fence `P` as a receiver reached through its secondary link, so the argument above holds.
- **Single-parent COW child.** It has no live fallback, so neither the check nor the extra leases are needed. The argument above holds.
- **Self-refusal.** The admission owner lease is handed to the creation writer (L279–281). Per FILES-30 and FILES-38, a second acquisition would refuse, so this handoff is required, and the doc specifies it.

### Re-traced round-1 counterexamples

- **Same-value rewrite and tombstone (P2-1).** `last_write` supplies `R@5` and the `C@3` tombstone change, so `D` reads the design's result.
- **Interleavings A and B (P2-2).** Both are excluded because all four format items sit in the atomic set and a Core-only bump fails a gate.
- **`A`/`P`/`C` secondary receiver (P2-3).** It is discovered by the new scan in slice 3, and fenced and gated with two sessions in slice 4, before any merge to `main`.
- **Lazy fallback and marker (P3-3, P3-4).** Both are now conditioned on persisted sources and the stated invariants.

### Round-1 failed attacks, still holding on the revised text

- the frontier definition and its replay availability
- crash atomicity of the frontier with the unit metadata write
- no AB-BA deadlock, because leases never wait
- maintenance exclusion order (re-stated at L294–295)
- reuse of `check_structural_fallback`, with the walk now explicit as the "overlay-only closure through each live direct link" (L258–259)
- derived-set keying
- the "no new member repository" verdict

## 3. Risks and next action

- **Required revision.** P2-4 is a one-paragraph change to §6 plus the closure test above. It keeps the operator's lease scope.
- **Residual risks, nonblocking:**
  - The busy-unit `WriterBusy` diagnostic needs a carrier. Today `core::WriterBusy` holds no unit, so Core, core-py and the shared-py error mapping may need a row once the spelling is chosen.
  - The multi-link refusal rate stays an open measurement, with the FILES-39 fence as the recorded fallback.
  - The per-field decisions on embedded flat captures remain a slice-2 obligation.
- **Target.** `main`, GyldanDB alpha. The atomic set lives on an integration branch, and no release slot is assigned.
