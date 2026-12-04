# Native handles with mixed parent links — Safety-axis review, round 5

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at gyldan-wz `89c18b221d71d8143208442fb12d2c17fbdeed3e`, blob `808a9460cd42f9a6779f7599347bfba505d27849`. Draft-stage design, round 5. Prospective target `main` (GyldanDB alpha, release slot unassigned). Changed range under review: `2a109f70e0e6aae841e87756022b90ed865f7cc4..89c18b2`.
**Baseline:** Member repositories were read with `git -C <member> show <sha>:<path>` and `git grep` at gyldan `0bd5385e`, gyldan-core `f2305478`, gyldan-engine `53901d62`, gyldan-core-py `8cdaf7d8`, gyldan-python `777b2dc0`, gyldan-test-py `45e2b148`, gyldan-shared `29ecf672`, gyldan-shared-py `8987b889`, gyldan-catalog `006c256a`, gyldan-journal `6ba51a0a`, gyldan-mapped `39be3d15`, gyldan-store `955a6540`, gyldan-query `2acc9a6e`, gyldan-docs `38cba30e`. The full SHAs matched the assigned tuple both at the start and at the end of the review. The draft was read with `git show 89c18b2:<path>`.
**Date:** 4 December 2026
**Axis:** Safety: what the text permits to go wrong in admission, concurrency, conversion and recovery. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO.** 0 P0, 0 P1, 0 P2, 2 P3. Both P3 findings are text and qualification fixes that can be made during implementation planning. Neither blocks starting implementation.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| S-P2-1 (round 4, on `2a109f7`); same defect as C-P2-1 | **Fix.** Add owner `Child` admission to the structural publication invariant. The check uses `copy_compatible` and the coordinated creation capture, and holds coordination until the owner decides. A refusal leaves the child invisible, adds no registry entry and consumes no ordinal. Replay keeps the recorded-evidence boundary. | **Re-traced.** Setup: `R` holds `Instrument` and record `i`. Sibling overlays `P` (optional text `sample`, UUID `p`) and `A` (optional numeric `sample`, UUID `a`) are both committed, with no concurrent schema writer. Creating `C` over live owner `P` (first) and live secondary `A` reaches the creation path at lines 721–725, which now applies the structural check under creation coordination. Line 501–503 lists child creation as a publication invariant. Lines 507–513 compare `C`'s effective binding (`P`'s text definition, by first-link precedence) with every binding reachable through live links. That set includes `A`'s numeric `a`. `copy_compatible` requires equal definition UUID and type (Engine `migration.h:71–77`), so `p ≠ a` is a conflict. Creation is refused before the owner record. `C` stays invisible, gets no owner registry entry and consumes no creation-order position (lines 515–517 and 724–725). `A`'s later write `sample = 7` therefore never reaches a durable `C`. Variants traced: the same type with independent UUIDs is refused; a shared definition is admitted; with the `A` link frozen, the birth is admitted because no future fallback exists (lines 510–512). The qualification at lines 915–925 matches. | **Closed** (static review). See P3-2 for one untested variant with the same root cause. |
| C-P2-2 (Consistency finding; checked here under the legacy-merge review area) | **Fix, per the operator's decision.** Converted merges carry no source ordering evidence. | Traced the legacy example at lines 306–314 and its qualification at lines 940–946. See §2. | Fix holds on the Safety axis. |

## Changed-range analysis

`git diff 2a109f7 89c18b2 -- dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` adds 117 lines and removes 15. `git diff --check` is clean. The changes:

1. **Status header** (lines 3–7). Text only.
2. **Contract inventory** (lines 100–108): adds PYC-34, SHR-101 and SHR-64. All three IDs exist at the pinned SHAs (Core-py `REQUIREMENTS.md:170`; Shared `REQUIREMENTS.md:524,551`). This implements C-P3-1.
3. **Causal rule, legacy merge evidence section, history, merge, replay and upgrade bullets** (lines 179–181, 285–320, 639–640, 688–689, 755–756, 787–789). Each change implements the operator's C-P2-2 decision.
4. **Child-creation structural check** (lines 501–517, 723–725, 915–925). This implements S-P2-1.
5. **Phase 2 native effective-history entry point** (line 801). This implements C-P3-2.
6. **Phase 4 conversion results and legacy qualification** (lines 803, 940–946).

Every change falls within the approved dispositions. **No new architectural root cause was found.** The birth check is local to the new receiver and reuses the existing predicate and admission coordination. The legacy marker is a per-record evidence withholding that the operator decided. The one editing defect, a paragraph split, is P3-1.

## 0. Evidence base

**Commands run**
- Tuple checks: `git rev-parse HEAD`, `git rev-parse HEAD:dev-docs/MIXED_PARENT_HANDLES_DESIGN.md`, and `rev-parse` in each member, at both start and end.
- `git diff --stat` and `git diff 2a109f7 89c18b2` on the design, and `git diff --check`.
- A full read of the design at `89c18b2` (974 lines).

**Prior-round inputs read**
- `MIXED_PARENT_HANDLES-ReviewSafety-4.md`
- `MIXED_PARENT_HANDLES-Triage-4.md`. The operator approval is recorded there as "settled 4 December 2026".
- `MIXED_PARENT_HANDLES-RemPlan-4.md`

**Pinned sources read**
- Engine `database.h:3700–3800` (current child creation): it allocates the UUID, prepares and commits child storage, and only then commits the owner record. The label derives from `child_ids.size()+1` and is consumed only on success.
- Engine `database.h:3940–4200` (current merge): a merge writes one `Records::merge(child, parent, source.version(), destination.version())` record and no `Begin` record. Begin records are written only at `transaction.h:497` and in `bootstrap_unit` (`database.h:3504`, a root's own coordinate).
- Engine `migration.h:60–90` (`copy_compatible`) and `migration.h:505–545` (`check_structural_fallback`): it compares each live ancestor pin's whole effective `target->graph`, and checks the first COW-moded ancestor before it breaks.
- `JOURNAL_FORMAT_UPGRADE_DESIGN.md:1–80`: conversion to a separate destination, the original left intact on interruption, current-format journals preserved, and an upgrade-required refusal on normal open.
- `git grep` for PYC-34, SHR-64 and SHR-101 in Core-py and Shared `REQUIREMENTS.md`.

The analysis is static. No builds or tests were run, as the read-only rules require.

## Problem, requirement provenance, and scope

**Requested outcome.** The operator asked for ordered direct parent links, each live or COW, with ordered precedence and pinned shared-root captures. A newly incompatible live binding must be refused where it is introduced, even with no stored value. For this round, the operator also decided that converted pre-mixed-parent merges carry no source ordering evidence (Triage-4, "Operator decision for C-P2-2").

**Necessity of the round-5 changes**
- The birth check is the minimal local means of enforcing the operator's existing refusal invariant at the one publication that can create live fallback without a schema change. It needs no index, no catalog-wide scan and no new infrastructure. It reuses the existing `copy_compatible` predicate and the existing creation and admission coordination (lines 438–448).
- The legacy marker is the operator's chosen remedy for a demonstrated change to historical results. It is required by AGENTS.md: every shipped journal format needs a tested conversion path, and the upgrade design's preservation guarantee applies.

**Scope.** No dependency or infrastructure prerequisite was added. Only the design document changed; member repositories were used as evidence only. No unauthorized expansion was found. The capture wire encoding, the selector and fault spelling, the audit API shape, owner-only listing, the `require_repair` default and the legacy-merge outcome are deferred or operator decisions. They were not reported, except where the text permits an implementation error (P3-2).

## 1. Findings

### [P3-1] The "Child creation" paragraph absorbed the general publication-invariant rules

- **Location.** Lines 501–529. The bold "**Child creation.**" lead-in (line 505) was inserted between "including definitions without a migration head." and "Apply it under both `require_repair` and …" with no paragraph break.
- **What moved.** Several rules that apply to every structural publication now sit inside the birth paragraph:
  - applying the check under both policies;
  - "Recheck the current publications and topology … through the publisher's durable commit, so a newly admitted or changed live receiver cannot escape the check";
  - the `migration_conflict` diagnostic fields (receiver, ancestor, live path, concept and slot, both definitions);
  - keeping the old schema, versions, ownership and captures intact;
  - "Merges receive the same refusal".
- **Violated invariant.** The structural refusal, its recheck through the durable commit and its diagnostic must apply equally to ordinary direct schema commits, explicit migrations and schema-changing merges. That is the closure of the round-3 Safety P2, re-confirmed in round 4.
- **Reproduction.** Read lines 501–529 as structured. An implementer who scopes requirements by their bold lead-ins could attach the recheck-through-commit and diagnostic requirements only to child creation. The literal text then also says the births are checked "under both `require_repair` and … `retain_existing`", although births take no migration policy.
- **Impact.** The design is not wrong once reconstructed: lines 426–448 and the qualification at lines 904–909 still require the publication recheck. But it is the controlling paragraph for the invariant that closed the prior two rounds' P2 findings, and its structure now misattributes scope. This creates a documentation-driven risk that the ordinary-edit path ships without the through-commit recheck or the specified diagnostic.
- **Required correction.** End the "Child creation." paragraph after "no creation-order position is consumed." Restore "Apply it under both `require_repair` …" through "Merges receive the same refusal while the structural conflict persists." as a separate paragraph that applies to all four publication kinds. If the conflict diagnostic should also apply to births, say so in the birth paragraph.
- **Closure test.** Textual: the bold birth paragraph contains only birth-specific rules, and the policy, recheck and diagnostic sentences sit in a paragraph governed by the line-501 invariant list. The existing ordinary-edit qualification bullet (lines 889–896) already checks the diagnostic for the direct-edit path.

### [P3-2] The birth check's binding set is ambiguous for a live parent whose conflicting binding comes through that parent's own COW link, and no test covers it

- **Location.** Lines 507–512: "compare the prospective child's effective bindings with every binding reachable through its proposed live links … A COW link contributes its frozen bindings to the child's effective schema but no future fallback". The rule at line 476 says "A frozen COW link stops a route". The qualification at lines 915–925 has no such case.
- **Violated invariant.** A newly live writer whose effective binding conflicts with the receiver's winning binding must be refused at birth. A writer reached by overlay-only links writes under its own effective schema, which includes bindings it inherits through its own COW links.
- **Reproduction (state sequence).**
  1. `R` holds `Instrument` and record `i`, with no `sample` binding.
  2. `Q` overlays `R` and defines optional numeric `sample` (UUID `a`).
  3. `A` is created with a COW link to `Q` after that commit. `A` has no local `sample` definition, but its effective schema carries `a`.
  4. `P` overlays `R` and defines optional text `sample` (UUID `p`).
  5. Create `C` with live owner `P` first and live secondary `A`.

  Under a literal reading, the route `C → A → Q` crosses a COW edge, so `a` is "not reachable through live links" and is excluded. `C` is admitted with effective text `p`. `A` then writes numeric `sample = 7` on `i`, which its effective schema permits without any schema publication. A fresh `C` capture reaches that write under its text binding. This is the S-P2-1 failure, reached through a different route.
- **Why P3 and not P2.** The correct reading is "the effective bindings of each handle reachable from the child by overlay-only links." The draft says to use "the same rule", and the cited existing check implements exactly that reading: `check_structural_fallback` (Engine `migration.h:505–545`) compares each live ancestor pin's whole effective `target->graph`, including frozen-inherited definitions, and checks the first COW-moded ancestor before breaking. A faithful port therefore refuses this case. The defect is an ambiguous sentence plus a missing regression test, not a wrong rule.
- **Required correction.** In the birth paragraph, state that the compared set is the effective bindings of every handle reachable from the child by overlay-only links, including bindings those handles inherit through their own COW links. A COW link stops only the propagation of *its parent's* future writes.
- **Closure test.** Add the sequence above to the structural live binding qualification at lines 915–925. Expect refusal before the owner record, with no listing entry or ordinal. Add a control in which `C`'s link to `A` is itself COW, which is admitted.

## 2. Invariant analysis

### Birth admission: attacks that failed

- **Race with a parent schema commit (multiple processes).**
  - If the birth goes first, it reserves `P`, `A` and their overlay-only ancestors (lines 441–444) until the owner decides (lines 514–515). `A`'s schema publisher contends on `A`'s reservation. After the birth commits, the publisher's repeated committed-definition scan finds `C` (lines 388–396 and 426–429) and refuses.
  - If the publisher goes first, the birth waits or fails admission and then rechecks against `A`'s committed numeric binding (lines 445–448).
  - Both sides acquire units in deterministic order (lines 431 and 722), so the reservations cannot deadlock.
- **Race with another birth.** A birth changes no existing receiver's bindings. A not-yet-committed child cannot be a parent, because parents must be live handles (lines 13–15). So concurrent births cannot invalidate each other's checks. "Existing receivers are unaffected by a birth" holds.
- **Uncertain owner outcome after a crash.** Cross-process coordination ends with the process. A later schema publisher's scan checks each definition against its owner publication. Unavailable owner evidence is reported as incomplete coverage rather than assumed uncommitted (lines 395–396). Outcome recovery uses the owner journal and attempt identity (lines 729–730). Neither path lets an uncertain birth escape the check.
- **Partial state on refusal.** The check precedes "any owner record or ordinal" (line 725). The pinned Engine derives the label and ordinal from the committed `child_ids` (`database.h:3727–3728`). If an implementation prepares child storage before the check, that storage is unadopted and invisible under Shared's adoption-before-initialization separation (lines 738–746). This is the existing failed-creation footprint, not a new state.
- **COW links.**
  - A child whose only conflicting route is its own COW link is admitted (line 924). Frozen data under an incompatible effective binding is then caught by migration-on-read refusal (lines 346–353). That outcome is deterministic, is never a silent composition, and can be repaired by a receiver-local write or tombstone.
  - A COW-first child with a live secondary carrying an incompatible binding is refused, because the live binding is compared with the child's effective (frozen-first) binding.
- **Replay.** Replay of a committed birth repeats no scan (lines 760–769 and 924–925). The recorded-evidence boundary is unchanged.

### Legacy merge evidence: attacks that failed

- **Can conversion leave other descendant evidence behind?** The equivalence argument needs the source capture to be the only recorded observation that places a descendant's write before an ancestor's later write. The pinned Engine confirms this:
  - Merge attempts journal only the Merge record with both versions, and no Begin record (`database.h:4162–4163`).
  - Begin records come only from the transaction's own captured base (`transaction.h:497`) or from root bootstrap (`database.h:3504`).
  - Migration frontiers and activation headers are not causal evidence under the rule at lines 167–176.

  So withholding the source observation removes every descendant-before-ancestor edge in a converted chain.
- **First-match equivalence.**
  - The nearest layer's eligible write has no recorded successor among the candidates, so it is causally maximal and wins ties by precedence. That is the first-match result.
  - Full merges copy effects into the destination as destination writes. A later source write is then ordered after the merge only through its own Begin capture, which gives the source's later write precedence either way.
  - Old COW children freeze a chain prefix and cannot capture descendants.
  - The equivalence holds for overlay chains, COW chains, and both selected and full merges.
- **Post-conversion merges.** A fixed view changes only if an event outside its capture orders two captured writes. That would require the later write's Begin, or its transitive predecessors, to have observed the outside event, so the event could not be newer than the capture. Lines 316–320 and 945–946 hold. Live views of converted chains do change after a new current-format merge plus a later ancestor write. That is the declared CORE-134 behaviour change (lines 97–99), not a silent change to committed results.
- **Mixed, interrupted or repeated conversion.**
  - The upgrade tool writes a separate destination, leaves the source usable on interruption, and carries current-format journals unchanged (`JOURNAL_FORMAT_UPGRADE_DESIGN.md`, tool criteria and flow steps 1–4).
  - Normal open refuses a recognized older format.
  - So a single runtime database cannot mix unconverted old merges with new ones, and re-converting a current journal does not re-mark it.
- **Recommendation (non-blocking).** The deferred encoding should include a decoder invariant: only the upgrade tool emits the marker, and replay refuses a marked merge that appears after a current-format publication in the same journal. This turns a would-be silent writer bug into a diagnosable refusal. I record it as a recommendation rather than a finding, because the encoding is deferred and the text does not permit the runtime to set the marker.

### Carry-forward

The audit and replay separation, the bounded traversal limits, owner-only navigation and strict migration approval are unchanged in the changed range. Their round-4 Safety analysis still applies.

## 3. Risks and next action

- **Residual risks.**
  - P3-1 (paragraph scope) and P3-2 (ambiguous binding set and missing birth fixture) should be fixed in the text before implementation begins. Both are one-paragraph edits plus one qualification bullet.
  - The marker's decoder invariant belongs in the deferred encoding work.
  - Births reserve every overlay-only ancestor until the owner decides, which can delay ordinary writers on deep live ancestries. This is an accepted liveness cost, not a correctness defect.
- **Next action.** Implementation may start from this text. Fold the P3-1 and P3-2 corrections into the first implementation-planning revision, and add the P3-2 sequence to the structural qualification.

**Tuple confirmed unchanged at review end.** The gyldan-wz HEAD, the design blob and all member HEADs matched the tuple above.
