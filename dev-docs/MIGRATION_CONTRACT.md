# Migration contract, phase 0

Contract ID: `gyldan.migration.v1`. Status: **ready for root review; not frozen**.
Prepared 24 November and reconciled with the plan on 25 November 2026 in lane
`migration`. Integration target `main`, alpha, with no backport. This document
specifies the planned interfaces.

The phase 0 documentation includes this contract, [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)
and the [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md). Member repositories are reference-only
until this shared gate is reviewed. Do not modify the original main checkout,
GWZ configuration, staging or commits as part of this gate. Application schema
evolution is in scope; record concept reassignment and compatibility with older
alpha software are not.

## 1. Settled behavior and selected engineering defaults

User decisions are fixed: a separate `Migration` record stores the Python
script/class and links exact old/new schemas. Python receives two distinct
objects, immutable `old` and staged `new`, with the same record UUID and concept
UUID. Copy compatible unchanged fields, run `migrator(old, new)`, validate the
target, then atomically stage values and an applied marker. Never mutate or
reclassify `old`. Earlier committed values/history remain unchanged.

An up-to-date read starts no transaction. A migrated live read on a writable
handle reuses its transaction or starts a handle-owned migration transaction.
Multiple reads share it. Commit persists conversions even without application
edits; rollback discards them. There is no per-read/per-row commit. The outer
integration owns lifecycle; converter code cannot begin/commit/rollback its
supplied transaction. Assessment starts no writer. Historical views retain
their captured schema and values. Queries and lenses use converted values before
matching/projecting, with the same captures as direct reads.

A successful conversion makes the target record current in its effective
view. Existing live Python references expose the converted fields and values
through the same object. The converter's captured source and fixed historical
views remain separate. Schema changes are prepared and checked before opening
the caller's write transaction. Staging takes that transaction explicitly.

The following are engineering defaults selected for implementation, subject to
this contract review, rather than new user-policy questions:

| Detail | Selected default and reason |
| --- | --- |
| Implicit ownership | One transaction per existing live provider endpoint. Copies sharing that endpoint share it; independently opened handles/sessions do not. Reuses current Engine ownership instead of adding a database-global transaction. |
| Explicit entry after migrated reads | `start_transaction()` and `with handle.transaction()` adopt an implicit migration transaction without another BEGIN. Nested entry into an already explicit transaction still refuses. Makes the existing Python context manager usable after a read. |
| True read-only current access | Refuse conversion requiring writes with `migration_requires_write`; never escalate permissions. Existing up-to-date reads work. Detached assessment is the explicit nonmutating way to evaluate a proposed conversion. |
| Historical access | Never starts/enlists a writer. Pre-transition views use their original definitions. A later fixed view may evaluate the transition chain visible in that view in a transient context, memoized for that captured view; it never consults today's chain or changes history. |
| Validator tightening | Under `retain_existing`, report untouched invalid values as repair needs and preserve reads and unrelated edits. Every new assignment, including assignment of the same invalid value, must pass. `require_repair` is an explicit proposal option. |
| Previously held live objects | Resolve the effective schema before field access. Refresh the same live object with the target fields and values after conversion succeeds. Qualify generated-class and backing-state refresh together. Fixed views and converter source objects keep their captured values. |
| Script loading | Store explicit UTF-8 source and class name. Instantiate the class without arguments for each invocation and call `migrator(old, new)`, which returns `None`. |
| Callback errors | Discard the failed record's complete candidate batch (the whole selected batch for explicit `run_migrations`); preserve earlier successful migrated reads and unrelated pending work. An existing transaction stays active. If outer integration just created an otherwise empty implicit transaction, it rolls that empty transaction back. |
| Metadata storage | Ordinary model concepts/properties and existing logical journal records. Markers have a handle-local lookup using existing store properties. No new physical record family or lower-library dependency is required by this contract. |

These defaults do not impose a Python sandbox, import ban or general external
side-effect prohibition. Database read-only assessment is enforceable; arbitrary
Python external effects are not described as rolled back. Python may produce
different results on another invocation: revalidate every fresh result. Cache
within the specified invocation/capture scope; do not claim trial success proves
determinism or future execution success.
The defaults here resolve the engineering options left open in the earlier
implementation plan; they do not reopen its settled user decisions.

## 2. Existing routes and exact change boundary

| Verified source | Contract use |
| --- | --- |
| [Core HandleProvider](../gyldan-core/include/gyldan/core/handle.h), [identities](../gyldan-core/include/gyldan/core/identities.h) | Retain `start_transaction`, `commit`, `rollback`, `Version`, existing property reads and full ancestry ordering. Const read methods may enlist an endpoint transaction through the provider; C++ constness is not a promise of database read-only execution. |
| [Core definitions](../gyldan-core/include/gyldan/core/definition.h), [query metadata](../gyldan-core/include/gyldan/core/cursor.h) | Reuse `PropertyDefinition`, `ConceptDescriptor`, `PropertyRef`, `ViewIdentity`, tagged `Key` and `Value`. Do not substitute string-only values or a single change number for a Version. |
| [Core Py interfaces](../gyldan-core-py/src/gyldan_core/interfaces.py), [values](../gyldan-core-py/src/gyldan_core/values.py) | Mirror existing UUID strings, `Version`, `QueryView`, `PropertyValue`, `QueryKey` and carried schema descriptors. |
| [Python transactions](../gyldan-python/src/gyldan/objects.py) | Existing context entry always begins and exit commits/rolls back. Add adoption/origin synchronization; do not add another private object-layer transaction competing with the provider. |
| [Engine transaction](../gyldan-engine/include/gyldan/engine/transaction.h), [database](../gyldan-engine/include/gyldan/engine/database.h) | Add an atomic candidate-batch attachment route. Public setters through incompatible intermediate schema states are insufficient. Existing commit journals/installs one unit. |
| [Engine queries](../gyldan-engine/include/gyldan/engine/query.h), [Core graph](../gyldan-core/include/gyldan/core/graph.h) | Matching and projection must call the same migration-aware captured reader, rather than converting only returned Python objects. |
| [Shared authority](../gyldan-shared/include/gyldan/shared/authority.h) | Existing unit authority reports `WriterBusy`; generalize private source reservations already used by Engine merge. Prove exclusion across processes before assuming new infrastructure. |
| [Shared Python native host](../gyldan-shared-py/native/module.cpp), [CMake](../gyldan-shared-py/CMakeLists.txt) | CPython already hosts native Shared calls; `ReleasedGil` exists. Add a runner callback bridge with explicit GIL/lifetime/reentry handling. This is not proof that migrations already work. |
| [Base SHA-256](../gyldan-base/include/gyldan/base/sha256.h) | Reuse `base::Sha256::Digest` and `Sha256::of`; no new hash dependency. |

Implementation members: Core, Engine, Core Py, Python, Test Py, Memory, Shared,
Shared Py, and user documentation in `gyldan`. Validator, Query, Journal,
Catalog, Files, mapped storage, Generations, Store and other lower libraries
remain reference-only. Changed requirements/callers/tests/docs must be updated
together when implementation begins. A demonstrated failure of the supported
route and separate scope authorization are needed before changing those lower
dependencies. No client changes or native multiple-parent inheritance work.

## 3. Stored vocabulary and canonical identity

### 3.1 Installation and reserved identifiers

`install_migrations()` runs inside an existing caller transaction and atomically
installs four ordinary concepts plus their property definitions. It is
idempotent if definitions exactly match; a conflicting definition refuses with
`migration_vocabulary_conflict`. It does not silently repair an installation.
Engine/Core recognize the following fixed identities. This is an ordinary
vocabulary installation, not a new journal encoding or release-data migration.

| Concept name | UUID |
| --- | --- |
| `Migration` | `a9f61e0a-8b79-5df8-b068-10a06b9f4aac` |
| `MigrationSchema` | `c786eb11-0858-5841-a29c-1b886245620e` |
| `MigrationBinding` | `f0d502b8-cd5b-544f-bd3b-eca20a7b9c19` |
| `MigrationApplied` | `80512920-38b5-59ad-b7de-6a6c4a087a14` |

Derivation is UUIDv5 using existing Core namespace
`56f5715e-1c28-51b0-9d9a-bc13c4544663` and UTF-8 name
`migration.v1/concept/<name>`. Every property definition below uses UUIDv5 of
that same namespace and `migration.v1/property/<owner>.<name>`. The ordinary
optional scalar reference `concept.migration_head` has UUID
`cf749cb5-f5da-5fc5-9e5f-9b7ea76141cb`, targets `Migration`, and points to the
latest transition visible through that concept's handle. Install it as a
compatible optional extension of the built-in concept definition; no rewriting
of existing instance values is needed.

Vocabulary records are provider-managed after installation. Migration/snapshot/
binding/applied records become immutable when committed. A future transition
creates new records and advances `migration_head` in the same guarded commit.
Direct writes that forge or mutate committed migration metadata refuse with
`immutable_migration_metadata`; replay validates their coherence. Application
schemas remain ordinary schema data, with their migration-aware publication
checks applied to direct Core mutations too.

### 3.2 Field tables

`ref(X)` means Core `concept_instance` with `target_concept=X`. `map(ref(X))`
uses existing keyed slots and UUID-text keys. All fields are unkeyed scalar
unless a map is stated. Fields are required unless explicitly optional. Text
format IDs are versioned data formats for this new feature, not compatibility
modes for earlier alpha software.

| `Migration` field | Type / value |
| --- | --- |
| `format` | string, `gyldan.migration.v1` |
| `name` | string, identifier satisfying the existing name rule |
| `concept` | ref(`concept`), subject concept; derived instances retain their actual concept UUID |
| `source_schema`, `target_schema` | ref(`MigrationSchema`), exact old and new snapshots |
| `kind` | string, `python` or `identity`; identity is the compatible-change case |
| `python_source`, `python_class` | string; required for `python`, absent for `identity`; class is a simple top-level identifier |
| `source_digest` | string, lowercase SHA-256 of exact stored source bytes; absent for identity |
| `runtime_manifest` | canonical JSON string described below; absent for identity |
| `depends_on` | optional map(ref(`Migration`)); explicit DAG edges, keyed by referenced Migration UUID |
| `input_definitions`, `output_definitions` | canonical JSON strings containing sorted property-definition UUID arrays; empty means conservative all source/target fields |
| `validator_policy` | string, `retain_existing` or `require_repair` |
| `bindings` | optional map(ref(`MigrationBinding`)), keyed by handle UUID |
| `assessment_digest` | string, canonical successful assessment/token digest |

| `MigrationSchema` field | Type / value |
| --- | --- |
| `format` | string, `gyldan.migration_schema.v1` |
| `concept` | ref(`concept`), same subject identity |
| `view` | canonical JSON string encoding the complete committed Version at which this graph is interpreted |
| `graph` | canonical JSON string of captured `ConceptDescriptor` records and property definitions, including effective inherited bindings, descendant actual classes and reached reference schemas needed by the transition |
| `digest` | string, SHA-256 of canonical graph bytes; the snapshot UUID plus digest is its identity |

The source `view` is already committed. A staged target uses the exact prepared
graph; final transaction preparation fills its `view` with the destination's
actual next change and captured ancestry before making the batch durable.
Child overlay target anchors replace the destination layer in their projected
Version; they do not invent a child commit. Reject any caller edit that changes
the prepared graph without a fresh assessment. Both graph snapshots remain
available after reopen even if live schema slots subsequently change.

| `MigrationBinding` field | Type / value |
| --- | --- |
| `format` | string, `gyldan.migration_binding.v1` |
| `migration` | ref(`Migration`) |
| `handle_uuid` | string, logical handle UUID, not a file UUID |
| `source_schema`, `target_schema` | ref(`MigrationSchema`), this handle's effective graphs |
| `source_version` | canonical full committed Version before this transition |
| `role` | string, `publisher`, `overlay` or `cow_retained` |
| `closed` | boolean, assessed closure state |
| `topology_digest`, `scan_digest` | string, SHA-256 of the token's topology and this handle's scan summary |

A retained COW binding has equal source/target schemas for immediate impact; it
does not adopt the parent's new schema. The binding is recorded in the publishing
parent. A newly created child derives its binding from its creation Version and
inherited transition path; no rewrite of every older Migration is required.

| `MigrationApplied` field | Type / value |
| --- | --- |
| `format` | string, `gyldan.migration_applied.v1` |
| `owner_uuid`, `record_uuid` | strings, owning handle and converted application record |
| `concept` | ref(`concept`), actual concept UUID, unchanged |
| `kind` | string, `converted` or `created`; created marks an instance born under the target epoch |
| `target_schema` | ref(`MigrationSchema`) |
| `source_schema` | optional ref(`MigrationSchema`); required for converted |
| `path` | canonical UUID array of applied Migration IDs in dependency order; may be empty for created |
| `source_version` | canonical full Version for converted; absent for created |
| `runtime_digest` | optional string, digest of runner manifest for converted Python paths |
| `read_set`, `retained` | canonical arrays described in sections 3.3/5; empty arrays for created |
| `writes_digest` | SHA-256 of the final owned slot patch associated with this marker in this transaction, recomputed during final preparation after subsequent user edits |

The existing handle-local store property `migration_applied`, keyed by the
canonical string `<record_uuid>/<target_schema_uuid>`, references that handle's
applied record. Store properties are not inherited or normally merged. Therefore
an inherited parent's marker alone never certifies a child. Migration-aware
merge explicitly carries/rebuilds the marker and its dependency closure; it
does not copy arbitrary store properties. New records under a migration-enabled
schema get a `created` marker in their creation transaction. Before that first
transition, source eligibility comes from the pinned binding and record creation
visibility, not from an assumed preexisting marker.

Value writes, new applied record and local store lookup are one atomic batch.
Repeated reads/opens reuse the staged/applied target epoch and create neither
duplicate markers nor duplicate history. The marker is an epoch/provenance
receipt, not a live checksum that invalidates ordinary later target-schema
edits. Replay checks its batch association and references without rerunning
Python. Historical input slots are never overwritten.

### 3.3 Canonical bytes, manifests and limits

Persist metadata JSON as UTF-8, no BOM or final newline, compact separators,
object keys sorted by UTF-8 bytes, non-ASCII characters emitted literally, and
no untyped JSON numbers. UUIDs are lowercase canonical strings. Counts, changes
and numeric literals use canonical decimal strings, with no leading plus/zero
except zero itself. Arrays with semantic ordering retain it; sets sort by UUID
or existing Core key order. SHA-256 is over those exact bytes, rendered as 64
lowercase hex digits. Original script source is stored byte-for-byte as valid
UTF-8; do not normalize its whitespace or line endings.

- Version: `[["<handle_uuid>","<change>"], ...]` in existing handle-through-root
  order, never UUID-sorted. Use the existing Version validity checks.
- Key: `["none"]`, `["boolean",true]`, `["integer","-2"]`,
  `["float","<16 lowercase binary64 hex digits>"]`, or `["text","key"]`.
  Preserve Core's float-key zero normalization and NaN refusal.
- Value: `["text","s"]`, `["integer","2"]`, `["real","<binary64 hex>"]`,
  `["bigint","2"]`, `["boolean",false]`, `["null"]`, or
  `["reference","<uuid>"]` / `["reference",null]`. Integer/real/bigint,
  model null/null reference and missing value remain distinct. Missing is
  represented by an absent slot or explicit `null` patch value, never a Value.
- Graph: an array sorted by concept UUID. Each entry has `concept_id`, `name`,
  `python_name` (string/null), ordered `extends`, and `properties`. Properties
  sort by `(name,definition UUID)` and include every current PropertyDefinition
  field, using the typed Value encoding for a default. Capture resolved
  inherited property bindings per actual concept; do not hash names alone.
- Runtime manifest: object with `runner="gyldan.python_migration.v1"`,
  `implementation` (for example `cpython`), exact `python_version`, `cache_tag`,
  `environment_digest`, and `modules`, a name-sorted array of
  `[module_name,artifact_sha256]`. The supplied host resolver attests the
  environment digest and verifies module artifacts, including native extensions.
  It never installs/upgrades dependencies implicitly. This is an identity
  contract, not a prohibition on imports. A loaded environment change invalidates
  the binding/token; an unverifiable environment refuses certification.
- Read evidence: canonical object fields `handle`, `version`, `record`,
  `definition` (UUID/null), `property`, `key`, `kind` (`slot`, `keys`, `schema`,
  `existence`), `digest`. Include missing-slot and full key-set reads as evidence;
  record the actual source layer and effective Version. Typed keys/values and
  effective definition stamps form the digest. `retained` is an array of such
  slot identities with the source value digest, not a new assignment exemption.
- Patch digest: array of `(record UUID, definition UUID, storage name, typed key,
  typed value-or-absence, output owner UUID)` rows sorted by record/property/key.

Default configurable limits: 1 MiB script UTF-8; 4 MiB per metadata string; 256
module manifest entries; 64 transition steps per record. Respect any smaller
existing provider value limit and refuse `value_too_large` before attachment.
These are feature-local validation defaults, not reasons to alter lower storage
libraries. Assessment rows stream and are not limited to one metadata string.

## 4. C++ Core/Engine interface freeze candidate

The following declarations are the proposed shared API delta, not existing
source. Put the value shapes and abstract runner in a cohesive Core migration
header; Engine implements them. Existing Core aliases (`Uuid`, `Version`,
`Value`, `Key`, `PropertyDefinition`, `ViewIdentity`, `RevisionNumber`) are reused.
The normal ModelTraits binding is the first implementation; do not redesign all
trait specializations during this work.

```cpp
namespace gyldan::core {
using MigrationDigest = base::Sha256::Digest;
enum class TransactionOrigin { explicit_user, migration_read };
enum class MigrationMode { live, assessment, historical };
enum class ValidatorRetention { retain_existing, require_repair };
enum class MigrationOutcome {
    passes_unchanged, passes_after_conversion, repair_required,
    conversion_failed, unreadable
};

struct TransactionInfo {
    Uuid attempt;
    TransactionOrigin origin;
    Version base;
    RevisionNumber logical_revision;
    bool rollback_only;
};
struct MigrationSchemaSnapshot {
    Uuid id;
    Uuid subject_concept;
    Version anchor;
    std::vector<ConceptDescriptor> graph;
    MigrationDigest digest;
};
struct PythonMigrationScript {
    std::string source;
    std::string class_name;
    std::string runtime_manifest;
    MigrationDigest source_digest;
};
struct MigrationProposal {
    Uuid subject_concept;
    std::string name;
    std::vector<ConceptDescriptor> target_graph;
    std::optional<PythonMigrationScript> script;
    std::vector<Uuid> depends_on;
    std::vector<Uuid> input_definitions;
    std::vector<Uuid> output_definitions;
    ValidatorRetention validator_policy;
};
struct MigrationReadEvidence {
    Uuid handle;
    Version version;
    Uuid record;
    std::optional<Uuid> definition;
    std::string property;
    Key key;
    std::string kind;
    MigrationDigest digest;
};
struct MigrationSlotPatch {
    Uuid definition;
    PropertyRef slot;
    std::optional<Value> value;
    Uuid output_owner;
};
struct MigrationRecordPatch {
    Uuid record;
    Uuid actual_concept;
    Uuid target_schema;
    std::vector<MigrationSlotPatch> slots;
    std::vector<MigrationReadEvidence> reads;
    std::vector<MigrationReadEvidence> retained;
};
struct MigrationInvocation {
    Uuid migration;
    Uuid database_uuid;
    Uuid handle;
    Uuid record;
    Uuid actual_concept;
    ViewIdentity source_capture;
    MigrationSchemaSnapshot source_schema;
    MigrationSchemaSnapshot target_schema;
    PythonMigrationScript script;
    MigrationMode mode;
    std::optional<Uuid> transaction;
};

class MigrationRecordReader {
  public:
    virtual ~MigrationRecordReader() = default;
    virtual Uuid record_id() const = 0;
    virtual Uuid concept_id() const = 0;
    virtual const MigrationSchemaSnapshot &schema() const = 0;
    virtual std::vector<PropertyDefinition> properties() const = 0;
    virtual std::optional<Value> try_get(std::string_view property,
                                       const Key &key) const = 0;
    virtual std::vector<Key> keys(std::string_view property) const = 0;
    virtual std::shared_ptr<const MigrationRecordReader>
    reference(Uuid target) const = 0;
};
class MigrationRecordTarget : public MigrationRecordReader {
  public:
    virtual void set(std::string_view property, const Key &key,
                     const Value &value) = 0;
    virtual void remove(std::string_view property, const Key &key) = 0;
};
class MigrationRunner {
  public:
    virtual ~MigrationRunner() = default;
    virtual std::string runtime_manifest() const = 0;
    virtual void invoke(const MigrationInvocation &invocation,
                        const MigrationRecordReader &old_record,
                        MigrationRecordTarget &new_record) = 0;
};

struct MigrationReportRow {
    Uuid handle;
    Version version;
    std::optional<Uuid> record;
    std::optional<Uuid> actual_concept;
    std::optional<Uuid> definition;
    std::string property;
    std::optional<Key> key;
    std::optional<Uuid> migration;
    MigrationOutcome outcome;
    std::string reason;
    bool blocks_publication;
};
class PreparedMigration;       // immutable owner of normalized proposal/pins
class MigrationAssessment;    // immutable token/summary plus owned source pins
using MigrationReportSink = std::function<bool(const MigrationReportRow &)>;
}
```

`PreparedMigration` exposes const `proposal()`, `proposal_digest()`,
`topology_digest()`, and `versions()` (`vector<pair<Uuid,Version>>`).
`MigrationAssessment` exposes those three digests, `versions()`, `complete()`,
`eligible()`, `counts()` (outcome/count pairs using uint64), `runtime_digest()`
and `read_set_digest()`. They own their captured readers, not live-handle
callbacks. A sink returning false cancels the scan and produces an incomplete,
ineligible assessment. No report row implies success in the absence of that
completed summary.

Add these normal-binding operations to HandleProvider/BasicHandle, with Core Py
equivalents below. Shared pointer parameters retain ownership, not raw borrowed
Python references. New APIs are intentional alpha changes; no legacy shim.

```cpp
std::optional<TransactionInfo> transaction_info() const;
void set_migration_runner(std::shared_ptr<MigrationRunner> runner);
void install_migrations();  // requires an existing transaction
PreparedMigration prepare_schema_change(const MigrationProposal &proposal) const;
MigrationAssessment check_migrations(const PreparedMigration &prepared,
                                    const MigrationReportSink &sink) const;
void stage_schema_change(const PreparedMigration &prepared,
                         const MigrationAssessment &assessment);
bool ensure_migrated(Uuid instance);  // requires supplied active transaction
```

`set_migration_runner` is endpoint-scoped and refuses during an active
transaction. Child handles and fixed captures inherit the shared runner value;
already captured readers retain their original runner. Passing null unsets it.
No runner is needed for up-to-date data or an identity transition. Missing runner
for a Python step refuses by name, rather than exposing old values under the
new schema. No native library is required to embed CPython: Shared Py supplies
the first real bridge, and native applications may inject a Python-capable runner.
`ensure_migrated` returns true only when it newly attaches a conversion; it
returns false for an already created/applied/staged target epoch. Preparation
assigns private candidate record IDs through the configured UUID source;
staging checks uniqueness before publishing them. Preparation/assessment change
no model slots, versions, journal records or markers.

Engine's internal `attach_migration_batch(vector<MigrationRecordPatch>, markers)`
validates the prospective state, then attaches it atomically to the existing
transaction's persistent pending delta and journal staging path. A failed batch
attaches none of its records. It is not a public raw-schema-validation bypass.
Direct reads/queries call internal `begin_migration_read(expected_capture)` only
when needed; callers cannot request another handle's transaction or bypass
ordinary read-only/fork/closure/stale-session guards.

## 5. Python/Core Py contracts and old/new record semantics

Core Py exports frozen dataclasses with the exact fields above, using UUID
`str`, existing `Version`, `QueryView`, `PropertyValue`/`QueryKey`, bytes digests
of length 32, tuples instead of vectors, and `None` for optional. Public
`MigrationProposal.target_graph` is `tuple[ConceptDescriptor,...]`; graph metadata
is carried, never generated Python code. A read evidence `key` is always a
`QueryKey` (including `QueryKey(None)`); a report `key=None` means no applicable
slot, which is distinct. TransactionInfo's revision is a nonnegative Python int.

Normalize existing descriptor differences explicitly: C++ property `definition`
maps to Core Py `identity`, `type` to `property_type`, and Required to `bool`.
Optional `python_name`, `shape`, `element_type`, `value_type` and `validator` use
their existing named string entries in PropertyDescriptor `metadata`;
`target_concept` is its reference-valued entry. No new Python-only property
descriptor is introduced. Concept `extends` maps to `parents`, and Core Py's
`schema_view` is the snapshot anchor. Detached target descriptors carry the
source base anchor until final preparation supplies the committed target anchor;
graph digest excludes those per-descriptor anchors because the snapshot stores
its Version separately. Counts are outcome/count tuples in declared
MigrationOutcome order. Dataclass field names otherwise match the C++ shapes.

```python
class Handle:
    def transaction_info(self) -> TransactionInfo | None: ...
    def set_migration_runner(self, runner: MigrationRunner | None) -> None: ...
    def install_migrations(self) -> None: ...
    def prepare_schema_change(self, proposal: MigrationProposal) -> PreparedMigration: ...
    def check_migrations(self, prepared: PreparedMigration,
                         report: Callable[[MigrationReportRow], bool]) -> MigrationAssessment: ...
    def stage_schema_change(self, prepared: PreparedMigration,
                             assessment: MigrationAssessment) -> None: ...
    def ensure_migrated(self, instance_id: str) -> bool: ...

class MigrationRunner(Protocol):
    def runtime_manifest(self) -> str: ...
    def invoke(self, invocation: MigrationInvocation,
               old_record: MigrationOld, new_record: MigrationNew) -> None: ...

class MigrationOld(Protocol):
    @property
    def uuid(self) -> str: ...
    @property
    def concept_uuid(self) -> str: ...
    @property
    def schema(self) -> MigrationSchemaSnapshot: ...
    def get(self, property: str, key: Key = None) -> PropertyValue | None: ...
    def keys(self, property: str) -> tuple[QueryKey, ...]: ...
    def reference(self, target_uuid: str) -> MigrationOld: ...

class MigrationNew(MigrationOld, Protocol):
    def set(self, property: str, value: PropertyValue, key: Key = None) -> None: ...
    def remove(self, property: str, key: Key = None) -> None: ...

class PersonNames:
    def migrate(self, old, new):
        new.full_name = old.first + " " + old.last
```

The protocol methods provide unambiguous raw tagged access; bridge-generated
class properties provide normal Python scalar/collection/reference conveniences
for the captured class version. Old collection wrappers and reached source
records are immutable. Keyed maps preserve `QueryKey` identity, not lossy raw
dict equality between `True`, `1` and `1.0`. Attribute setters on `new` encode
through existing PropertyValue rules. Identity/context attributes are immutable.
Source reference traversal resolves only the captured old view; target reference
values retain UUIDs and are validated in the target view. `new.reference()` is a
read-only reference lookup in that target capture, not permission to edit a
second record through the proxy. Its read evidence is included in the batch.
If that target lookup requires another conversion, evaluate it in the same
candidate context and attach its dependency patch only with the successfully
validated owner batch. Detect recursive `(record,path)` invocation as
`migration_cycle`; source-reference lookups never recurse into current migration.

Construct `old` with the source snapshot's graph/class, not the current generated
class. A newly added target field is absent on old's class. `new` has a different
class/version and independent mutable field storage. Copy fields only where
definition identity, storage binding, shape, declared type, entry type and
reference target remain compatible. Copy defaults as definition semantics, not
invented stored values. Copy collection keys/values and nulls exactly. Exclude
removed/rebound/incompatible fields; the migrator initializes them. Copying is
an in-memory baseline, not unconditional child-local writes. Explicit target
removals append ordinary tombstones; removing a definition alone does not erase
historical/raw slots (Core CORE-96).

Every conversion step runs once per `(record, source capture, path, runtime)`
within its read/transaction context. The loader compiles exact source using
`<Migration UUID>` as filename, resolves its top-level class, constructs it with
no arguments and calls `migrator(old, new)`. Non-None return is
`invalid_migration_result`. The runner accumulates actual reads/writes, validates
the full target, seals its temporary target proxy, then attaches the candidate
patch/marker. User-visible generated objects wrap validated provider state;
retaining a runner proxy cannot mutate the transaction after invocation.

Required-field/default checks belong to migration target validation, not a
general change to Engine ENG-56. An untouched legacy validator failure copied
under `retain_existing` is explicitly retained evidence and is not emitted as
a new assignment. Any script/user assignment clears retention for that slot and
must validate, even if its value is bitwise equal to the old invalid value.
Invalid rules/defaults or unsupported cross-field validators still block.

Core Py implements the provider interface. The approved `gyldan.migrations`
facade takes the caller's active transaction explicitly for staging.

```python
install(handle) -> None                         # existing transaction required
prepare_schema_change(handle, proposal) -> PreparedMigration
check_migrations(prepared, *, report=None) -> MigrationAssessment
stage_schema_change(transaction, prepared, token) -> None
run_migrations(handle, concept) -> int           # existing transaction required
```

Normalize the proposed target definition to the provider's `MigrationProposal`
using the existing concept UUID and Core Py descriptor shapes. A Python
converter supplies both source text and class name. A compatible schema-only
change can use the existing definition API without a converter. Preserve its
connection to any earlier migration path. The prepared change identifies the
publishing handle used for the scan. The facade's report exposes completion,
blocking count and the token that carries the eligible provider assessment.
Without a report sink, collect a summary rather than every value.

Before delegating to the provider's staging operation, verify that the supplied
transaction is active, belongs to the publishing endpoint, and matches the
assessed base. The provider still performs its admission checks. Staging
returns without committing. The caller ends the supplied transaction.
`run_migrations` attaches all selected records as one isolated candidate batch
and returns their converted count. It does not begin/end a transaction.
The proposed `schema_change` context can build a detached proposal through the
same API. Publication remains an explicit step in the caller's transaction.

## 6. Transaction state machine and failures

`transaction_info()` is authoritative. ObjectHandle synchronizes its wrapper
with the provider; it cannot infer transaction absence from its own cached
`_transaction` field. Add `ObjectHandle.in_transaction()`, `commit()` and
`rollback()` delegating to the same wrapper/provider lifecycle, so reads outside
a context can be ended explicitly without private backend access.

| State/event | Required transition |
| --- | --- |
| Idle + up-to-date read | Remain idle; no BEGIN, marker, callback or write. |
| Idle + live migrated read | Check runner/metadata/permissions, reserve destination writer and begin once at the exact captured base; origin `migration_read`. Convert and atomically stage batch; remain active. |
| Active + migrated read | Reuse attempt UUID, base and pending logical view. Stage in that transaction. Do not emit another BEGIN. |
| Implicit + explicit `start_transaction`/context enter | Adopt same attempt/base and change origin to `explicit_user`; no new journal record. Context now owns normal commit/rollback on exit. |
| Explicit + explicit entry | Existing `transaction_open` refusal; no nested transaction/savepoint invented. |
| Active + commit | Final target/schema/descriptor/readset validation, normal per-unit durable commit, clear active wrapper/provider state. Reads-only conversion batches are real writes. No-op current reads remain ordinary no-op commits if a caller explicitly began one. |
| Active + rollback | Discard staged conversions, markers and edits. Existing live references follow the restored view. A reverted schema edit restores prior fields. An already committed target can trigger conversion again on the next access. The existing rollback rule for newly created records and captured cursor guards still apply. |
| Implicit + ordinary user edit | Use the same transaction and normal target validation; do not start a parallel explicit transaction. |
| Handle `close()` with active implicit or explicit transaction | Refuse `transaction_open`, preserving work for explicit commit/rollback. Implicit reads cannot unexpectedly close/commit a logical handle. |
| Storage/session explicit close or destruction | Existing teardown abandons pending transactions; never commits. A close that returns successfully has discarded implicit conversion work. Preserve existing explicit close/fork/read-pin rules. |
| Transaction context normal/exceptional exit | Adopt/begin as above, then existing normal commit or exceptional rollback of the whole owned transaction, including earlier migrated reads. A body exception is not swallowed. |
| Conversion/validation exception | Discard the failed record/dependency candidate batch (the entire explicit run batch for `run_migrations`); preserve earlier successful reads, other pending work and active transaction. If this operation just created an otherwise empty implicit transaction, outer integration rolls it back and returns idle. |
| Explicit run fails on last record | None of that run attaches. Earlier unrelated pending work remains. Converter code performs no lifecycle calls. |
| Commit staging/I/O/unknown outcome | Existing StagingIOError, stale session and handle/attempt outcome protocols apply; do not auto-retry conversion or fabricate a second commit receipt. |

The first implementation is single-threaded per endpoint as existing mutable
handle use; callbacks may perform source-proxy reads but not concurrent lifecycle
operations on that endpoint. While invoking a converter, provider lifecycle calls
on its supplied endpoint refuse `migration_transaction_control`. The proxy exposes
no transaction methods. This enforces PY-102 without granting the converter
ownership of the outer transaction.

Ordinary set/remove still requires an active transaction. Before accepting an
application mutation to an older-epoch record, run `ensure_migrated` in that
transaction, then apply the new target-schema edit. This applies to direct Core
calls as well as generated Python attributes, so a late conversion cannot
overwrite already accepted target edits. New records with a created-epoch
marker skip conversion. Runner writes affect only its detached target until
the candidate validates; they are not recursive public setters.

Closed handles retain their existing read permissions. A closed live handle that
would need a new conversion writer refuses `migration_requires_write`; an already
captured historical/transient context can finish without writing. Read-only live
handles use the same refusal. Assessment explicitly evaluates with detached
objects even for read-only storage and never calls the ordinary live opener.

## 7. Captures, overlays, assessment and publication

### 7.1 Logical capture versus internal materialization

Capture committed Version plus current pending logical revision once per direct
operation/query/lens. A migration-aware reader resolves the transition graph
and memoizes converted records for that capture. Schema-only metadata lookup or
an up-to-date record does not begin a transaction. If a candidate needs migration,
begin/reuse the owner transaction at that capture before attaching any candidate.
If idle current state changed since capture, refuse `migration_capture_changed`
without attaching anything; caller can rerun. Never silently move a cursor to a
new base after emitting rows.

Internal conversion is already part of that capture's logical effective view;
attaching its identical physical patch does not increment the public logical
pending revision. Track an internal materialization counter separately. User
edits/schema edits do increment the existing logical revision. Later user edits
do not change an already captured cursor's pending snapshot. Cursor rows,
matching metadata and lens projection all read the same capture/memo rather
than reopening the current handle. A cursor that needs another attachment after
its owning transaction ended refuses `migration_context_ended`; already owned
immutable result snapshots retain existing read rules.

Each migrated candidate actually evaluated by a native predicate stages its
complete record patch/marker in the same owner transaction, even if filtered out.
Attach before yielding the converted record. Query/lens iteration creates no
per-row commit: the whole owner transaction still commits or rolls back together.
Early cursor close leaves already read/staged records in that transaction, so
committing after just `next(cursor)` persists that migrated read. A later
conversion failure discards its failed record batch and leaves earlier successful
reads staged; an enclosing transaction context exception rolls all of them back.
This is ordinary incremental reading, not a hidden query-level savepoint.

Direct record access likewise attaches before returning. Eager graph/lens
evaluation follows the same successful-read staging rule. Only explicit
`run_migrations` promises run-level all-or-none attachment: it gathers a private
multi-record candidate batch and attaches after the whole run validates.
Cancellation/errors invalidate only unaccepted candidate wrappers. No capture
can recursively start a writer while loading its old-schema input.

Preserve one canonical live Python object per record ID on its owning
ObjectHandle for migration-aware access. Resolve the target binding before
property dispatch so accessing a newly added field through an existing
reference can trigger conversion. After atomic attachment, refresh the class
and value state together, including cached values and compatible retained
collections. Writes use the target validator. Keep committed-only access
bound to the committed view and fixed access bound to the fixed view.
Cursor membership and descriptors stay captured while live objects it yields
follow their owning handle on subsequent access. This rule is the narrow
exception to the starting committed class rules for existing affected concepts
in a transaction that successfully stages a migration. See the
[A/B example](MIGRATION_IMPLEMENTATION_PLAN.md#objects-held-across-a-schema-change).

### 7.2 Effective provenance and guard token

For each affected handle pin its full committed Version; scan effective
instances including inherited subclasses, child-only subclasses and child-only
records, with nearest-layer UUID deduplication. Check unchanged/missing/default,
keyed and reference values as well as trial Python outputs. Definition errors,
unreadable views and cancellation are explicit incomplete/ineligible outcomes.
Do not keep a writer throughout assessment.

The assessment token binds normalized proposal and Python source/class/runtime
digests, schema graph digests, every assessed Version, topology/modes/closure,
actual read-set digests and complete/eligible flags. It is process-owned evidence
with pins, not a bearer token accepted from arbitrary JSON. Topology includes
the publishing ancestry and affected overlay subtree plus relevant COW states.

Old input in an overlay is that handle's effective source: local old overrides
plus exact ancestor values in its binding, not a parent's converted outputs.
An explicitly assigned output conservatively depends on the entire invocation
read set; a copied output depends on its individual input slot/binding. Preserve
inherited output ownership only when source bindings and result match the
parent; otherwise the output is local. Child-only records stay local. Do not
copy every inherited compatible value into the child merely to apply a marker.
COW keeps its captured schema until separately assessed adoption/merge.

Order Migration records by source/target edges and `depends_on`; reject cycles,
missing edges, competing output writers without an explicit order, or ambiguous
parent/child paths. Python statement order inside one class is the class's own
execution; a separate expression evaluator is not introduced. Dynamic source
reads add evidence. A source that cannot be tied to a captured Version cannot
certify publication. New runtime/dependency identities invalidate the token.

At staging, require an existing destination transaction with the token's base.
Reuse its writer; nonblockingly reserve all other relevant units in UUID order.
On contention release extra reservations and preserve the caller transaction.
Refresh topology, versions and closure under those reservations; any mismatch
invalidates the token, including newly created/closed children and unrelated
writes. On an expanded admission set, release extras and retry ordered
nonblocking acquisition. Do not wait holding an out-of-order destination writer.
Seal proposal/source bindings and check them again during final preparation.

Publish only the destination parent's schema, Migration/snapshots/bindings and
its own patches/markers in one ordinary journaled commit. No child commit or
simultaneous persisted cutover is promised. Holds exclude every operation that
can invalidate the token, including cross-process child creation, merge and
close; otherwise that publication case remains gated. Overlay reads interpret
the new parent metadata; COW reads keep their old captured graph. Reopen/replay
must reconstruct source versions without retained live-process pins.

Use the [per-hop merge rules](MIGRATION_IMPLEMENTATION_PLAN.md#schema-and-record-rules-for-each-merge-hop).
Validate compatible selected values directly. When conversion is required,
resolve the approved path from the record's actual source to the prospective
destination and validate its authorized mapped outputs. A missing path or
selection dependency refuses `migration_dependency_missing`. An unresolved
divergent path or conflict involving conversion inputs or outputs refuses
`migration_conflict`. Treat schema changes and their required dependencies as
one publication. Each direct-parent hop publishes only its destination and
preserves the child. Bulk-run and merge integration follow the read and
publication gates.

## 8. Errors, bridge proofs and ownership freeze

Add named Core faults with matching Core Py reasons; keep existing I/O failure
types and handle/attempt UUID fields. `MigrationFailed` extends Core Py
`NotAcceptable`; `SchemaChanged` extends `NotAllowed`. A MigrationFailed carries
`migration_uuid`, `handle_uuid`, optional `record_uuid`, optional property/key,
phase (`load`, `copy`, `execute`, `validate`, `attach`) and the original Python
exception as `__cause__`. Do not match exception text. KeyboardInterrupt and
async cancellation discard the operation batch and propagate as cancellation;
they are not converted into successful or incomplete commits.

| Error family | Named reasons |
| --- | --- |
| Value/definition | `migration_vocabulary_conflict`, `invalid_migration`, `invalid_migration_result`, `migration_cycle`, `migration_conflict`, `migration_dependency_missing`, `migration_failed` |
| State | `schema_changed`, `migration_requires_write`, `migration_runner_unavailable`, `migration_runtime_mismatch`, `migration_dependency_changed`, `migration_capture_changed`, `migration_context_ended`, `migration_transaction_control`, `immutable_migration_metadata`, `migration_token_stale`, `migration_scan_incomplete` |

The loader validates source digest/UTF-8, manifest identity, class availability,
callability and result shape. Module/class/load exceptions surface in phase
`load`; missing/mismatched runtime/dependency identity uses the named state
reason. Source changes require a new immutable Migration record, not editing
the committed class in place. Do not reload a different module under an already
certified runner identity. Current script/global external behavior is not
claimed to be rollbackable or deterministic.

Required implementation proofs, **not current capabilities**:

| Gate | Concrete acceptance evidence | Owner |
| --- | --- | --- |
| G1 old/new/copy | Python class sees old fields through old class, new fields through a distinct target class; compatible scalar/keyed/reference data copies; removed/rebound fields do not; old mutation and aliases are impossible. UUID/concept unchanged. | A + D |
| Live object and explicit staging | An existing live alias reads an added field after conversion without another lookup. Commit and rollback update aliases as the plan specifies. Staging requires the supplied active transaction on the publishing handle and caller rollback discards the schema and Migration record together. | A + C + D |
| G2 assessment | Same script executes with detached context; no transaction/writer, journal, marker or recursive current-schema migration, including failure/cancellation and read-only storage. | A |
| G3 transaction | Current read starts none; several migrated reads begin once/reuse; explicit context adopts; no-edit commit persists; rollback and first-read failure cleanup follow section 6. | C + D |
| G4 real Python native bridge | Native predicate on derived field and lens membership/projection invoke the real stored Python class before testing. Shared Py retains runner/proxy lifetime, acquires/releases GIL correctly and reenters source reads without locks deadlocking. A runner double alone does not pass. | B + D |
| G5 capture/batch | Many candidates, filtered-out rows, user edits after cursor capture, partial iteration, cancellation and commit/rollback preserve section 7 captures and operation atomicity. Direct/query/lens agree. | B + C + D |
| G6 guards | Two Shared processes race data/schema writes, new/closed children and ancestor commits against final recheck; reservation prevents stale publication or refuses it. Only parent commits. | C |
| G7 persistence | Reopen and journal rebuild retain schema snapshots/source bindings; crash/unknown outcome restores both patch/marker or neither; replay never reruns materialized Python. | B + C + D |
| G8 closure | COW adoption and selected/all merge carry dependencies, reject divergent paths/inputs and publish one destination without changing child. | B + C after G1–G7 |

Four bounded assignments after root freezes this contract:

- **A — Python authoring and assessment:** Python class loading/runner/facade;
  detached Engine proposal/scan modules; report/token generation. Own source
  loading and assessment, not Engine publication entry points. Add matching
  requirement updates for those behaviors.
- **B — effective reads and metadata:** Core migration value/runner types;
  Engine migration-aware reader, copy/provenance, snapshots/marker interpretation,
  query/graph capture adapters and replay validation; Memory binding. Own the
  Core shared contract header and reader modules; supply C's batch adapter.
- **C — transactions and publication:** Engine endpoint origin/adoption,
  atomic attach/final preparation, implicit lifecycle, admission and Shared
  authority/durability. Own changes to shared transaction/database assembly
  entry points; do not let B edit those files concurrently.
- **D — Python bridge and conformance:** Core Py mirrored dataclasses/ABCs,
  Shared Py native callback/proxies, Python ObjectHandle synchronization and
  old-object checks, Test Py independent state semantics and joint fixtures.
  Consume A's real loader and B's reader contract, not a second migration engine.

A–D can build against frozen runner/value/batch interfaces concurrently.
Contract edits go through one integration owner before consumer updates.
Source publication remains disabled until G1–G7 pass; the minimal read-triggered
patch/marker path is required before enabling an incompatible schema. Broader
materialization and G8 integrate afterward. No stream may widen scope because
its isolated approach fails. Fast syntax-aware checks for touched C-style control
bodies and explicit conditional boundaries must inspect disabled branches too.

**Phase 0 result:** contract is concrete and ready for root review/freeze.
No unresolved user-policy question blocks starting the four bounded streams
after that review. G1–G8 remain implementation gates; none is claimed passed.
