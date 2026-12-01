# Fixed-view typed read reuse implementation

Target `main`, GyldanDB alpha. The accepted design is revision `1aec1f05f5a33337cd84f7fafc1cd40b1d93d26d`. This implementation uses a private typed scope on an existing fixed committed handle. The scope is explicit during qualification. Naming and activating a public API are separate decisions. [Design](FixedViewReadReuse-Proposal.md) · [Design verdict](FixedViewReadReuse-Verdict.md)

Shared Py acquires a short committed read lease at entry and checks for migration vocabulary. Its proof carries the exact fixed backend and immutable native token. Fixed-view scalar readings can carry a receipt with weak references to the exact producing backend and reading. The typed state separately verifies that it retained that reading before sending a cached hint. Copies, matching-token counterfeits and a genuine reading from a different owner follow the ordinary read path. The token's private version coordinate now uses a tuple.

The typed facade owns context and lifetime. Nested scopes restore the prior entry. Exiting retires the shared entry, including for copied contexts. A context token proves that the caller is in the entering context. Query iteration checks scope state at each step and keeps the ordinary pre-query transaction poll. Expected lifecycle rejection at admission disables the optimization. The requested read then produces its usual result or error. Every optimized use keeps the storage and process check.

Reference fields and collections follow ordinary reads. An immediate reference lookup may describe the target, after which the ordinary native token can satisfy another access. The accepted draft's "one per access" phrase refers to a read that actually resolves the edge. For a warm token hit the expected count is zero. The separate native diagnostic observed zero target descriptions during scalar reads, one during the first link, and zero when repeating that link. Following the second link described its owner and immediate target. No further record was described. Both arms gave the same trace. [Native trace](fixed-view-read-reuse/native-reference-trace.json)

## Qualification

Run the typed and Shared Py suites with the lane's Windows x64 Release extension and installed source packages. Use the [integrated benchmark](fixed-view-read-reuse/benchmark_integrated.py) to compare the ordinary path and the scope. Each pair uses the same binary and includes admission and exit in the candidate elapsed time. The provenance, lifecycle, query and lazy-reference checks are in [the integrated tests](../gyldan-shared-py/tests/test_fixed_read_scope.py).

` & $python -I -B dev-docs/fixed-view-read-reuse/benchmark_integrated.py run --package-root <site-packages> --output <new-jsonl> `
