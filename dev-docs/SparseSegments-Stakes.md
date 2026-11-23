# Sparse segments amendment: review package and stakes

**Outcome (2026-11-23):** review GO from both axes at revision 5, sha256
`62517df7548730f64534850b5ae2e756c0fde279d952e47ba562779ca7bc3c7b`, after two
remediation rounds (revisions 4 and 5). Rounds: ReviewConsistency /
ReviewSafety (NO-GO, 6 P2 + 16 P3), -2 (NO-GO, 3 P2 + 6 P3, all new),
-3 (GO, 2 P3 open). No architectural root cause was found in any round.
Triage: `SparseSegments-Triage.md`, `SparseSegments-RemPlan.md`,
`SparseSegments-RemPlan-2.md`.

Lane owner: main session, 2026-11-23. Process: the review-loop skill, used in
the "anywhere else" mode, because this workspace has no
`CurrentProgramCheckpoint.md` or `AgentProcessRules.md`.

## The object

- `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md` in the workspace root, revision 3,
  with decisions D1–D8 recorded on 2026-11-23.
- The file is untracked, and the user has not asked for a commit. The object is
  therefore settled by content hash instead of by commit:
  sha256 `5f529aca8f94b4e3fff4d0a35ca6d3e34587f37fff42d1628de810548af220ea`
  (906 lines). Reviewers verify the hash at the start and at the end.
- The controlling documents are read at these member revisions, with
  `git -C <member> show <sha>:<path>`, so other lanes' commits cannot move
  them:

| Member | Revision |
|---|---|
| gyldan-files | `f0a2342` |
| gyldan-mapped | `ae3bbfe` |
| gyldan-generations | `913d38b` |
| gyldan-shared | `6c513ed` |
| gyldan-core | `b58360f` |
| gyldan-engine | `a305cf3` |
| gyldan-python | `fff5637` |
| gyldan-space-probe | `e6489f7` (evidence; one untracked working-tree file is out of scope) |

## Stakes

- **What it is.** A draft amendment to frozen requirements (FILES-43 and
  MAP-12) and new requirements (FILES-74 to FILES-76, MAP-96), with dependent
  contract changes in generations, shared, core, engine and python. Dual review
  is mandatory: it amends frozen contracts and touches durable state.
- **The decision that depends on it.** Whether the amendment is applied to the
  requirement files of gyldan-files and gyldan-mapped and implementation
  starts, with V1–V7 still to run.
- **What a wrong object costs.** A published generation that refers to a store
  the disk never held (data loss); faults that end the process where the text
  promises containment; a signal or SEH handler that hides real faults; churn
  across seven members' contracts. The implementation would be built against
  it.
- **Are its users adversarial?** No. The users are Gyldan's own writers and
  downstream applications. The hazards are full volumes, other processes
  sharing the files, and third-party signal handlers (Python's
  `faulthandler`, crash reporters).
- **Operator stance.** The user does not want new mechanisms or tests invented
  beyond what the outcome needs (said for D6 and D3).
- **Token budget.** About 300k reviewer tokens for round 1, both axes
  together. Remediation re-verdicts go to the same two reviewers.

## Reviewers

| Axis | Report |
|---|---|
| Consistency | `dev-docs/SparseSegments-ReviewConsistency.md` |
| Safety | `dev-docs/SparseSegments-ReviewSafety.md` |
