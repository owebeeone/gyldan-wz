# Parent rebind position prototype verdict

**GO for the bounded native prototype.** Code and State accepted workspace `6bf6b74bf1cd654969b1deb231d0894845a1e96b` and Engine `b182e79d4591d53bc37b63b52efff9566942efdb`. The exact prototype is isolated. Future integration would target `main` for the next GyldanDB alpha and requires a separate production verdict. The historical map-continuity NO-GO remains in force. [Exact review tuple](/C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4-tuple.json) · [Historical verdict](MAP_SCHEMA_LINK_CONTINUITY-ReviewVerdict.md)

| Gate | Code | State |
| --- | --- | --- |
| Initial prototype | [NO-GO](MAP_REBIND_POSITION_PROTOTYPE-ReviewCode.md) | [NO-GO](MAP_REBIND_POSITION_PROTOTYPE-ReviewState.md) |
| Revised prototype | [GO](MAP_REBIND_POSITION_PROTOTYPE-ReviewCode-2.md) | [GO](MAP_REBIND_POSITION_PROTOTYPE-ReviewState-2.md) |

In the tested root rebind, the parent recorded the exact positions of all four surviving overlay keys in its own commit. The late key kept its raw incarnation and placement token. Its value and order survived a warm reopen and forced native journal rebuild of both the parent and overlay. The test checked that the overlay's earlier captured order persisted and that reinserting a key moved it using a new incarnation. The tested recipe field was absent. [Controlling draft](MAP_REBIND_POSITION_PROTOTYPE.md) · [Native test source](/C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-shared-py/tests/test_map_rebind_position_prototype.py)

Both first-round counterexamples were reproduced independently. A newer carry had hidden a key in an explicitly older overlay snapshot. The revised lookup skips headers that require a newer capture and can recover an earlier eligible header from the same parent. A 700-key rebind across five overlays had also written a body over the recovery decoder's limit. The revised writer checks that limit before publication, refused the rebind with `value_too_large`, and preserved all six versions. All six working roots then rebuilt from the prior journal state. The empty-owner control also passed. [Remediation plan](MAP_REBIND_POSITION_PROTOTYPE-RemPlan.md)

| Qualification | Result |
| --- | --- |
| Maintained native prototype tests | 5 passed |
| Existing focused native map, replay, and merge regressions | 29 passed |
| Engine database Release CTest | 1 target passed, including genuine owner-activation omission controls |
| Independent scratch probes | Exact carry, mixed-version history, and oversized refusal with recovery passed |

Native extension SHA-256 `74d7075dfc3e1fa929f862849d576bc223a666be94bf9b9abd284a80f4f6f93d`. The checks used scratch catalogs. The review does not establish production authority for the recorded positions. Replay of the parent journal can install a structurally valid carry. It lacks the information to compare those positions with the earlier overlay state or detect an omitted carry. Production decisions also cover reference-provider parity, deeper and joined overlays, membership changes, and the cost of full-map carries.
