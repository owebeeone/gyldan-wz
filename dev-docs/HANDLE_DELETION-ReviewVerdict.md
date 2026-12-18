# Online handle deletion review verdict

**Status: Review complete, NO-GO at `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c`.** Target `main` for a GyldanDB alpha. This verdict covers the design and test strategy. The deletion protocol remains a draft.

## Reviewed revisions

| Round | Design revision | Consistency | Safety |
| --- | --- | --- | --- |
| 1 | `054924536d7c5cbbefb4dba58d00bd463371e72c` | [NO-GO](HANDLE_DELETION-ReviewConsistency.md) | [NO-GO](HANDLE_DELETION-ReviewSafety.md) |
| 2 | `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c` | [NO-GO](HANDLE_DELETION-ReviewConsistency-2.md) | [NO-GO](HANDLE_DELETION-ReviewSafety-2.md) |

The [first remediation](HANDLE_DELETION-RemPlan.md) addressed the original Windows directory barrier, file substitution during removal, survivor enumeration, target-local drain, Gadren handoff, Main close, and management discovery cases. The reviewers retraced those cases. The original post-durability interruption before derived publication is also covered in the revised admission rule. The journal still needs a rule that distinguishes observable tail bytes from durable authority, as recorded below.

## Open design blockers

| Severity | One root cause | Review evidence and disposition |
| --- | --- | --- |
| P1 | A readable Main journal tail can be mistaken for durable purge authorization. | Consistency P1-1 and Safety R2 P1-1 independently reproduce the same failure. A resumed unlink can survive a power loss that drops the unsynchronized authorization. Accept as one blocker. Existing Shared recovery distinguishes readable commits from protected commits, but the draft does not make that distinction a purge precondition on takeover. |
| P2 | A reverse dependency can become durable after the eligibility check has returned a negative result. | Safety R2 P2-1. Engine can prepare a child and append its birth and secondary-parent capture in a surviving journal before that journal is protected. Recovery can later adopt the capture. Accept as a distinct dependency-proof blocker. Stabilizing Main alone does not settle that survivor journal. |
| P2 | Ordinary file identity checks can validate a symlink referent while deletion affects only its name. | Consistency P2-7. CAT-63 permits member links. The current Files open and unlink paths can refer to different objects even in a quiescent catalog. Accept as a file-ownership boundary distinct from the cooperative replacement race addressed in round 1. |
| P2 | A stable offline copy can contain an interrupted purge it has no authority to finish. | Consistency P2-8. CAT-62 and the documented offline-copy route allow separate copies. A copied partial purge binds authorization to the unavailable source namespace. Accept as a recovery and compatibility blocker, with no requirement to grant the copy authority over source files. |

The Consistency reviewer classified the purge-authority, link-entry, and offline-copy findings as three materially new architectural roots. The Safety reviewer independently classified the survivor-journal dependency proof as another root. The review-loop stop condition applies. The next design needs a coherent durable-authority and recovery model before implementation can start. This review leaves that redesign decision open to the operator.

Consistency P3-2 records a separate diagnostics follow-up. Gadren should expose a recording-scoped reason when opt-in retention withdraws a Bucket but Shared refuses deletion before retirement. A refusal and an operation waiting on readers have different remedies. This finding does not block design acceptance on its own.

## Evidence boundary

This was a review of committed design text and source contracts. Both pairs of reviewers verified their tuples at the start and end. No executable deletion implementation, filesystem qualification, or destructive test was part of this package.
