# Map rebind position prototype — State re-verdict, remediation round 1

**Review object:** DRAFT `dev-docs/MAP_REBIND_POSITION_PROTOTYPE.md` at workspace `6bf6b74bf1cd654969b1deb231d0894845a1e96b` and Engine `b182e79d4591d53bc37b63b52efff9566942efdb`.

**Date:** 2026-11-30

**Axis:** Durable publication, captured-version semantics, and restart. Independent, adversarial, read-only.

**Verdict: GO for the bounded native prototype.** State P2-1 is closed. The remediated prototype preserves the exact placement in the qualified current and historical captures and refuses an oversized compound commit before publication. Production integration on `main` for the next GyldanDB alpha remains unaccepted. It needs carry-specific validation authority and evidence. The historical map-continuity NO-GO remains in force.

## 0. Evidence base

I verified the eight HEADs and their name-only deltas against the `gyldan-rebind-review-1se1qya4-tuple.json` manifest at entry and exit. The tuple was stable. All member worktrees were clean, and the workspace root listed only the seven nested member directories. `git diff --check` passed in the members. At the root it flagged only two Markdown hard breaks in the prior State report, which was filed verbatim.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `6bf6b74bf1cd654969b1deb231d0894845a1e96b` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `b182e79d4591d53bc37b63b52efff9566942efdb` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `d0b092b7f9cc0d237c3650fb73f627cf867897a2` |
| gyldan-shared-py | `0a9e7a0350445de5d94664e470729a792a1ed9a1` |

I read the revised draft and merged remediation plan, the Engine delta in `database.h` and `model_view.h`, and the Shared Python fixture delta. The main trace covers `model_view.h:660–707, 821–883`, `database.h:1273–1380, 1423–1511, 2541–2557, 4420–4445, 4793–4866`, Core `record_codec.h:28–49, 599–609, 622–659`, and Shared `native_replay.h:30–43` and `engine_recovery.h:227–264`. I checked the revised test cases at `tests/test_map_rebind_position_prototype.py:73–298` and the existing owner-omission control at Engine `tests/database_test.cpp:2507–2552`.

I ran no builds or tests and opened no catalogs. The lane owner independently reproduced my original mixed-version failure live, warm, and after forced replay, then qualified the corrected result on all three paths. The lane owner also qualified the original exact carry and the oversized refusal followed by rebuilding the prior working roots. The consecutive-skip analysis below is a source trace.

## Problem, requirement provenance, and scope

The original task asks whether a parent rebind can durably carry the exact prior placement of a surviving key in an unchanged direct overlay. P2-1 showed that the initial carrier could disturb another supported capture by suppressing its earlier eligible header. Eligibility and retained-root lookup are therefore necessary to preserve explicit-version reads while demonstrating the requested carry.

The owner-activation gate confines the experiment to the same collection as a planned genuine parent activation. The empty-root control shows a supported route that needs no carry when the root plans no activation for that collection. The native replay budget check addresses a reproduced failure in which the combined body could become durable and subsequently fail to decode. It uses the existing Core decoder and recovery limits. The remediation changes Engine, native tests, and the draft. It introduces no wire field, child-journal dependency, or new publication boundary.

## 1. Prior finding closure

| Prior finding | Retrace | Disposition |
| --- | --- | --- |
| State P2-1 | The root inserts key `1` while the property is a list and activates the map in that commit. The root raw incarnation for `1` has no authored position. O changes the attachment to a compatible map and back, creating a fresh O-owned activation that includes that incarnation. Save `O_before`, then delete `1` in O and rebind R. The resulting root carry omits `1` because it samples O after deletion. In the explicit capture `[O_before, R_after_rebind]`, the selected O still exposes the original incarnation. The revised lookup rejects the new carry because its O prerequisite is newer than `O_before`, then resolves `1` through the eligible O-owned header. The current overlay still omits `1`. The second fixture variant recovers the earlier eligible header from the parent’s own retained roots. | **Closed.** The original counterexample and the same-layer recovery variant preserve the exact earlier order live, warm, and after forced replay. |

A check of the scope coordinate alone would reject the new carry in the original two-layer example, since `O_before` is the only prerequisite the selected capture lacks. The revised rule also verifies the ancestor topology and every recorded ancestor coordinate. This matters to the shared reader when a header’s prerequisite vector also names an intermediate layer. The selected scope and publisher coordinates could cover that header while the intermediate layer is still too old.

## 2. Invariant analysis

- **Retained search and supersession.** After finding an ineligible header, the search locates the oldest retained root at its numbered publication and steps to that root’s predecessor. This crosses any unnumbered later generations at the same change. The `through` bound falls below the removed publication each time, so two consecutive ineligible same-layer carries are skipped in turn and the search reaches the next eligible header or absence. A missing numbered root, incorrect owner, forward owner coordinate, or mismatched topology still refuses. An eligible newer header governs the complete scope, and the binding and raw incarnation checks remain in force. A live reinsertion cannot use a carried row for its former incarnation.
- **Exact carry and frontier.** The root still uses the reserved and rechecked live frontier through installation. The planner compares unchanged binding and interpretation, canonical key population, and winning raw incarnations, then copies the effective position token and optional recipe from the exact prior overlay capture. The original fixture compares the parent rows against the prior overlay and root journal rows, including the absent recipe. The gate now requires a planned genuine owner activation for the same collection before planning any carry.
- **Atomic budget refusal.** Engine encodes the complete body with both owner and carry headers, then runs the default `CommitBody::decode` before private apply or the durability callback. Native recovery uses that same default budget. The refusal reaches the preparation rollback path while the reserved frontier is still held. Neither model root nor numbered rebind commit advances. The oversized native control checks the root and five overlay versions, the existing journal rows, and rebuild of all six prior working roots.
- **Genuine activation and recovery dependencies.** Replay still demands the exact preceding publisher suffix. For a genuine owner activation, it validates the final binding, full key population, and row incarnations. A remaining overlay carry cannot satisfy the required owner header if that header is stripped. Replay applies recorded rows without allocating positions or opening a descendant journal solely to interpret the carry. Parent-local collision and recipe consistency checks still apply where the parent has both claims.

## 3. Risks and next action

Accept the exact tuple as the bounded native prototype. Parent-only replay still cannot establish that a structurally valid descendant carry exactly matches the prior effective positions, or detect an omitted carry for an unchanged binding. Production acceptance needs a defined carry authority and a policy for verifying descendant evidence while preserving parent-only recovery. Recipe-bearing positions, population changes, reference-provider parity, deeper propagation, and realistic carry costs remain outside the qualified experiment.