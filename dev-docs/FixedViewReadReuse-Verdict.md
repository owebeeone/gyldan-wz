# Fixed-view typed read reuse — merged verdict

Status: **accepted at review-branch commit `1aec1f05f5a33337cd84f7fafc1cd40b1d93d26d` after [FixedViewReadReuse-ReviewConsistency-2.md](FixedViewReadReuse-ReviewConsistency-2.md) and [FixedViewReadReuse-ReviewSafety-2.md](FixedViewReadReuse-ReviewSafety-2.md) reported GO.** This accepts the DRAFT design and its scratch feasibility evidence only. It supports proceeding to implementation on `main`, GyldanDB alpha. It does not approve an implementation, a public API name, production qualification, a performance claim beyond the recorded scratch fixture, a merge or a push.

**Tuple:** root `c91d0c1e4b154ab6400c42fbd350fcb4606780f9`, lock blob `4526e03fbfdab81a60438ac67049f1ce3ab9485e`. Members:
- Python `5ee434b30c9946c109809b13dd773449c21fb2a7`
- Shared Py `43b83528c210bd3f3b5d2256d94ac034d1219e03`
- Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7`
- Engine `102cbf696398a18cac8a94033fef758d04ee88bb`
- Core `d8fe8089eb310d4759125515b5642659294b40f9`

Scratch Release extension SHA-256 `40ceabfed0a37d800b879a1f5650bb4df7a41e084a110339e3d6906941783e06`.

## Rounds

| Round | Object | Consistency | Safety | Merged |
| --- | --- | --- | --- | --- |
| 1 | `6083601` | GO: P3-1, P3-2, P3-3 | NO-GO: P2-1, P3-1 | NO-GO |
| 2 | `1aec1f0` ([remediation plan](FixedViewReadReuse-RemPlan.md)) | GO: all round-1 findings closed; new P3-1 | GO: S-P2-1 and S-P3-1 closed; no findings | **GO** |

The lane used one remediation round of the two allowed. Neither round-2 reviewer found a new root cause, architectural or otherwise.

**Reviewer replacement.** The round-1 reviewers were subagents of the Codex drafting session. That session could not be reached after this Claude Code session took over the lane. Two fresh same-axis reviewers replaced them, within the two-reviewer cap. Each inherited its axis's findings and re-ran the original counterexamples itself. The Safety reviewer reproduced S-P2-1 with its own script on the corrected tree:

| Read, session closed before entry | Ordinary | Original scope | Corrected scope |
| --- | --- | --- | --- |
| Unknown attribute | `AttributeError` | `NotAllowed("storage_closed")`, raised at entry | `AttributeError` |
| Known field | `NotAllowed("storage_closed")` | the same error, raised at entry | `NotAllowed("storage_closed")` |

It also exercised a real close racing admission, 300 of 300 rounds, and nested declined scopes. Both matched the ordinary path.

**Convergence.** The two round-2 axes found different nonblocking issues. The round-1 axes converged on no root cause.

## Open nonblocking items

These are recorded, not fixed. Fixing them now would change the accepted bytes.

- **Consistency round-2 P3-1.** `fixed-view-read-reuse/README.md` says the remediation "left every earlier file unchanged". In fact it appended to that README and revised the proposal. The ten files listed in the remediation plan are unchanged, so the timing evidence is intact. Correct the sentence at the next documentation touch.
- **For the implementation plan** (from the Safety round-2 risks):
  - Keep the Python session guard ahead of any native admission call, or also decline native `forked_session`.
  - A non-lifecycle storage fault during the migration-vocabulary probe would still propagate at entry.
  - Measure "no new wrappers" against the ordinary arm.
- **For the implementation plan** (from the Consistency round-2 notes):
  - Read "one per explicitly accessed edge" as one per access.
  - Tidy the remediation plan's "other rows" sentence and the `admission.py` "two declines" comment.
- **Integrated qualification** is still owed: the Python and Shared Py correctness suites, the qualification rows in the proposal, and paired Windows Release measurements. The scratch results of 36.51% lower point-read time and 43.55% lower scan time hold only for the warm fixed-snapshot fixture.

**Next action:** the operator decides whether to start implementation on `main`, alpha.
