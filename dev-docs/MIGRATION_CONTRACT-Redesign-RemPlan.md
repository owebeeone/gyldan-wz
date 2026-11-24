# Migration redesign review remediation

Target `main` for alpha. The independent reviews of
`baf427c8cc61bbf3b325e2c42c6578e4b0bff8af` verified the replacement rules
for overlay ownership, local COW migration, separately published schema edges,
canonical digests, facade mutation guards and proposal names.
Both found that a newly bound storage name could expose historical values
excluded from the detached conversion result.

| Finding | Contract correction | Closure check |
| --- | --- | --- |
| Consistency P2-11 and Safety P2-7 | §7.2 requires the same candidate projection check in assessment and final attachment. Mask excluded values at reused names and keys with ordinary receiving-layer tombstones, or refuse if the patch cannot be represented. | Retrace the rebound map and the A→B→C scalar/keyed reuse examples. Detached and effective reads must agree. Preserve earlier fixed/raw history and compatible untouched inheritance. Add staged, rollback, reopen, replay and query/lens coverage during implementation. |
| Safety P2-8 | §7.2 distinguishes saved descendant assessment evidence from required causal source history. Owner-only replay validates self-contained evidence. A selected view relying on it requires its exact source coordinates. Merges use their existing causal coordinates for actual source history. | Retrace root-only recovery with an unavailable overlay journal and selected-overlay recovery with required history. Repeat for merge replay with real dependencies present and unnecessary assessment-only journals omitted. |
| Consistency P3-4 | §5 documents the existing facade operation with explicit `None` to clear the idle endpoint runner. | Walk built-in install, explicit clear, named refusal on a later Python conversion, and capture retention. |

The correction keeps ordinary physical slots, journal operations and COW
ancestry. Request focused re-verdicts from the original two reviewers on the
same revised commit. Runtime proof remains in the implementation gates.
