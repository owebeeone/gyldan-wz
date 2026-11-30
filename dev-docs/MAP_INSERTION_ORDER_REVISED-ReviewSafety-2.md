# Revised map insertion order design — Safety re-verdict

**Verdict GO.** Safety P2-5 closes at design level. The corrected rule preserves the authored placement and optional repeat recipe when a list writer updates a slot that a live overlay still reads as a map. The changed range introduces no blocking Safety finding.

**Review object** `MAP_INSERTION_ORDER_REVISED_DESIGN.md` at `9c94dbcb39be4d9240486077b00da5cbc420171c`, targeting `main` for the next GyldanDB alpha. Independent, peer-blind, read-only Safety re-review dated 30 November 2026, Australia/Sydney.

## Prior-finding closure table

| Finding | Disposition in the plan | Retrace on the corrected design | Status |
| --- | --- | --- | --- |
| Safety P2-5 | Preserve the authored placement and optional repeat recipe on retained incarnations, including writes under a committed list binding. | Root `R` and live overlay `O` independently activate the same integer-key collection as a map. `R` selectively imports moved key `0`. Its receiving incarnation misses both activation rows and sorts after receiver-only `3`, while its imported placement sorts before `3`. `R` then commits a list binding and updates `0` in a separate transaction. Under §3, the Set takes the authored pair from the winning raw slot and records it with the unchanged incarnation. `R` reads positionally. `O` retains its own map occurrence, sees the new value and still reads `0` before `3` using the same pair. Replay uses that pair and the recorded effective decision. | **Closed at design level.** |
| Safety P2-4 | Retain the approved best-effort scope for a same-attempt map-to-list-to-map roundtrip. | A surviving write in the intermediate list interval carries an existing authored pair. An eligible write without one can use its own raw incarnation with absent recipe. Restoring the same occurrence still gives a matching activation row precedence. The final plan and replay use the same recorded pair. | **Prior closure retained.** The approved exception is bounded to the intermediate shape sequence. |

[Remediation plan](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED-RemPlan.md>) · [Corrected keyed-write rules](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:45>) · [Focused qualification](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:64>)

## Changed-range analysis

From `fe6e4f51094950e02086e7ade23aae83128f87f3`, §3 extends preservation of authored metadata to ordinary surviving keyed updates under any binding. It limits creation of a raw-incarnation fallback to eligible writes in the intermediate shape interval. §1 adds a per-record comparison against the private logical receiver before attachment and allocation. The focused qualification cases cover both changes. The inherited design is byte-identical. I found no new architectural root cause in the changed range.

## 0. Evidence base

I verified the complete tuple at entry and exit. I read both revisions and the remediation plan from committed objects with `git show` and compared the changed design with `git diff`. The revised design SHA-256 was `8f254bbbdd9c8b4745213d5e8dffa08bc426cfb7ce5b5521bd2828224822f60c`. The inherited design at `2310d97f8ee02eb3bde2bb66d746413b6f498d4f` had SHA-256 `b80a544edc529d06b7b9bd01b0538a8e156c9b693522f3c4aad4ad47f3ab9d6f`. The source references below were inspected at the pinned revisions. I made no writes and ran no builds or implementation tests.

| Repository | Verified HEAD |
| --- | --- |
| Review checkpoint | `9c94dbcb39be4d9240486077b00da5cbc420171c` |
| Gyldan workspace | `0c559592fd3766bb25723f9ee91f994bf9ed547e` |
| `gyldan-core` | `a1ca59422f574e72182125ec5956d0b02300c73f` |
| `gyldan-core-py` | `3284868dbdfd0dca5100ca4bb36b9359e6240c9a` |
| `gyldan-engine` | `b25756cb5d991eaa3f3a186bf40036721caa4b0c` |
| `gyldan-python` | `357b759a8c03c2c11cc7baee5f2ce0e106a5a2f7` |
| `gyldan-shared-py` | `5b50b23ed06afb554d2849aeac3285865887ced3` |
| `gyldan-test-py` | `c96e420b793ff8ef8b03f2cc0eeaf8819a4439f1` |
| `gyldan-shared` | `e6a41aaedf018641202a3017feb35b0dba7c753a` |
| `gyldan-journal` | `0246714c7103c3e3aaf59915e49e802a935f2af2` |
| `gyldan-store` | `8feaba2c21ff45c1cc0172b23dd47711f1226af0` |

## Problem, requirement provenance, and scope

The operator requires persisted Python map insertion order, stable position on an update, and an append on same-value reinsertion. Independent layers may compose deterministically. The base records canonical sorting after save and a same-value move that produced no effective write. Engine’s canonical enumeration and value-based preparation account for both observations. A reader-only change cannot reconstruct a move the writer already discarded. The operator’s same-attempt exception leaves the stable overlay in P2-5 under the ordinary map rule. [Base evidence](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_DESIGN.md:11>) · [Operator scope decision](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER-ReviewVerdict.md#safety-p2-4-scope-decision>) · [Engine traversal](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/model_view.h:376) · [Engine preparation](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:626)

The correction uses the proposed optional Set fields and the existing atomic journal and root publication path. Carrying the pair at the slot avoids adding overlay scans or writes to ordinary value updates. The per-record comparison extends existing Engine and Test Py merge seams. Explicit schema already supplies the baseline for scalar and reference maps. The correction requires no additional application-format field, infrastructure prerequisite, decorator work, publication or release operation. [Design implementation boundary](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_DESIGN.md:122>) · [Engine publication seam](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1320) · [Explicit map fixtures](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/conftest.py:21)

## 2. Invariant analysis

- **Ownership and absence.** A write preserves the winning raw slot’s authored token and its optional recipe together. An activation row still supplies both fields when it applies, including recipe absence. The call-time write cannot copy an activation recipe into a dormant authored slot. A slot with no authored pair stays absent under ordinary list updates, and list traversal stays positional. [Corrected pair ownership and writes](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:37>) · [Raw slot precedence](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/model_view.h:350)
- **Incarnations and captures.** A tombstone drops the slot pair. A committed reinsertion or explicit map move uses a fresh incarnation under the existing rules, so a former activation row cannot recover that key’s discarded pair. Genuine committed list-to-map activation still initializes sparse numeric positions through the regular activation plan. Fixed and COW captures retain their earlier roots. The effective Set and its journal decision apply the value and stored pair together, so replay can reproduce the overlay’s order without reading current ancestor heads. [Corrected slot and activation rules](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:45>) · [Numeric activation](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_DESIGN.md:50>) · [Native branch capture](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:227) · [Shared replay contract](/E:/projects/limbo/gyldan-wz/gyldan-shared/dev-docs/REQUIREMENTS.md:439)
- **No-op attachment gate.** A selected scalar equal to the private receiver’s logical value leaves that record’s conversion unapplied. A private map insert and a separate effective record cannot open this record’s gate. A real equal-value placement change can open it when the authorized token, recipe or requested subsequence differs under the applicable comparison. Attachment then uses the existing prerequisites, and the receiving plan resolves positions once. This preserves the pre-allocation refusal boundary and keeps unused private ranks, writes, markers and receipts out of the durable change. [Corrected gate](</C:/Users/gianni/.codex/review-checkpoints/gyldan-map-order-lnupvtqa/MAP_INSERTION_ORDER_REVISED_DESIGN.md:23>) · [Native compare before attachment](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_merge.h:528) · [Reference inspect before attachment](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_merge.py:511)

## 3. Risks and next action

Record Safety GO for this exact design checkpoint and merge it with the independent Consistency verdict. Implementation qualification remains unrun, including both provider paths, historical captures, warm reopen and forced replay.