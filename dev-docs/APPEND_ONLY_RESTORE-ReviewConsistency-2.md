# Append-only transaction restore — Consistency-axis review

**Review object:** `dev-docs/APPEND_ONLY_RESTORE_DESIGN.md`, sealed draft checkpoint `791303e77dc3b22b19c8531a7b58be858f54a89c`, blob `70c2d50db10e5bae3df6cdfbe83d197aa7d9f4a2`, SHA-256 `d04bd7a57dac761b76280a514084e25df2131bd1df08722575ac4851ac11872f`.  
**Baseline:** Root `0c559592fd3766bb25723f9ee91f994bf9ed547e`, prior draft and checkpoint parent `988fc1f709066a4ac6e4e6bf7ca69ee6b528815c`, member revisions below.  
**Date:** 2026-11-30, Sydney.  
**Axis:** Consistency and public Surface. Independent, adversarial, read-only. The other axis runs in parallel. This report uses only independent evidence and the filed prior-round inputs. Filed verbatim by the lane owner.  
**Target:** `main`, GyldanDB alpha.

**Verdict: NO-GO** — Two new P2 findings block. One P3 finding remains. I pre-commit to GO on a revision that resolves P2-4 and P2-5 as specified.

---

## Prior-finding closure table

I am the replacement Consistency and Surface reviewer under Step 5.5. I retraced the original counterexamples from `APPEND_ONLY_RESTORE-ReviewConsistency.md` on the exact round-two draft.

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Specify native and Python absence, selected-layer history, and facade forwarding. | Original trace creates X at 4, commits unrelated 5, restores 3 as 6, then restores 5 as 7. At 6, the native cursor yields `present() == false`, no concept, and absent property reads. Shared serializes the presence bit before concept lookup. Both Python coordinate lists include 6 and `last_change_number(X)` can return it. At 7, both `previous(X)` paths select `AbsentInstanceSnapshot` at 6. Before the second touch they return `None`. The absent fixed handle faults on instance lookup, and a present typed null remains a value. Draft lines 396–441 and 527–529 cover this result. | Closed at design level. |
| P2-2 | Give root and child coordinates the same public origin on each provider. | Save a fresh root’s coordinate, commit a store-only update, then restore the saved coordinate. In both Python providers and heap Memory, the saved root is 1, the update is 2, and restore appends 3 with no logical predecessor. Both forms of `at` distinguish empty zero from the initialized root. Physical next from root zero yields 1. A fresh child still starts at zero and cannot restore it. Draft lines 141–156 and 325–355 settle the original source-eligibility and navigation discrepancy. The separately added bootstrap history promise conflicts with an Engine requirement. | Original counterexample closed at design level. See new P2-4. |
| P2-3 | Specify common exception classes, reasons, and observable precedence. | The original fixed, closed and never-visible-instance examples now have prescribed outcomes of `NotAllowed("fixed_handle")`, `NotAllowed("closed_handle")`, and `NotThere("unknown_instance")` across both Python providers. A stale expected head wins over a disordered source after the writer fence. Invalid type and mode, busy, scope and unknown-outcome fields are named. The implementation sequence requires fault-based translation on both Shared dispatch paths and forwarding through `ObjectHandle`. Draft lines 54–100 and 502–508 cover the original failure. | Closed at design level. |
| P3-1 | Identify effective fixture entry points for Python and native conformance. | Core Py history calls replace native seek and cross-layer list assertions in the Python matrix. Paired catalogue sessions share a database owner. Reference uses `ChangeMonitor`, Shared uses `Catalog.open_changes` and detects evaluator fallback, and `HeapWorld` is distinct from captured replay. The DAG row uses Reference only. The original fixture and method mismatches are addressed in draft lines 501–532. | Closed. See P3-2 for a narrower Shared dispatch distinction. |

## Changed-range analysis

The range `988fc1f709066a4ac6e4e6bf7ca69ee6b528815c..791303e77dc3b22b19c8531a7b58be858f54a89c` modifies only the design. The patch adds a public refusal table and check order, common numbering, a Reference DAG scope boundary, distinct durable versus readable outcomes, replay dependency detail, floor-adjusted history projections, explicit public absence, and provider-specific qualification paths.

P2-4 is a new requirements conflict introduced in the number-origin correction. It can be corrected within bootstrap metadata and its fixture without changing the restore architecture. P2-5 is a newly identified public ordering conflict. The deduplication rule was already present, and the revised segment rules make the conflicting sequence explicit. Its correction concerns the order of a convenience result and the clauses defining it. Neither finding is a new architectural root cause.

## 0. Evidence base

The retained review ref, checkpoint parent, blob, and all 31 member heads matched at the start and end. A read-only probe verified the draft SHA-256 and resolved all 69 relative links and their line ranges against the pinned members. The scoped `git diff --check` completed cleanly. The filed prior remediation plan matched its supplied SHA-256 `3e84a7845979fd8059bfe153f3fe4ea274a2657f1d1d960ef43c43f8b68742bf`. I made no writes and ran no runtime tests.

Before opening the draft, I read the pinned workspace instructions, the five provider and object-layer READMEs, the Core C++ `Handle` and history declarations, Core Py `Handle` and package exports, the Core Py catalogue and history API, the public Python reference, transactions and object tutorial pages, and the Shared Python first-use guide. After opening the draft and its scoped diff, I inspected the pinned Engine capture and history walk, bootstrap publication and replay, history selector and index metadata, the Reference envelope and history implementation, public Shared dispatch and history encoding, `ObjectHandle` access, and the path each proposed test harness enters. I used `git show`, `git grep`, `git ls-tree`, explicit-object diffs and `gwz forall -- git rev-parse HEAD`. Source paths and line ranges below refer to these pinned objects.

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

The operator requires an earlier numbered publication’s exact local model and recorded ancestry to become a fresh numbered publication on the same handle. Physical history, current child registry, live overlay inheritance and existing COW pins remain available as specified. The operator also requires selectable backward navigation, physical forward navigation, and behavioral parity across Reference Python and Shared Python, with matching model coverage in native C++ heap Memory. Existing `at` supplies retained reading. Existing transaction mutations and rollback cannot reproduce an arbitrary old local publication and its ancestor coordinates as a new commit.

The native Core and Engine seams support receiver-local copy-on-write replacement. `gyldan::memory::Database` opens the model over heap storage and Shared opens it over files. Reference supports the same outcome directly through its retained immutable envelopes and writer guards. Those existing routes support the design without a new provider, dependency or command family. The reference numbering correction is necessary for source eligibility and first-change parity. Extending the change to public bootstrap touch history is unnecessary for that correction, as P2-4 demonstrates.

The schema and migration exclusions are proposed alpha scope choices. They limit which data can be safely restored without schema-publication or converter semantics, while keeping ordinary data available under stable schema. The Reference-only restriction on direct restore through a branching graph limits admission to the shared topology. Reference continues to expose its existing ordered-parent reads and projects a restoring branch inside a DAG descendant. Shared file durability, crash and rebuild qualification are supported only on that provider. Heap capture/replay is a separate existing route for checking deterministic replay.

The design and review records are the editable deliverables at this gate. The inspected code, APIs and public requirements are reference inputs. The conformance sequences are prospective and provide no runtime parity result.

## 1. Findings

### [P2-4] The numbering correction adds bootstrap property history that Engine expressly omits

**Location and invariant.** Draft lines 143–148 attribute built-in property history to 1, and the number-origin matrix requires parity for bootstrap metadata. ENG-122 expressly excludes the change that made the built-in concepts from selected property history. Pinned Engine uses empty creation and touch lists for the numbered bootstrap in both its live and replay paths. Reference numbering can align without making those events public.

**Counterexample and impact.** Open a fresh heap Memory or Shared root. Choose a built-in concept and one of the property slots installed at bootstrap. A read at 1 sees the property, while `property_history` on that slot has no current entry, and Python `last_property_change` has no event. Draft lines 145–146 also require that property history be attributed to 1. Implementing this language only in Reference creates a material Python parity difference. Implementing it in Engine as well changes deliberate live, replay and index behavior for an ordinary fresh-root read. [ENG-122](../gyldan-engine/dev-docs/REQUIREMENTS.md#L739-L755), [live bootstrap](../gyldan-engine/include/gyldan/engine/database.h#L3261-L3274), [replay bootstrap](../gyldan-engine/include/gyldan/engine/database.h#L4413-L4430), [index treatment](../gyldan-engine/include/gyldan/engine/database.h#L154-L159).

**Required correction and closure.** Give Reference a numbered bootstrap at 1 with the same stored built-in membership, slots and creation ordering as native. Match the existing public bootstrap metadata omission. Specify that restore does not publish bootstrap touch events retroactively. On a fresh root, compare built-in lookup and creation ordering and separately compare bootstrap creation/touch metadata and `last_property_change` for a known built-in slot. Repeat the no-event assertion after native captured replay. Keep the store-only trace that makes `restore(1, 2)` succeed at 3.

### [P2-5] Latest-occurrence deduplication can reverse two changes in the same layer

**Location and invariant.** Draft lines 359–373 specify the two restore history segments. Lines 443–448 keep the latest visible occurrence and reverse the resulting unique newest-first list. CORE-36 and ENG-122 both require changes from a single layer to appear in ascending order in `changes_touching`. Reversing the deduplicated list fails that guarantee when a restore traversal expands its ancestor suffix.

**Counterexample and impact.** At `R2`, create X with `X.p = a`. Let `O3` and `O4` capture `R2` without overriding `p`. Changes `R3` and `R4` write `b` and `c`, respectively. Let `O5` capture `R4` while touching an unrelated slot, then restore `O3` as `O6/R2`. From the live receiver, open the retained explicit `Version(O6/R3)`. This satisfies the public explicit version shape and the two coordinates exist. For `X.p`, the after segment walks `R3 → R2` and emits `R3`. The restore boundary compares `O6/R2` with `O5/R4` and emits `O6`. The before segment later emits `R4`, then the earlier visibility of `R3`. In the newest-first list the relevant subsequence is `R3, O6, R4, R3`. Keeping the first `R3` and reversing puts `R4` ahead of `R3` in an ostensibly oldest-first result. This is observable on the native Core convenience path. Python selected-layer history sorts its own numbered events separately, so that test cannot catch the native contradiction. [Core history order](../gyldan-core/dev-docs/REQUIREMENTS.md#L378-L404), [Engine history order](../gyldan-engine/dev-docs/REQUIREMENTS.md#L739-L753), [explicit version resolution](../gyldan-engine/include/gyldan/engine/database.h#L275-L294).

**Required correction and closure.** State which ordering guarantee controls the deduplicated coordinate list when ancestor visibility repeats. Preserve the existing same-layer ascending contract with an explicit deterministic reconciliation rule, or explicitly justify and identify the CORE-36 and ENG-122 clauses the restore design amends if recorded visibility takes priority. Keep the owned item cursor’s actual occurrence order independently defined. Add the `O6/R3` example to native Memory qualification and assert the cursor sequence, the single occurrence of `R3` in the convenience list, and the exact intended placement of `R3` and `R4`.

### [P3-2] The Shared scripting fixture leaves raw native dispatch coverage ambiguous

**Location and invariant.** Draft lines 56–58 and 123–128 cover both Shared dispatch paths, while lines 505–508 say to invoke the scripting dispatch separately. The normal Shared session returns `CoreHandle`. Its inherited `previous_change()` and `versions()` use `CoreHandle._call`, which routes `"previous"` to `core_call`. `CoreHandle` also overrides `at`. Calling the scripting conveniences on the normal returned handle exercises the inherited public surface and the Core dispatch. That fixture does not reach the raw `NativeHandle._call` route to `model_call`.

**Impact, correction and closure.** A test passing through the public scripting methods can legitimately establish their observed behavior. It cannot establish that `native/model_bridge.h` applies the same new argument and exception mappings if that route is also changed. Document the actual route and, if the design keeps the raw model bridge in scope, name its separate bridge-level fixture and the mapping assertions it makes. The ordinary public example should obtain the session-returned handle and avoid constructing a capsule. [Shared session return type](../gyldan-shared-py/src/gyldan_shared/provider.py#L157-L168), [scripting helpers](../gyldan-shared-py/src/gyldan_shared/model.py#L9-L44), [dispatch override](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L187-L207), [raw native dispatch](../gyldan-shared-py/native/model_bridge.h#L368-L399).

## 2. Invariant analysis

- **Exact local state and single-receiver publication.** A source tombstone is copied, and a row absent from the source is erased to resume ordinary inheritance. This gives different outcomes even when effective values happened to match at the initial head. A reappearing record keeps its original identity and creation order. The current unit’s allocator, child ordinal and registry survive. A child adoption at head 5 becomes the physical publication predecessor, while the numbered 5 still supplies the historical pre-restore comparison. Native row namespaces and Reference immutable envelopes can represent these distinctions.
- **Ancestry and navigation.** The canonical example sets historical `O6/R2` and live `O6/R4`. A normal subsequent write captures the parents actually read. COW and previously fixed views retain their pins. Physical `6→5`, logical `6→2`, ordinary logical `7→6`, nested logical `8→2`, and physical forward `2→3` and `5→6` all follow the stated rules. Integer `at(5)` from fixed historical `O6/R2` opens `O5/R3`. Passing that same coordinate as an explicit `Version` remains subject to the fixed reader’s component-wise limits.
- **Descendant visibility.** For `D1/O6/R3` with descendant floor `O5/R3` and no slot overrides, both descendant projections see `R3` at the boundary. Receiver history can still attribute `R2` versus `R3` to `O6`. A restored local difference that survives the descendant’s overrides remains an event. Reference’s DAG clause retains coordinates needed by an independent branch and uses the selected layer’s own projection for Python selected-layer history.
- **Admission and outcomes.** An earlier source still appends when its local rows already match. Two calls carrying the same expected head cannot append twice once the writer repairs any unresolved publication and rechecks the number. Native heap and Shared share Engine semantics. Reference publishes the new immutable envelope and outcome together. Shared can have a confirmed durable journal outcome and an unreadable new model checkpoint while installation remains unresolved. Inspection of the next number after a lost reply and attempt identity can establish what happened at that number while caller identity remains unresolved.
- **Index and watch behavior.** A coalesced watch from `O5/R4` to `O7/R4` has equal parent coordinates at its endpoints. The required interval scan still sees `O6` and triggers full evaluation at the exact target. This covers a bare membership removal that can evade an incremental scan based on changed properties and original creations. Reference uses direct reads and Core Py graph advancement. Shared must exercise native advancement, and Engine’s warm index must fall back at the restore boundary. The matrix assigns these observations to the appropriate capabilities.

## Surface

The cold public APIs place transaction writes, version reads and fixed views on the handle. C++ already names `previous_transaction`, `next_transaction` and `at`. Core Py’s `previous(instance_id, layer_uuid=...)` names a historical instance touch. Keeping that verb and adding typed transaction traversal makes both discoverable. `TransactionNavigation.PHYSICAL` is the default. Forward traversal and Shared scripting `versions()` are physical. The proposed surface fits the existing handle lifecycle without a new CLI command.

A first user opens `gyldan::memory::Database` and gets a `core::Handle`, gets a Reference handle from `MemoryStorage` or `MemoryCatalog`, or gets a Shared `CoreHandle` from `Catalog.open(...).get_handle(...)`. Python applications can wrap either returned Core handle with `ObjectHandle`. On the idle live receiver, `restore(3, 5)` returns the receiver’s layer-qualified change 6 and attempt identity. `restore_info(6)` provides source ancestry, logical predecessor and attempt. `previous_transaction(6)` gives 5. Passing the logical mode gives 2. `next_transaction(5)` gives 6. A Python caller passes the resulting `.change_number` to `at` and receives a fixed historical view. The Shared scripting `previous_change()` still returns the physical integer predecessor, and `last_commit` remains the explicit transaction acknowledgment.

To recover the model at 5 after a successful restore, a caller with a live receiver and eligible retained source can call `restore(5, 6)`. It appends 7 and records 5’s ancestors. Pending transaction rollback retains its existing lifecycle. A Shared uncertain-outcome exception supplies the attempt identity for the storage outcome query. The revised absence type and refusal mapping now give the same Python control flow on both providers. P2-4 affects bootstrap observation in this first-use path, and P2-5 affects the native multi-layer history convenience result after the user opens a retained mixed version.

## 3. Risks and next action

Make one scoped design correction for the two blocking findings and retrace the explicit bootstrap and mixed-version examples on a new sealed checkpoint. Clarify the public scripting fixture’s dispatch in the same revision if the raw bridge remains in scope. The resulting verdict covers the design and its specified qualification paths. Runtime qualification belongs to implementation.