# Online handle deletion review verdict

**Status: accepted at `41e39a8c4ba8ff13764f08e54eef4d3c80325ee1` after both final reviews reported GO.** Acceptance covers the design and test strategy for GyldanDB alpha on `main`.

The initial design received a NO-GO at `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c`.

## Reviewed revisions

| Round | Design revision | Consistency | Safety |
| --- | --- | --- | --- |
| 1 | `054924536d7c5cbbefb4dba58d00bd463371e72c` | [NO-GO](HANDLE_DELETION-ReviewConsistency.md) | [NO-GO](HANDLE_DELETION-ReviewSafety.md) |
| 2 | `f231fda479c0d0f9b3d0b3fb6bf4bc1380c3547c` | [NO-GO](HANDLE_DELETION-ReviewConsistency-2.md) | [NO-GO](HANDLE_DELETION-ReviewSafety-2.md) |

The [first remediation](HANDLE_DELETION-RemPlan.md) addressed the original Windows directory barrier, file substitution during removal, survivor enumeration, target-local drain, Gadren handoff, Main close, and management discovery cases. The reviewers retraced those cases. The original post-durability interruption before derived publication is also covered in the revised admission rule. The journal still needs a rule that distinguishes observable tail bytes from durable authority, as recorded below.

## Design blockers from round 2

| Severity | One root cause | Review evidence and disposition |
| --- | --- | --- |
| P1 | A readable Main journal tail can be mistaken for durable purge authorization. | Consistency P1-1 and Safety R2 P1-1 independently reproduce the same failure. A resumed unlink can survive a power loss that drops the unsynchronized authorization. Accept as one blocker. Existing Shared recovery distinguishes readable commits from protected commits, but the draft does not make that distinction a purge precondition on takeover. |
| P2 | A reverse dependency can become durable after the eligibility check has returned a negative result. | Safety R2 P2-1. Engine can prepare a child and append its birth and secondary-parent capture in a surviving journal before that journal is protected. Recovery can later adopt the capture. Accept as a distinct dependency-proof blocker. Stabilizing Main alone does not settle that survivor journal. |
| P2 | Ordinary file identity checks can validate a symlink referent while deletion affects only its name. | Consistency P2-7. Superseded as a blocker by the operator's scope decision that deliberately created symlinks are unsupported for handle deletion. The original report remains the record of the reviewed revision. |
| P2 | A stable offline copy can contain an interrupted purge it has no authority to finish. | Consistency P2-8. CAT-62 and the documented offline-copy route allow separate copies. A copied partial purge binds authorization to the unavailable source namespace. Accept as a recovery and compatibility blocker, with no requirement to grant the copy authority over source files. |

The Consistency reviewer classified the purge-authority, link-entry, and offline-copy findings as three materially new architectural roots. The Safety reviewer independently classified the survivor-journal dependency proof as another root. The review-loop stop condition applies. The next design needs a coherent durable-authority and recovery model before implementation can start. This review leaves that redesign decision open to the operator.

Consistency P3-2 records a separate diagnostics follow-up. Gadren should expose a recording-scoped reason when opt-in retention withdraws a Bucket but Shared refuses deletion before retirement. A refusal and an operation waiting on readers have different remedies. This finding does not block design acceptance on its own.

## Operator scope decision after round 2

The operator confirmed that handle deletion assumes a Gyldan-managed namespace and adds no special handling or checks for deliberately created symlinks. This settles Consistency P2-7 for this operation. The cooperative file replacement race from round 1 remains in the verification plan.

The operator specified a write-once delete flag that refuses all further opens. The draft now records when the flag becomes effective, how existing access drains, and how retry preserves the flag and operation identity.

The operator selected Cowar as the only supported catalog backup and restore route for the deletion-enabled format. This changes the external-copy premise of Consistency P2-8. The operator then chose Main as the authority for a write-once, UUID-indexed deletion marker. The redesign builds the index from committed Main records. A marked UUID refuses an ordinary open, and a status query shows the progress of physical cleanup.

## Main UUID redesign review

| Round | Design revision | Consistency | Safety |
| --- | --- | --- | --- |
| 1 | `a83998c1ce2402294f7c0a723e466dfcd83da5c4` | [NO-GO](HANDLE_DELETION-UUID-ReviewConsistency.md) | [NO-GO](HANDLE_DELETION-UUID-ReviewSafety.md) |
| 2 | `6a161b0e23c4f0f79f0db4c852aa88f8670c6068` | [GO](HANDLE_DELETION-UUID-ReviewConsistency-2.md) | [NO-GO](HANDLE_DELETION-UUID-ReviewSafety-2.md) |
| 3 | `41e39a8c4ba8ff13764f08e54eef4d3c80325ee1` | [GO](HANDLE_DELETION-UUID-ReviewConsistency-3.md) | [GO](HANDLE_DELETION-UUID-ReviewSafety-3.md) |

The first pass closed the original purge-authorization and recoverable-dependency findings. On takeover, Shared proves the exact marker and purge authorization are in Main's protected prefix before touching files. A durable structural-publication intent makes a recoverable dependency visible to retirement before the publisher can write the dependency.

Both reviewers reproduced a separate backup gap. Cowar could include an unchecked database from the same directory. The [first redesign remediation](HANDLE_DELETION-UUID-RemPlan.md) holds the whole catalog stable, checks every database, and carries the exclusion through retained native work. The safety re-review reproduced a remaining case in which an older runtime could create another database without taking the new catalog authority. The [second redesign remediation](HANDLE_DELETION-UUID-RemPlan-2.md) uses an isolated Cowar process to create a private archive. Gyldan compares the archive's actual membership with the validated inventory before publication.

Both final reviews confirmed the staged check closes the legacy-creator race and preserves the earlier corrections. The Gadren diagnostic for refusal before retirement remains a nonblocking P3. The implementation plan includes verification of late-arriving members, retained seal work, coordinator death, and restore without the source.

## Evidence boundary

These reviews inspected committed design text and source contracts. Each reviewer verified the tuple at the start and end. Implementation still needs to qualify cross-process lease release after the last mapping, recovery and journal conversion, platform-specific namespace barriers, and Cowar capture and restore. No production code or catalog data was changed for this redesign.
