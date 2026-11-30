# Map schema-link continuity — Final State re-verdict, remediation round 2

**Review object:** DRAFT remediation at workspace 4a9068da311132f0a6d8936edcfcaebac7ef9156 and Engine 6043008986ded23da4adf902c5ff9c749d70b18f, 2026-11-30.

**Axis:** Durable placement, captured-version semantics, and replay. Independent, adversarial, read-only.

**Verdict: NO-GO.** The prior separate-commit counterexamples close. State P2-7 remains open when the middle overlay copies the key and rebinds in one transaction. State P2-8 is a new architectural root cause involving the loss of a genuine recorded activation established after the upper link takeover.

## 0. Evidence base

I verified all eight HEADs and their name-only deltas against the frozen manifest at entry and exit. `git status` with optional locks disabled showed clean member worktrees and the seven nested member directories at the workspace root. `git diff --check` passed for all changed member repositories. I used `git show`, `git diff`, and `rg` for the source trace. The lane owner ran 15 native cases against artifact SHA-256 `97ac515c25a5c1b01455d48f966258be5d962220a1dd7077e4349681cb93324b`, including forced replay. The two failing sequences below are independent source traces.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `4a9068da311132f0a6d8936edcfcaebac7ef9156` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` |
| gyldan-engine | `6043008986ded23da4adf902c5ff9c749d70b18f` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` |
| gyldan-test-py | `d0b092b7f9cc0d237c3650fb73f627cf867897a2` |
| gyldan-shared-py | `d562c146637f09a875b3ecab45be94f36969a496` |

The changed range from the `s8_50jfh` freeze is Engine `model_view.h`, Test Py `map_order.py` and its reference fixture, Shared Py’s regression fixture, and the workspace draft and review records. I traced Engine `model_view.h:695–1035`, `transaction.h:308–350, 744–779, 858–870`, and `database.h:1269–1319, 4751–4797`. I traced reference placement and activation at `map_order.py:120–156, 329–511, 663–716, 726–760`. The state conclusions use the committed sources in this tuple. [Controlling draft](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/dev-docs/MAP_INSERTION_ORDER_BINDING_CONTINUITY.md) · [Merged remediation plan](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/dev-docs/MAP_SCHEMA_LINK_CONTINUITY-RemPlan-2.md)

## Problem, requirement provenance, and scope

The operator requires persistent Python insertion order and deterministic composition across live layers. The accepted design preserves the binding occurrence on an order-only schema-link move, keeps an unchanged upper map active across lower schema publications, and preserves placement on ordinary value updates. Both counterexamples use a single committed schema change per transaction. The best-effort allowance for repeated shape switches in one transaction does not apply.

The remediation uses the existing selected version, retained roots, raw incarnation tokens, and recorded activation coordinates. Those are sufficient evidence for the separate-commit cases and support the existing install boundary. No new wire field, journal dependency, publication step, or external prerequisite enters this changed range. The remaining bugs concern when existing evidence is admissible and how it is found. [Base design, activation and lookup rules](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/dev-docs/MAP_INSERTION_ORDER_DESIGN.md:46) · [Revised design, shape-switch boundary](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/dev-docs/MAP_INSERTION_ORDER_REVISED_DESIGN.md:47)

## 1. Findings

### [P2-7] A copy and rebind in one commit aborts lineage before checking the copy’s recorded predecessor

**Classification:** Failure of the prior supplier-to-origin disposition. The same lineage proof still rejects a valid middle-overlay handoff at a different publication boundary.

1. R exposes list definition P. Its child M inherits the list. Leaf O makes P a map and takes over the inherited attachment through a same-reference move. O has an existing activation.
2. R commits a late list key `k`. O reads `k` under its existing map using the raw incarnation. Pin O here.
3. In one M transaction, update `k` while M sees P as a list, then rebind `items` to a different compatible map P2. The value update takes local ownership with R’s same raw incarnation and no authored pair. M’s commit publishes that slot and its valid P2 activation.

O keeps P and its unchanged map occurrence. Its own activation and takeover predecessor predate `k`, and M’s P2 activation is inapplicable to O. The historical fallback finds M’s first publication supplying `k`. It sees P2 in that publication and returns false before resolving the recorded predecessor. The predecessor actually shows P as a list and exposes R’s same unauthored token. Both providers refuse O’s ordered read after the valid commit. A pinned pre-rebind O can still read the key, and replay can install M’s legal commit and reconstruct the same refusal. [Native list write](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-engine/include/gyldan/engine/transaction.h:330) · [Native early exit](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-engine/include/gyldan/engine/model_view.h:894) · [Reference early exit](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-test-py/src/gyldan_testing/map_order.py:444)

For `main`, next GyldanDB alpha, distinguish the first local copy from the incarnation’s introduction. For a copy, use the exact recorded predecessor to establish the handoff, including its interpretation, address, unauthored incarnation and selected ancestry. Require non-map origin evidence at the original writer. Extend the three-layer fixture with a single M transaction that updates and rebinds. Assert identical positions in the pinned and live views, then after native warm reopen and forced replay. Preserve the committed reinsert and malformed-evidence refusals.

### [P2-8] A genuine lower activation established after takeover becomes unreachable on a subsequent rebind

**Classification:** New architectural root cause. P2-7 concerns an existing raw fallback and its copy lineage. This key first gets an effective position from a valid recorded lower activation. Fixing the raw lineage proof cannot recover that recorded position.

1. R holds a populated list P. O makes P a map, receives its activation for the existing keys, and moves the inherited attachment without changing the binding.
2. In a later R transaction, insert a new key `k` while R sees P as a list, then change P to map and commit. The slot effect is unauthored. R’s genuine list-to-map activation includes `k` and its exact raw incarnation. O’s full binding is unchanged, so O receives no new activation. O reads `k` through R’s activation. The lower before-capture lacks `k`, so there is no earlier raw fallback to keep.
3. In a subsequent R transaction, rebind the property to a different compatible map P2. O’s local attachment and shape keep P and its map occurrence, and `k` survives with the same raw incarnation.

O’s current activation and link takeover capture both predate `k`. R now exposes P2 and its activation is inapplicable to O. The raw history proof correctly finds that the incarnation first appeared in a committed **map** publication. Its valid placement was recorded in that publication’s P activation. The current reader has no path to recover that activation, so both providers refuse O’s ordered read. The rebind itself is legal and replay can reproduce the same unreadable upper map. This loses access to a surviving value in the ordered projection even when the original recorded position remains in retained history. [Native slot effect preparation](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-engine/include/gyldan/engine/transaction.h:744) · [Native activation population](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-engine/include/gyldan/engine/model_view.h:972) · [Native current and takeover lookup](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-engine/include/gyldan/engine/model_view.h:821) · [Reference recorded and fallback lookup](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-test-py/src/gyldan_testing/map_order.py:398)

For `main`, next GyldanDB alpha, define how a continuing receiving map retains access to an applicable recorded position established after takeover when the lower scope subsequently changes. Require an exact historical receiving binding and interpretation, selected-version bounds, and the same surviving incarnation. Keep current matching activation precedence and genuine missing-header refusal. Add the sequence above to both providers and assert the pinned and live placement and value before and after rebinding, plus native warm and forced recovery. Include a reinsert control that cannot reuse the historical row.

## 2. Prior-finding closure and invariant analysis

| Prior finding or control | Retrace at this tuple | Disposition |
| --- | --- | --- |
| State P2-7, direct-parent and middle-overlay separate commits | The supplier walk crosses unchanged value updates, checks the unauthored incarnation against the recorded predecessor on each handoff, and reaches the original list author. A committed reinsertion yields a different token. | The prior repros close. P2-7 stays open for the combined copy and rebind publication. |
| P2-7, in-place lower conversion | For the populated and initially empty upper maps, the new path checks upper birth and binding-source coordinates against the lower activation’s recorded before-vector. It holds the already-visible raw token while the lower map uses its new activation order. A current upper activation still wins. The reference guard leaves independent joins on their existing scope path. | The qualified control sequences hold. They do not exercise an entry first covered by the lower activation. |
| State P2-6, order-only inherited move | Live and replay still derive the same binding from the recorded receiving base. The move changes the built-in placement without requiring an owner activation for the unchanged dependent map. | Prior closure stands. |
| Selected older ancestry | Historical evidence that needs a newer ancestor is skipped. In-range missing roots and invalid topology still refuse. | Prior closure stands. |
| Malformed stable-map placement and omitted raw or dormant owner activation | The replay owner-header check still precedes apply. A missing stable-map position cannot use the historical fallback when the winning slot comes from the selected stable map. An actual activation is required for the two stripped list-to-map cases. | Existing refusal controls remain intact by source trace. |

[Native expanded fixture](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-shared-py/tests/test_map_order_review.py:28) · [Reference fixture and token assertions](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-test-py/tests/test_reference_map_order.py:140) · [Reference join control](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-test-py/tests/test_reference_map_order.py:320) · [Engine replay refusal fixtures](/C:/Users/gianni/.codex/review-checkpoints/gyldan-map-implementation-kzvppxru/gyldan-engine/tests/database_test.cpp:2459)

The round changes retained reads and leaves the model-root installation sequence intact. Both failing sequences can commit and replay their valid owner publications. The resulting upper placement failure therefore survives rebuilding from the same records.

## 3. Next action

Keep the tuple unaccepted. P2-7 needs closure at the copy publication boundary. P2-8 adds a recorded-placement retention problem at the final bounded gate and requires the lane owner’s redesign-or-accept decision under the review loop.