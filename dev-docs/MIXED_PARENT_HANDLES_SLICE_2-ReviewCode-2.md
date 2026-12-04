# Mixed-parent Slice 2 Code re-review

**Verdict: GO for the corrected Slice 2 source checkpoint.** No new P0–P2 blocker found. Target: `main`, GyldanDB alpha; no backport target assigned.

This replaces the unavailable Code reviewer and independently retraces its counterexamples using the remediation mapping. No other current-round report was consulted.

## Reviewed object and integrity

Reviewed the corrections since root `19e2b4ec5a501ad07aa40a815a36c79478f37460`, against the controlling design, implementation plan, remediation plan, and repository instructions.

Exact tuple verified at both start and end:

| Component | Commit |
| --- | --- |
| Workspace | `bb5952dde4e9c923bc0e5c90fbf59d9d7ab03330` |
| Core | `a4dfa4afb4fae7a4145c485c4bc65ea1012785dc` |
| Core Python | `184c2ab854464da1567b2c47648780593370c980` |
| Test Python | `72a01b92a1c9a33bc0935313915e180c033cb854` |
| Python facade | `3fd9eaeb27db90626f22e6c6e12f321c808bd492` |
| Shared | `0e18a56a4ae6c9d5a5de7c538fec4b5fc12a9e0d` |

`gwz status` reported a clean workspace at both boundaries.

## Problem and authorized scope

The corrections address concrete capture, lifetime, parity, diagnostic, bounded-construction, and normative-contract defects in the accepted Slice 2 scope. The additional multi-parent effective-cycle birth check follows the operator’s explicit requirement, includes all-COW composition, and preserves single-parent validation scope.

Native runtime implementation, durable coordination, upgrade qualification, and the explicitly deferred first-attachment race remain later work. None is introduced here as an additional prerequisite.

## Prior-finding closure

| Finding | Source-level closure evidence |
| --- | --- |
| Code P2-1: occurrence-only stale tracked query | Core `graph.h:213` and Core Python `graph.py:611` pair canonical occurrences only when topology matches and cutoffs advance monotonically. Newly admitted writes are collected per occurrence and deduplicated by local coordinate. Splitting, coalescing, changed links, and backwards cutoffs force reevaluation. The original earlier-occurrence case is represented by conformance `layer_cases.py:510`; Core also tests occurrence advancement and topology refusal. |
| Code P2-2: borrowed graph lifetime | `Version::graph()` is lvalue-qualified and deleted on rvalues. Rvalue `bytes()`, `layers()`, and `AmbiguousBranch::candidates()` return owned values. Compile-time assertions cover temporary access and return ownership. The original temporary graph-borrow counterexample is rejected. |
| Code P2-3: composed-cycle reason parity | Reference `_migration_publication.py:556` translates a cycle discovered in prospective live receiver composition into `migration_conflict`, identifying the receiver and concept. The shared provider conformance case retains that expected reason. Existing single-schema validation still reports `concept_cycle` (`tests/test_reference.py:373`). |
| Code P2-4: birth diagnostic representations | `_migration_schema.py:450` now reports both definition identities and representations through the shared formatter, alongside concept, property, and live path. The regression checks string versus numeric representations and the secondary parent identity. |
| Code P2-5: public Reference graph construction | `_View.version` at `state.py:95` performs one memoized DAG traversal and interns equivalent nodes, rather than composing every intermediate Version. The public `receiver.get_version()` regression instruments actual expansion and link access, requiring 62 expansions and 120 link visits and forbidding intermediate `Version.compose`. |
| Code P2-6: Shared normative ancestry | Shared SHR-101 now specifies ordered links, owner first, and per-link mode/birth capture. SHR-64 specifies owner-only recording/listing and no secondary registry entry. The contradictory first-build multiple-parent deferral is removed. |

## Separately requested checks

**Multi-parent cycle birth:** `schema.py:217` checks the effective combined concept graph before registry or owner-child installation (`storage.py:1061`). Tests cover all four mode combinations, unchanged publications and registries after refusal, successful acyclic controls, released writer guards, and unchanged single-parent scope.

**Retained pre-birth history:** integer `at()` now applies `_within` against the retained capture (`storage.py:776`). The regression checks that an older reconstructed state cannot reopen the actual newer birth, while ordinary receiver birth access remains available.

## Validation boundary

This was a read-only source review. No builds, tests, writes, or landing operations were performed. Regression bodies and enforcement paths were inspected; this GO does not substitute for the separately required execution evidence or later native and upgrade gates.