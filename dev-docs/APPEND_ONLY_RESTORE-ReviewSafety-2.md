# Append-only restore — Safety-axis review

**Review object:** `dev-docs/APPEND_ONLY_RESTORE_DESIGN.md`, DRAFT at `791303e77dc3b22b19c8531a7b58be858f54a89c`, blob `70c2d50db10e5bae3df6cdfbe83d197aa7d9f4a2`, SHA-256 `d04bd7a57dac761b76280a514084e25df2131bd1df08722575ac4851ac11872f`  
**Baseline:** Root `0c559592fd3766bb25723f9ee91f994bf9ed547e`, prior reviewed draft `988fc1f709066a4ac6e4e6bf7ca69ee6b528815c`, and pinned member revisions in §0  
**Date:** 2026-11-30 (Sydney)  
**Axis:** Safety of history, publication, recovery, and provider parity. Independent, adversarial, read-only. The other axis runs in parallel. This report relies exclusively on this axis’s evidence and is filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P2 findings block the draft. The original five Safety findings close at the design gate.

---

## Prior-finding closure table

I replaced the round-one Safety reviewer under review-loop Step 5.5. I re-traced each original counterexample against the corrected checkpoint. These closures are design evidence.

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Compare contiguous projections at the descendant’s floor. | For live `D1/O6/R3` with `D1` recording `O5/R3`, the `O6` comparison stays at `R3` on both sides. Inherited `a` at `R2` is invisible in this descendant comparison, while the re-rooted receiver compares `O6/R2` with `O5/R3` and sees it. An unmasked local change still appears in the descendant projection. Seek uses the same crossing step and consumes the restore coordinate. Design lines 359–379. | Closed |
| P2-2 | Separate journal durability from readable storage installation. | After the hook confirms 6 and installation fails, the durable outcome reports `Committed(6)`. The numbered model frontier still excludes 6. The next admitted writer repairs before comparing the expected head, so retry with expected head 5 cannot append again. The pre-durability, ambiguous and confirmed-but-uninstalled states are distinct. Reference Memory specifies an atomic in-memory outcome and envelope. Design lines 173–208. | Closed |
| P2-3 | Transport absent history entries through Shared and define the same Python result. | Trace `X` created at 3, removed by restore at 4 and reintroduced at 5. At 4 the row remains encodable with absent presence and optional concept. At 5 the penultimate event returns `AbsentInstanceSnapshot` at 4 through either Core provider and `ObjectHandle`. A never-visible UUID still faults, and a typed null on a present instance stays distinct. Design lines 396–441, 530. | Closed |
| P2-4 | Specify and test fault types, reasons and ordering. | A fixed receiver now has `NotAllowed("fixed_handle")` in both providers, including when another independent write guard also applies. A locally active transaction maps to `transaction_already_open`. After acquiring authority, an outdated expected head wins over source invalidity. Missing descendant references use `unknown_instance`, even though current reference reading raises `NotThere("reference")` for that case. The matrix uses same-database catalog sessions and asserts class and reason. Design lines 54–100, 501–509, 533. | Closed |
| P2-5 | Scope direct reference DAG restore and preserve existing multi-parent descendant projections. | In `D,B,R,Q`, restoring `B` preserves unrelated `Q` and keeps shared `R` at one coherent coordinate during the `B` crossing. Selecting `B` re-roots to its own suffix. Selecting `D` retains its own events with both branches visible. Direct restore on `D` refuses before publication. Design lines 158–171, 381–394, 531. | Closed |

## Changed-range analysis

The scoped Git diff changes only the design. It adds typed faults and precedence, a reference bootstrap coordinate, explicit reference DAG scope, independent durability and installation states, floor-compatible history crossing, absence transport, and more precise harness routing. The existing receiver-only write boundary, journal payload shape, logical backward navigation and physical forward navigation remain as previously reviewed.

Round-two P2-1 is introduced by the bootstrap parity disposition. It is a bounded conflict with an existing history requirement. P2-2 is a newly identified allocation-guard gap in the inherited row-copy design. The receiver already retains the UUID intern map, which supplies a localized guard against the specific reuse traced here. P2-3 is a newly identified **architectural root cause** in the journal-to-replay trust boundary. The design equates a retained, structurally valid ancestor coordinate with admissible live validation evidence. That premise affects full replay, partial rebuild and checkpoint-plus-suffix recovery.

## 0. Evidence base

At entry and exit I ran `git rev-parse` on the round-two ref and checkpoint parent and ran `gwz forall -- git rev-parse HEAD`. Both checks matched the following tuple. The scoped Git diff and tree inspection identified one changed path. `git cat-file` supplied the draft bytes for the SHA-256 check. The three process override documents were absent from the pinned root. I read the review-loop skill and canonical template, the pinned `AGENTS.md` and `AGENTS_GWZ.md`, the original Safety report, and the filed remediation plan. The remediation plan matched SHA-256 `3e84a7845979fd8059bfe153f3fe4ea274a2657f1d1d960ef43c43f8b68742bf`. No runtime tests were run.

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

The design and its references were read with `git show`, `git grep`, and pinned-object diff commands. I inspected Engine capture and hydration, writer admission and failure, bootstrap, replay, schema validation, row and intern encodings, reverse history and index catch-up. I traced the public history and fault paths through the Shared native and Python adapters, reference immutable state and reads, and `ObjectHandle`. I also inspected the two graph advancement routes and each named conformance harness. Evidence links below identify the applicable ranges.

## Problem, requirement provenance, and scope

The operator required an earlier retained numbered model to become a fresh numbered commit on one receiver. That commit needs the source’s historical pins, ordinary live ancestry, retained intervening changes, and independent navigation semantics. Both memory implementations must cover the behavior, with equivalent Core Python results through reference Memory and native Shared. The target is `main` in alpha. The current numbered open selects historical state but does not publish it. Ordinary commit can return the current number for an empty edit and records a different base from the one a restore needs. The proposed exact row diff and separate journal kind address those gaps with existing storage and writer mechanisms. [Numbered lookup and historical capture](../gyldan-engine/include/gyldan/engine/database.h#L251-L273), [ordinary commit preparation](../gyldan-engine/include/gyldan/engine/database.h#L1294-L1338), [storage publication](../gyldan-engine/include/gyldan/engine/storage.h#L534-L568).

Stable schema, no visible migration state and a single-parent restoring path are proposed alpha limits. Prospective schema and value validation already has a candidate-view seam. The Shared binding already limits parent topology, while reference Memory’s ordered parent graph is verifiably broader. The draft confines only direct restore on the broader reference topology. Aligning reference numbering is necessary for exact observable parity, but emitting different native bootstrap history is unnecessary for that alignment. P2-1 identifies the narrower alternative. This gate authorizes design and review artifacts. Providers, bindings and tests serve as reference evidence, with runtime parity reserved for implementation qualification. [Candidate validation](../gyldan-engine/include/gyldan/engine/transaction.h#L443-L475), [Shared parent limit](../gyldan-shared-py/native/core_provider.h#L1259-L1271), [reference parent merge and capture](../gyldan-test-py/src/gyldan_testing/state.py#L110-L163).

## 1. Findings

### [P2-1] Numbering alignment changes the existing bootstrap history contract

**Location.** Design lines 141–156 and 524. Attributing built-in property history to change 1 asks for an observable change in native history. ENG-122 explicitly excludes the built-in bootstrap from selected property histories. Both the live and replay paths leave their bootstrap creation and touch lists empty.

**Counterexample and impact.** Open a fresh root at 1. Select a built-in instance’s stored `name` slot and call `last_property_change` or `iterator_for`. The built-in value is readable at 1, and the native query has no change event for it. Applying the draft’s property-history attribution to reference Memory yields change 1 there. Applying it to all providers changes a baseline Engine requirement and exposes a new event in existing native and Python histories. The needed parity is numbered state at 1 and restore eligibility. Those work with the existing history omission. [ENG-122](../gyldan-engine/dev-docs/REQUIREMENTS.md#L739-L755), [live omission](../gyldan-engine/include/gyldan/engine/database.h#L3261-L3279), [replay omission](../gyldan-engine/include/gyldan/engine/database.h#L4427-L4431), [ordinary history selectors](../gyldan-engine/include/gyldan/engine/database_history.h#L213-L235).

**Correction and closure.** Retain the native bootstrap history omission and match it in reference observables. Distinguish creation order in the model from event lists. In native heap, reference and Shared, verify that zero is empty, root 1 contains the built-ins, the selected built-in slot has no bootstrap history event, and a store-only write at 2 still permits `restore(1, 2)`. Check identical event behavior after captured replay or durable reopen where supported.

### [P2-2] Reopening Shared can free a historical instance identity for ordinary creation

**Location.** Design lines 219–235, 311–317 and 527. The design keeps the current intern map and allocation high-water marks but assumes the existing ordinary creation guard still protects the UUID of an instance removed by restore.

**Counterexample and impact.** After schema is stable, create `X` in the Shared root at 3. Restore 2 at 3, removing the `X` membership row at 4. Reopen the same working database through native adoption. Supply an ordinary creation UUID source that offers `X` first for the next model identity and a fresh value afterward. The reopen path loads numbered roots and records publication attempts and built-ins in `drawn`. It does not register old ordinary model creations there. `Session::next()` can therefore return `X`. Ordinary creation checks current effective membership and now finds `X` absent. The model row can be created with the old UUID and a fresh creation order. History then conflates two independently created instances, and restoring 3 resurrects an earlier incarnation of an identity that an ordinary creation has reused. Reference Memory keeps `owner.used` across catalog sessions. Native full replay also registers creation IDs, so a normal heap replay can mask the durable reopen defect. [Shared adoption](../gyldan-shared/include/gyldan/shared/native_open.h#L549-L556), [hydration](../gyldan-engine/include/gyldan/engine/database.h#L369-L396), [UUID draw](../gyldan-engine/include/gyldan/engine/database.h#L790-L799), [ordinary creation](../gyldan-engine/include/gyldan/engine/database.h#L2985-L2994), [prospective collision check](../gyldan-engine/include/gyldan/engine/transaction.h#L522-L532), [replay identities](../gyldan-engine/include/gyldan/engine/database.h#L4447-L4452), [reference reservation](../gyldan-test-py/src/gyldan_testing/state.py#L75-L93).

**Correction and closure.** Require ordinary creation to treat receiver-local UUIDs previously allocated and then hidden by restore as consumed across reopen and checkpoint recovery. The preserved UUID intern map provides a candidate local guard. Restore still reintroduces the saved row with its original identity. Add a durable Shared fixture with an injected UUID source that offers the removed ID before a fresh one. Prove the ordinary write cannot claim the old ID, restore can reintroduce it with its original order, and the removing restore retains its history event. Use an ordinary same-owner collision case for reference and a separate native heap case for captured replay.

### [P2-3] Replay accepts stale ancestor evidence that could not have passed live restore admission

**Location.** Design lines 175–187, 258–265 and 283–309. This is a new architectural root cause. The durable validation boundary proves that the claimed coordinates exist on the right chain, but supplies no minimum bound establishing that the live capture was possible at that receiver head.

**Counterexample and impact.** Let root `R2` have stable schema and no `X`, and let `R3` add `X`. Overlay `O3/R3` stores a local reference to `X`. Remove that local reference at `O4`. Root `R4` restores `R2`, removing `X`. An ordinary overlay write then creates `O5/R4`. A live attempt to restore `O3` at head 5 fails against `R4` because its source reference points to missing `X`. Now present a well-shaped recorded restore at 6 claiming live pre-restore `O5/R3` and canonical source `O3/R3`. All named checkpoints exist. The identity, sequence, parent chain, source canonical equality and stable schema checks pass. Resolving validation at the claimed `R3` also passes the reference check. The draft permits replay to create a result that live admission at this head refuses, even though the ordinary predecessor records `R4` and supplies enough evidence to disprove the claim. The existing explicit historical resolver returns retained coordinates by identity and number. It cannot itself attest their suitability as a live capture. [Explicit historical resolution](../gyldan-engine/include/gyldan/engine/database.h#L274-L296), [replay candidate base](../gyldan-engine/include/gyldan/engine/database.h#L4203-L4228), [reference validation](../gyldan-engine/include/gyldan/engine/schema.h#L510-L521).

**Correction and closure.** Define the parent-coordinate lower bound that replay can verify from accepted live observations, including birth and the last relevant receiver publication. A restore’s regressed historical pins cannot substitute for its earlier live validation observation. Preserve or recover the necessary live evidence in checkpoint-plus-suffix replay. Permit a valid captured coordinate older than the ancestor’s incidental current replay frontier when it satisfies the verified bound. Add the malformed record above and reject it before numbered or row publication. Repeat after an intervening restore whose historical and validation suffixes differ, and verify that a valid independently advanced ancestor remains replayable. Exercise native captured replay and Shared’s durable and checkpoint-based paths. Reference Memory checks the matching live refusal without needing journal evidence.

## 2. Invariant analysis

- **Fencing, outcomes and receiver isolation.** Receiver authority covers repair and the numbered fence. Mutable ancestor reservations and a capture recheck extend through publication. If an ancestor changes before reservation, capture recheck sees the movement. If a competing receiver writes first, the repaired numbered head determines the fence. The Shared outcome resolver can establish journal commitment before a model checkpoint is admitted. The revised design distinguishes this from `restore_info` and gives no ancestor a publication. [Engine writer and publication paths](../gyldan-engine/include/gyldan/engine/database.h#L1074-L1188), [Shared outcome resolver](../gyldan-shared/include/gyldan/shared/outcome.h#L79-L121).
- **Local row consistency and numbered lineage.** The data and creation namespaces can be copied independently of the next-creation counter and intern maps. Deleting a receiver-only row can re-expose inheritance, while a tombstone retained from the source still masks it. The writer’s current physical base supplies the previous anchor, so intervening child adoption can remain physically linked without becoming another numbered history point. P2-2 concerns subsequent UUID admission and does not require changing the row-diff operation. [Model row layout](../gyldan-engine/include/gyldan/engine/model_layout.h#L233-L357), [writer and anchor](../gyldan-engine/include/gyldan/engine/storage.h#L445-L568), [numbered hydration](../gyldan-engine/include/gyldan/engine/database.h#L349-L423).
- **Dependency materialization and navigation.** The source, its recorded ancestry, the previous numbered historical ancestry, and the captured live validation ancestry are separately resolved. A journal witness by itself does not authorize publication when the model root is unavailable. Logical previous shrinks by receiver number, including across nested restores. Physical next remains the numbered successor. An integer open can resolve `O5/R3` from fixed `O6/R2` within its receiver frontier, while an explicit `Version` remains component-bounded. [Replay dependencies](../gyldan-engine/include/gyldan/engine/database.h#L4085-L4141), [Shared replay scheduling](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L453-L479), [historical bounds and navigation](../gyldan-engine/include/gyldan/engine/database.h#L2621-L2658).
- **Coalesced selection and warm index.** Advancing live `O5/R4` to `O7/R4` can conceal a membership-removing `O6` without an endpoint ancestor regression. The interval marker check forces a fresh target evaluation and computes the removal from the prior result. Where the interval is incomplete, the same fallback prevents speculative reuse. The read-index barrier addresses the existing absorption path, which otherwise marks memberships on creation and lacks restore removal semantics. [Read-index absorption](../gyldan-engine/include/gyldan/engine/read_index.h#L639-L670), [native tracked advancement](../gyldan-core/include/gyldan/core/graph.h#L885-L914), [Python tracked advancement](../gyldan-core-py/src/gyldan_core/graph.py#L688-L744).
- **Harness routing.** `HeapWorld` uses `gyldan::memory::Database::open()` with `NoJournal` for Core and graph conformance. Heap capture/replay uses a separate journal path. Reference Python uses `MemoryStorage`, same-owner `MemoryCatalog` sessions and the Core Python `ChangeMonitor`. The Shared fixture opens production Shared sessions, while its watch test guards against falling through to the reference graph evaluator. The revised matrix also calls the separate scripting bridge and constructs `ObjectHandle` over each Core provider. These fixtures can exercise the intended paths. File durability and durable reopen require Shared. [Heap harness](../gyldan-memory/tests/conformance_test.cpp#L6-L25), [heap capture and open](../gyldan-memory/include/gyldan/memory/memory.h#L33-L74), [reference catalog](../gyldan-test-py/src/gyldan_testing/catalog.py#L38-L84), [reference monitor](../gyldan-test-py/tests/test_change_handles.py#L19-L43), [Shared session fixture](../gyldan-shared-py/tests/conftest.py#L159-L179), [Shared watch](../gyldan-shared-py/tests/test_changes.py#L165-L220).

## 3. Risks and next action

The draft has three open design blockers. P2-3 affects the durable replay trust boundary and requires the lane owner to apply the architectural stop rule before authorizing further remediation. If the loop permits another scoped correction, the closure cases above target `main`, GyldanDB alpha. The evidence here verifies design traces only.