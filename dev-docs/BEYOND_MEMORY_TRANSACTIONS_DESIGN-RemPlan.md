# Streaming design — first review dispositions

Object `e4b3951baa236f33db14e0441566404c194cbf17`. Apply one document revision.
The existing contracts govern all four corrections. No format, architecture,
interface or implementation change is authorized by the corrections.

| Finding | Disposition | Closure test for the reviewer |
| --- | --- | --- |
| Consistency P2-1 | Accept. Separate Journal lookup from Shared evidence per SHR-99. | Retrace committed then aborted, duplicate commits and missing evidence against `shared/outcome.h`. |
| Consistency P2-2 | Accept. Distinguish own and historical dependency spans before validation. | Retrace the two protected-truncation and damage cases in `native_replay_plan_test.cpp` and an extended dependency cut. |
| Consistency P2-3 | Accept. Distinguish commit I/O failure from known staging rollback per CORE-143/149 and SHR-100. | Trace retained uncached pending state across fresh recovery, lock release and stale write refusal. |
| Safety P3-1 | Accept. Charge permanent address table storage under MAP-18. | Trace map/evict cycles in distinct windows through restart under a fixed budget. |

Compare the corrected clauses against the cited source and the regression
matrix. Scope is documentary. Runtime tests remain future qualification work.
