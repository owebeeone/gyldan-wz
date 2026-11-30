# Map rebind position prototype — Code-AXIS RE-VERDICT

**Review object:** Revised DRAFT *Carry existing overlay positions in a parent rebind*, workspace `6bf6b74bf1cd654969b1deb231d0894845a1e96b`, Engine `b182e79d4591d53bc37b63b52efff9566942efdb`. [Controlling draft](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/dev-docs/MAP_REBIND_POSITION_PROTOTYPE.md>)

**Date:** 2026-11-30

**Axis:** Architecture, interfaces, call graphs, and wire compatibility. Independent, adversarial, and read-only. This verdict relies on no other current-round report.

**Verdict: GO for the bounded native prototype.** Code P2-1 and P3-1 close, with no new Code findings. Future production integration on `main` for the next GyldanDB alpha requires separate design and qualification. The historical continuity NO-GO remains in force.

## 0. Evidence base

I verified all eight HEADs and name-only deltas against the manifest at entry and exit. Member worktrees were clean. The workspace root listed the seven nested member directories as untracked. `git diff --check` passed for both changed members. At the workspace root it flagged two Markdown hard-break spaces in the verbatim prior State report. I read the committed draft and remediation plan with `git show`, used `git diff` for the remediation, and traced the current source with `Get-Content` and `rg`. I made no writes, builds, test runs, or catalog opens. [Frozen manifest](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4-tuple.json>) · [Merged remediation plan](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/dev-docs/MAP_REBIND_POSITION_PROTOTYPE-RemPlan.md>)

| Repository | Frozen HEAD |
| --- | --- |
| Workspace | `6bf6b74bf1cd654969b1deb231d0894845a1e96b` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `b182e79d4591d53bc37b63b52efff9566942efdb` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `d0b092b7f9cc0d237c3650fb73f627cf867897a2` |
| gyldan-shared-py | `0a9e7a0350445de5d94664e470729a792a1ed9a1` |

The comparison baseline was the prior prototype at workspace `8898cf1b8911e9a75d8a07dc432e68cdcded5543` and Engine `04c74edeb4226e12c9db5e9e61c8e2db3658f9ca`. The source delta is Engine `database.h` and `model_view.h`, plus the Shared Py prototype regression. The lane owner reproduced the oversized durable body’s forced-replay refusal on the initial artifact. The revised artifact refused the same transaction before version or committed-activation changes, then rebuilt all six working roots. The lane owner also qualified exact-row replay, the empty-owner control, and mixed older-overlay reads.

## Problem, requirement provenance, and scope

The operator requested a native proof that a direct root rebind can record a continuing overlay key’s existing position and recover it from the journal. In historical State P2-8, the key’s first usable position comes from the root’s list-to-map activation. The overlay’s prior activation and link takeover predate that key. A later root rebind makes the recorded lower position unreachable in the overlay’s ordered projection.

The existing activation record and reserved publication frontier suffice for the direct native case. A complete carry preserves all rows when the newer header supersedes the earlier one. The remediation uses the existing recovery decoder because the original compound body crossed its actual admission limit. It adds the requested owner-activation gate and checks captured prerequisites because a supported explicit older-overlay version can exclude a deletion already reflected in a newer root carry. These changes stay within the Engine and native fixture boundary. No new journal field, recovery budget, or publication dependency is introduced. [Historical P2-8](</E:/projects/limbo/gyldan-wz/dev-docs/MAP_SCHEMA_LINK_CONTINUITY-ReviewState-3.md>) · [Explicit historical version lookup](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-engine/include/gyldan/engine/database.h:275>)

## 1. Prior-finding closure

| Finding | Retrace and closure | Disposition |
| --- | --- | --- |
| **Code P2-1** — A compound carry can publish a body that recovery refuses | Six 700-entry headers contribute at least 121,800 CBOR items before headers and commit overhead. The final assembled body now goes through the same default `CommitBody::decode` that Shared native recovery uses. This occurs before assigning the attempted change, applying the private model, or calling the durable commit. Trusted construction already validates the canonical body. Exceeding the replay budget returns `value_too_large` through the existing pre-apply rollback path. The regression compares all six versions and the root’s prior activation rows, then displaces and rebuilds all six working roots. | **Closed** |
| **Code P3-1** — A carry could be emitted without a genuine owner activation | The owner is visited first. Only a normally planned owner header inserts the exact `(instance, property)` into the collection set that authorizes an overlay carry. An empty root map with no prior activation leaves no such entry. The regression checks the overlay’s authored order, zero root journal rows for the collection, and successful rebuild of both working roots. | **Closed** |

[Owner-activation gate](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-engine/include/gyldan/engine/database.h:1329>) · [Final-body admission](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-engine/include/gyldan/engine/database.h:1437>) · [Pre-apply rollback](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-engine/include/gyldan/engine/database.h:1506>) · [Shared replay decoder](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-shared/include/gyldan/shared/native_replay.h:32>) · [Closure tests](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-shared-py/tests/test_map_rebind_position_prototype.py:223>)

## 2. Invariant analysis

- **Visibility and supersession.** The reader validates the activation’s owner coordinate against the layer being searched. It then checks the scope’s own prerequisite and every ancestor coordinate against the requested version. When a header needs a newer prerequisite, lookup resumes immediately before its numbered publication. `numbered_root` selects the oldest root at that number, so an unnumbered registration at the same number cannot retain the header being skipped. The first eligible header per publisher still feeds the existing binding and causal-coverage comparison. A selected eligible header governs the complete scope, and each row still requires the winning incarnation. A malformed ancestry or missing numbered root follows the existing damage path. [Capture eligibility and precedence](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-engine/include/gyldan/engine/model_view.h:821>) · [Numbered root selection](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-engine/include/gyldan/engine/model_view.h:669>)

- **Historical and live reads.** The mixed-version test uses a root after rebind and an overlay before deletion. It verifies that the late key remains in its original historical position while the live overlay omits it. The test exercises both an eligible overlay-owned activation and an earlier parent-owned carry hidden by a newer header, including warm reopen and forced rebuild. The original four-key case still checks exact carried rows, genuine Q activation, a pinned view, no-op assignment, and same-value reinsertion. Its recipe field is absent. [Mixed-version regression](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-shared-py/tests/test_map_rebind_position_prototype.py:164>) · [Exact-row regression](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-shared-py/tests/test_map_rebind_position_prototype.py:73>)

## 3. Risks and next action

Proceed to the prototype verdict merge on the exact reviewed tuple.

Production integration needs a carry authority and validation contract. Parent-only replay can verify structure and coordinates, but it cannot establish that a carried pair equals the descendant’s prior effective pair or detect an omitted carry for a continuing binding. The publication budget check establishes a safe refusal boundary. It does not qualify the cost of preparing, rereading, and recording a complete map per overlay. Production scope also requires decisions about other publication paths, topology coverage, and reference-provider parity. [Replay validation](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/gyldan-engine/include/gyldan/engine/database.h:4793>) · [Prototype limits](</C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-1se1qya4/dev-docs/MAP_REBIND_POSITION_PROTOTYPE.md:56>)