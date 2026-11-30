# Map insertion order design remediation

The first design review is NO-GO at checkpoint
`620f3d59144bd7a1f35304f8c180d94d039ac28a`. The design targets `main`
for the next alpha. It must pass independent review before source work starts.

The [Consistency review](MAP_INSERTION_ORDER-ReviewConsistency.md) and
[Safety review](MAP_INSERTION_ORDER-ReviewSafety.md) independently found gaps
in schema activation, migration evidence, and transformed merge placement.

| Findings | Disposition | Closure case |
| --- | --- | --- |
| Consistency P2-1 and Safety P2-1 | Specify how every supported schema change and bootstrap establishes initial order before a map becomes visible. Preserve existing list order, including sparse positions. Cover effective bindings and inherited slots. | Commit a populated list-to-map change and a populated binding change. Verify canonical old and ordered new views, built-in maps, fixed snapshots, reopening, and replay. |
| Consistency P2-2 and Safety P2-3 | Distinguish placements from durable source entries and provisional converter output. Specify the receiving allocator, uniqueness and repeatable merge identity for provisional placements. | Retrace both reported converted-merge sequences. Preserve destination-only entries, prevent complete-token reuse, and prove repeated selected and full merges elide the same effects after reopen and replay. |
| Consistency P2-3 and Safety P2-2 | Specify ordered migration observations and final placement effects in capture comparisons and receipts. Preserve the canonical contract for raw key observations. | An order-dependent converter reads the first key. Move that key with the same value while a cursor holds the old capture. Reject the stale result, attest the final committed order, and verify replay. |
| Consistency P2-4 | Qualify the baseline using existing explicit schema declarations. Check decorator parity once the separate decorator change is present. | Run the required acceptance path from the pinned baseline without the decorator patch. Verify decorator parity independently. |
| Consistency P3-1 | Identify each affected Core, Engine, Python, Test Py, and migration clause. Specify the map-specific no-op rule and retained canonical key contract. | Cross-check the revised clauses against an ordinary equal-value update and a same-value reinsertion. |
