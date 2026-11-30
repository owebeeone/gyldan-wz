# Migration implementation plan

This plan targets `main` for alpha and was updated on 25 November 2026.
The Phase 0 review accepted the [migration contract](MIGRATION_CONTRACT.md).
The [implementation status](IMPLEMENTATION_STATUS.md) tracks the accepted
phases, the guarded-publication candidate under review, and the work that
follows it.

**Alpha support scope.** Converter inputs are limited to the record being
migrated for the supported guarantee. Cross-record reads are a known
unsupported behavior, including where the callback exposes a lookup.
The operator accepted this limitation as-is and added no gate for it.
[Phase 2 operator acceptance](IMPLEMENTATION_STATUS.md#phase-2-operator-acceptance)

## Deliverable and authorization boundary

The original planning assignment delivered this plan and used member
repositories as references. A subsequent implementation assignment on `main`
for alpha authorizes the member work described below, subject to the phase
gates. The implementation boundary is application schema evolution within an existing
concept: adding, splitting and removing fields, and tightening value validators,
while preserving instance UUIDs and committed history. Changing an instance's
concept/type is deferred. This is application data evolution, not compatibility
with older alpha software. Do not add legacy software readers, release-format
migrations, shims or compatibility modes.

The first complete implementation consists of pinned-view assessment, guarded
publication on one receiving handle, consistent Python conversion on object access,
transaction-owned converted state, and safe COW local migration and merge
checks. It does not promise simultaneous persisted conversion of several
handles. Bulk repair scheduling and a durable multi-handle publication protocol
are separate future work.

## Requirements, proposals and existing evidence

The requested behavior in this table is required. Python execution, a separate
`Migration` record and the three-step Python API are user-approved choices.
Exact proposal and report types, metadata layout, admission algorithm and
runner interfaces remain implementation decisions.
Migrated reads stage conversions that persist on commit even without an explicit
application edit. An ordinary up-to-date read starts no transaction. A read
requiring migration reuses the current transaction or the outer read integration
begins a migration transaction; it does not commit separately per read.

| Required behavior | Maintained requirement or task authority |
| --- | --- |
| Preserve instance UUIDs, record before/after definitions and a conversion between them; compose conversion chains | [Python PY-30–PY-33](../gyldan-python/dev-docs/REQUIREMENTS.md#migrations); task scope preserves concept identity |
| Assess existing data without modifying it; allow compatible changes without a converter | Python PY-34–PY-35; [Engine ENG-51–ENG-52](../gyldan-engine/dev-docs/REQUIREMENTS.md#checks) |
| Never overwrite committed history; stored conversion is a new change | Python PY-101; [Engine ENG-40 and migration deferral](../gyldan-engine/dev-docs/REQUIREMENTS.md) |
| Converter code uses its supplied transaction and never opens, commits or rolls it back; failure leaves none of a run applied | Python PY-102 and its migration acceptance cases; the explicit user decision permits outer read integration to begin a needed migration transaction |
| Store the Python migration script/class in a separate `Migration` record linked to the new schema and its exact schema transition; pass old objects through that class | Explicit user decision; Python PY-30–PY-31 and Engine ENG-52 provide the storage/evaluator basis |
| Conversion state belongs to the current transaction, persists with its commit even if application code only read objects, and is discarded by rollback; never commit separately per read | Explicit user decision; Python PY-102 applies to converter code, not the outer integration beginning a needed migration transaction |
| Ordinary up-to-date reads start no transaction; migrated reads reuse an active transaction or begin one when none exists, without escalating truly read-only permissions | Explicit user decision; implicit transaction ownership/lifetime and errors need a precise technical contract |
| Open migration input through the old concept/schema version and output through the new version; do not construct old records with a current class that expects new fields | Explicit user decision; record UUID/concept identity and original historical views remain unchanged |
| Use two distinct objects: immutable old record and staged new record. Copy compatible unchanged fields first, then Python `migrator(old, new)` fills/transforms target values; validate and stage the result | Explicit user decision; the objects share logical record/concept UUIDs but are not aliases and do not share mutable state |
| Resolve effective overlay data/schema, local overrides, child-only instances/subclasses, COW local migrations and per-hop merge | Task requirements and operator decisions; [Core CORE-20–CORE-23, CORE-100–CORE-109, CORE-130–CORE-138](../gyldan-core/dev-docs/REQUIREMENTS.md) |
| Pin committed views; report handle/instance/property, unchanged invalid values, conversion failures and incomplete scans; bind scan to versions, proposal and topology | Task requirements; Python PY-34 supplies the read-only assessment basis |
| Prepare and check before opening a writer. Pass the active caller transaction explicitly to staging, with the prepared change and its assessment token. The caller owns commit and rollback. | User-approved [schema-change API](#approved-schema-change-api) |
| Keep older invalid values readable after a validator tightening while rejecting new invalid writes | Task requirements; Engine ENG-57 already preserves untouched values; Core CORE-96 preserves stored reads after definition changes |
| Make direct reads, queries, generated objects and lenses agree; keep fixed historical views unchanged | Task requirements; Core CORE-42, CORE-122, CORE-146; Python PY-81 and PY-101 |
| Make the converted record the current value in its effective view. Existing live references see the converted fields and values through the same object and record ID. | User correction recorded in [Objects held across a schema change](#objects-held-across-a-schema-change) |
| Guard stale inputs, concurrent writes, new/closed handles and conflicting conversions; publish only one handle durably at a time initially | Task requirements; Engine's current publication unit is one handle |

Before implementing, reconcile the maintained future requirements with two
explicit task constraints: validator-only tightening can retain readable invalid
values, and publication is one durable handle commit. PY-32's blanket wording
must be read with PY-35's compatible-change exception. ENG-56 currently leaves
`required` and defaults to the upper layer; migration assessment must check
their effective meaning without silently introducing global engine-wide
required-field enforcement. Record these narrow contract updates with their
provenance in phase 0. Clarify PY-102 narrowly: the converter class cannot manage
transaction lifecycle; the outer read integration may begin a migration
transaction when needed, as explicitly requested.

Existing supported routes were checked in source; none of the following is a
claim that migration support already exists:

| Current capability | Verified extension point and implication |
| --- | --- |
| Fixed complete ancestry versions, committed/pending snapshots, effective property lookup, subclass listing | [Core HandleProvider](../gyldan-core/include/gyldan/core/handle.h), [Engine ModelView](../gyldan-engine/include/gyldan/engine/model_view.h), [Core Py interfaces](../gyldan-core-py/src/gyldan_core/interfaces.py). Reuse these for scans; a long write transaction is unnecessary. |
| Schema is ordinary model data; schema validation accepts a Reader protocol | [Engine schema](../gyldan-engine/include/gyldan/engine/schema.h), ENG-106. Build a candidate schema reader; avoid a second independent schema database. |
| Property validators check rules/types/defaults and assignment values; field references are refused | `schema::detail::prepare_validator` rejects nonempty `Rule::fields()`. [Validator Rule](../gyldan-validator/include/gyldan/validator/validator.h) has broader expression support, but that does not make cross-field engine validation available. |
| Transactions stage logical changes and validate their final effective writes | [Engine Transaction::prepare](../gyldan-engine/include/gyldan/engine/transaction.h). Extend one atomic batch path for conversions rather than sequence public setters through temporarily incompatible definitions. |
| Queries scan through a Reader's `try_get` and `keys`; graph/lens operations use captured Core reads | [Engine query](../gyldan-engine/include/gyldan/engine/query.h), [Core graph](../gyldan-core/include/gyldan/core/graph.h). Insert a shared migration-aware reader below matching/projection, not only in Python object access. |
| Commit durably journals and installs one unit; merge reserves private source/destination writers in UUID order | [Engine BasicDatabase](../gyldan-engine/include/gyldan/engine/database.h), `Session::commit`, `merge_unit`, `begin_writer`. Reuse writer reservations for guarded publication; ordinary commit is not a multi-handle commit protocol. |
| Child creation reserves its parent writer; close reserves the affected writer; Shared supplies unit authority | `Session::child` and `close_unit`; [Shared authority](../gyldan-shared/include/gyldan/shared/authority.h), [NativeFactory](../gyldan-shared/include/gyldan/shared/native_factory.h). Test reservations across processes before proposing any new lock infrastructure. An in-process metadata mutex alone is insufficient. |
| Generated classes are keyed by definition shape; providers carry explicit query/class-schema metadata | [Python ObjectHandle](../gyldan-python/src/gyldan/objects.py), [Core Py PYC-42–PYC-44](../gyldan-core-py/dev-docs/REQUIREMENTS.md). An in-memory CPython 3.13 probe switched an actual generated object between source and target classes with changed inherited fields. An existing reference saw the target properties and returned to the source properties after reversal. This proves layout feasibility for that case. State handoff, descriptor dispatch and transaction integration still need qualification. |
| Shared Python already hosts native operations inside a CPython extension, but has no verified migration callback path | [Shared Python CMake](../gyldan-shared-py/CMakeLists.txt), [native module](../gyldan-shared-py/native/module.cpp), including `ReleasedGil`. An existing Python host is a feasible bridge route; callback lifetime, GIL/reentrancy and converted predicate execution still require proof. |

## Proposed ownership and repository boundary

These are the implementation responsibilities. Phase 0 review uses the
members as references. Update each changed member's requirements, callers,
tests and documentation together; do not expand into general storage refactors.

| Member | Proposed responsibility |
| --- | --- |
| `gyldan-core` | Language-neutral transition identities, scan/publication tokens, evaluator contract and named errors; shared native conformance cases; historical and read-capture semantics. |
| `gyldan-engine` | Candidate schema reader, effective-view scanning, ordered Python-runner invocation, migration-aware reads, atomic staged batches, exact publication guards, migration metadata validation/replay and COW local-migration and merge checks. No mandatory embedded Python runtime in Engine. |
| `gyldan-core-py` | Matching public provider contracts and typed report values; evaluator bridge; shared Python conformance cases. No provider-private introspection. |
| `gyldan-python` | `gyldan.migrations` Python class/script authoring and runner, check/run facade and generated-object behavior; invoke provider assessment and conversion without owning storage locks. |
| `gyldan-test-py` | Independent reference behavior for the same supported single-parent migration cases and failure cases. Do not broaden native inheritance to match reference-provider multiple parents. Explicitly refuse migration publication for unsupported topology initially. |
| `gyldan-memory` | Supply the evaluator/admission binding and run common Engine/Core cases. Keep schema/conversion logic in Engine. |
| `gyldan-shared` | Bind existing unit authority to reservations; durable reopen, replay and commit-outcome qualification; retain source-version readability. No new file/lock protocol is assumed. |
| `gyldan-shared-py` | Expose provider contracts and evaluator lifecycle; installed-wheel tests through the same native path, including query/lens parity. |
| `gyldan` | User-facing migration documentation and executable examples after behavior is implemented. |

`gyldan-validator`, `gyldan-query`, journal/catalog/files, mapped storage,
generations, store and other lower libraries remain reference-only dependencies
in this proposed first scope. Existing value rules, scan query evaluation and
ordinary logical set/remove/create records are the intended route. A concrete
failed feasibility case, its impact and a separately authorized scope change are
required before editing them. Application repositories remain reference-only.

## Proposed transition model and minimal contracts

A `Migration` record is ordinary Gyldan data on the handle that publishes the
schema change. The new schema points to it. It identifies the exact source and
target concept versions. When a converter is needed, the record stores the
Python source text itself and the name of the class to run. Preflight checks
that source, the publishing transaction commits it with the new definition,
and later conversions use the saved source for that transition. A
validator-only transition can record the policy and both definitions without a
Python converter. A transaction that converts an individual record stores its
new values and applied marker together in the handle doing the conversion.
Journal replay restores the recorded state directly. Exact metadata fields and
encoding remain implementation decisions.

A descriptor contains:

- Transition UUID, concept UUID, predecessor transition IDs, exact source and
  target schema fingerprints, and the before/after effective definition graph
  needed for interpretation, including inherited definitions and reference
  targets. Property-definition UUIDs identify bindings; names alone do not.
- References on the Migration record to both captured schema/concept versions:
  the old input class/view and the new target class/view, with their exact
  effective definition stamps. The concept UUID stays the same across versions.
  Loading the old object must not ask the current class to read a newly added
  field that was absent in that old definition.
- Exact versioned Python source, class/entry-point identity, source digest,
  dependency identities and runner/runtime identity needed to reproduce its
  execution. Define how imported dependencies are identified before claiming
  source identity alone makes a scan reusable. Ordered steps, input/output
  bindings and actual read sets describe dependencies; they do not replace
  Python execution. A compatible transition still records its source/target.
  Schema fingerprints include validators and defaults.
- Validator-retention policy, assessment identity and the source bindings for
  the publishing handle and affected overlays: exact committed Version, effective schema, applicable
  transition path and conversion input provenance. These bindings are committed
  in the publishing parent, without committing child values or markers.
- Per-instance materialization metadata in the layer that actually converts it:
  transition path/epoch, source binding/input digest and output provenance.
  Creation under the target schema records that fact. Values and marker are
  always written together; an inherited marker alone never certifies a child.

### Approved schema-change API

| Operation | Contract |
| --- | --- |
| `prepare_schema_change(committed_handle, proposal)` | Validate and normalize a detached proposal, capture before/after graphs, build the affected topology and conversion dependency DAG; no database writes. |
| `check_migrations(prepared)` | Pin committed views; stream report rows and return a completion/token summary. No long-lived writer, mutation, transaction start or marker creation. |
| `stage_schema_change(transaction, prepared, token)` | Use the explicitly supplied active transaction on the publishing handle. Reserve and recheck the assessed views, then stage the schema and Migration record together with any materialized values in the same publishing-handle batch. The caller commits or rolls back. Reservations survive until publication or abandonment. Refuse an inactive, wrong-handle or mismatched-base transaction. |

The caller reviews the preflight report before opening the staging transaction.
Staging leaves commit and rollback to the caller. Phase 0 will reconcile this
workflow with the earlier proposed signatures in the Python requirements and
define concrete proposal, report and token types.

Proposed internal operations for the read path and converter:

| Operation | Contract |
| --- | --- |
| outer `read_instance(handle, instance)` integration | If up to date, perform the ordinary read without starting a transaction. If migration is required, reuse the active transaction or begin a migration transaction, then invoke `ensure_migrated`. Never auto-commit an individual read. Exact public API/lifecycle spelling remains design work. |
| `ensure_migrated(transaction, instance)` | Pass the old-view object through its stored Python migration class using the supplied transaction context; atomically stage the converted patch plus applied marker. Repeated access reuses that transaction's converted object. Commit persists it even without explicit application edits; rollback discards it. This inner operation does not open/end a transaction. |
| runner `invoke(migration, old_record, new_record, context)` | Prepare two separate versioned objects, copy eligible unchanged fields, then invoke the Python class's `migrator(old, new)` operation. Collect actual source reads and new-object assignments/removals in the supplied context. Python converter code never opens/commits/rolls back a transaction (PY-102). Assessment uses a detached trial context that cannot write the database. Runner/class registration spelling remains proposed. |

The caller can display or save the returned report. Assessment leaves the
database untouched. The explicit bulk `run_migrations` operation remains
separate from this workflow.

Python is the migration execution language, not an expression/patch-language
substitute. Each invocation constructs two separate record objects: immutable
`old` under the captured old concept/schema/class version, and mutable staged
`new` under the target version. The Migration record references both views.
They share the record UUID and concept UUID but are not aliases: do not mutate
or reclassify `old`, or expose the new object's pending state through it.
The supplied context owns `new` and its typed patch; that patch is the internal
result of Python execution, not a substitute authoring language.

Initialize `new` by copying only compatible unchanged fields visible in the
target definition, matching property-definition identity and the declared
binding, shape and value type. Preserve typed keys, collection entries, explicit
nulls and value/removal semantics. Reference values retain their UUIDs, with
visibility and target-concept compatibility checked in the captured target
view; do not copy source-bound wrapper objects into the new view. Exclude
removed fields and changed/incompatible bindings from automatic copying. The
Python `migrator(old, new)` then initializes/transforms new or changed fields
from the old record. Validate the complete resulting target, required/default
semantics, keyed values and references before attaching its patch and marker.
If the retained-invalid policy permits carrying forward an untouched legacy
value, track it explicitly as retained source state rather than a new invalid
assignment; converted or reassigned values must pass target validation.

Copying establishes the in-memory target baseline; it does not force every
inherited value to become a child-local write. Derive the staged delta and
per-output ownership from the effective source, so compatible inherited fields
keep their overlay behavior. Old fields remain available on immutable `old`
even when absent from `new`. All source reads resolve through the captured old
view and record dependencies; all target writes belong to the supplied context.
A chain consists of independently committed exact schema transitions, each
with its own Migration record. A record can traverse the supported ordered
path in one conversion transaction. Each validated detached target becomes
the next step's immutable old input. The final local patch and ordered receipt
publish together, with history intact. The application record and concept IDs
stay the same throughout. Intermediate results require no durable application
records or revisions.

The same class invocation supports detached preflight and real transaction
access. Propose reporting exceptions with migration/class/step and
handle/instance/property context, discarding the failed candidate patch and
preserving prior unrelated pending work. Settle cancellation, retry, import/
dependency resolution and execution/error policies explicitly; no sandbox,
import ban or general side-effect prohibition is approved by this plan.
Preflight's read-only guarantee concerns database changes. Trial success is
evidence for that invocation and pinned inputs/runtime, not a claim that
arbitrary Python execution is deterministic. Reuse trial output only if bound
to the exact token; rerun outputs must be validated again before attachment.

Topologically sort transition steps. Distinguish `old.field` from a declared
earlier step's output; never infer ordering from incidental iteration order.
Reject cycles, missing producers, ambiguous paths from one schema fingerprint,
unaccounted dependencies and two writers to an output unless the proposal
explicitly orders them. Include dynamically observed reads in the dependency
set; if they cannot be bound to captured inputs, that assessment cannot certify
publication. Capture one immutable input view and execute each class step once
per instance/view context; multiple output fields share that result. Missing runner or
unsupported descriptor version gives an explicit unavailable-conversion error,
not a partially interpreted value.

### Python callback bridge gate

Engine/Core expose an injectable runner rather than requiring every native
library to embed Python. Shared Python's existing native CPython extension is
the first concrete host for a bridge into the stored Python migration class.
The native migration-aware reader calls that runner below direct reads, query
predicate evaluation and graph/lens matching/projection. A Python wrapper that
converts only returned objects is insufficient: native predicates would already
have tested old values. Python filtering after native matching is likewise not
a substitute for the common effective-view contract.

Prove a native query on a new derived field invokes the real Python class before
testing its predicate, and a lens sees identical membership/projection at the
same view. Reuse one converted object/result per instance, transition and
transaction/read context, so separate property callbacks cannot produce a mixed
instance. Query preparation must enlist/reuse the migration transaction before
accepting a migration-bearing result; if discovering that need requires a read
pass, restart/recapture coherently rather than mix its old and new bases.
Predicate-examined records requiring conversion also need a specified staged
read outcome, even if they do not appear in the final result.
Prove that many migrated records examined/read by one query or lens stage into
one transaction, with no per-row commit, while predicate, result and projection
captures remain coherent as those internal patches accumulate. Separately prove
preflight uses immutable old-view input with a detached new record, starts no
implicit writer and cannot recursively invoke current-schema migration.

The bridge proof includes Python object/runner lifetime, GIL handling around
native calls, source-proxy reentry without lock deadlock, exception translation,
and transaction patch/marker atomicity. Standalone native clients supply a
Python-capable runner through that interface; if none is configured, access
requiring migration fails explicitly while up-to-date/historical access still
works. A native test double qualifies the callback protocol only, not Python
execution. No missing Python embedding in lower libraries is established as a
blocker: test this existing host/injection route before proposing broader
infrastructure changes.

## Read-only assessment

1. Capture the proposal digest and enumerate the selected handle's effective
   topology, identifying overlay descendants that inherit the change and COW
   descendants that retain older ancestry. Record modes, parents and closure
   states. Capture each view as a complete committed Version, excluding pending
   edits. Enumeration/capture need not stop writers: any inconsistency makes the
   token ineligible until final validation, rather than authorizing publication.
2. Pin those views for the scan. Use an explicit detached assessment mode: old
   input reads resolve through the captured old schema/class and cannot recurse
   into current-schema migration or start an implicit migration writer. Resolve each handle's candidate schema
   independently. Enumerate all affected instances including descendant concepts,
   child-only instances, child-only subclasses and inherited UUID deduplication.
   Do not scan only the parent's local values or assume a passing parent means a
   passing child. Record COW impact separately from immediate overlay impact.
3. Validate candidate definitions, inheritance, supported validator syntax/types,
   defaults and reference targets before trial conversion. Walk every effective
   affected property, including untouched stored values, missing required
   properties, defaults, collection entries and references. Check default/value
   semantics at the responsible layer; do not persist defaults during scanning.
4. Check the original value against the candidate rules. If a converter applies,
   trial the entire ordered instance patch in memory, then validate its complete
   candidate result, including outputs not assigned by the converter. Track
   actual dependencies and their source layers. Failed conversion, malformed or
   unreadable data/schema, unsupported rules and cancellation are explicit rows.
5. Stream rows with database/handle UUID and display label, complete Version,
   instance UUID and actual concept UUID, property-definition UUID/name, optional
   typed collection key, transition/step, classification and named reason. Use
   `passes_unchanged`, `passes_after_conversion`, `repair_required`,
   `conversion_failed` and `unreadable`; definition/handle failures may lack an
   instance. Report whether a row blocks publication. Counts and a completion
   flag prevent a truncated/cancelled scan being mistaken for success.
6. Return a token binding proposal and exact Python source/class, dependency and
   runner/runtime identities, versions, schema fingerprints, data dependency/
   source bindings, topology, modes and closure states.
   A token is evidence for those pinned views only, not an indefinite guarantee
   about current data. Retain source versions until staging completes or the
   caller discards the assessment.

Validator-only tightening has an explicit proposed `retain_existing` policy:
report existing failures as repair needs and keep the values readable.
Unrelated fields remain editable. A new assignment to the constrained
property or collection entry must pass the rule, even when the caller explicitly
assigns the same invalid value already stored there. Validate explicit
assignments before Python elides equal values as no-ops. An identical valid
assignment still needs no new revision. Invalid defaults and invalid rules
block publication. Missing required data and values incompatible with a changed
representation need a valid conversion or repair before exposure. A
required/default-compatible change can use an identity transition.
Cross-field and cross-record validator rules are outside the supported
value-only scope.

## Authoring examples

The field split, default-only addition and validator tightening use APIs
available in the Phase 3 candidate on `main` for alpha. Phase 3 acceptance
remains in review. In these examples, `handle` is the publishing `ObjectHandle`.

```python
from gyldan.migrations import configure_runner, install

# Enable execution of stored migration source on this trusted endpoint.
configure_runner(handle)
with handle.transaction():
    install(handle)
```

Installation is repeatable and already-installed vocabulary remains durable.
After opening a new endpoint on the same trusted database, configure the runner
again before a read or assessment that needs Python. A staged schema change
can be rolled back. A committed schema reversal uses a new assessed transition.
At an idle endpoint, `configure_runner(handle, None)` clears its runner.

### Split one field into two

The existing `Run` concept records a `title` and an integer
`duration_seconds`. Replace the duration field with `whole_minutes` and
`remaining_seconds` within the same concept. The `@concept` decorator
uses the Python class name `Run` to identify the existing concept.

On a fresh database, set up the original concept and a sample record in
separate transactions. Capture the committed view before the split.

```python
from gyldan import concept, concept_property, instance_id


@concept(name="Run")
class OriginalRun:
    title: str
    duration_seconds: int


with handle.transaction():
    handle.define(OriginalRun)
with handle.transaction():
    run = handle.create("Run", title="Nightly run", duration_seconds=125)

fixed_run = handle.at(handle.get_version()).get(instance_id(run))
```

```python
@concept
class Run:
    title: str
    whole_minutes: int = concept_property(required=True)
    remaining_seconds: int = concept_property(required=True)

split_duration_source = """\
class SplitDuration:
    @staticmethod
    def migrator(old, new):
        duration = old.duration_seconds
        if duration is None or duration < 0:
            raise ValueError("Duration must be a nonnegative number of seconds")
        new.whole_minutes, new.remaining_seconds = divmod(duration, 60)
"""
```

The example supplies the self-contained converter as Python source text.
The proposal pairs that text and its class name with the revised definition.
The runner copies compatible unchanged fields such as `title` and passes
the immutable old record and separate target to `migrator`. A duration of
`125` produces `2` minutes and `5` seconds. A missing or negative duration
is a blocking conversion failure in this example because the target cannot
obtain both required fields.

```python
from gyldan.migrations import (
    check_migrations,
    prepare_schema_change,
    stage_schema_change,
)

proposal = {
    "name": "split_duration",
    "definition": Run,
    "migrator": {
        "source": split_duration_source,
        "class_name": "SplitDuration",
    },
}


def assess_split():
    prepared = prepare_schema_change(handle, proposal)
    report = check_migrations(prepared)
    if not report.eligible:
        raise ValueError("Resolve the blocking preflight findings before staging")
    return prepared, report.token
```

To try the change without publishing it, stage it and roll back the caller's
transaction. The live reference follows the restored definition.

```python
split, token = assess_split()
with handle.transaction() as transaction:
    stage_schema_change(transaction, split, token)
    assert (run.whole_minutes, run.remaining_seconds) == (2, 5)
    handle.rollback()

assert run.duration_seconds == 125
```

To publish, assess again and let the staging transaction commit on normal
exit. Reading the live record within that transaction also saves its
conversion with the schema change.

```python
split, token = assess_split()
with handle.transaction() as transaction:
    stage_schema_change(transaction, split, token)
    assert (run.whole_minutes, run.remaining_seconds) == (2, 5)

assert run.title == "Nightly run"
assert fixed_run.duration_seconds == 125
```

The omitted validator policy defaults to `retain_existing`. The scan trials
the converter without writing. Staging rechecks the
assessment against the current state. Commit stores the source string and
class name in the Migration record alongside its exact old and new schema
references. After publication, a read that needs conversion uses that
stored code and stages its result in the transaction. Existing live
references see the converted fields. A fixed view from before publication
can still read `duration_seconds`.

### Add a field with a default

Starting with `Run` after the split above, add `execution_mode` and give
it a schema default of `"batch"`. Keep the existing fields in the target
definition.

```python
@concept
class Run:
    title: str
    whole_minutes: int = concept_property(required=True)
    remaining_seconds: int = concept_property(required=True)
    execution_mode: str


with handle.transaction():
    definition = handle.define(Run)
    definition.properties["execution_mode"].default = "batch"
```

This is a schema-only change. The transaction adds the field and its
default to the definition. A Python read under the new definition returns
`"batch"` for a Run with no stored `execution_mode`. The read creates no
record revision or applied marker. A fixed view from before the change
keeps the earlier definition. The provider verifies that the extension
preserves old bindings and introduces no ambiguous or previously used slot
binding. The extension keeps the same materialization epoch. An untouched
older record follows its saved transition to that epoch and reads the default
under the extended definition.

### Add a validator and preview a failing value

An existing `Task` concept has `title` and integer `estimate_hours`. Add
a value-only rule requiring a nonnegative estimate. The field keeps its
stored representation.

```python
from gyldan import concept, concept_property
from gyldan.migrations import check_migrations, prepare_schema_change
from gyldan_core.validation import value


@concept(name="Task")
class TaskWithEstimateRule:
    title: str
    estimate_hours: int = concept_property(validator=value >= 0)


tightening = prepare_schema_change(
    handle,
    {
        "name": "tighten_estimate",
        "definition": TaskWithEstimateRule,
        "validator_policy": "retain_existing",
    },
)
report = check_migrations(tightening)
```

Suppose the catalog contains one task whose estimate is `4` on Main and
whose estimate is overridden to `-2` in the Estimates Review overlay. The
preflight reports each effective view of the same record.

| Handle | Record | Property | Value | Finding | Blocks publication |
| --- | --- | --- | --- | --- | --- |
| Main | Prepare estimates | `estimate_hours` | `4` | `passes_unchanged` | No |
| Estimates Review | Prepare estimates | `estimate_hours` | `-2` | `repair_required` with reason `validator_failed` | No under `retain_existing` |

The real report includes the record ID, committed versions and completion
status. It leaves both values intact. With a complete report and no
blocking findings, the caller can stage and commit the new rule using the
same transaction pattern as the split example. An invalid declared default
or an invalid rule blocks even with the retention policy.

After publication, the rule applies on Estimates Review as follows.

| Operation | Result |
| --- | --- |
| Read the task and its `estimate_hours` | The task is readable and the value is still `-2`. |
| Change only the task's title | The title edit can commit with `-2` still stored. |
| Set `estimate_hours` to `-3`, or explicitly reassign `-2` | Validation refuses the assignment. |
| Set `estimate_hours` to `2` | The valid replacement can commit. |

Generated Python field assignment validates an explicit value before applying
the no-op check, so reassigning the retained invalid estimate also fails.

## One guarded parent publication

The proposed admission set includes the publishing handle, ancestry used by its
view, every affected overlay descendant and any unit that can change an assessed
topology edge. Include assessed COW units when their topology/closure state is
part of the decision, even though their captured schemas do not advance.

Use the caller transaction's already-held destination writer; do not reacquire
it. Acquire the remaining private unit-writer authorities in UUID order using
nonblocking admission, generalizing the source reservation already used for
merge. Existing Shared authority maps `LockBusy` to `WriterBusy`; qualify that
route for the whole reservation set. Never wait while holding the destination
out of acquisition order. On contention, release the extra reservations and
leave the caller transaction unmodified, for its caller to end/retry.
Non-destination reservations never publish or journal. Refresh/enumerate again
under reservation and compare all versions, edges, modes, closure states,
proposal, Python source/dependency/runtime identities and transaction bases. If the admission set expanded,
release the extra reservations and retry nonblocking acquisition in order.
Another pre-existing transaction or busy reservation fails with a retryable
admission error. Any changed version invalidates the token in the first
implementation, even for an apparently unrelated write; incremental scan reuse
is optional later work.

Prove that every writer, child creation, merge and close that can
invalidate the scan uses the reserved authority, including another Shared
process. New children use the already-verified parent-writer route. Do not rely
on process-local metadata locks. If that proof fails for an operation, keep that
publication case disabled with a named refusal until the gap is addressed within
the authorized assembly scope; do not claim a new storage protocol is needed
without testing this existing route.

Stage the parent's schema, immutable descriptor, child source bindings and any
parent materialized patches in one candidate batch. Validate the final state
once, without forcing an order of public setters through invalid intermediate
schema. Publish through the existing caller transaction and per-unit journal.
The parent commit is the sole durable cutover; children have no persisted value
cutover. Release reservations only after publication/failure cleanup. A reader
that already captured the old version finishes with that version; a new reader
captures the complete new parent descriptor or the old parent state.

Seal the proposal/input binding when staging and verify it again in final
transaction preparation. Pending or subsequent schema, descriptor or old-input
edits that change that binding require a new assessment; they cannot reuse the
token. Ordinary subsequent target-schema assignments and creations use final
write validation and belong to the same caller commit. This guard must apply
to direct Core writes as well as the Python facade.

The initial parent batch may materialize all parent instances in one caller
transaction, or leave them to the mandatory read-through path. The proposed
default is lazy materialization to keep publication bounded; preflight has
already proved trial conversion for the pinned inputs. Do not turn optional
bulk conversion into a prerequisite. Both choices require the same reader and
marker semantics and must not promise persisted conversion of descendants.

## Effective reads, overlays and conversion on open

Put migration interpretation in one Engine reader used by property/value/key
reads, query matching and metadata, reference traversal, graph/lens selection
and projection. The reference provider implements the same contract. Keep raw
historical/source reads as an explicitly internal route; public current queries
must not match raw old values and then return converted objects. Ordinary
non-migrated slot reads keep the existing fast path. Migration reads may read
their declared additional source properties; record that narrow extension to
ENG-48 rather than silently changing all point-read behavior.

For an overlay, the conversion's old instance is its own effective source view:
local overrides plus the exact ancestor source values from before that
transition, not the parent's newly converted outputs. The parent descriptor's
per-handle source binding makes those inputs reproducible after reopen. A child
with `first="Jo"` overriding a parent's `first="Ann"` must derive its own
`full_name` from `Jo`, including after the parent persists its `Ann` result.
An already-current inherited record keeps ordinary inheritance whenever the
overlay has no old-epoch state requiring conversion. Verify effective bindings
and the ancestor's proven epoch as well as local source evidence.
When an overlay executes a conversion, write the surviving converter outputs
and explicit removals as ordinary local slots and tombstones. These shadow
later parent updates. Preserve compatible untouched inherited fields. Commit
the local writes and receipt together and reopen them without rerunning the
converter. The parent receives no write.

After cutover, writes use the target schema. Target-epoch local assignments
override inherited or virtual outputs; explicit removals remain removals and
are not refilled by a converter. Pre-cutover local inputs are immutable history
for that transition. Local schema overrides and child transitions are resolved
by property-definition identity and explicit transition edges. If a child has
its own conversion of the same output or a different source schema, require an
explicit composition/rebase and fresh assessment; do not order parent and child
conversions by commit time. Include a second parent migration before child
materialization in the chain tests.

A newly created child inherits the parent's current transition metadata and
target epoch; it cannot acquire pre-cutover local overrides. Derive its source
binding from its captured creation view as needed, without rewriting every old
descriptor. New records created under the target schema need no old conversion.
A COW child sees its exact creation ancestry and own changes, including after
reopen. It can prepare, assess and publish an independent local transition
from that effective view. A caller can inspect a later parent and submit
equivalent inputs as a new child proposal. The child resolves migration
authority through its ordinary ancestry and own state. Replay uses the
captured parent prefix and the child journal.

An ordinary read of an up-to-date object does not start a transaction or stage
work. A live read requiring conversion reuses the handle's current transaction;
if none exists, the outer integration begins a migration transaction and passes
it into the Python class context. Converted state and its applied marker enter
that transaction atomically. Multiple migrated reads, including native query
filters and lens operations, accumulate in that same transaction. Commit
persists them even if no application assignment occurred; rollback discards
them all. No individual read or query row performs its own commit. The Python
converter itself never begins, commits or rolls back the transaction (PY-102).

Proposed implicit-transaction contract to settle in phase 0: the handle/provider
owns it, `in_transaction` exposes it, and existing handle commit/rollback or a
documented transaction context ends it. Objects, iterators and individual reads
do not own separate transaction lifetimes. Specify how later explicit transaction
entry adopts/refuses an already active implicit transaction, how long retained
cursors keep its captured view, and how close/abandonment reports or discards
pending state. No close, iterator exhaustion, context exit or failure may invent
an auto-commit policy. Failed conversion discards that candidate's patch/marker;
the exact error/rollback-only behavior for the remaining transaction must be
documented and tested. Existing commit-I/O stale-session rules still apply.

Assessment and fixed historical reads are distinct modes: assessment never
enlists a writer and historical reads keep the schema/values of their captured
version. A truly read-only live handle/session must not gain write permission
because conversion is needed. Settle a named refusal or an explicitly transient
conversion mode for that case before enabling it; neither may silently stage
durable work or change the supplied access rights.

An explicit `run_migrations` computes all selected patches in an isolated batch
before attaching them to its supplied transaction: a failure leaves none of
that run attached and preserves earlier unrelated pending work. All read-triggered
and explicit conversion commits preserve the same stable UUID/concept and
append new history rather than overwriting the input version.

Required capture proof: query predicates, result metadata and lens projections
use the same captured source/target schema views and effective converted values
while internal patches accumulate. Internal materialization cannot cause a
cursor to recapture, enumerate a record twice, or skip a result. A later commit
publishes the staged changes normally. Already captured cursors keep their
membership and metadata. Live Python records returned by a cursor follow
their owning handle on subsequent access, as described below.

Once a layer materializes a record, its marker certifies only that layer's
target epoch and input binding. Replay restores the patch and marker, not the
conversion. Repeated converted reads/opens reuse their staged/applied result and
do not append duplicate history. Later user edits are
target-epoch data, not triggers to rerun an old converter. Recheck marker/source
consistency against the transaction base before staging.

Fixed views interpret descriptors visible in their exact Version. A view from
before a schema change keeps its original definitions, classes and values.
A later fixed view can use the conversion chain visible in that view. History
entry snapshots retain their original interpretation. Removing a definition
preserves old slots and history (CORE-96). An explicit conversion deletion
appends tombstones.

Lens tracking must include transition/schema dependencies as well as physical
value touches. A schema publication can change virtual values without touching
those slots. Start by invalidating/re-evaluating the affected lens subtree or
whole captured selection on such a change; prove its delta equals fresh
evaluation. Fine-grained reuse is optional, and a forced refresh is preferable
to an incorrect empty delta. Existing watches wake from the publishing handle's
ordinary committed change; no additional notification infrastructure is assumed.

### Objects held across a schema change

Once a conversion stages successfully, its target fields and values become
the record's current state in that transaction. Every existing live
reference to that record through the owning ObjectHandle sees the same
target state. The record and concept IDs stay the same, and a fresh lookup
returns the same canonical live object. Access through a held object can
trigger the conversion if the record still needs it.

Resolve the effective schema before dispatching a field read or assignment,
including when the old Python class lacks the requested name. Switch the
field definitions and converted values together. A newly added field is
available through an existing reference. A removed field is absent.
Subsequent writes use the target class and its validators. A conversion
failure reports the error and exposes neither obsolete fields as current
nor a partially converted object.

A successfully staged migration is a narrow exception to the starting
committed class and lookup rules in [Python PY-46, PY-79, PY-81 and PY-98](../gyldan-python/dev-docs/REQUIREMENTS.md)
and [Core Py PYC-42](../gyldan-core-py/dev-docs/REQUIREMENTS.md#queries-and-result-metadata).
For affected existing concepts, including subclasses, live access and new
lookups, queries and lenses in the staging transaction use the target
schema. Ordinary schema edits and definitions of new concepts keep their
existing class rules. Other transactions continue on their own captured
views. The committed-values accessor, `current(obj)`, uses the committed
schema and values of its selected view and advances when that view advances.
It excludes uncommitted edits, including staged conversions.

For example, look up record A of concept T, stage an assessed change to T,
then look up B, another T record. B converts when read. Holding A alone
stages nothing for A. Reading a field through the existing reference to A
now converts A as needed and returns the current target value. A fresh ID
lookup follows that same path. Both reads contribute to the same
transaction. Assessment and source-binding checks still apply to pending
edits of migration inputs.

A commit persists the staged conversions and makes that state available to
new committed views. Rollback discards staged conversions and refreshes
existing live references from the restored view. If the transaction also
staged the schema, that includes restoring the prior fields. If the target
schema was already committed, the next access still follows that schema
and can stage the conversion again. PY-106 and PY-107 continue to govern
commit-I/O failure and unknown outcomes.

The immutable source and staged target objects supplied to the converter
are distinct from the caller's live object. Fixed historical views and
explicitly captured old values keep their original schema and data.
Refreshing a live object does not alter a value already copied out of it.

The first Python route to qualify is one canonical live object per ID on
each ObjectHandle, with the generated class and its schema-bound state
updated together. Refresh before old descriptor dispatch and check the
binding even when returning cached or pending values. Keep transaction
edits associated with the record so rebinding cannot lose or duplicate
them. Retained live collection views resolve the current property binding
on access. If the binding still exposes that collection shape, use its
current entries and validate mutations against the current definition. If
the collection was removed or changed shape, refuse operations on that
collection view. The record itself exposes the current fields. A metadata-only
change without conversion keeps the compatible generated class and refreshes
cached definition data. Exact class refresh and inspection behavior must be
proved with the supported generated hierarchies before choosing the
implementation mechanism.

## COW local migration, merge and recovery boundaries

### Schema and record rules for each merge hop

The alpha design keeps the existing direct-parent merge scope. Capture the
child's published view and the parent's published view. Build the prospective
parent schema from the changes allowed by the merge selection. For each
selected value, determine the effective source definition and conversion
history of that record and the target definition in the prospective parent.
Compare field identities and declared transitions as well as value types.
Selected merges still start from the child's visible values. Merge-all
still starts from the child's own writes and creations. Apply ordinary
selected-value overwrite semantics where schema interpretation is compatible.
[Core merge rules](../gyldan-core/dev-docs/REQUIREMENTS.md#merges)

The user-facing rule is to use a converter that applies to the record and
its exact source-to-destination transition when conversion is required.
Refuse the hop when that conversion cannot be established or completed.
The following cases specify the proposed alpha behavior.

| What the hop encounters | Expected result |
| --- | --- |
| Matching or proven compatible definitions for the selected values | Carry the selected values or removals and validate them against the prospective parent. Unchanged bindings can merge even when other parts of the schemas differ. A shared field name, value type or numeric value alone does not establish compatibility. |
| Older source and a parent on the target schema | Follow the unique, approved path from the record's actual source definition to the parent's target definition. Use the captured source inputs. Trial the converted result and validate its mapped writes in the prospective parent. |
| Newer source and a parent on an older schema | Require an approved conversion path in that direction, or an expressly selected and assessed schema upgrade of the parent. A data-only selection leaves the parent's schema in place. In the absence of a supported path or selected upgrade, refuse the hop. |
| Source and parent diverged | Require an explicit, assessed reconciliation with unambiguous ordering and resolved conflicts on migration inputs and outputs. Refuse ambiguous or unresolved changes. Ordinary selected-value overwrite behavior remains governed by CORE-106. |
| Already converted source record | Reuse its target values when the transition, input provenance and destination interpretation agree. Validate the actual values, including later target-schema edits. A copied marker alone proves nothing about the destination. Reassess against exact source inputs if the binding differs, or refuse if those inputs cannot be established. |
| Field split, rename, removal or selected conversion needs related data | Carry the schema, transition and value dependencies allowed by the selection. Distinguish fields read by a converter from values authorized for writing. A split can map one selected old field to several target fields only when that mapped output set is allowed. A field absent from the old definition is not a request to clear a target field. Carry genuine selected removals using their mapped target semantics. Refuse a selection that cannot produce a valid, unambiguous result within its authorized writes. |
| Selection changes the receiving schema | Assess existing affected parent records and inheriting overlays against the prospective schema, including records the selection does not write. Keep local COW proposals separate from merge. Carry the definition, exact transition and required data dependencies as a coherent set. |
| Converter, source history or dependency missing, converter fails, or output is invalid | Report which record or definition failed and refuse the hop. A pre-existing invalid value can survive only under the agreed retention rule for untouched values. Every new effective write must satisfy the destination constraints. |
| Source, destination, relevant ancestors or affected topology changes after assessment | Reject the stale assessment and obtain a fresh one before publication. A token binds the selected writes and conversions to the exact views checked. |

Compare each record's authorized candidate value, removal and placement
effects against its validated detached receiver. An ineffective selection
leaves the receiver-local conversion detached. After an effective selection
or independent publication reason, fold the authorized local and import
sequences. Reuse the longest compatible prefix and resolve the remainder in
receiving order. See [the accepted map-order amendment](MAP_INSERTION_ORDER_REVISED_DESIGN.md#1-collection-wide-transformed-placement).

For example, an older COW grandchild can merge a Run that stores
`duration_seconds = 125` into its parent that uses the split duration
fields. The exact split converter can produce `2` minutes and `5` seconds
for that parent. A second hop from that parent into Main is assessed again.
If Main still uses `duration_seconds`, the second hop needs its own approved
path or an assessed schema upgrade included in the selection. Refusing that
second hop leaves the already committed first hop in place.

### Publication and recovery

Guard the captured source, destination and affected views through publication.
Publish the parent changes, including any converted values and corresponding
markers, as one parent change. The child's committed view stays intact.
Qualify conversion in the merge operation's private candidate before deciding
whether its implementation needs any new public transaction entry point.
CORE-107 currently refuses a merge while either endpoint has an open
transaction.
A local COW migration uses the ordinary assessment and publication rules
on the child, with its creation ancestry. Diagnostics should identify the hop, record,
property or key, source and target definitions, and the reason for refusal.
The merge API, how callers authorize mapped outputs, and exact diagnostic
types remain implementation decisions. Unsupported reverse or divergent
paths can be refused while those cases have no approved conversion.

Durable state has only two publication outcomes: no transition in the parent's
committed view, or the complete descriptor/schema/parent batch in that view.
An unknown commit outcome uses the existing handle/attempt UUID outcome lookup
and fresh-session recovery. Do not retry conversion on the stale session or
invent a second commit receipt. A materialization crash similarly recovers both
values and marker or neither through its ordinary transaction. Journal replay
must validate descriptor references/patch coherence but must not need the
evaluator to reproduce already materialized values. A lazy current read still
needs the evaluator; absence gives an explicit error while eligible historical
views remain readable.

Persisted source Versions and before-definition data must survive reopen and
working-copy rebuild for selected views and actual causal dependencies. A saved
descendant assessment alone does not make the descendant journal required for
publisher-only replay. Existing
committed histories are the proposed source authority. Do not introduce history
pruning or storage reclamation work here. Verify source-version reconstruction
through native journal replay before making reopen claims. No multi-handle
prepare/commit record, background child write, compensation transaction or
simultaneous persisted cross-handle atomicity is included.

## Phased deliverables and technical gates

Each phase has one bounded review and its listed acceptance checks. Later
phases depend on the named gates, not on optional optimizations. An inspection
or test failure is evidence for a scoped decision, not automatic authorization
to change lower dependencies.

| Phase | Deliverable and owners | Dependency and exit proof |
| --- | --- | --- |
| 0. Contract and format | Core/Core Py/Python/Engine specify the approved Python Migration record/class behavior, two schema/class views, runner bridge, transition/report/token semantics and implicit transaction lifecycle. Carry the live-object refresh rule and narrow staged-schema exception into the affected requirements during implementation. | Resolve the technical decisions below. Review encoding, stable concept and record identity, and the staged-schema exception at each read entry point. |
| 1. Detached proposal and assessment | Engine candidate reader/DAG/scan; Core Py report contracts; Test Py reference; Python facade. No public schema publication yet. | Phase 0. Read-only scans leave values, versions, journals and markers unchanged; pinned results are stable during ordinary writes and distinguish incomplete results. |
| 2. Effective read path and metadata | Engine migration-aware reader/runner and Migration storage/replay; Memory/Shared bindings; real Python bridge and distinct immutable-old/staged-new records, compatible-copy baseline and target validation. Include minimal atomic read-triggered patch/marker and implicit-transaction path. | Phase 0 permits independent development; phase 1 supplies real assessment integration before exit. Prove ordered Python invocation, overlay provenance, separate class/version loading, nonaliasing, historical invariance, nonmutating dry-run, query/lens capture parity and commit/rollback of migrated reads without edits. Reopen/replay reproduces bindings. |
| 3. Guarded parent cutover | Engine admission reservations and atomic candidate staging; Shared authority qualification; reference-provider equivalent. Enable publication only after both read path and guards pass. | Guard development starts after phase 0; publication waits for phases 1–2 and proven guards. A two-process Shared test demonstrates child creation, closure and writes cannot pass the final recheck unnoticed. Exactly one destination commit is durable; all observer captures are coherent. |
| 4. Bulk materialization, COW local migration and merge | Extend the qualified read-triggered patch/marker path to explicit multi-instance runs, qualify COW local migration and validate each merge hop. | Phase 3. Run failure atomicity, idempotence, conflict refusal and supplied-transaction boundaries pass. COW keeps its creation ancestry, and merge cannot expose incompatible new schemas with old values. |
| 5. Qualification and documentation | Shared/Shared Py recovery/fault cases, Memory/reference parity, `gyldan` examples and documented limitations. | Phases 0–4. Complete acceptance matrix below through installed providers. Report exact build/test commands, platforms, results and any named unsupported cases; no broader compatibility or platform claim. |

Required technical proofs are executable focused cases: candidate-reader
equivalence to an actual committed target view; reservation exclusion across
Shared processes; reproducible historical source binding after replay;
single-destination atomic publication; marker/patch atomicity and idempotence;
and real-Python equality/capture consistency of direct, query and lens results.
Preflight must prove it never starts an implicit writer, while live migrated
reads prove reuse/start and grouped commit without edits. Test the existing
reservation route in phase 3 before considering new infrastructure. Do not
compile every platform variant merely to enforce source-shape rules: use fast
syntax-aware checks that inspect disabled branches for newly changed C-style
control bodies and conditional-compilation boundaries.

## Proposed parallel implementation schedule

Most implementation construction can proceed in parallel after a short phase 0;
integration and publication gates remain sequential. This is a recommended work
allocation for a future implementation assignment, not authorization to start
implementation or launch agents. Use four bounded workstreams, not one per
repository. The phase table describes delivery gates; it does not require one
stream to finish before another starts developing behind the agreed contracts.

First freeze the Migration record's exact Python source/class identity and
old/target schema references, runner/proxy/context interface, source bindings,
atomic patch/marker batch, report/token fields, named errors and provider method
signatures. Agree both captured class views and the implicit/supplied-transaction
lifecycle. One integration owner maintains these shared contracts;
the streams propose amendments through that owner before changing consumers.

The user has settled the following API, language, record and read-commit choices.
The remaining technical recommendations are identified separately.

| Settled choice or remaining recommendation | Effect on parallel work |
| --- | --- |
| Approved: execute stored Python migration classes from a separate Migration record linked to the new schema and exact transition, with old-input/new-target class views. | Freeze runner/context signatures, source/dependency/runtime identities and record encoding. A authors/classes and scans, B native readers and D the Python callback bridge then develop against one contract. An expression-only evaluator is not an alternative baseline. |
| Approved: migrated reads reuse/begin a transaction, stage conversions and persist on commit even without explicit edits; current reads start none. | Freeze handle ownership/lifetime, explicit-transaction entry, permission and error behavior. B/C/D can develop their reader, transaction and Python paths independently, but real grouped-read and capture proofs gate publication. Converter code never manages transactions. |
| The approved API prepares and checks without a write transaction, then takes the caller's transaction explicitly for staging. | Define the report and token types and use the same ownership contract in the Python facade and provider. Verify staging returns without publishing and caller rollback discards the complete schema batch. |
| Older validator-invalid values may remain readable while new invalid writes fail. Once a conversion stages, existing live references expose the converted fields and values. | Settle the retention/report API. Qualify same-object refresh through field access, existing lookups, queries, collection views and rollback. |
| Approved separate Migration record; proposed ordinary-record journal encoding with source bindings/markers. | Freeze exact vocabulary, two schema references, limits and atomicity. Reader/replay and admission/recovery work can proceed independently; no lower-level journal redesign is assumed. |

| Workstream | Exclusive implementation ownership | Starts after phase 0; agreed substitutes until integration |
| --- | --- | --- |
| A. Python authoring and assessment | Python migration class loader/runner and authoring/report facade; detached proposal/DAG/candidate-schema/scan modules. | Build nonmutating scans using immutable old records and distinct detached new records, with eligible-field copying and target validation. A runner double may unblock plumbing until the real Python runner and D's bridge are available. Own scanner/class loading, not native publication or matching. |
| B. Effective reads and persisted meaning | Engine runner interface, migration-aware reader, Migration/source-binding/marker interpretation and replay validation; Memory binding. | Develop direct/query/lens and capture semantics against a runner double and two-version source/target fixtures. Own reader/query integration and patch adapter; C wires transaction lifecycle and D supplies the real Python bridge. A C++ double is not a replacement execution language. |
| C. Transactions, admission and durable publication | Engine implicit/read transaction lifecycle, atomic patch/marker staging, publication reservations and Shared authority/recovery binding. | Qualify grouped read staging, nonblocking reservations and topology rechecks with synthetic tokens/patches. Own transaction/database publication entry points and durability cases. Publication stays gated on B/D's real-Python and capture proofs. |
| D. Python bridge, objects and independent conformance | Core Py/Shared Py callback bridge and distinct old/target record construction; Test Py reference behavior; object epoch handling and shared fixtures. | Implement adapters against frozen runner/provider signatures, using A's Python runner. Build independent reference state semantics and bridge tests for GIL/reentry, old/new class loading, compatible-copy/nonaliasing, no-edit commit and rollback. Own bindings/records/reference fixtures; coordinate facade calls with A. |

Integration batches are bounded: **batch 0** specifies the settled Python,
Migration-record and transaction choices and resolves the remaining technical
contracts; **batch 1** develops A–D concurrently and replaces test doubles with
real script/runner/proxy/token/binding paths; **batch 2** enables
one-parent publication only after read-only assessment, migration-aware reads,
query/lens parity/capture, read-triggered atomic staging and grouped no-edit
commit/rollback, replayed source provenance and cross-process guards all pass;
**batch 3** integrates bulk materialization, COW local migration and migration-aware merge
after that publication gate, then completes failure/recovery qualification and
documentation. Bulk-run and merge-closure unit work may be prepared earlier;
their public integration waits for batch 3. The minimal read-triggered
patch/marker path must already pass before publication because it implements
the approved read semantics, rather than an optional later optimization.

Within batch 1, avoid competing edits to the same Engine assembly files: B
provides the reader/batch adapter, C owns wiring it into transaction/publication
entry points, and D bridges A's Python runner to the provider API. No stream may widen
the repository boundary or enable a public path based solely on its own passing
tests. Publication requires integrated real components; materialization requires
the patch/marker and caller-transaction proofs. COW local migration and merge additionally
requires closure/conflict and destination-view assessment proofs. Stubs and
independent progress do not waive any of these gates.

## Meaningful acceptance matrix

Use the same conceptual data set across the reference provider, native Memory
and native Shared, plus installed Shared Python for object/query behavior.
Shared-only durability/concurrency cases need real separate processes and the
existing failure-injection facilities, not mocks of successful publication.

| Case | Required observation |
| --- | --- |
| Optional field/default; required field without default; invalid default; removal; split/combine field | Compatible changes need no converter; missing required data blocks or converts; defaults validate; explicit deletion appends history; UUID and concept UUID never change. |
| Validator tightened around an untouched scalar and collection entry | Preflight names the handle, record, property and key. Retained-invalid values remain readable and unrelated edits commit. Explicit invalid assignments fail even when equal to the stored value. Equal valid assignments still produce no new revision. |
| Invalid rule, unsupported cross-field rule, wrong reference target or invisible target; inherited binding conflict | Definition/instance errors are precise and publication eligibility is explicit. No validator-engine expansion is required. |
| Parent passes, overlay overrides an input and fails; child-only record; child-only subclass; nested overlay | Scan includes all effective instances and definitions. Child conversion reads the child source; parent materialization does not replace the child's derived result. |
| COW created before parent cutover, then independently publishes a local migration chain | The child sees its birth view and local data throughout. Publish at least three local edges separately, leave a record at its old epoch, and convert it through the chain in one transaction. Reopen and rebuild from the child journal and birth prefix. Fixed views and the parent stay intact. |
| Open overlay converts a record using a changing host input | Both rollback and commit affect only the overlay. Reopen and rebuild restore the exact accepted local value without callback execution. Later parent assignment or tombstone stays shadowed. An untouched inherited field still follows parent writes. |
| Already-current inherited record in an overlay with no applicable old local state | Read the inherited value without opening a writer or staging a conversion. |
| Parent schema proposal introduces an incompatible live fallback into an existing overlay binding | Refuse before staging even when the scalar or map is empty. Compatible untouched fields still inherit future parent writes and earlier fixed views stay unchanged. |
| Nested merge from an old duration definition into the split definition, followed by a hop to an older Main | Convert and validate the first hop's selected duration when its mapping and path are approved. Refuse the second hop if Main has no matching path or expressly selected upgrade. The first commit remains. |
| Field keeps its type but has a declared change in meaning, or a materialized marker with a different input binding | Resolve the exact transition before equality and no-op checks. Reuse a materialized value only when its conversion provenance fits. A conflicting destination edit to a conversion input or mapped output demands explicit resolution. |
| Select one field whose migration writes two target fields, or select a name the source schema predates | Require authorization for both mapped outputs. The missing source definition cannot implicitly delete a target value. Verify refusal preserves both handles and a genuine selected removal follows its mapped target semantics. |
| A selective merge includes a schema change, with a record it does not write under an inheriting overlay | Assess the prospective affected views and refuse an incompatible result before any publication. Validate each included reference and new effective value under the prospective destination schema. |
| Ordered dependent converters, cycle, duplicate writer, parent/child divergent paths and changed inputs | Valid order is deterministic. Ambiguities/conflicts are named; stale data is never accepted by an old scan token. |
| Concurrent data/schema edit, child born/closed, ancestor commit, process restart between scan and stage | Exact token mismatch or admission failure; no partial schema/marker publication. After fresh scan, valid work can proceed. |
| Stage with an inactive transaction, a transaction from another handle, or a valid publishing transaction | Refuse the first two without staging. With the valid transaction, schema and Migration record remain private until caller commit. Caller rollback discards both. |
| Write/child creation/close attempted after final recheck but before commit | It is excluded by the held authority or safely ordered after cutover, including from a second Shared process. New child then sees a coherent target epoch. |
| Cancellation, unreadable view, converter exception or missing evaluator | Scan remains explicitly incomplete/failed; no writes. Current access fails by name if conversion is unavailable; supported historical reads still work. |
| Stored script/class, imported dependency or runtime identity differs from assessment | Invalidate the exact scan token or report runner unavailability by name; do not execute another class under the assessed transition identity. Real Python execution and final target validation remain required. |
| Direct get, collection keys, query predicates/metadata, reference traversal, lens membership/projection/delta | Same effective values and epoch at the same captured view; no matching against unconverted values; lens delta equals a fresh evaluation. |
| Old record lacks a new field; changed/removed field; retained scalar, keyed collection and reference | Construct distinct immutable old and staged new objects using their referenced concept versions. Copy only eligible fields; `migrator(old, new)` initializes/transforms the target. No new-field lookup through the old class, source mutation, aliasing or blind copying of removed/incompatible fields. Target validation precedes staging. |
| Up-to-date read with no active transaction | No transaction starts, no conversion is run and no marker/history is written. |
| Several migrated reads with no active transaction, followed only by commit | Outer integration begins one migration transaction; all reads reuse it. Atomic patches/markers persist together despite no explicit application edit. No per-record commit; stable record/concept UUIDs and unchanged old history. |
| Migrated reads inside an explicit active transaction, followed by rollback | Reuse the existing transaction. Rollback discards new records, patches and markers; immutable old records/views remain identical. Python converter starts/ends no transaction. |
| Preflight/dry-run of those same records | Old input uses captured old schema and a separate detached new record. No implicit writer/transaction, database patch, marker, journal or recursive current-schema migration occurs. |
| Real native filter/lens converts multiple candidate records while iterating | Invoke the stored Python class before matching/projecting; stage conversions in the same transaction even without edits. Internal staging preserves cursor membership/order, schema/value capture and consistent result objects; no row auto-commit. |
| Truly read-only access, missing Python runner, converter exception, explicit transaction entry during implicit migration transaction | No permission escalation or auto-commit. Enforce the specified refusal/transient and ownership/error contract; no partial failed patch/marker. Real Python callback failure/lifetime tests qualify the bridge. |
| Read A, stage an assessed change to T with lazy materialization in the same transaction, then read B of T | B uses the target schema. Access a newly added field through the original A reference before any new ID lookup. That access converts A and returns the new value. Other aliases see that value and removed fields are absent. A same-ID lookup returns the same object. Verify exactly one staged conversion per accessed record and commit them without explicit edits. |
| Roll back after converting A and B, then repeat with a previously committed target schema | Clear the staged values and markers. All live aliases follow the restored view. With a rolled-back schema edit, the old fields return. With an already committed target schema, a new access can stage the conversion again. |
| Retain a live list or map across conversion | A compatible collection view follows the converted entries and current validation. Operations on a removed or incompatible collection view fail. Verify changes cannot be applied through old cached values or an outdated property binding. |
| Tighten validators without value conversion, then stage a shape-preserving value conversion | Validator-only changes keep the live object and apply new rules to new writes. The same reference also sees converted values after a shape-preserving conversion, including after a warm cached read. |
| Fail while converting a record already accessed through a live reference | Report the conversion error. The original read remains a captured value and subsequent live reads never present a partially converted state or fall back to source values. |
| Several transitions with an earlier fixed view, history cursor, and concurrent overlay transaction | Fixed and captured views keep their original schema/value interpretation. An already open transaction in another handle sees its original class until it ends. Ordinary uncommitted schema edits do not activate the staged-migration exception. |
| Repeated writable opens and a run failing on its last record | First conversion and marker commit once. Failure attaches none of the run, preserves unrelated pending edits, and never starts/ends the caller's transaction. |
| Failure before durability, unknown commit outcome, crash/replay after parent commit or materialization | Ordinary outcome lookup resolves the attempt; recovered state contains both schema/descriptor or neither, and both patch/marker or neither. Replay does not rerun conversion. |

Run focused affected suites first, then the existing common Core/provider and
installed Python qualification appropriate to these changes. Do not multiply
test runs without an unresolved concern. If Raspberry Pi Shared Python
qualification is assigned, use the repository's Release/external-XFS route with
four pytest processes, separate fixture directories and reused wheels; that
platform run is not a prerequisite for this planning document.

## Remaining technical decisions before implementation

Python execution, the separate Migration record holding its script/class and
old/new schema references, two distinct old/new record objects, and commit of
read-triggered conversions without explicit edits are settled. The
schema-change API takes an explicit caller transaction for staging. The outer
read path may begin a migration transaction. Converter code receives its
transaction context from that path.

1. **Python runner and reproducible identity.** Specify versioned source/class
   storage, dependency/import and runtime identity, loading/lifetime, proxy and
   context interfaces, compatible-copy rules, error/cancellation/retry behavior
   and dynamic read-set capture. Prove the real CPython-to-native-reader bridge;
   do not substitute an expression language or assume lower libraries must embed
   Python. Execution restrictions beyond supplied transaction ownership are
   proposals requiring their own justification, not approved requirements.
2. **Implicit migration transaction contract.** Specify handle ownership and
   lifetime, public commit/rollback visibility, later explicit-context entry,
   cursor capture and failure/close/abandonment behavior. Settle the named refusal
   or transient conversion behavior under truly read-only permissions. There is
   no read-only-transaction persistence question left: eligible migrated reads
   on writable access persist on commit, even without edits, and never auto-commit.
3. **Retention/report API and metadata details.** Existing invalid values may
   remain readable and new invalid writes fail. Settle the retention/report
   API and the exact Migration record vocabulary, source/target references,
   bindings/marker encoding and practical size limits through the existing
   journal path.
4. **Python live-object refresh mechanism.** Verify class and backing-state
   refresh together for inherited and newly added fields, retained collection
   accesses, rollback and captured reads. Specify the timing of generated
   class inspection. The user-facing requirement is settled. Existing live
   references must see the current converted record with its target fields
   and values once conversion succeeds.

These are bounded design decisions, not known external blockers to producing
this plan. Publication remains gated in implementation until the listed proofs
pass. No dependency or infrastructure change has been demonstrated necessary.

## Findings outside the first boundary

| Observation and evidence | Impact and suggested follow-up | Blocks the planned outcome? |
| --- | --- | --- |
| Confirmed limitation: Engine `prepare_validator` rejects field operands although Validator can represent them. | Cross-field/record validators require a separately scoped enforcement/dependency design. Preserve an explicit unsupported result here. | No; value-only tightening and declared converter inputs cover this scope. |
| Confirmed limitation: ordinary Engine commits install one handle publication; merge publishes the destination. | Simultaneous persisted cross-handle conversion needs its own durable decision/recovery protocol before it can be promised. | No; guarded parent publication with effective child reads is the first contract. |
| Confirmed limitation: queries currently scan; migration-aware values would also affect any future index. | Keep scans correct. Qualify effective-value index keys if indexing is later implemented; do not add indexes for this task. | No. |
| Confirmed topology difference: native supports one direct parent; the Python reference provider supports more. | Qualify the common single-parent migration contract and explicitly refuse unsupported migration topology. A native multiple-parent design is separate. | No for the declared first contract. |
| Confirmed selective-merge contract difference for a newly copied record. [CORE-105](../gyldan-core/dev-docs/REQUIREMENTS.md#merges) limits a newly copied record that owns a selected field to its selected properties. [ENG-91](../gyldan-engine/dev-docs/REQUIREMENTS.md#merge) and [the Engine planner](../gyldan-engine/include/gyldan/engine/merge.h#L273) expand every child-local field on that record. | A named-field merge can copy additional fields when it must create the owner. Reconcile the ordinary merge contract as a separate task. The proposed migration path must verify authorized outputs or refuse. | No demonstrated blocker. Qualify migrated selective merges independently before enabling them. |

Future bulk repair tooling, a general package-distribution/deployment service,
history pruning and receipt/index optimizations require separate authorization. They
must not become prerequisites through implementation preference alone.
