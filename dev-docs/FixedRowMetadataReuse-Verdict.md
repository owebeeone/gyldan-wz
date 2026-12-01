# Fixed-view row metadata reuse verdict

**Accepted for the internal fixed-view scope on `main`, GyldanDB alpha.** Code and State reported GO on workspace `3066666adb78d1360ec8dc86f0196eac577c28e8`, lock blob `2e23ac5627f3383447bafe98060d71b9b17d4b79`, Python `4440b18f0931f8fd9d305df41a63ea77191000d4`, and Shared Py `a52cb0b100e0ac05ea91a7f85c4fa56c183efad7`. The operator authorized publication to main. Public activation remains outside this decision. [Plan](FixedRowMetadataReuse-Plan.md) · [Code review](FixedRowMetadataReuse-ReviewCode.md) · [State review](FixedRowMetadataReuse-ReviewState.md)

## Windows x64 Release

CPython 3.13.5 called both engines on the same Intel Core Ultra 9 275HX and Windows build 26200. The GyldanDB baseline includes the accepted fixed-view scope. Each arm used its own installed release build. The candidate native extension SHA-256 was `99294a1b53bcd8ecce0d11343058aafdbdfec1e9390534591a60771856f7ed0c`. LMDB used py-lmdb 3.0.0 and packed scalar values.

| Workload | Prior GyldanDB | Candidate | LMDB alongside candidate | Candidate time / LMDB |
| --- | ---: | ---: | ---: | ---: |
| Warm shuffled point reads, 1,000 rows | 33.780 ms | 7.515 ms | 0.285 ms | 26× |
| Warm full scan, 1,000 rows | 28.597 ms | 13.334 ms | 0.237 ms | 56× |
| Warm index, empty typed cache, 1,000 points | 109.314 ms | 112.506 ms | | |
| 1,000 inserts, one durable commit | 1,065.041 ms | 1,082.381 ms | 2.262 ms | 479× |
| 128 inserts, one durable commit each | 1,882.328 ms | 2,029.771 ms | 223.965 ms | 9.1× |

Eight alternating read pairs used nine iterations per workload in each worker. The median paired savings were 77.99% for warm points and 53.71% for warm scans. Each pass verified the same two returned field values and order. The warm index incurred zero additional fetches. Native point descriptions fell from 1,000 to zero on the repeated point pass. Full Python metadata conversions fell from 1,000 to one per scan. The empty typed-cache pass had a median paired 4.35% increase in time.

Five alternating durable write pairs timed transaction start through commit with schema and input preparation outside the timed region. Each pass reopened the database and verified every committed value. The candidate's batched median paired time increased by 1.26%, and the per-record estimate varied substantially across pairs. These data show no write speedup from the read work.

## Correctness and review record

The full typed suite passed 151 tests. Shared Py passed 273 and skipped 10. The installed dependency check passed. Integrated tests covered provenance, inherited rows and order, scope context, lazy links, publication visibility, and close. A scratch check also verified that interleaved ordinary and shared iterators preserve metadata and order, and that a close after native compact capture raises the existing storage-closed error.

Code P3-1 identified missing permanent regression coverage for conversion failure. A scratch regression confirmed that a fresh iterator after a failed first conversion requests full metadata before accepting compact rows with the same capture. The current Engine emits a single metadata owner per native cursor, so the different-capture fallback was verified by inspection. State reported no findings.
