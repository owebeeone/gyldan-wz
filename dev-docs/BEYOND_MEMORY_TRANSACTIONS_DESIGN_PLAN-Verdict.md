# Beyond-memory transactions design plan — accepted

**Accepted at `a49b51385b861cba80daee460269a02f02aaa58d` on 2027-01-01.**
Both independent reviewers returned GO for the [design plan](BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN.md).
This decision accepts the questions, scope and evidence requirements only.
It leaves the format, implementation and release decision open.

Target `main`, next GyldanDB alpha. No backport proposed. The reference
revisions are pinned by `gwz.conf/gwz.lock.yml` blob
`1a012fb9f4458b5aeafb128d427c69ad2900a4d8`.

| Review | Verdict | Findings |
| --- | --- | --- |
| [Consistency](BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN-ReviewConsistency.md) | GO | None |
| [Safety](BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN-ReviewSafety.md) | GO | None |

One independent dual review round, no remediation, no known escaped defects.
Both reviewers identified remaining transaction-sized state after a hypothetical
decoder limit increase. Both found that separate commits would sacrifice the
required atomicity. No additional prerequisite emerged.

The plan passed the whitespace check and all 15 source and document references
resolved. Safety inspected pinned revisions directly after its enumeration
command failed. Consistency independently verified the workspace revisions.
No runtime changes or tests were part of this review. The next decision needs
a comparison of design alternatives under constrained memory, including
recovery without scratch files and disk exhaustion at the commit boundary.
