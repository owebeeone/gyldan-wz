# Mixed parent handles design: triage of round 4

Lane owner, 4 December 2026. Inputs:
[MIXED_PARENT_HANDLES-ReviewConsistency-4.md](MIXED_PARENT_HANDLES-ReviewConsistency-4.md)
(C) and [MIXED_PARENT_HANDLES-ReviewSafety-4.md](MIXED_PARENT_HANDLES-ReviewSafety-4.md)
(S), both on `2a109f7` (design blob `1f6d761`). Both verdicts are NO-GO
with no P0 or P1.

Status: **settled 4 December 2026.** The operator approved these
dispositions, including the semantic decision for C-P2-2, and directed one
more review round as the intended final iteration.

## Stakes

- The object is a draft design. It will drive a future journal-format
  change across Core, Engine, Shared, Catalog and the Python packages.
- The decision that depends on it is whether to start implementation from
  this text.
- A wrong design costs rework of a durable format and its upgrade
  conversion after it ships to alpha users. It could also silently change
  results for data that users have already committed.
- Users are not adversarial. Concurrent writers across processes are
  ordinary.

## Merged verdict

- Consistency: 2 P2, 2 carried-forward P3. Safety: 1 P2.
- **Blind convergence.** C-P2-1 and S-P2-1 found the same defect
  independently, with essentially the same counterexample: two sibling
  overlays commit incompatible `sample` bindings, and a later child with
  live links to both is admitted with no structural check. This is the
  highest-confidence finding of the round.
- Both reviewers confirmed that the round-3 P2 (an unchanged receiver
  getting an incompatible live fallback at schema publication) is closed at
  design level.

## Review-loop cap

Rounds 2, 3 and 4 each classified at least one new architectural root
cause, so the loop's stop-the-lane cap is formally reached. The operator
has made the redesign-or-accept decision: continue with a targeted
amendment and a final round of fresh reviewers. The round-4 reviewer agents
ran in another tool and cannot be continued. If round 5 reports a further
blocking finding, the lane stops and returns to the operator.

## Dispositions

| ID | Finding | Disposition | Reason |
| --- | --- | --- | --- |
| C-P2-1 / S-P2-1 | Child creation can join committed parents whose live bindings are incompatible, with no schema commit | **fix** | Same invariant the operator already required at schema publication. Check the prospective child at owner creation admission using the coordinated creation capture. Local; no new scan or index. |
| C-P2-2 | The new winner rule changes old fixed views after upgrade, because old single-parent merges already record source captures | **fix** with the operator's decision (below) | Would silently change committed users' historical reads and break the upgrade design's preservation guarantee. |
| C-P3-1 | Contract inventory omits PYC-34, SHR-101 and SHR-64 | **fix** | Text only. |
| C-P3-2 | Phase 2 routes general history qualification only through Python provider interfaces, which filter ancestor-sourced entries | **fix** | Text only: name the direct native effective-history entry point. |

## Operator decision for C-P2-2

Merges converted from a journal format that predates mixed parents carry
**no source ordering evidence**. Only their destination base takes part in
the causal rule. Merges published in the current format carry both
observations, as the design already specifies.

The reasoning: in a legal single-parent chain, an ancestor transaction's
`Begin` captures only that ancestor's own ancestry, never a descendant. A
merge source is the only recorded observation that can place a
descendant's write before an ancestor's later write. Without it, no
eligible ancestor write can causally follow a descendant's write. In each
receiver view, the nearest layer's write is therefore causally maximal. It
wins any unordered tie by depth-first precedence, which is the first-match
result. Old fixed lookups and effective history resolve to the same values
before and after conversion.

The marker is recorded per converted record. It is not a read mode or a
compatibility switch. It also records the plain fact that the old writer
did not publish merge observations under the causal rule.
