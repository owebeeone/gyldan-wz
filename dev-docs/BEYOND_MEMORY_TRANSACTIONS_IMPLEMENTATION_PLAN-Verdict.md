# Streaming transaction implementation plan decision

Accepted the [plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md)
at `30564a6ed79c906c43b739ba83a0199e63e8c917`, lock blob
`1a012fb9f4458b5aeafb128d427c69ad2900a4d8`, for `main`, next alpha, no backport.

[Consistency](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN-ReviewConsistency.md)
and [Safety](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN-ReviewSafety.md)
both returned GO in one independent round. No blockers or known escapes.
Both P3-1 observations identify the same ambiguity. Apply the following
qualification instruction to the plan's matrix in accordance with the
[design](BEYOND_MEMORY_TRANSACTIONS_DESIGN.md).

For each fresh synthetic and authorized archive fixture, import, close,
reopen and repeat the import in **that same catalog**. Compare the repeat
outcome, version history and values against the importer oracle, including
expected duplicate or no-change behavior. Run that sequence again from
another fresh catalog as a separate reproducibility check.

After verifying publication, begin phase 0 with the small oracle and resource
baseline. Approval covers sequencing and tests only. No runtime qualification,
threshold selection, format assignment or production activation is implied.
