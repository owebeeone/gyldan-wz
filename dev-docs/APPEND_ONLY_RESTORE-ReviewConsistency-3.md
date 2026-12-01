# Append-only transaction restore — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/APPEND_ONLY_RESTORE_DESIGN.md` at sealed checkpoint `0120b5120ea45c4285864073122268247eec156e`, blob `085588f1c9daf4ec14161b853a9b38b10935bdd3`, SHA-256 `499c761e323495ce7ee4bfd6e1ce9b96df469be90bb4f47adba29d989c1fda2c`. Design for `main`, GyldanDB alpha.  
**Baseline:** Root `0c559592fd3766bb25723f9ee91f994bf9ed547e`, previous checkpoint `791303e77dc3b22b19c8531a7b58be858f54a89c`, and the pinned members in §0.  
**Date:** 2026-11-30, Sydney.  
**Axis:** Consistency and public Surface. Independent, adversarial, read-only. The other axis runs in parallel. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P2 provider-parity finding blocks. All six prior findings on this axis close at design level. I pre-commit to GO on a revision that resolves P2-6 as specified.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Represent absence explicitly in native and Python item history. | Create X at 3, remove it by restoring 2 as 4, and bring it back by restoring 3 as 5. Draft lines 461–506 and 608–609 give event 4 an absent native snapshot and an explicit wire presence bit. Both Python histories include 4. `previous(X)` at 5 returns `AbsentInstanceSnapshot` at 4, while at 3 it returns `None`. A typed null remains an observable value on a present instance. Both history lookup and bridge serialization can proceed when X is absent. | Closed |
| P2-2 | Align Reference numbering with the native root bootstrap and child before-first sentinel. | Draft lines 144–162 and 602 give root 1 the built-in state, root 0 an empty state, and a child its existing local zero with captured parents. The same store write lands at root 2 in both Python providers. `restore(1, 2)` appends 3, `previous_transaction(1)` has no result, and `next_transaction(0)` on the fresh root yields 1. Fresh child zero remains an invalid restore source. | Closed |
| P2-3 | Define public fault classes, stable reasons and precedence across Python dispatches. | Draft lines 54–100 prescribe a fault-based mapping independent of existing diagnostic strings. The original fixed, closed and unknown-instance calls now have canonical reasons. A losing second session with an invalid source receives `stale_expected_head` after authority and repair. Lines 574–587 and 612 assign exact class, reason and unchanged-head assertions to both Python providers and Shared bridges where applicable. | Closed |
| P2-4 | Keep bootstrap model data at 1 and preserve omission of bootstrap history events. | Engine live bootstrap applies the creation and slot records and constructs empty public creation and touch vectors. Replay explicitly clears both vectors at root change 1. Draft lines 146–155 and 602 require readable built-in state with empty event lists through native property history, Python `last_property_change` and `iterator_for`, and after captured replay. Later restore records only its own transition. The store-only restore from bootstrap remains eligible. This preserves ENG-122. | Closed |
| P2-5 | Preserve cursor occurrence order and reconcile coordinate deduplication with same-layer ascending order. | In the original mixed `O6/R3` trace with physical predecessor `O5/R4`, the cursor emits `R3,O6,R4,R3`. Deduplicating newest first and reversing initially gives `R4,O6,R3`. Sorting R into its own positions gives the specified `R3,O6,R4`. With live `O6/R4` and prior `O5/R3`, distinguish the two R writes and keep the same slot unmasked. The corresponding cursor subsequence is `R4,R3,O6,R3`. Deduplicating and reversing gives `O6,R3,R4`, already ascending for R. Lines 508–521 preserve both results and explicitly give the same-layer clause of CORE-36 and ENG-122 priority when the orders conflict. The native fixture observes the cross-layer cursor and convenience outputs directly. | Closed |
| P3-1 | Name the provider paths that can observe each matrix assertion. | `HeapWorld` instantiates the native Core and graph suites without a journal. The separate heap capture fixture exercises `CaptureJournal` and `Database::replay`. Core Python cases use Reference `MemoryStorage` and a real Shared session. Paired-session cases open the same ID via each catalog. The Reference monitor uses `handle.get_version`; the Shared native watch has an explicit evaluator-fallback failure check. Native ordering and seek live in the native row. The Python history row calls the selected-layer methods actually exposed by the ABC. | Closed |
| P3-2 | Exercise both Shared Python native dispatch entry points. | `NativeDatabaseSession.get_handle()` returns `CoreHandle`. Inherited `previous_change()` and `versions()` call its overridden `_call`, which invokes `core_call`. The separate fixture uses the exported `NativeHandle` with a capsule from the actual session's native `get_handle` entry point and requires `model_call` execution. It compares result types and fault reasons on the new typed operations. Draft lines 123–131 and 579–587 distinguish the two paths. | Closed |

## Changed-range analysis

The exact parent-to-checkpoint diff corrects bootstrap visibility and event metadata, makes Shared dispatch coverage explicit, specifies a same-layer ascending normalization for repeated ancestor visibility, adds a receiver-local historical UUID reservation, and persists evidence for the lower bound of captured live validation coordinates. The new conformance rows exercise those changes. The numbered restore envelope, exact local data replacement, and physical versus logical navigation retain their earlier shape.

I traced the new bound with `O5/R4` already observed. A proposed replay restore with live capture `O5/R3` fails the receiver-local bound even if the referenced object would validate at R3. A valid restore with historical suffix R2 and live validation at R4 carries R4 into later admission. An unnumbered child adoption records the live receiver view in its birth record and can raise the bound at the same local change. Rebuilding the root through R5 first does not by itself raise the overlay's bound. The bound can be carried in the checkpoint or recovered from the admitted prefix. The design distinguishes this corroboration from the journal's assertion of the actual live capture.

I also traced the retained UUID reservation. A row erase removes local membership while the current intern map survives. An ordinary creator can therefore detect the receiver-local UUID after a durable reopen. Restore reinstates the saved row without going through ordinary allocation. Reference retains its existing owner-wide reservation. This is sufficient for the newly documented receiver-local scenario.

P2-6 is a new finding on this axis. It is a bounded public view-selection rule and an existing provider divergence exposed by restore. It does not require a new architectural mechanism or another durable metadata change.

## 0. Evidence base

I verified the round-3 ref, parent, draft blob and all member HEADs at the beginning and end. The root baseline was confirmed as an ancestor, and the draft blob hash matched the sealed task. I read the draft and implementation sources from pinned objects. The named round-2 remediation plan matched SHA-256 `f2e60689a240d07fe58c48492cc86a891aca948096d4c056a75b560db37cb826`. I read only the permitted own-axis prior reports and the named plan. I ran no runtime tests and made no file or Git changes.

The cold read covered the `gyldan-memory`, `gyldan-core-py`, `gyldan-test-py`, `gyldan-shared-py` and `gyldan-python` READMEs, Core C++ `handle.h` lines 36–135 and 384–410, Core Py `interfaces.py` lines 173–330 and package exports, the Core Py catalogue and history contract, and the public handle, transaction, version and Python reference pages. Afterward I read the exact draft and its explicit-object diff. Key implementation traces were Engine capture and fixed-view selection (`database.h` lines 227–294 and 2621–2658), numbered navigation (3117–3150), live and replay bootstrap (3231–3279 and 4413–4431), child adoption (3433–3504), merge publication (3645–3723 and 3779–3823), replay admission (4112–4228), `model_view.h` lines 175–198 and `database_history.h` lines 389–466. For Python I inspected Reference allocation, projection and retained history (`state.py` lines 75–162 and `storage.py` lines 703–817), Shared `provider.py` lines 157–168, `core_provider.py` lines 187–207, 319–330 and 525–580, native Core `core_provider.h` lines 838–846 and 1368–1446, `model.py` lines 11–54, `model_bridge.h` lines 296–399, and `ObjectHandle` construction and fixed-view forwarding in `objects.py` lines 174–206 and 370–390. I checked the named heap, Reference and Shared fixtures and the Core Py watch advance path against the conformance assignments.

```text
gyldan                  1aca938cc67292f856d0a2643af7ffbeb9b09809
gyldan-base             ebfb55018c3ab86eca6f4e0727b8cd3451bd2ccf
gyldan-bigint           24aa96ee1f7c7046dbdef35d377d179f554b3dc0
gyldan-bplus-tree       da933eeab6c3ec2175bff7b30b3059547a54ad29
gyldan-catalog          006c256a12771c791600989a469281354ffaaaf0
gyldan-core             a1ca59422f574e72182125ec5956d0b02300c73f
gyldan-core-py          3284868dbdfd0dca5100ca4bb36b9359e6240c9a
gyldan-docs             02d6467834effc4ce2a632ab8ab04f478216fc0e
gyldan-engine           b25756cb5d991eaa3f3a186bf40036721caa4b0c
gyldan-files            5736befbeffb6d99c47ecdc60205418ca596d2d2
gyldan-fsmon            6a292d090b134afc08fdc767ea392f471f740c18
gyldan-gci              191cb26824c76b5cfebdeb2c218812e76da09836
gyldan-generations      22d76c95ecee5357534fccdf6fe5b88d6508061e
gyldan-grow-list        4191430ed8ed3f115ebb7393810e1f362752ef8a
gyldan-journal          0246714c7103c3e3aaf59915e49e802a935f2af2
gyldan-json             003b4391254767ec352d0121bd9c9c8c33a7907a
gyldan-key-encoding     cd646cc2c128a7c7579f9d84aa8ecf483dc9b851
gyldan-log              2029b923b3643fc619d207011a98edf04e2bdb0d
gyldan-mapped           f253a42d4670614e0e962bc5f70ce868e30f917b
gyldan-memory           13085fcf308dfc1a213bddfdc36d5f7582015865
gyldan-object-table     bfb89f245ac0618accea197162589bc68c79ade9
gyldan-python           357b759a8c03c2c11cc7baee5f2ce0e106a5a2f7
gyldan-query            f11ebf1112077221d76ea7b4ce0bfa2e029b08be
gyldan-radix-map        5c0fd3a69e4de4c8cf36de55ed3705ec4a34e097
gyldan-shared           e6a41aaedf018641202a3017feb35b0dba7c753a
gyldan-shared-py        5b50b23ed06afb554d2849aeac3285865887ced3
gyldan-space-probe      e58448ba3a9be6b63ed7e794038c2dd8f7b43a7d
gyldan-store            8feaba2c21ff45c1cc0172b23dd47711f1226af0
gyldan-test-py          c96e420b793ff8ef8b03f2cc0eeaf8819a4439f1
gyldan-testing          8269484e23f6838888372458a946cfa363d006d0
gyldan-validator        b4e743802bf00b95467a3dcaeafa888de242d85d
```

## Problem, requirement provenance, and scope

The operator requires exact restoration of an earlier handle-local model and recorded ancestry as a new numbered commit. The same request preserves earlier physical transactions, normal live overlay and COW captures, and the current child registry. It defines two backward modes, one physical forward route, and matching observable behavior across the two Python providers with matching native heap model coverage.

The current read-only `at` can select an existing checkpoint. The current rollback discards pending changes. Neither operation can append the earlier local state and its recorded ancestors. Engine has retained checkpoint roots, an ordered writer and durable publication path. Reference has retained immutable publications and owner-local synchronization. Those existing routes are sufficient and require no new dependency or command family. The new metadata carries information the current control and history surfaces cannot reconstruct from restored rows alone.

Stable schema and migration exclusions are proposed alpha boundaries. They make ordinary data restore possible without extending this design to schema publication or converter execution. The Reference-only multi-parent limit applies to direct restore. Existing Reference multi-parent reads and restore effects from a supported branch remain exercised in the design. Durable file behavior is qualified on Shared, while heap capture and replay qualify the existing in-process journal route. The editable scope is the design and authorized review records. Pinned code and public documentation are evidence inputs, and the qualification matrix describes future runtime work.

## 1. Findings

### [P2-6] Explicit historical opens can replace a restored COW birth pin on only one Python provider

**Location and invariant.** Draft lines 133–142 promise the same historical ancestry across providers and wrappers. Lines 414–420 preserve the component-wise upper bounds for explicit `at(Version)` on fixed or active handles. The COW matrix at lines 603 and 607 checks live pins and integer opening, but leaves the acceptance rule for a well-shaped explicit COW version below those upper bounds unspecified. This is observable through the public Core Python and `ObjectHandle.at` surfaces after a successful restore.

**Counterexample and impact.** Install the schema before root R2. Write different values for an inherited slot at R2 and R3 without changing its schema. Create a COW child C at R3, give it ordinary local changes C1 and C2, and call `restore(1, 2)`. Both providers should return C3 and give `C.at(3)` the historical version `C3/R3`. Now call `C.at(3).at(Version((LayerChange(C_uuid, 3), LayerChange(R_uuid, 2))))`. Both coordinates are retained, the ancestry shape is correct, and neither exceeds the fixed frontier. Engine checks that upper bound and loads R2 without comparing the COW edge with the birth suffix. Its `ModelView` constructor verifies Version shape without applying COW pins. Shared forwards that exact request to Engine. Reference additionally requires the projected parent suffix at each COW edge to equal the captured birth suffix and raises `NotThere("version")`. `ObjectHandle.at` inherits the divergence. A caller therefore receives an inherited value at R2 on Shared and a public exception on Reference. The existing open decision for arbitrary explicit Versions does not choose either result for this design. [Engine fixed bounds](../gyldan-engine/include/gyldan/engine/database.h#L2621-L2658), [Engine explicit coordinate resolution](../gyldan-engine/include/gyldan/engine/database.h#L275-L294), [Engine ModelView construction](../gyldan-engine/include/gyldan/engine/model_view.h#L175-L198), [Shared Python `at`](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L319-L330), [Shared dispatch](../gyldan-shared-py/native/core_provider.h#L838-L846), [Reference COW check](../gyldan-test-py/src/gyldan_testing/storage.py#L703-L754), [ObjectHandle forwarding](../gyldan-python/src/gyldan/objects.py#L370-L376), [Core open decision](../gyldan-core/dev-docs/DESIGN.md#L478-L498).

**Required correction and closure.** Choose one explicit COW rule for the restore-related view surface. Applying the existing Reference birth-suffix equality check in Engine is a bounded option consistent with COW pins. Specify the observable fault and keep the existing component-wise upper bounds. Preserve integer `at(change)` canonical-selection behavior and explicit mixed overlay versions used for history and tracking. Add the C3 trace to common Python and native Memory qualification. Compare the disputed R2 request through the fixed handle, an equivalent valid explicit `C3/R3` open, and integer `at(3)`. Exercise the public `ObjectHandle` path on both Python providers. Check the same pin rule on an active COW reader alongside its existing bound.

## 2. Invariant analysis

- **Local replacement and receiver scope.** Copying a source tombstone continues to mask the parent. Erasing a receiver-only row resumes inheritance. The row diff, exact creation ordering and retained intern namespace preserve X's original identity when it reappears. Current child registry and ordinal metadata survive even when the last physical publication is an unnumbered adoption. Only the receiver publishes.
- **Ancestry and numbered traversal.** For the canonical overlay trace, historical `O6/R2` and live `O6/R4` are distinct. With no further movement the next write records `O7/R4`. Numbered selection is independent of both views. Physical `6→5`, logical `6→2`, ordinary logical `7→6`, nested logical `8→2`, and forward `2→3` and `5→6` follow the stated rules. Integer `at(5)` from fixed `O6/R2` opens canonical `O5/R3`, while explicit `Version(O5/R3)` exceeds the fixed R2 frontier. P2-6 concerns an explicit COW version *within* those numerical bounds.
- **Effective history and descendant floors.** In `D1/O6/R3` with floor `O5/R3` and no slot override, D sees R3 on both sides and omits an O6 transition. O's own history can compare the canonical O6/R2 against O5/R3 and emit O6. A real unmasked local change survives the D projection. In the Reference DAG case, keeping the shared ancestor and independent branch at their current traversal coordinates lets the local restoring branch contribute without retargeting the other branch.
- **Admission, outcomes and scope.** Equal model rows with an eligible earlier source still create a number. A fenced attempt at head 5 can succeed only once after unresolved publication is repaired. The Reference envelope and outcome become visible together. Shared can confirm the durable journal outcome while the corresponding working checkpoint is unavailable for inspection. An attempt lookup resolves caller-specific ambiguity when its identity is available. Next-number marker inspection establishes the published restore and source when that identity is lost. Stable schema and migration checks precede deterministic prospective validation against captured parents. Replay executes no converter.
- **Index and watch behavior.** The interval from `O5/R4` to `O7/R4` can cross O6 with identical ancestor endpoints. The interval check still triggers full evaluation at the delivered version and can observe a membership removal absent from ordinary creation and slot lists. Engine index absorption stops at the restore. Reference evaluates directly. The native Shared fixture and common Python cases can observe the resulting delta without treating one evaluator as evidence for the other.

## Surface

The existing public discovery route places the operation on the handle beside `at`, number traversal and transaction lifecycle. C++ already distinguishes `previous_transaction` from item history. Core Python currently names item history `previous(instance_id, layer_uuid=...)`, so the proposed typed `previous_transaction` preserves that established distinction. The physical default also preserves Shared's inherited `previous_change()` and `versions()` behavior. Forward traversal has one meaning and no mode argument. The current CLI remains outside this library API gate.

A first user obtains `core::Handle` from `gyldan::memory::Database::create().open()`, the Core Python handle from `MemoryStorage` or `MemoryCatalog`, or Shared's `CoreHandle` using its catalog. Both Python Core handles can be wrapped in `ObjectHandle`. On an idle receiver at 5, `restore(3, 5)` returns a layer-qualified 6 and attempt identity. `restore_info(6)` gives the canonical source Version, logical predecessor and attempt identity. `previous_transaction(6)` gives 5, while explicit logical mode gives 2. `next_transaction(5)` gives 6. Python opens the returned coordinate using `at(result.change_number)` where `result` is the returned `LayerChange`. Shared's scripting helpers keep their integer physical results, and `last_commit` continues to refer to an explicit transaction acknowledgment.

To recover the eligible retained model at 5 after accepting 6, call `restore(5, 6)` on the live handle. This appends 7 with 5's recorded ancestors. Ordinary `rollback()` still closes an active attempt without deleting a publication. An uncertain Shared restore provides the handle and attempt identity for `transaction_outcome`. A caller who opens the restored COW snapshot with an explicit Version encounters the unresolved behavior in P2-6.

## 3. Risks and next action

Record the NO-GO on the sealed revision and resolve the explicit COW view rule before implementation. The demonstrated closures and remaining finding concern the design and the behavior it requires. Runtime parity remains to be qualified.