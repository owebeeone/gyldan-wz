# Append-only restore — Safety-axis review

**Review object:** `dev-docs/APPEND_ONLY_RESTORE_DESIGN.md`, DRAFT at `0120b5120ea45c4285864073122268247eec156e`, blob `085588f1c9daf4ec14161b853a9b38b10935bdd3`, SHA-256 `499c761e323495ce7ee4bfd6e1ce9b96df469be90bb4f47adba29d989c1fda2c`  
**Baseline:** Root `0c559592fd3766bb25723f9ee91f994bf9ed547e`, prior draft `791303e77dc3b22b19c8531a7b58be858f54a89c`, and pinned member revisions in §0  
**Date:** 2026-11-30 (Sydney)  
**Axis:** Safety of admission, publication, recovery, history, and provider parity. Independent, adversarial, and read-only. The parallel review supplied no evidence for this report. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P2 remains. The original same-receiver UUID counterexample closes, but an overlay child can still allocate the restored-away UUID of an ancestor after durable reopen.

---

## Prior-finding closure table

I replaced the round-two Safety reviewer under Step 5.5. All closures below are source-backed design traces.

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| Round 2 P2-1 | Preserve native bootstrap event omission and align reference numbering. | A stored built-in slot is readable at root 1, with empty bootstrap creation and touch lists in live and replay paths. Reference is required to match that split. A store-only change 2 can still precede `restore(1, 2)`. Design lines 145–165 and 602. | Closed |
| Round 2 P2-2 | Reject already interned receiver-local UUIDs during ordinary creation and replay. | After X is restored away and Shared adopts its working set, the same receiver’s committed intern namespace still identifies X. The new guard catches the original allocation counterexample before staging. Replay checks the pre-unit state, and restore reinstates X through its saved row. Reference retains its owner reservation. An overlay with no local X intern entry can bypass the guard. Design lines 243–255 and 606. | Original trace closed. Remaining scope defect in §1. |
| Round 2 P2-3 | Persist a lower bound from ordered live ancestry evidence. | A child’s birth at R4 establishes the floor immediately. Ordinary `O5/R4` rules out a restore record claiming `O5/R3`. A later O restore records historical R2 without lowering its live R4 evidence. An unnumbered adoption observing R5 raises the bound at the same O number. Checkpoint-plus-suffix must obtain the bound from admitted metadata or the verified prefix before proceeding. A captured R4 still qualifies on a receiver whose evidence ends at R4 when replay happened to materialize root R5 first. Design lines 314–356 and 614. | Closed |
| Round 1 P2-1 | Compare contiguous projections at the descendant floor. | In `D1/O6/R3` with `D1` recording `O5/R3`, R3 remains on both sides of the O6 crossing. An inherited difference visible only at R2 emits no O6 event in D. A visible O-local transition still emits one. The selected receiver projection compares its canonical pins. Design lines 424–444. | Remains closed |
| Round 1 P2-2 | Separate journal durability from readable model installation. | After confirming 6 durably and failing installation, the outcome can report `Committed(6)` while `restore_info(6)` still requires repair. The next writer repairs before fencing, so expected head 5 cannot append again. Reference publishes its immutable envelope and in-memory outcome atomically. Design lines 179–215. | Remains closed |
| Round 1 P2-3 | Carry explicit absence through both Python providers. | With X created at 3, removed at 4 and restored at 5, Python `previous(X)` at 5 returns the absent snapshot at 4 through either Core provider and `ObjectHandle`. A typed null and an unknown UUID follow separate result paths. Design lines 461–505 and 609. | Remains closed |
| Round 1 P2-4 | Specify the public refusal types, reasons and order. | A fixed receiver still yields `fixed_handle`. With competing sessions, repair precedes the numbered fence, and stale expected head wins over an invalid source. The common fixture uses two catalog sessions on the same database. Design lines 54–100 and 574–587. | Remains closed |
| Round 1 P2-5 | Limit direct restore on broader reference topology and preserve descendant projection. | In `D,B,R,Q`, crossing a B restore preserves Q and their common R. Selecting B re-roots history, while selecting D keeps the complete descendant projection. Direct restore on D refuses before publication. Design lines 167–177 and 446–459. | Remains closed |

## Changed-range analysis

The scoped diff changes one design file. It separates stored bootstrap state from history events, adds an ordinary-create UUID guard, persists a live ancestry floor, distinguishes production Shared Core dispatch from the raw bridge, and specifies deduplication and ordering for repeated ancestor visibility. The receiver-only restore publication and public navigation rules retain their prior shape.

The repeated-visibility example gives newest-first cursor occurrences `R3,O6,R4,R3`. Keeping the latest occurrence and reversing gives `R4,O6,R3`. Sorting the two R coordinates among their occupied positions yields the stated convenience result `R3,O6,R4`, while the cursor retains occurrence order.

The remaining P2 is a scope defect in the round-two UUID remedy. The same reservation invariant applies along the receiver’s existing readable ancestor chain. The correction can extend the local admission rule to that chain using retained evidence. It does not require settling ENG-111’s separate decision about units outside the chain. I classify this as a remaining part of the allocation-guard defect, with no new architectural root cause identified.

## 0. Evidence base

At entry and exit, `git rev-parse` confirmed the round-three ref, its parent and the draft blob. `gwz forall -- git rev-parse HEAD` matched the complete member tuple below on both checks. A SHA-256 hash of the raw Git blob confirmed the draft digest. The pinned-object diff identified `dev-docs/APPEND_ONLY_RESTORE_DESIGN.md` as its sole changed path. The pinned root has no `CurrentProgramCheckpoint.md`, `AgentProcessRules.md`, or `GwzProcessOptimization.md` in `dev-docs`.

I read the review-loop skill and canonical template, pinned workspace instructions, the prior Safety report, and the second remediation plan. The plan matched SHA-256 `f2e60689a240d07fe58c48492cc86a891aca948096d4c056a75b560db37cb826`. I read design and implementation text from pinned objects using `git show`, `git grep`, and explicit-object diff commands. The principal source ranges are cited below. No runtime tests were run.

```text
gyldan               1aca938cc67292f856d0a2643af7ffbeb9b09809
gyldan-base          ebfb55018c3ab86eca6f4e0727b8cd3451bd2ccf
gyldan-bigint        24aa96ee1f7c7046dbdef35d377d179f554b3dc0
gyldan-bplus-tree    da933eeab6c3ec2175bff7b30b3059547a54ad29
gyldan-catalog       006c256a12771c791600989a469281354ffaaaf0
gyldan-core          a1ca59422f574e72182125ec5956d0b02300c73f
gyldan-core-py       3284868dbdfd0dca5100ca4bb36b9359e6240c9a
gyldan-docs          02d6467834effc4ce2a632ab8ab04f478216fc0e
gyldan-engine        b25756cb5d991eaa3f3a186bf40036721caa4b0c
gyldan-files         5736befbeffb6d99c47ecdc60205418ca596d2d2
gyldan-fsmon         6a292d090b134afc08fdc767ea392f471f740c18
gyldan-gci           191cb26824c76b5cfebdeb2c218812e76da09836
gyldan-generations   22d76c95ecee5357534fccdf6fe5b88d6508061e
gyldan-grow-list     4191430ed8ed3f115ebb7393810e1f362752ef8a
gyldan-journal       0246714c7103c3e3aaf59915e49e802a935f2af2
gyldan-json          003b4391254767ec352d0121bd9c9c8c33a7907a
gyldan-key-encoding  cd646cc2c128a7c7579f9d84aa8ecf483dc9b851
gyldan-log           2029b923b3643fc619d207011a98edf04e2bdb0d
gyldan-mapped        f253a42d4670614e0e962bc5f70ce868e30f917b
gyldan-memory        13085fcf308dfc1a213bddfdc36d5f7582015865
gyldan-object-table  bfb89f245ac0618accea197162589bc68c79ade9
gyldan-python        357b759a8c03c2c11cc7baee5f2ce0e106a5a2f7
gyldan-query         f11ebf1112077221d76ea7b4ce0bfa2e029b08be
gyldan-radix-map     5c0fd3a69e4de4c8cf36de55ed3705ec4a34e097
gyldan-shared        e6a41aaedf018641202a3017feb35b0dba7c753a
gyldan-shared-py     5b50b23ed06afb554d2849aeac3285865887ced3
gyldan-space-probe   e58448ba3a9be6b63ed7e794038c2dd8f7b43a7d
gyldan-store         8feaba2c21ff45c1cc0172b23dd47711f1226af0
gyldan-test-py       c96e420b793ff8ef8b03f2cc0eeaf8819a4439f1
gyldan-testing       8269484e23f6838888372458a946cfa363d006d0
gyldan-validator     b4e743802bf00b95467a3dcaeafa888de242d85d
```

## Problem, requirement provenance, and scope

The operator requires a single receiver to publish an earlier retained local model and its recorded ancestor pins as a new numbered change, preserving the intervening history. Live overlay ancestry and COW birth pins retain their existing meanings. Backward mode is selectable, physical by default. Forward remains physical. The operator also requires the native heap and reference memory implementations to cover the behavior, and equivalent common public Python results through reference Memory and Shared. The release target is `main`, GyldanDB alpha.

Existing historical open reads a retained state. Existing ordinary commit builds a publication from the transaction’s captured base and can return the existing number for an empty edit. These are concrete reasons to use a private row diff with a separate numbered journal unit and publication metadata. The chosen path uses the existing writer and anchor and needs source and validation ancestry materialized through the existing replay boundary. A retained journal witness can establish a coordinate’s presence in the source stream, while a row diff additionally needs the corresponding model roots. [Historical capture](../gyldan-engine/include/gyldan/engine/database.h#L251-L296), [ordinary commit](../gyldan-engine/include/gyldan/engine/database.h#L1294-L1338), [replay dependencies](../gyldan-engine/include/gyldan/engine/database.h#L4085-L4141).

The stable-schema, no-visible-migration-state and direct single-parent restore limits are proposed alpha scope. Shared’s native binding already enforces the parent limit. Reference exposes a broader graph and can preserve that graph for all reads and for descendant history while refusing direct restore on a branching receiver. A targeted fix to P2-1 can consult stored identity evidence on the existing ancestor chain. A new database-wide coordinator, including the handling of hidden sibling units, has no established dependency for this counterexample. Only the design and review products are editable at this gate. Provider code, bindings, and harnesses are reference evidence. [Shared parent limit](../gyldan-shared-py/native/core_provider.h#L1259-L1271), [reference capture and projection](../gyldan-test-py/src/gyldan_testing/state.py#L110-L163), [Engine UUID requirement and open decision](../gyldan-engine/dev-docs/REQUIREMENTS.md#L663-L670).

## 1. Findings

### [P2-1] The UUID guard omits restored-away identities on a readable ancestor chain

**Location and invariant.** Design lines 243–255 and the historical UUID admission case at line 606. A receiver-local intern check protects the original root-reopen sequence. ENG-111 also requires an ordinary draw to avoid another instance in the handle’s readable ancestry. Restore makes a previously allocated ancestor identity temporarily invisible while keeping it retained and eligible to return. The design must preserve identity across that interval. [ENG-111](../gyldan-engine/dev-docs/REQUIREMENTS.md#L663-L670), [allocation and prospective membership guard](../gyldan-engine/include/gyldan/engine/transaction.h#L519-L532).

**Counterexample.** Use stable schema at R2 and an overlay child D with no rows or references mentioning X. Create X in root R3. Restore root R2 as R4, so D’s current view loses X. Reopen the actual Shared working set and begin an ordinary transaction on D. Have the test UUID source offer X for the model allocation after the transaction attempt is allocated. The adoption path builds a new Engine owner. Its load registers publication attempt IDs and built-ins, but X was allocated as an ordinary model ID. D’s local intern map lacks X and its live ancestor membership at R4 lacks X. Both checks pass and ordinary creation can use X for a distinct D-local instance. Restore R3 as R5 on the root. The exact row diff reinstates the original X without changing D. D’s live view now contains two independent allocations of X in its layers and resolves D’s copy first. Choosing different existing concepts for the two allocations makes the identity split visible through a concept lookup. Reference Memory’s shared `owner.used` rejects D’s allocation of X, so the corresponding public operations diverge. Native full replay can mask the live adoption case by registering creation IDs in `drawn` as units are applied. The specified replay check against D’s pre-unit local namespace would still miss the collision if it encountered such a child `Create` record. [Shared working-set adoption](../gyldan-shared/include/gyldan/shared/native_open.h#L549-L557), [hydration](../gyldan-engine/include/gyldan/engine/database.h#L369-L397), [built-in registration on adoption](../gyldan-engine/include/gyldan/engine/database.h#L4663-L4673), [ordinary allocation](../gyldan-engine/include/gyldan/engine/database.h#L2985-L2994), [replay allocation registration](../gyldan-engine/include/gyldan/engine/database.h#L4443-L4457), [layer lookup precedence](../gyldan-engine/include/gyldan/engine/model_view.h#L328-L348), [reference builder and reservation](../gyldan-test-py/src/gyldan_testing/model.py#L270-L283), [reference owner](../gyldan-test-py/src/gyldan_testing/state.py#L75-L93).

**Correction and closure.** Require an ordinary creation in an overlay to reject already allocated identities evidenced by its own state or its readable ancestor chain, including a retained ancestor allocation made currently invisible by restore. Keep identity-preserving restore and resolved merge paths distinct from fresh allocation. Apply the guard to live admission after working-set adoption and checkpoint recovery, and to ordinary replay against the corresponding admitted pre-unit state. Add the root–overlay regression above. Shared must exercise actual durable working-set adoption, with a separate replay refusal against a recorded duplicate. Reference must exercise the same owner through catalog sessions, and native heap must cover applicable ordinary admission and captured replay. Verify a fresh identity still succeeds, root R5 restores X with its original concept and order, D never obtains an independent X, and the earlier removal remains visible in history.

## 2. Invariant analysis

- **Receiver fencing and durable outcome.** If a competing writer wins, the restored or ordinary head is read after authority and repair. If journal confirmation happens before a failed working install, the outcome and the readable restore marker can temporarily disagree as specified. A retry at the old expected head cannot append after repair. The newest physical root, including an unnumbered adoption, is the writer base, while old numbered checkpoints retain their historical pins. [Engine authority and install](../gyldan-engine/include/gyldan/engine/database.h#L1074-L1146), [Shared outcome resolver](../gyldan-shared/include/gyldan/shared/outcome.h#L79-L121), [anchor publication](../gyldan-engine/include/gyldan/engine/storage.h#L534-L568).
- **Replay ancestry and atomicity.** Live capture follows ancestors until a COW layer fixes its suffix. An ordinary numbered commit has a captured base, merge carries its destination capture, and an unnumbered adoption records the parent’s live version in the child record. These are separate from the historical pins produced by restore. The new floor can use those inputs while current cross-journal scheduling remains free to advance a parent past a valid recorded capture. Preparation still requires exact retained checkpoints. A missing model root or required evidence prevents publication. [Capture and historical resolution](../gyldan-engine/include/gyldan/engine/database.h#L227-L296), [ordinary capture](../gyldan-engine/include/gyldan/engine/database.h#L1294-L1322), [adoption](../gyldan-engine/include/gyldan/engine/database.h#L3452-L3488), [merge](../gyldan-engine/include/gyldan/engine/database.h#L3785-L3832), [Shared replay eligibility](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L453-L479).
- **History and graph.** Receiver 6 can have physical predecessor 5, logical predecessor 2, and historical parent R2 simultaneously. An explicit `at(Version)` remains component-bounded, while the integer lookup can open a retained predecessor’s canonical pins. A coalesced live watch from `O5/R4` to `O7/R4` can cross a removing restore at O6 with identical endpoint parent numbers. The interval check and direct evaluation fallback cover that case, and the history boundary attributes an actual removal to O6. [Numbered navigation](../gyldan-engine/include/gyldan/engine/database.h#L3117-L3150), [index absorption](../gyldan-engine/include/gyldan/engine/read_index.h#L639-L670), [native tracking](../gyldan-core/include/gyldan/core/graph.h#L885-L914), [Python tracking](../gyldan-core-py/src/gyldan_core/graph.py#L688-L744).
- **Conformance routing.** `HeapWorld` opens native `gyldan::memory::Database`, and heap capture and replay have a separate fixture. Reference `MemoryCatalog` exposes shared-owner sessions and the reference monitor. The production Shared session returns `CoreHandle`; its typed calls and inherited previous helper enter `core_call`. The raw exported handle has a separate `model_call` path, which the revision exercises with real session ownership. Shared native graph and file durability cases have explicit separate routes. These are valid qualification paths for the planned feature. [Heap conformance](../gyldan-memory/tests/conformance_test.cpp), [heap capture and replay](../gyldan-memory/tests/database_test.cpp#L141-L215), [reference catalog](../gyldan-test-py/src/gyldan_testing/catalog.py#L38-L84), [Shared production session](../gyldan-shared-py/src/gyldan_shared/provider.py#L157-L168), [Core dispatch](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L187-L207), [raw dispatch](../gyldan-shared-py/native/model_bridge.h#L296-L333).

## 3. Risks and next action

The ordinary identity check needs a concrete rule for evidence within the receiver’s ancestry when Shared adopts a working set. The scoped regression in §1 can establish that rule without resolving Engine’s broader sibling-identity decision. The design gate supplies source-backed traces. Runtime provider equivalence remains a later qualification result.

File the final NO-GO with the cross-receiver UUID defect open. This is the final authorized remediation review.