# MIGRATION_CONTRACT — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/MIGRATION_CONTRACT.md`, Phase 0 draft at workspace commit `31841b8efc2e05fa0a1faa44e41df4225c1b3389`.  
**Target:** `main` for alpha.  
**Date:** 25 November 2026.  
**Axis:** Consistency and public API Surface. Independent, adversarial, and read-only. The parallel axis did not inform this report.

**Verdict: NO-GO** — eight P2 findings block the freeze. Two P3 findings concern onboarding and the converter example. I pre-commit to GO on a revision that resolves P2-1 through P2-8 as specified.

## 0. Evidence base

`git rev-parse HEAD`, `gwz status`, and `gwz forall -- git rev-parse HEAD` returned the same clean `main` baseline at the beginning and end. The reviewed document and its controlling plan and status were read with `git show 31841b8:<path>`. The Python declarations and converter example were walked through before comparison with the plan and existing APIs.

| Repository | Verified HEAD |
| --- | --- |
| Workspace | `31841b8efc2e05fa0a1faa44e41df4225c1b3389` |
| `gyldan-core` | `0d134391ac8f62cebfa414265cf1f09c63831c2e` |
| `gyldan-engine` | `848acfb7922505f194eddffc9ed56b5a354e2db1` |
| `gyldan-core-py` | `1d21acef1d4d5713197ffbfd575958b35e799e3a` |
| `gyldan-python` | `fff5637ae41d1a43f64ffd57c247e41bfbc0fb83` |
| `gyldan-test-py` | `06661aa44af913e5b0596c88d04aa60ac47ed324` |
| `gyldan-memory` | `494eef36e6817aaf2e094ccb2b64d3b7cb2654e0` |
| `gyldan-shared` | `6a54f4e454c1e0b3c655d4093420aea85a85ea8e` |
| `gyldan-shared-py` | `2bbba89b6c8b73c5f2d10012fdc3e4598e1c0f85` |
| `gyldan` | `572a862a408fecc6d9dc3f708e0c76089a5c5eef` |

- Read the contract §§1–8, plan requirements, approved API, authoring cases, overlays, merge, recovery and acceptance matrix, and the implementation status at lines 1–35.
- Inspected committed Core requirements around `CORE-42`, `CORE-83`, `CORE-96`, `CORE-131`, `CORE-146` and `CORE-149`; Core `handle.h`, `cursor.h`, `definition.h`, `errors.h` and `graph.h`; Engine `query.h`, `schema.h`, `transaction.h` and `database.h`; Engine requirements `ENG-51`–`ENG-57` and migration deferral; Core Py interfaces, values and `PYC-42`; Python `objects.py`, `generation.py`, `README.md` and migration/object requirements; and the Shared writer authority and Shared Python GIL entry points.
- A read-only Python `uuid.uuid5` calculation reproduced all four specified concept UUIDs and the `concept.migration_head` UUID from the stated namespace and names. Findings below are document and source traces. Runtime implementation gates remain pending and no builds ran.

## Problem, requirement provenance, and scope

The operator authorized implementation of application schema evolution within an existing concept, preserving record UUIDs, concept identity and committed history. The approved workflow prepares and assesses without a writer, stages against the caller's explicit transaction, and publishes the exact old/new definitions and stored Python converter with the schema. The live path must update existing aliases, honor commit and rollback, preserve fixed history, and resolve every adoption or merge against its receiving parent. The delegated order is read-only preflight, live conversion, guarded publication, bulk conversion and then adoption/merge.

The observed problem is that the current Engine leaves existing-instance migration checks and evaluation as later work (`gyldan-engine/dev-docs/REQUIREMENTS.md` lines 315–323 and 1092–1099). The Python object layer currently reports `definition_changed` after a generation mismatch and caches objects by record UUID and class signature (`gyldan-python/src/gyldan/objects.py` lines 106–117 and 326–348). Those behaviors explain why the authorized work needs provider-level conversion and live-object integration. Existing captured views and schema readers support a localized detached scan. The Engine merge reservation, Shared `WriterBusy` translation and existing native CPython GIL bridge give grounded routes to qualify publication and execution. Cross-process exclusion, real callbacks and recovery are necessary implementation proofs. The inspected sources establish extension points for those proofs.

The authorized implementation members are Core, Engine, Core Py, Python, Test Py, Memory, Shared, Shared Py and user documentation in `gyldan`, within the plan's responsibilities. Client applications, lower storage and journal libraries, Validator, Query and similar dependencies remain reference-only. No change to those dependencies has been shown necessary. Existing limitations on value-only validation and native single-parent topology are documented boundaries. Separate concept/type migrations, earlier alpha compatibility and durable multi-handle cutover remain outside this assignment.

## 1. Findings

### [P2-1] The provider stage operation cannot identify the supplied transaction attempt

**Location.** Contract lines 404–414, 459–469, 538–561 and 697–704. Plan lines 153–164 and 829–836.

**Invariant and counterexample.** The approved staging operation takes the caller's active transaction. The plan carries that ownership contract through the facade and provider. The facade declares `stage_schema_change(transaction, prepared, token)`. The proposed C++ and Core Py provider operations take only the prepared change and assessment. Consider caller attempt T1 on the publishing endpoint at committed base V. Roll back T1 without changing V, begin T2 on the same endpoint, and dispatch a saved staging request intended for T1. The provider receives identical inputs for that stale request and a request deliberately made against T2. Base equality gives no attempt identity. The prepared change likewise needs an issuer check that distinguishes independent runtimes with equal persistent UUIDs and Versions, consistent with `gyldan-core/include/gyldan/core/cursor.h` lines 12–27.

**Correction and closure.** Bind the prepared change to the issuing runtime and publishing endpoint. Pass the expected attempt identity, or an equivalent bound transaction capability, to provider staging and validate it when admitting the batch. Preserve the existing transaction model. Test an ended T1 replaced by T2 at the same base, a different endpoint and a valid T2 request. The first two must leave the pending schema and metadata empty. The valid request must stage privately and remain subject to caller rollback.

### [P2-2] A compatible definition edit can strand an existing migration chain

**Location.** Contract lines 128–150, 549–553 and 690–695. Plan lines 395–421 and 528–533. Existing definition route in `gyldan-python/src/gyldan/objects.py` lines 277–307.

**Invariant and counterexample.** The approved examples allow a default-only `handle.define()` change after publishing a split. Publish the exact A→B split with lazy materialization and leave one A record untouched. Add a defaulted field through the ordinary definition API, creating current graph C. The recorded exact path ends at B. The contract requires the path to stay connected and defines an identity `Migration` with a successful assessment digest, while the ordinary definition example has neither an assessment nor a staging call. Looking up the A record under C leaves no specified way to finish the exact path. Treating C as a fresh materialization epoch for all records also violates the no-marker, no-record-revision expectation for the default-only edit.

**Correction and closure.** Specify the compatible continuation and how the provider proves it on an ordinary definition commit. The design can retain the latest migration epoch and apply a proven compatible schema tail, or define an equivalent metadata representation consistent with ordinary compatible edits. Qualify an unconverted A record and an already materialized B record after the C edit and after reopen. The first must use the stored split exactly once and expose the C default. The second must expose the default without a new record revision or marker. A fixed B view must retain its schema.

### [P2-3] Overlay ownership can hide a legitimate later parent edit

**Location.** Contract lines 176–205 and 681–687. Plan lines 546–562.

**Invariant and counterexample.** With matching source bindings and no local override, the plan keeps a derived output inherited so later target-epoch parent writes remain visible. The contract requires both matching source bindings and a result that “match[es] the parent” but leaves the comparison epoch unspecified. Start with the same effective old name on Main and an overlay. Convert on Main, then explicitly edit the new `full_name` before that parent transaction commits. The marker's `writes_digest` represents the final owned patch, including the user's edit. On its first read, the overlay callback derives the original name. Comparing it with the current parent value classifies the output as local and hides the user's committed parent edit. The stored final patch digest cannot recover a separate pre-edit comparison value.

**Correction and closure.** Define inheritance in terms of the applicable transition, effective source binding and output ownership, with clear rules for a parent result that has already become authoritative target-epoch data. An ordinary parent target edit must leave a matching inherited output inherited. Test the parent conversion and target edit in the same commit, followed by the overlay's first conversion, commit and reopen. The overlay with matching inputs must follow the parent. A sibling with a relevant local source override must retain its own derived result.

### [P2-4] A captured cursor has no rule for attaching after an intervening write

**Location.** Contract lines 423–432, 599–605 and 615–649. Plan lines 247–255 and 612–618.

**Invariant and counterexample.** Matching must use the captured pending revision, while writes and markers must preserve the live transaction's newer target edits. With a committed target schema and an old record R, open a cursor filtering on derived `score == 1` but pause before it evaluates R. Set R's target `score` to `2`. Under §6 this first materializes R and then applies the edit in the same transaction. Resume the cursor. Its older capture still requires the derived score `1`. Evaluating against the latest application value changes membership. Applying its older complete patch to the live transaction can overwrite `2` or duplicate the marker. The stated refusal for an ended owning transaction does not cover this case because the owning attempt is still active.

**Correction and closure.** Specify how a capture can reuse a matching materialization or serve its detached captured result while attachment checks the live attempt, target epoch and dependencies. Define the refusal when the old capture's patch cannot attach safely and has no eligible materialization to reuse. Test cursor membership from before the edit, the still-current value `2`, one marker and commit of `2`. Add a variation in which an intervening edit changes another record read by the converter, to exercise stale dependency handling.

### [P2-5] Tracked lenses can skip conversion after schema-only publication

**Location.** Contract lines 615–649 and gates G4/G5 at lines 749–758. Plan lines 634–640. `gyldan-core/include/gyldan/core/graph.h` lines 132–148, 253–292, 631–651 and 882–905.

**Invariant and counterexample.** The plan requires an advanced tracked lens to agree with fresh evaluation when a lazy schema publication changes virtual membership or projected fields without touching those record slots. Existing `graph::advance` can return the entire prior result and an empty delta before invoking a reader. For example, track a reference-only lens following R's `next` from A. Publish a converter that changes the logical `next` to B under the same storage name, with no physical write to R in the publication. The outward node's recorded read is `(R, next)`. The publication touches schema/metadata records. Installing a migration-aware reader leaves the existing no-intersection shortcut free to return A without consulting it.

**Correction and closure.** Add the plan's transition/schema invalidation rule to the captured graph contract and G5. Coarse reevaluation of affected selections is sufficient. Qualify `advance` against fresh evaluation across a publication with no materialized record writes. Check the returned delta and membership for an outward reference, and include the unchanged COW capture as a control.

### [P2-6] The frozen assessment API cannot render the approved report as specified

**Location.** Contract lines 372–398 and 439–469, 541–556. Plan lines 289–306 and 369–385, 440–464.

**Invariant and counterexample.** The approved split caller consumes `report.complete`, `report.blocking_count` and `report.token`. The facade signature returns `MigrationAssessment`, whose enumerated provider accessors include completion, eligibility and per-outcome counts but no blocking count or token accessor. There is no distinct facade report declaration. A run of the retained-validator example needs a `repair_required` row to leave `blocking_count` at zero. A repair finding under `require_repair` needs to count as blocking. Outcome counts alone cannot distinguish them, and the default facade call collects a summary instead of retaining rows. The frozen row omits the database UUID, display label and step identification requested by the plan. The accessor prose also names “those three digests” after listing two on `PreparedMigration`.

**Correction and closure.** Declare which type owns the user-facing report fields and the provider-owned staging token. Specify a typed aggregate blocking count and scan completion/eligibility semantics, the required row context, and the return convention for a streaming callback. Correct the accessor list. Type-check and run the split and validator examples against the public declarations. Check unchanged pass, eligible retained failure, blocking repair and callback cancellation, with no stageable token on an incomplete scan.

### [P2-7] The persisted canonical encoding permits different hashes for the same data

**Location.** Contract lines 207–248 and 393–395. Plan lines 126–143, 301–306 and 822–827.

**Invariant and counterexample.** A frozen canonical encoding must assign one byte sequence to each accepted value and graph. For a tagged text value containing a slash, `["text","a/b"]` and `["text","a\/b"]` both satisfy the stated UTF-8, compactness, ordering and numeric rules. Their bytes, and thus their hashes, differ. The rules also allow multiple encodings for common escaped control characters. Generic ordering by UUID or Core key order does not specify a total sort and duplicate policy for read evidence spanning several handles, records, definitions, properties and kinds. Independent native and reference encoders could produce different digests while following the text.

**Correction and closure.** Specify a deterministic JSON escaping profile and a total ordering and duplicate policy for each digest-bearing collection. Name an existing suitable codec or use a confined implementation in the authorized members. Provide golden bytes and digests for slash, quote, control and non-ASCII text and for unordered read sets, with a signed-zero/tagged-key control. Verify native and reference implementations agree on the same fixtures.

### [P2-8] Converter helper names collide with supported application fields

**Location.** Contract lines 476–515. `gyldan-python/src/gyldan/generation.py` lines 15–31 and 63–75. Plan lines 178–196.

**Invariant and counterexample.** The converter should see supported fields through the actual captured classes, while the same declared proxy must expose raw helper methods. An otherwise valid existing concept can have `get`, `schema`, `keys` or `uuid` as a Python field because the current generator does not reserve those names. With an old string property `get`, the draft requires `old.get` to provide the generated string and `old.get("get")` to be the raw accessor. Privileging the helper breaks generated access. Privileging the descriptor removes the raw operation. A materialized new record faces the same collision on `set` or `remove`.

**Correction and closure.** Use a collision-free namespace or separate view for raw operations and identity metadata, or define an equally capable dispatch rule that preserves existing supported schema names. Qualify a stored converter using application fields named `get` and `uuid`, plus tagged raw access and stable record identity in the same invocation.

### [P3-1] The converter example declares a different entry point

**Location.** Contract lines 491–493 and 522–526. Plan lines 345–353.

The Phase 0 Python example defines `PersonNames.migrate`, but execution and the plan use `migrator`. A caller copying the class gets a load or invocation refusal before conversion. Specify the exact expression used by the loader, including whether it calls a method on the constructed instance. Make the example execute through that loader as written.

### [P3-2] The first Python workflow omits runner and vocabulary setup

**Location.** Contract lines 416–422, 538–565 and 569–587. Plan lines 321–326 and 364–385. Existing construction in `gyldan-python/README.md` lines 7–24.

The walkthrough can infer that `install(handle)` belongs in `with handle.transaction()`, but the examples start at preparation. No Python public sequence says whether construction or installation supplies the interpreter runner, how the first publishing handle gets one, or what must be set after reopen. The provider setter alone also refuses during an active transaction, so setup guessed inside the installation context can fail. Document a complete fresh-handle and reopen workflow, including automatic or explicit runner setup, and the default for an omitted validator policy in the split proposal. The examples can then use a public `ObjectHandle` without reaching into its backend.

## 2. Invariant analysis

- **Storage and identity.** The old and new snapshots, same record/concept UUIDs, committed-history preservation, ordinary atomic journal batch and replay without rerunning already materialized Python agree with the approved outcome. The five fixed UUIDs derive correctly. Exact-byte interoperability and compatible-tail traversal remain open under P2-7 and P2-2.
- **Transaction lifecycle.** An up-to-date read avoids a transaction. An outer migrated read may begin one, an explicit context can adopt it, and commit or rollback ends the grouped state. Callback candidate failure and existing I/O failure protocols can coexist. The focused qualification should exercise both callback refusal, which preserves unrelated pending work, and a staging I/O failure covered by `CORE-149`, which discards the failed transaction's whole pending state and latches the end notification.
- **Shared reads.** The narrow exception to starting committed class metadata is consistent with the approved A/B live-reference case. Core and Core Py requirements must carry the staged exception during implementation. The lens proof should also exercise failures through outward reference traversal or projection. The current `graph::Evaluation::value` catches generic `ValueError` at `graph.h` lines 399–413. A migration refusal classified as a value failure must reach the caller through that seam.
- **Overlay and merge scope.** The per-hop rules are incorporated by reference to specific controlling plan clauses. They preserve direct-parent placement, recheck each receiving schema and permit atomic refusal for unavailable reverse or divergent paths. The plan deliberately leaves exact merge selection spelling to implementation. The inherited-output case in P2-3 is a distinct ordinary read obligation. No amendment to the normal merge selection scope, native handle ancestry model or atomic publication unit is needed.

### Surface

The public placement under `gyldan.migrations` fits the existing Python package, and `handle.transaction()` is discoverable from user documentation. The `prepare`, `check` and `stage` names describe distinct actions. A paper first-day walkthrough reached the following outcomes:

| Step | Result |
| --- | --- |
| Create an `ObjectHandle` and install the vocabulary | The existing transaction context and proposed `install(handle)` give a clear write boundary. Runner configuration and its timing are missing from the first-use and reopen flow, as recorded in P3-2. |
| Define a stored class, prepare the change and check it | The split example supplies source and class name. The contract example uses a conflicting method name, and the typed report and default configuration are incomplete. See P2-6, P3-1 and P3-2. |
| Stage once and undo during the caller transaction | `with handle.transaction() as transaction` provides the supplied handle at the facade. Normal exit commits and exceptional exit rolls back. The provider needs the same attempt binding under P2-1. |
| Read a migrated object and end the implicit transaction | The proposed `in_transaction()`, `commit()` and `rollback()` are aligned with the existing vocabulary. Explicit context adoption and rollback cover the accidental-pending-read case. Fixed views remain separate and read-only. |
| Reverse a committed edit | Ordinary commit leaves durable history. A committed schema reversal requires a new supported transition and its own check/stage sequence. The walkthrough needs to state that lifecycle distinction alongside rollback. An uninstall that deletes transition history is unnecessary. |

## 3. Risks and next action

Revise the Phase 0 draft against P2-1 through P2-8 on `main` for alpha, then re-review the corrected committed document. Keep the provider, rollback, reopen, replay and cross-process acceptance work in their assigned implementation gates. The contract fixes should make the expected tests and their success conditions explicit.
