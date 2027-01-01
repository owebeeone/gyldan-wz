# Streaming transactions — design review decision

**Accepted for feasibility evaluation at `fe2237d57b0a50d1361987dfd2d4d67926742f0c`.**
The [design](BEYOND_MEMORY_TRANSACTIONS_DESIGN.md) targets `main`, next alpha,
with no backport. The [accepted plan](BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN-Verdict.md)
controls the evaluation. Both rounds used member lock blob
`1a012fb9f4458b5aeafb128d427c69ad2900a4d8`.

| Revision | Consistency | Safety |
| --- | --- | --- |
| `e4b3951` | [NO-GO, three P2](BEYOND_MEMORY_TRANSACTIONS_DESIGN-ReviewConsistency.md) | [GO, one P3](BEYOND_MEMORY_TRANSACTIONS_DESIGN-ReviewSafety.md) |
| `fe2237d` | [GO, three closed](BEYOND_MEMORY_TRANSACTIONS_DESIGN-ReviewConsistency-2.md) | [GO, one closed](BEYOND_MEMORY_TRANSACTIONS_DESIGN-ReviewSafety-2.md) |

Two independent rounds with the original pair and one [corrective revision](BEYOND_MEMORY_TRANSACTIONS_DESIGN-RemPlan.md).
Both axes identified the limits of compact encoding alone. The initial
findings were distinct. No known open or escaped findings. The reviewers
retraced outcome conflicts, historical cuts, stale read ownership and address
table retention against existing contracts. Relative links, explicit source
paths and whitespace were checked. No implementation or runtime qualification
is included. No encoding or interface is frozen.

The next evidence needed is a capped-memory rollover experiment comparing hot
rewrites with distinct creations, measuring physical retry work, permanent
address metadata, the first read and journal-only recovery. Include abort
followed by unfinished ID reuse. Measure the conservative 512 MiB per-table
leaf allowance on constrained hardware before setting the supported minimum.
