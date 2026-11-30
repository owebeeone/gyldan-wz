# Map schema-link continuity verdict

**NO-GO for the local candidate targeting `main` for the next GyldanDB alpha.** Both reviewers declined acceptance at workspace `4a9068da311132f0a6d8936edcfcaebac7ef9156` and Engine `6043008986ded23da4adf902c5ff9c749d70b18f`. State identified an additional architectural root cause at the final bounded gate. The two remediation rounds are complete. [Exact eight-repository tuple](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru-tuple.json)

| Gate | Code | State |
| --- | --- | --- |
| Initial correction | [NO-GO](MAP_SCHEMA_LINK_CONTINUITY-ReviewCode.md) | [NO-GO](MAP_SCHEMA_LINK_CONTINUITY-ReviewState.md) |
| First remediation | [NO-GO](MAP_SCHEMA_LINK_CONTINUITY-ReviewCode-2.md) | [NO-GO](MAP_SCHEMA_LINK_CONTINUITY-ReviewState-2.md) |
| Second remediation | [NO-GO](MAP_SCHEMA_LINK_CONTINUITY-ReviewCode-3.md) | [NO-GO](MAP_SCHEMA_LINK_CONTINUITY-ReviewState-3.md) |

The original State P2-6 replay blocker is closed on its reported sequence. When an overlay moves an inherited schema link with the same definition, live commit and replay now derive the same binding. Its dependent map retains its placement through a real warm reopen and forced journal rebuild. The selected older-ancestor version also retains its own map order. Both reviewers independently confirmed the separate-commit middle-overlay value-copy failure in the first remediation. The second remediation closes that sequence. [Independent qualification script](/C:/Users/gianni/.codex/review-checkpoints/gyldan-baseline-source-eekup0xi/qualify_schema_link_continuity.py) · [Explicit ancestor probe](/C:/Users/gianni/.codex/review-checkpoints/gyldan-baseline-source-eekup0xi/explicit_older_ancestor_probe.py)

## Confirmed blockers

| Finding | Observed on the final candidate |
| --- | --- |
| Code P2-3, joined upper scope | A reference-provider join owns its map over two parents sharing the same root. With an initially empty upper map, late list keys traverse `8, 0, 3, 1`. After the root converts the same definition to a map, the live join returns `0, 1, 3, 8`. The fixed older join still returns `8, 0, 3, 1`. A native descendant created after a correct parent conversion also loses the order its immediate parent still exposes. |
| State P2-7, copy and rebind in one commit | A middle overlay updates an inherited list key and rebinds to a different map in the same commit. The leaf keeps the original map but reports `missing map placement` on live read, warm reopen and forced replay. |
| State P2-8, recorded position after takeover | A root inserts a key while its property is a list and activates it as a map in the same commit. The upper map can read the recorded position. When the root later rebinds the property to a different definition, the unchanged upper map loses access to that position. Native live, warm and forced-replay reads each report `missing map placement`. This is a separate recorded-activation retention problem from the raw position and copy proofs. |

[Native scratch reproduction](/C:/Users/gianni/.codex/review-checkpoints/gyldan-baseline-source-eekup0xi/inherited_link_with_activation_probe.py) · [Joined reference scratch reproduction](/C:/Users/gianni/.codex/review-checkpoints/gyldan-baseline-source-eekup0xi/joined_owned_map_late_key_probe.py)

The review gate requires a new design decision for retaining a later lower activation's exact position when an upper map keeps its binding and the lower scope changes. A provisional reference-only change that passes an inherited join probe is saved in scratch. The working source matches all 102 paths recorded in the reviewed candidate. The provisional change addresses propagation through an existing upper scope and leaves the join-owned and recorded-position blockers open. [Provisional scratch source](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-joined-propagation-draft-3345b004/gyldan-test-py/src/gyldan_testing/map_order.py)

## Final qualification

| Suite | Result |
| --- | --- |
| Engine Release CTest | 55 passed, including rejection of malformed stable-map placement and omitted raw or dormant owner activation |
| Shared Python | 214 passed, 8 skipped |
| Python and reference provider | 460 passed, 1 skipped |
| Independent native closure probes | 15 passed, including nested overlays, explicit older ancestry, and forced rebuilds |
| Independent remaining regressions | Native live and durable State repros reproduced. Joined reference and later-born native propagation regressions reproduced. |

The tested Windows extension SHA-256 was `97ac515c25a5c1b01455d48f966258be5d962220a1dd7077e4349681cb93324b`. Its fixture SHA-256 was `cc4b62b861a7bbdf56a1eca0c6050b6581f48e61632778de4334c261ccac7632`. Earlier broad test invocations exposed scratch packaging errors involving the isolated subprocess package paths and the CLI launcher. The final Shared Python result is from a complete scratch installation using the exact candidate. All reproduction and recovery work used fresh scratch catalogs. The implementation remains local.
