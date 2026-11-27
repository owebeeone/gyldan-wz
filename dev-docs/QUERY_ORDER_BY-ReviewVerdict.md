# Order By design and implementation plan review verdict

28 November 2026. Target `main` for GyldanDB alpha.

**Accepted at isolated snapshot `898992108b89337baedebd75ec9a0383977300d9`
after both axes reported GO with zero open findings.** This accepts the
[proposal](QUERY_ORDER_BY_PROPOSAL.md) and
[implementation plan](QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md) at G0.
It is a design verdict. Runtime conformance and live activation require
the evidence in the later gates.

| Round | Sealed candidate | Consistency | Safety | Remediation |
| --- | --- | --- | --- | --- |
| 1 | `5fb151dfab4f86e646555d8d6f3a5ebbdd819d72` | [NO-GO](QUERY_ORDER_BY-ReviewConsistency.md) | [NO-GO](QUERY_ORDER_BY-ReviewSafety.md) | [Plan](QUERY_ORDER_BY-RemPlan.md) |
| 2 | `51969f35f9558701f52e5a56d119b6d13d54bf0a` | [NO-GO](QUERY_ORDER_BY-ReviewConsistency-2.md) | [NO-GO](QUERY_ORDER_BY-ReviewSafety-2.md) | [Plan](QUERY_ORDER_BY-RemPlan-2.md) |
| 3 | `898992108b89337baedebd75ec9a0383977300d9` | [GO](QUERY_ORDER_BY-ReviewConsistency-3.md) | [GO](QUERY_ORDER_BY-ReviewSafety-3.md) | None |

Both initial reviewers independently found that a committed version by
itself could not reproduce sort keys produced by transient migration.
The accepted page path requires converter-free eligibility. The first
remediation also settled identity-and-key entries, authorization before
anchor and lookahead, rank disclosure, database-source lifetime and
retained-memory accounting. Fresh reviewers retraced the original
findings because that revision defined new interface and authorization
boundaries.

The second remediation fixed three remaining design gaps. A key emitted
by a live page now continues a fixed read at its issuing version.
A delayed reply cannot revive an expired client generation. Initial seeks,
one-shot pages, resnapshots and refreshes share the same admission limits.
The two round-two reviewers retraced those changes and found no new root
causes.

## Evidence boundary

- The review reports record the pinned 12-repository tuple. The workspace
  baseline is `a2fabe7fa05d621102798e1f07f922333ae1fdfc`. All three exact
  candidates are retained in verified local Git bundles under
  `.gwz/review-snapshots/`. The accepted snapshot records the versions
  reviewed at G0. The workspace proposal and plan were subsequently
  clarified to spell out the current index limitation, how the page
  boundary filters results, and the scan required by the baseline
  evaluator for one-shot pages and live refreshes.
- Local checks compiled the illustrative Python sketches and verified the
  repository-relative references. Abstract model checks exercised 4,032
  seek and lookahead cases, version handoff, coalescing, old-generation
  delivery and common admission. They do not qualify provider behavior or
  establish production latency.
- G1 starts with the exact Reference oracle. G4 selects an eligible
  bounded scan or qualified ordered seek for the target workload. G5
  requires the measured foreground latency, cancellation, authorization
  expiry, retained memory and contested drain evidence before serving
  live pages. The design and review records remain local.
