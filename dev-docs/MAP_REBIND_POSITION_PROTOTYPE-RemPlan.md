# Map rebind position prototype remediation

The initial prototype demonstrated exact position carry through forced replay. Both independent reviewers returned NO-GO on workspace `8898cf1b8911e9a75d8a07dc432e68cdcded5543` and Engine `04c74edeb4226e12c9db5e9e61c8e2db3658f9ca`. [Code review](MAP_REBIND_POSITION_PROTOTYPE-ReviewCode.md) · [State review](MAP_REBIND_POSITION_PROTOTYPE-ReviewState.md)

| Finding | Disposition | Closure test |
| --- | --- | --- |
| State P2-1 | Select a recorded activation only when its prerequisite capture is covered by the requested view. An inapplicable newer header must leave the older eligible one selectable. Keep invalid in-range evidence on the existing refusal path. | The overlay activates its own map, then deletes a late key. The newer root rebind carries the current smaller map. An explicit version selecting the overlay before deletion and root after rebind reads the old key in its original position live, warm, and after forced replay. The current overlay still omits the deleted key. |
| Code P2-1 | Use the replay decoder’s actual commit budget to check the combined body before publication when it contains a carry. Refuse the whole rebind if the body cannot be replayed. Keep admitted owner and overlay headers complete. | With 700 keys and five direct overlays, the old prototype commits a combined body that forced replay refuses as `journal_invalid`. The revised prototype must refuse before advancing any version or publishing a rebind commit. A forced rebuild of the unchanged prior captures must pass. |
| Code P3-1 | Limit the experiment to collections with a planned genuine parent activation. | A populated overlay over an empty root map keeps its own order through a root rebind, and the root journal records no carry for that collection. |

Qualify the original four-key case again. This remediation addresses the prototype findings. Future production adoption still needs carry-specific validation evidence and provider coverage.

[Mixed-version scratch probe](/C:/Users/gianni/.codex/review-checkpoints/gyldan-baseline-source-eekup0xi/rebind_older_overlay_probe.py) · [Replay-budget scratch probe](/C:/Users/gianni/.codex/review-checkpoints/gyldan-baseline-source-eekup0xi/rebind_replay_budget_probe.py)
