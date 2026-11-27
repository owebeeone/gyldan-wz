# Order By publication review remediation

28 November 2026. Target `main` for GyldanDB alpha.

The publication candidate `0970d7a1f32585874c55a6b5d60f3087e32404cd`
received [Code NO-GO](QUERY_ORDER_BY_PUBLICATION-ReviewCode.md) and
[State GO](QUERY_ORDER_BY_PUBLICATION-ReviewState.md). Publication waits
for a re-verdict on a single Core Python patch and the corresponding GWZ pin.

| Finding | Disposition | Closure test |
| --- | --- | --- |
| Code P2-1. Malformed terms can bypass constructor checks | Recreate the exact base `SortTerm` from each submitted term at the shared Core Python request boundary. The constructor applies the same field rules and the two providers consume the resulting immutable terms. | Run the original malformed direction and missing-placement counterexamples in Reference and installed Native Shared. Both must raise `NotAcceptable("invalid_query_order")` from `find` before returning a cursor. Rerun valid and ordinary query conformance. |

The round-one P3 findings stay open. The only runtime change is in Core
Python. The provider bridge, Engine and persisted formats are unchanged.
