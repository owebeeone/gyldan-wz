# Typed schema reuse review corrections

The first review covered proposal commit `3022c38dbe654b14422c4363652f48b68f3d75bf` on 2026-12-01. The consistency verdict was NO-GO. The safety verdict was GO. Both reviewers independently found that the facade-only alternative’s retained byte count depends on input length.

| Finding | Disposition | Closure check |
| --- | --- | --- |
| Consistency P2-1 | Specify an eligible Shared Py warm hit and an ordinary warm fallback for the reference provider or an initially ineligible capture. | Run the same typed assignment and rollback in both arms on both providers. Verify the candidate slot precondition and the observed values before, during and after the transaction. |
| Consistency P3-1 | Correct the rounding of two entries in the point lookup row. | Recalculate both from the recorded 12 pairs using `summarize.py` at the displayed precision. |
| Consistency P3-2 and Safety P3-1 | Distinguish alternative A's one-entry count from its variable byte size. | Trace a long concept name with an alias and a single long property name through the alternative's witness. |

The correction changes the qualification text and adds a reproducible untimed diagnostic. Design B and both timing probes retain their original call paths. The [diagnostic](typed-schema-reuse/check_paths.py) passed for both providers and both arms on the benchmarked Windows Release packages. Each combination returned 7, 8 and 7 across the rollback. Only the Shared Py candidate primed a memo. Each 1,000-row warm baseline point or scan pass called the converter 1,000 times, the hierarchy function 5,000 times and the property-fact function 6,000 times. All three counters read zero on each candidate pass. The separately rerun summary gave 50.2847 ms and a 41.2748283% upper endpoint.
