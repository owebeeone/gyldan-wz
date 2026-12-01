# Fixed-view typed read reuse qualification and verdict

**Accepted for the internal fixed-view scope on `main`, GyldanDB alpha.** Code and State both returned GO on the same workspace checkpoint `225e7d962be4a8428ae024d1a1a4360e38dcb47c`, with Python `d2b28b83283bddfc536f97dbc48a5e3f0300f228` and Shared Py `f2e3ef37d97d176c1f4afc6ce88191bf00ab8020`. The checked lock blob is `7a311ab7f650e08bdff946ee4baa8551283f8145`. This decision covers the implementation and Windows Release evidence in the isolated lane. Public scope naming and activation remain open. [Code review](FixedViewReadReuse-Implementation-ReviewCode.md) · [State review](FixedViewReadReuse-Implementation-ReviewState.md) · [Implementation](FixedViewReadReuse-Implementation.md)

## Windows Release

Elapsed times are medians across 12 workers. Each worker ran nine alternating pairs and checked all returned values and their order. The candidate includes scope admission and exit. Both arms loaded the same MSVC x64 Release native extension and checked their imports. The comparisons used an Intel Core Ultra 9 275HX, Windows build 26200 and CPython 3.13.5. Extension SHA-256 was `7d9a47807025e3c7d910a5d309625e9dfa5fc854516959d123d609649423555f`. [Harness](fixed-view-read-reuse/benchmark_integrated.py) · [Raw pairs](fixed-view-read-reuse/integrated-timings.jsonl)

| Workload | Ordinary | Scoped | Median paired time saved | Descriptive paired 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Warm shuffled points, 1,000 rows | 47.309 ms | 33.033 ms | 30.81% | 28.71% to 31.36% |
| Warm full scan, 1,000 rows | 42.158 ms | 27.572 ms | 35.14% | 34.29% to 36.38% |
| Warm short points, 8 rows | 0.357 ms | 0.262 ms | 27.57% | 26.12% to 28.21% |
| Warm mixed scalars, references and collections, 128 rows | 19.195 ms | 17.561 ms | 8.92% | 8.30% to 9.67% |
| Empty typed cache and warm index, 1,000 rows | 106.428 ms | 108.808 ms | 0.47% | −1.25% to 2.16% |
| Fresh session and cold index, 128 rows | 43.475 ms | 42.557 ms | −0.65% | −4.41% to 5.31% |

All timed warm workloads added zero read-index fetches. Each fresh-session arm added 460. Separate call counts show that the scope removed all 2,000 warm scalar native reading operations and 3,000 point or 3,002 scan transaction polls. It kept the pre-query poll, row descriptions or cursor steps, and process and storage checks. Paired reduction uses each worker's two medians, so it can differ from the ratio of the displayed medians. The cold intervals include zero.

A separate eight-pair run compared ordinary fixed reads in the predecessor and the reviewed build, with scopes inactive. It estimated 1.44% additional point-read time (−1.44% to 3.25%) and 2.89% additional scan time (−1.00% to 6.62%). Both intervals include zero and the run leaves a possible small ordinary-path cost. [Predecessor comparison](fixed-view-read-reuse/ordinary-comparison.jsonl)

## Correctness and review dispositions

The full typed suite passed 151 tests. Shared Py passed 271 tests and skipped 10. Seven skips were opt-in performance tests. The other three require real fork, ReFS or the POSIX resource module. Simulated inherited-session handling passed on Windows. The tests covered external publication, rollback, migration and unsupported-provider fallback, scope lifetime, error precedence, scalar decoding and lazy references. Generated-source and installed dependency checks also passed. The candidate inputs were compared against 648 tracked native files in the lane and the installed Python source matched the product commits.

- **Code P3-1, copied-context generator close.** The recorded interleaving retires the inner certificate and leaves the outer read on the ordinary path with the correct value. Support for recovering an outer optimization across that pattern remains a follow-up. Lexical nesting and scope exit in the entering context are covered by the integrated suite. [Focused observations](fixed-view-read-reuse/review-checks.txt)
- **Code P3-2, provider rejection evidence.** A direct check on the Release provider proof hit the genuine retained reading and declined a matching-token counterfeit, a genuine reading from another fixed backend and a genuine wrong-property reading. The integrated cases separately test ownership at the facade layer. [Focused observations](fixed-view-read-reuse/review-checks.txt)
- **Code P3-3, reference lookup counts.** Both arms made an ordinary native call for each reference read. The native trace found one target description on the cold link, zero on the warm hit, and zero target descriptions during scalar-only reads. It records immediate hops separately from the larger chain. This corrects the draft's literal one-per-access interpretation. [Native trace](fixed-view-read-reuse/native-reference-trace.json)
- **State P3-1, close after successful provider call.** A focused check completed close after native point metadata and after cursor EOF, before the facade returned. Both outcomes raised `NotAllowed("storage_closed")` with and without the scope. [Focused observations](fixed-view-read-reuse/post-success-close.txt)

The lane completed one dual review round with no blocking findings. The product tuple is the reviewed checkpoint. Additional validation and reports are recorded in the evidence commit.
