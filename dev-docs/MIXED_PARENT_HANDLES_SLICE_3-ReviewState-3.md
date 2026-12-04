**GO — Slice 3 State closure. No P0–P3 findings.** Target: `main`, GyldanDB alpha. Independent peer-blind, read-only review; no peer report read, builds, tests, writes, or landing performed.

**Settled tuple**

Verified clean with `gwz status` at start and end. The owner confirmed the amended root; its only delta from requested `c47ba5a` is one GWZ-generated merge marker.

| Repository | Exact revision |
| --- | --- |
| Root | `2bcfa43d1702e8381879e62a40aa39afd229dbfa` |
| Engine | `2f4e0615bb8df87fcc9ffe49d80fb8506665fa9c` |
| Core | `7796e01ce4c9a26e5d84ac52222e6e2cee4d836a` |
| Memory | `315c93a2c167ecdf143db279f8448a3131e6d21b` |
| Catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` |

**Problem and scope**

The design and Slice 3 remediation plans require native history to preserve occurrence-specific captured ancestry and causal write semantics. The corrections address those failures within Engine and Memory. No unsupported prerequisite or unauthorized scope expansion found. First-attachment concurrency remains explicitly deferred.

**Closure proofs**

| Check | Evidence and conclusion |
| --- | --- |
| Begin and synthetic birth boundaries | `capture/temporal.h:95–174` constructs zero-local initial views and blocks each occurrence against its recorded birth or next-publication anchors. Constraints are keyed by `(view, target)`, rather than handle-wide. `database_history_test.cpp:183` covers intermediate Begin, direct-first masking, and zero-local-change birth. |
| Direct-first masking | Independently ready occurrences remain candidates; advancing a shared source does not automatically advance blocked occurrences. The direct-first test asserts both the omitted frozen effect and exact retained graph. |
| Memory scheduler and interface | `memory/tests/database_test.cpp:293` calls production `temporal_steps` with both required callbacks. Evidence is cached by source coordinate; admission increments only on first consumption. The 1-, 8-, and 30-pair fixtures require one admission and step per source. Signature and callback return types match. |
| Causal transaction originals | `transaction.h:119` uses `base_.resolve_slot`. The regression at `transaction_test.cpp:644` verifies that assigning the losing value publishes, while assigning the inherited winner creates neither a standalone publication nor ownership during an unrelated publication. |
| Final equal assignments | Preparation selects the last accepted assignment and preserves its write coordinate when another effect publishes. The wholly net-no-op early return remains. `transaction_test.cpp:571` covers repeated and restored equal writes and inherited ownership controls. |
| COW close | Live close retains the last checkpoint capture; replay restores that capture before constructing the view (`database.h:4236`, `5025`). `database_test.cpp:1538` checks frozen and mixed captures, values, and closure after replay. |
| Retained history and catch-up seek | History stores exact before/after graphs and owning snapshots, emitting each source once. Retention assertions survive later root publication. `history.h:215` seeks the visible catch-up occurrence; `history_test.cpp:511` checks its position and copied-cursor independence. |
| Metadata admission | `database.h:3781` accepts any occurrence admitting the requested coordinate. The regression checks frozen-first/live-later admission and refusal beyond the frozen bound. |

The lane owner reports focused history and transaction passes. Full Memory qualification was still active when dispatched; this GO records State source closure and does not attest an unobserved test result.