# Phase 0 migration contract remediation

Target `main` for alpha. Reviewed baseline `31841b8efc2e05fa0a1faa44e41df4225c1b3389`.
The [Consistency review](MIGRATION_CONTRACT-ReviewConsistency.md) and
[Safety review](MIGRATION_CONTRACT-ReviewSafety.md) both reported NO-GO.
They independently found the cursor attachment and lens invalidation defects.

Apply one contract revision. Rerun each original counterexample on that
revision and require approval on both axes. The executable tests belong to
the delivery gates noted below. This revision specifies their expected results.

| Finding | Disposition and contract location | Closure check |
| --- | --- | --- |
| Consistency P2-1 | Require the exact caller attempt and endpoint through the provider in §§4–5 and 7.2. | Retire T1, begin T2 at the same base and refuse a T1 staging request without mutating T2. Stage a valid T2 request and roll back its entire batch. |
| Consistency P2-2 | Establish the compatible schema tail in §7.2 and align the default-only example with it. | Publish A→B lazily, materialize one record, add C's default and read both records before and after reopen. The old record converts once, the B record needs no new marker, and fixed B keeps its schema. |
| Consistency P2-3 | Resolve inherited output authority by transition and input provenance in §7.2. | Commit a parent conversion and subsequent target edit together. The matching overlay's first read and reopen follow the edited parent value. A sibling with different old input derives its own value. |
| Consistency P2-4, Safety P1-1 | Separate captured evaluation from attachment in §7.1. Reuse a matching materialization and protect later target edits. | Pause before reading R, convert and edit R, then resume. Check captured membership, one marker and the later edit through commit and rollback. A changed referenced dependency that prevents safe attachment produces a named refusal. |
| Consistency P2-5, Safety P2-3 | Add transition/schema invalidation and conversion error propagation to lens tracking in §7.1. | Compare tracked advance with fresh evaluation over a lazy reference/projection change on the publisher and overlay. Check unchanged COW and a failed outward conversion. |
| Consistency P2-6 | Specify typed report rows, blocking counts, sink behavior and access to the eligible assessment in §§4–5. | Walk the split and retained-validator example, including required repair and cancellation. Verify report context and the absence of a usable token on an incomplete scan. |
| Consistency P2-7 | Define canonical escaping, collection ordering and duplicate rules in §3.3. | Compare native and reference encoders with the declared golden text, ordered/deduplicated read evidence, signed-zero and typed-key fixtures. |
| Consistency P2-8 | Separate raw views and generated records in §5. | Run a converter using generated fields called `get` and `uuid` and raw tagged access from `migration_view` in the same invocation. |
| Consistency P3-1 | Use `instance.migrator(old, new)` throughout §5. | Load and invoke the documented converter class exactly as written. |
| Consistency P3-2 | Document runner configuration, installation, reopen, default policy and reversal in §5 and the authoring examples. | Walk the first-use, reopen and rollback sequences using public methods. |
| Safety P1-2 | Preserve read-through conversion on closed units and retained failure captures via transient evaluation in §§1 and 6. | Read a closed overlay with a local override after publication and reopen. Following an injected unknown outcome, read a previously untouched record through the retained capture and verify no writer attaches. |
| Safety P2-1 | Compare the caller's pending old-epoch delta with the assessed evidence in §7.2 and recheck the seal on final preparation. | Refuse pending old-input edits and later changes to the sealed graph. Permit unrelated pending edits and legitimate validated target writes. |
| Safety P2-2 | Guard supported synchronous provider entry points throughout loading and callbacks in §§1 and 6. | Reenter a second endpoint and an active transaction from Python. Verify permission refusal and preservation of values, journal, markers and pending work. |
| Safety P2-4 | Give COW a schema-only adoption rule with verified parent coordinates and local snapshots in §§3, 4 and 7.3. | Adopt the split on a COW child with a local source override and an unrelated parent edit after birth. Verify preservation of unrelated captured data, pre-adoption history and parent state after replay. |
| Safety P2-5 | Bind prepared data and the assessment to the same runtime database and endpoint in §§4–5 and 7.2. | Present a valid token from an independent copy with equal persistent coordinates. Refuse before touching the receiving transaction. |

The callback mutation boundary, staging identity and adoption representation
change the reviewed interfaces. Fresh reviewers on the same two axes will
retrace the original findings on the amended tuple. Phase 1 remains pending.
