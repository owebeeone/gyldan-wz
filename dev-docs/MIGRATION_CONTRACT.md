# Migration contract, phase 0

Contract ID `gyldan.migration.v1`. **Operator-authorized redesign for Phase 0 review.**
Prepared 24 November and reconciled with the plan on 25 November 2026.
The working branch and integration target are `main` for alpha. This document
specifies the planned interfaces.

The phase 0 documentation includes this contract, [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)
and the [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md). Member
repositories serve as references during phase 0 review. Application schema
evolution preserves each record's concept and identity. Release-format
compatibility with older alpha software is outside this design.

**Alpha support scope.** A supported converter derives its result from the
record it is migrating. The callback API can open another record, and doing
so puts the conversion result outside the correctness and consistency
guarantee. This is a known limitation accepted by the operator. It adds no
gate to the implementation plan. This scope applies to the traversal
mechanics and qualification examples below.
[Phase 2 operator acceptance](IMPLEMENTATION_STATUS.md#phase-2-operator-acceptance)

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
| Permanently closed or retained failure views | Evaluate through a transient context when their readable capture requires a conversion. Resolve only the schema, values and dependencies in that capture. |
| Validator tightening | Python proposals default to `require_repair`, which blocks approval while affected stored values fail validation. With deprecated `retain_existing` explicitly selected, report untouched invalid values as repair needs and preserve reads and unrelated edits. Every new assignment, including assignment of the same invalid value, must pass under either policy. |
| Previously held live objects | Resolve the effective schema before field access. Refresh the same live object with the target fields and values after conversion succeeds. Qualify generated-class and backing-state refresh together. Fixed views and converter source objects keep their captured values. |
| Script loading | Store explicit UTF-8 source and class name. Instantiate the class without arguments for each invocation and call `migrator(old, new)`, which returns `None`. |
| Callback errors | Discard the failed record's complete candidate batch (the whole selected batch for explicit `run_migrations`); preserve earlier successful migrated reads and unrelated pending work. An existing transaction stays active. If outer integration just created an otherwise empty implicit transaction, it rolls that empty transaction back. |
| Metadata storage | Ordinary model concepts/properties and existing logical journal records. Markers have a handle-local lookup using existing store properties. No new physical record family or lower-library dependency is required by this contract. |

Configure a runner only for migration source that the host trusts to execute
with its normal Python process permissions. Section 6 defines the supported
Gyldan API mutations refused during a callback. The execution contract permits
imports and code can have external effects. Python may produce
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

A retained COW binding has equal source/target schemas for immediate impact
and is recorded in the publishing parent. A newly created child derives its
binding from its creation Version and visible transition path. A local COW
publication uses its own effective source and target graph. Its parent data
ancestry stays at creation, including for recovery.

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
| `writes_digest` | SHA-256 of the finalized ordered patch and map witnesses, including applicable later target-epoch edits in the same attempt |

The existing handle-local store property `migration_applied`, keyed by the
canonical string `<record_uuid>/<target_schema_uuid>`, references that handle's
applied record. Store properties are not inherited or normally merged. Therefore
an ancestor's marker is evidence for that layer only. Inherit already-current
ancestor slots through ordinary visibility when the receiving overlay has no
local old-epoch state requiring a conversion (§7.2). Migration-aware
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
and object keys sorted by the unsigned bytes of their unescaped UTF-8 names.
Reject invalid UTF-8, unpaired surrogates and duplicate object keys. Escape only
quotation marks, reverse solidus and the C0 controls. Escape quotation marks and
reverse solidus as `\"` and `\\`, use `\b`, `\t`, `\n`, `\f`, `\r` for their five
controls, and use `\u00xx` with lowercase hex for the remaining C0 controls.
Emit solidus and every other Unicode scalar literally. No untyped JSON numbers
appear in this encoding. UUIDs are lowercase canonical strings. Counts, changes
and numeric literals use canonical decimal strings, with no leading plus/zero
except zero itself. Arrays with semantic ordering retain it. ID sets sort
canonical UUID strings and reject duplicates in persisted input. Module
manifests sort unique names using unsigned UTF-8 byte order. Read evidence
sets sort the unsigned bytes of complete canonical rows and deduplicate exact
repeats. A patch has at most one row for each owner, record, binding and key.
Reject duplicate semantic keys where an array represents a mapping.
SHA-256 is over those exact bytes, rendered as 64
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
  sort by `(UTF-8 name,definition UUID)` and include every current
  PropertyDefinition field by its C++ name. This encoding of a single property
  is called a Definition. Use a boolean for `required`, the stable Core property
  type name for `type`, and the typed Value encoding for nonmissing defaults.
  Optional fields without values are JSON null. Capture resolved
  inherited property bindings per actual concept; do not hash names alone.
- Topology: array sorted by handle UUID. Each entry has `handle`, `parent`
  (UUID/null), `mode` (`overlay`, `cow` or `root`), `closed` (boolean) and
  `version` (full Version as above). Record each handle once.
- Proposal: object whose keys match the normalized MigrationProposal fields.
  Store `target_graph` as a Graph, `script` as null or a script object with
  the declared fields. Encode digests in lowercase hex. Store the manifest
  as the canonical text described below.
- Runtime manifest: object with `runner="gyldan.python_migration.v1"`,
  `implementation` (for example `cpython`), exact `python_version`, `cache_tag`,
  `environment_digest`, and `modules`, a name-sorted array of
  `[module_name,artifact_sha256]`. The supplied host resolver attests the
  environment digest and verifies module artifacts, including native extensions.
  It never installs/upgrades dependencies implicitly. This is an identity
  contract, not a prohibition on imports. A loaded environment change invalidates
  the binding/token; an unverifiable environment refuses certification.
- Patch digest uses `['gyldan.migration.ordered_patch.v1', patch_rows, map_witnesses]`.
  Each row holds the record UUID, definition UUID, storage name, typed key,
  typed value or absence, output owner UUID, final placement or null, and
  lowercase repeat-recipe hex or null. Sort by record UUID, definition UUID,
  UTF-8 storage name, Core key order and owner UUID. Each witness names the
  record UUID, effective definition UUID and storage name, followed by its
  final visible traversal. A witness for an empty map carries `[]`. A retired
  binding carries null. Sort witnesses by record UUID, definition UUID and
  UTF-8 storage name. A persisted activation supplies placement and repeat
  provenance together when that activation owns the position.

Hash each preimage below using SHA-256 of canonical JSON. Labels in the first
array column are literal strings and domain-separate those digests.

| Digest | Exact preimage |
| --- | --- |
| A raw read's `digest` | `["gyldan.migration.read.v1",kind,payload]`, with the payload table below |
| An ordered map read's `digest` | `["gyldan.migration.ordered_keys.v1","ordered_keys",payload]` |
| Read-set digest | `["gyldan.migration.read_set.v1",rows]`, with all canonical ReadEvidence rows sorted and deduplicated by complete canonical bytes |
| A binding's `scan_digest` | `["gyldan.migration.scan.v1",handle,version,source_graph_digest,target_graph_digest,read_set_digest,counts,blocking_count]` |
| `assessment_digest` | `["gyldan.migration.assessment.v1",proposal_digest,topology_digest,runtime_digest,read_set_digest,scans,counts,blocking_count,complete,eligible]` |

Use the canonical Version for `version`, canonical JSON of Graph, Topology
and Proposal for the corresponding digests, and lowercase hex for all digest
elements. Use the manifest digest for `runtime_digest`, or JSON null if the
assessment invoked no Python. The read-set digest in a scan covers rows
with that `handle`; the assessment read-set digest covers all scan rows.
The assessment `scans` array has one `[handle,scan_digest]` entry per scanned
handle, sorted by UUID. Reject duplicate handles. Counts are always decimal
strings, including zero. `counts` has five elements in declared MigrationOutcome
order, counting each delivered report row once. `blocking_count` counts its
blocking subset. The final two elements are JSON booleans. Only complete,
eligible assessments can be persisted as publication evidence.

ReadEvidence is the canonical object with keys `handle`, `version`, `record`,
`definition`, `property`, `key`, `kind`, `step`, `side` and `digest`.
`handle` identifies the scanned or receiving view. `version` is its pinned
effective Version. `step` identifies the invoking transition. `side` is
`source` or `target`. `definition` is the binding UUID or null.
Use an empty `property` and `["none"]` for `schema` and `existence` reads.
Use `["none"]` for the key of a full `keys` read. A read origin is
`["layer",uuid]` when resolution found a slot, including a masking tombstone,
or `["step",uuid]` for an output computed in the detached path. Use JSON null
for absence without a supplying layer or step.

| Read kind | Exact payload |
| --- | --- |
| `slot` | `[definition_or_null,typed_value_or_null,origin]`. An absent value is bare JSON null, a stored model null uses the Value encoding. |
| `keys` | `[definition_or_null,entries]`; each entry is `[typed_key,origin]` for a returned effective key, sorted by Core key order. An empty key set is `[]`. |
| `ordered_keys` | `[definition_or_null,entries]`; each entry is `[typed_key,origin,placement]` in effective map traversal order. A durable placement is `["durable",origin_uuid,decimal_rank]`. A provisional placement is `["provisional",recipe_digest,decimal_position]`. |
| `schema` | `[actual_concept_uuid_or_null,graph_digest_or_null]` for the resolved effective definition graph. |
| `existence` | `[actual_concept_uuid_or_null,origin]` with both elements null for an absent record. |

`definition_or_null` is the complete Definition or JSON null for a missing
binding. The read row carries the property and key used for resolution. Hash
the observed payload even for absence so missing and tombstoned slots give
distinct evidence. `retained` uses the same canonical read rows and ordering.

The cross-provider golden fixtures must include a literal slash, quote,
reverse solidus, short-form control, hex-escaped control and non-ASCII text,
plus reordered/duplicate read evidence. Check normalization of signed-zero
keys and the distinction among boolean, integer, real and text keys.
For the tagged text value containing `a/b`, quotation mark, reverse solidus,
U+000A, U+0001 and U+00E9 in that order, the expected bytes in hex are
`5b2274657874222c22612f625c225c5c5c6e5c7530303031c3a9225d`. The SHA-256 is
`f99b73ed8530539c4ff94207ff653aea874c0e774c901aae98da013ea059a2f8`.

For a nested digest fixture, let `U(n)` be
`00000000-0000-4000-8000-` followed by `n` padded to 12 decimal digits.
Use handles `U(1)`, `U(2)` with Versions
`[[U(1),"1"]]` and `[[U(2),"0"],[U(1),"1"]]` respectively. Both read rows
use record `U(3)`, step `U(4)`, side `source` and key `["none"]`.
On the first handle read slot `missing` with definition and all three
payload entries null. On the second read the `keys` of `parts` with
definition `U(5)`, type `string`, required false, shape `map` and all other
metadata null. The entries are `["text","a"]` and `["text","b"]`, both
with origin `["layer",U(1)]`. Use synthetic source and target graph digests
of 64 `e` and 64 `f` characters, respectively, for each scan. Count one
`passes_unchanged` on the first handle and one nonblocking `repair_required`
on the second. The assessment is complete and eligible, with no runtime
digest. Use 64 `a` characters for the proposal digest and 64 `b` for topology.

| Fixture digest | SHA-256 |
| --- | --- |
| Missing slot | `9cb6fbfec07844dfc384b6388f4e9209ac87f46114f0920b73e7629d0ca2a889` |
| Full key set | `894999a70b90dbf7d07df17b66a8dbcc4cb16be143648e8588a4a21862830f66` |
| Read set, including when the second row is repeated and supplied first | `eef41ede059baab892514cd4c087fe7861d18270c2b7536c00d88e93ca609309` |
| First handle scan | `b8a4856c0083226f13d2b0dda95576b8de92562a2f8898493fb65899e2570982` |
| Second handle scan | `10887748a31feb09fdf787110c77d698c9c7a283db08cfb774a0824774cb7df9` |
| Assessment | `a681fe4e7e397f0d0473ba252a7a431dc5ae3904edb68a7067f288b4a4faca87` |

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
    Uuid step;
    std::string side;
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
    Uuid database_uuid;
    Uuid handle;
    std::string handle_label;
    Version version;
    std::optional<Uuid> record;
    std::optional<Uuid> actual_concept;
    std::optional<Uuid> definition;
    std::string property;
    std::optional<Key> key;
    std::optional<Uuid> migration;
    std::optional<Uuid> step;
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
`MigrationAssessment` exposes `proposal_digest()`, `topology_digest()`,
`runtime_digest()`, `read_set_digest()`, `versions()`, `complete()`, `eligible()`,
`counts()` (outcome/count pairs using uint64) and `blocking_count()` (uint64).
They own their captured readers and carry opaque issuing runtime database and
publishing endpoint identities. Assessment is bound to the exact prepared
change. The sink receives each row once in scan order. Returning true continues,
false stops after counting the delivered row and returns an incomplete,
ineligible assessment. A raised exception propagates. `eligible()` means that
the scan is complete and has zero blocking rows. A retained invalid value
under `retain_existing` therefore increases the repair count without increasing
the blocking count.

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
void stage_schema_change(Uuid expected_attempt, const PreparedMigration &prepared,
                         const MigrationAssessment &assessment);
bool ensure_migrated(Uuid instance);  // requires an active transaction
std::size_t run_migrations(const Uuid &concept_id);  // requires an active transaction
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
    def stage_schema_change(self, expected_attempt: str, prepared: PreparedMigration,
                             assessment: MigrationAssessment) -> None: ...
    def ensure_migrated(self, instance_id: str) -> bool: ...
    def run_migrations(self, concept_id: str) -> int: ...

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
    def migrator(self, old, new):
        new.full_name = old.given_name + " " + old.family_name
```

The protocol methods are on separate raw views supplied to the host runner.
The script receives generated records with normal Python field access.
It can import `migration_view(record)` from `gyldan.migrations` to obtain the
corresponding raw read or target view with tagged values, typed keys, identity
and schema. Raw members such as `get`, `set`, `schema` and `uuid` reserve no
application field names. Attribute reads use the class's usual defaults.
Raw `get` distinguishes missing slots from stored nulls. Both forms record
the evidence needed to validate the candidate. Generated maps use their
effective insertion order. Raw `keys` keeps its canonical key order.
An express generated map replacement gives its surviving members placement
intent. An in-place edit gives placement intent to an insertion or move.
Old collection wrappers and
reached source records are immutable. Keyed maps preserve `QueryKey` identity, not lossy raw
dict equality between `True`, `1` and `1.0`. Attribute setters on `new` encode
through existing PropertyValue rules. Identity/context attributes are immutable.
Target reference values retain UUIDs and are validated in the target view.
The callback traversal mechanics here describe the known unsupported behavior.
Source reference traversal resolves only the captured old view. Calling
`migration_view(new).reference()` looks up a read-only record in that target
capture. Its read evidence is included in the batch.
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
no arguments and calls `instance.migrator(old, new)`. Non-None return is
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
@dataclass(frozen=True)
class MigrationReport:
    complete: bool
    eligible: bool
    blocking_count: int
    counts: tuple[tuple[MigrationOutcome, int], ...]
    token: MigrationAssessment | None

configure_runner(handle) -> None                 # idle endpoint, built-in runner
configure_runner(handle, runner) -> None         # idle endpoint, supplied runner or None
install(handle) -> None                         # existing transaction required
prepare_schema_change(handle, proposal) -> PreparedMigration
check_migrations(prepared, *, report=None) -> MigrationReport
stage_schema_change(transaction, prepared, token) -> None
run_migrations(handle, concept) -> int           # existing transaction required
```

Normalize the proposed target definition to the provider's `MigrationProposal`
using the existing concept UUID and Core Py descriptor shapes. A Python
converter supplies both source text and class name. The facade uses the supplied
`name`, defaulting to `migration`, and validates it as an identifier. Migration
UUIDs identify transitions, so repeated display names are allowed. The default
validator policy is `require_repair` for mapping and typed Python proposals.
The deprecated `retain_existing` policy requires an explicit selection.
A compatible schema-only change can use the existing definition API under
the rule in §7.2. The prepared change identifies
the publishing endpoint used for the scan. The facade returns the provider
assessment in `token` only when `eligible` is true. Without a report sink,
collect the summary without retaining rows.

For a trusted database, call `configure_runner(handle)` on the idle
`ObjectHandle` before installing or checking Python migrations. Omission of
`runner` selects the built-in stored-source runner with its verified host
runtime identity. Explicit `configure_runner(handle, None)` clears the
idle endpoint's runner. Existing captures retain their runner. A later read
that needs Python on the unconfigured endpoint refuses
`migration_runner_unavailable`. Call `install(handle)` inside a normal transaction once
before preparing changes. Installation is idempotent. On reopen, configure
the runner on the new idle endpoint before Python conversion or assessment.
The built-in runner identifies the interpreter, intrinsic Gyldan conversion
code and declared dependency artifacts through its host resolver. A
self-contained converter needs no extra module declarations. An application
that uses additional modules supplies their verified identities through the
runner's resolver. Unverifiable dependencies refuse certification.
Fixed and child captures inherit the runner as specified above. Configuration
does not execute a migration. Rollback undoes a staged change and its
conversions. Reversal of a committed change is a new, assessed transition
that preserves history.

Before delegating to the provider's staging operation, verify that the supplied
transaction is active, belongs to the publishing endpoint, and matches the
assessed base. Include all caller-pending edits in source checks. The Python
facade may flush previously accepted edits using its normal transaction flush
before delegation, preserving their logical state. Pass the exact expected
transaction attempt UUID. The provider independently verifies that attempt,
the database runtime, endpoint, prepared change and assessment before acquiring
any additional authority. Staging
returns without committing. The caller ends the supplied transaction.
`run_migrations` selects records of the concept and its descendants in one
captured view. It attaches all newly converted records as one isolated batch and
returns their count. The caller owns transaction begin, commit and rollback.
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
handle use. A scope established before loading or invoking user Python and
cleared on every exit rejects reentrant lifecycle and mutation through supported
Gyldan facade and provider APIs in that callback's synchronous execution context. It
covers independently opened endpoints and pending mutation on an already
active transaction, as well as begin, commit, rollback, close and merge.
Check the scope at the first mutation point, including generated scalar
setters, list/map/collection edits and any other facade path that can buffer
transaction state before calling a provider. A warm working buffer or equal
input does not bypass this check. Apply the same guard before provider-native
mutation entry and while loading or invoking custom runners. Apply it when
delivering an assessment report row to a caller-supplied sink as well.
Treat a live read that would enlist a writer or attach a candidate as a
mutation too. Refuse with `migration_transaction_control` before changing any
facade or provider state. Reads and detached target proxy edits remain available. The
proxies expose no transaction methods. Apply the scope during assessment,
live, historical and bulk invocations. This scope governs supported Gyldan API
reentry, and other clients can still operate concurrently through normal
admission. Arbitrary execution outside the callback context is governed by
the host's trust decision in §1.

Ordinary set/remove still requires an active transaction. Before accepting an
application mutation to an older-epoch record, run `ensure_migrated` in that
transaction, then apply the new target-schema edit. This applies to direct Core
calls as well as generated Python attributes, so a late conversion cannot
overwrite already accepted target edits. New records with a created-epoch
marker skip conversion. Runner writes affect only its detached target until
the candidate validates; they are not recursive public setters.

A permanently closed unit retains ordinary read behavior, including live
overlay inheritance. A read that needs conversion evaluates transiently
against its one captured view. An endpoint retaining a readable capture after
commit I/O failure likewise uses that retained capture in a transient context.
It does not attach anything, reopen a writer or determine the commit outcome.
A live endpoint in an open unit with read-only storage permissions refuses
conversion requiring writes with `migration_requires_write`. Assessment uses
detached objects even for read-only storage and never calls the ordinary live
opener.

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

Before attaching a complete candidate/dependency batch, compare with the live
owner attempt and its current target epoch and input provenance. Reuse a
matching materialization already attached by that attempt, including one
followed by a target edit. The cursor reads its captured conversion result,
using the matching conversion baseline when available, and preserves the live
record's subsequent edits and marker. A journal marker's final writes digest
is not the conversion baseline. If the batch still requires attachment and
an intervening relevant logical edit changed a binding, observed input or an
affected output so that attachment would conflict, refuse
`migration_capture_changed` before changing the transaction or emitting the
candidate. An unrelated logical edit permits attachment when the dependencies
and outputs still match. These checks apply to each record in an atomic
dependency batch, including target reference reads.

Each migrated candidate actually evaluated by a native predicate stages its
complete record patch/marker in the same owner transaction or reuses an eligible
materialization, even if filtered out.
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

Lens tracking records effective transition and schema dependencies even when
no application slot changed. A transition or relevant definition-graph change
between the old and new captures invalidates reuse for affected selections.
The first implementation can reevaluate the entire selection and compute its
delta. Check inherited schema changes against the effective ancestry and
preserve unchanged COW captures. Both the query and graph paths propagate
conversion and admission failures. An outward reference lookup or projection
must not treat such a failure as an ordinary absent value.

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
If the committed source already has a lazy transition, reconstruct that source
using its saved edges in the detached capture. Use it as the exact input to
the proposed step, without enlisting an endpoint or staging older conversions.

The assessment token binds normalized proposal and Python source/class/runtime
digests, schema graph digests, every assessed Version, topology/modes/closure,
actual read-set digests and complete/eligible flags. It is process-owned evidence
with pins, not a bearer token accepted from arbitrary JSON. Topology includes
the publishing ancestry and affected overlay subtree plus relevant COW states.
Cap the authority of a prepared change and its token to the opaque runtime
database identity and exact live endpoint that prepared it. Persisted UUIDs,
matching histories and matching Version pairs do not establish this identity.
Read-only or fixed preparations can report findings but cannot authorize staging
on a different writable endpoint. Prepare and assess there to obtain a token
for publication.

An overlay sees the parent schema and Migration records through ordinary
visibility in the read capture. An already-current inherited record with no
local old-epoch state requiring conversion continues ordinary inheritance.
Determine that from the ancestor's proven epoch, effective bindings and local
source state, including local overrides and tombstones. Matching committed
inputs by themselves never certify a virtual ancestor result as current.

When the overlay executes a conversion, its old input comes from its effective
source in the recorded binding, including local overrides and captured ancestor
inputs. Stage every final assigned output or explicit removal that survives the
path as an ordinary local slot write or tombstone in the overlay. An
assignment equal to an inherited value still establishes local ownership.
Apply no-op elision only when it preserves that ownership and the accepted
value. Preserve compatible untouched inherited slots without copying them.
An explicitly assigned output conservatively depends on the entire invocation
read set. A copied slot depends on its individual input binding.
Commit the owned writes and receipt together. Reopen and replay restore
the accepted writes without calling Python. They shadow later parent writes
and tombstones through ordinary slot resolution. No writer is opened on the
parent. A transient historical or closed read follows §6 and creates neither
write nor receipt.

Order Migration records by source/target edges and `depends_on`; reject cycles,
missing edges, competing output writers without an explicit order, or ambiguous
parent/child paths. Publish each independently authored transition with its own
committed old and new definition. The staging API publishes one transition at
a time. A chain of separately committed edges can have any supported length.

A record can traverse the unmaterialized suffix of that chain in a single
conversion. Start from the receiving handle's immutable captured record at
its proven source epoch. Validate each step against its exact target graph.
Freeze its detached result and pass that result as the next step's immutable
input, using the next edge's exact source definition and any verified compatible
tail. The path's exact definition Versions describe schemas. They do not
substitute ancestor or committed intermediate values for earlier detached
outputs. Retain only the final owned slot patch and ordered receipt on success,
in a single atomic attachment. A failed step attaches none of that record
batch. Intermediate results have the same logical record and concept IDs,
with no application record or durable intermediate storage revision. Validate
reads from detached results against their producing step and the same captured
dependencies. New runtime/dependency identities invalidate assessment.

Preflight and final attachment use the same effective target projection
check. Compile a detached candidate to ordinary slot effects. In the same
capture, check typed values, absences, and complete key sets under every
effective target binding. Converted fields must match the validated result.
Resolve untouched compatible fields using ordinary effective target visibility
and preserve their ownership. The check covers scalar, keyed and reference
access before query matching or lens evaluation.

An old physical slot can share a storage name and key with a different
target binding, including after an intervening transition removed the
definition. If it would expose a value excluded by the detached result, the
final patch masks it with an ordinary tombstone in the receiving layer.
Include that effect in validation and the receipt's writes digest. Simulate
the same mask for transient reads. When the effect cannot be represented or
authorized, preflight reports a blocking `invalid_migration_result`; final
attachment likewise refuses the entire batch before changing the transaction.
Keep earlier fixed views intact and preserve ordinary raw reads of removed
fields whose names have no effective target binding. A stale cursor makes
no attachment that would overwrite a newer valid target edit (§7.1).

Check structural overlay fallback separately from projecting existing slots.
For each affected concept and changed storage name, compare the prospective
effective binding of each inheriting overlay with the bindings of ancestors
whose new writes at that name can reach it through live overlay links. Refuse with
`migration_conflict` if the proposal would introduce a path by which an
ordinary future ancestor write could reach an incompatible overlay binding.
A shared name or value type alone does not prove compatibility. In particular,
an empty slot, an empty key set, or tombstones for today's keys do not prove
a live fallback safe. The initial implementation refuses such a newly
incompatible path during detached preflight. Recheck it under the same
publication reservations. Apply the structural check to compatible direct
schema edits and schema-changing merges as well. COW's fixed parent ancestry
has no live fallback across its creation boundary. Compatible untouched
overlay fields keep ordinary inheritance.

At staging, require an existing destination transaction with the token's base.
Reuse its writer; nonblockingly reserve all other relevant units in UUID order.
On contention release extra reservations and preserve the caller transaction.
Refresh topology, versions and closure under those reservations; any mismatch
invalidates the token, including newly created/closed children and unrelated
writes in the assessed views. For a COW proposal, recheck the exact captured
ancestor coordinates and receiving topology. Newer ancestor data outside that
captured ancestry does not advance the COW source. On an expanded admission set,
release extras and retry ordered
nonblocking acquisition. Do not wait holding an out-of-order destination writer.
At admission compare the caller's pending old-epoch delta with the assessed
schema and input evidence. Refuse changes that affect captured slots,
key sets, observed map placements, definition bindings, reference visibility, or the assessed record set,
including relevant creations. Unrelated pending edits survive. Seal the proposal
and source against those same dependencies and check the seal during final
preparation. Post-stage target-schema edits and creations are valid ordinary
work after their required conversions. Keep them in the target epoch and
validate them normally. The final preparation checks the old-epoch effects
against the sealed observations separately, including when a target edit uses
the same physical address. A change
that does modify the assessed source or prepared graph needs fresh assessment
and cannot publish through this attempt's old token.

Publish only the receiving handle's schema, Migration/snapshots/bindings and
its own patches/markers in one ordinary journaled commit. No child commit or
simultaneous persisted cutover is promised. Holds exclude every operation that
can invalidate the token, including cross-process child creation, merge and
close; otherwise that publication case remains gated. Overlay reads interpret
the new parent metadata; COW reads keep their old captured graph. Reopen and
replay validate exact source history for the receiving handle and the actual
causal source dependencies of the publication using ordinary journal
coordinates.

Descendant bindings saved by an ancestor publication are assessment evidence.
Owner-only replay validates their encoding, UUID/Version structure, graph
digests, and internal references from the owner's journal. A descendant
listed only in that evidence does not add a causal replay dependency. Before
using a binding for a selected descendant's replay or fresh conversion,
resolve its exact required source coordinates and refuse absent or mismatched
required history. The same distinction applies to committed merge evidence:
validate real merge source dependencies through the ordinary merge coordinates.
Copied scan evidence alone does not expand that set. Replay restores committed
patches and receipts without invoking a runner.

The ordinary definition API permits a proven compatible schema-only tail
after the last recorded transition. For the initial direct route, this means
only adding previously unused fields that are optional or have valid defaults.
At final preparation compare effective graphs for the publishing view and
inheriting overlays. All prior bindings, interpretation and validators must
remain unchanged. Prove that each new binding is unambiguous and has no
uninterpreted old slot that the new definition could expose. Otherwise require
the explicit prepare/check/stage workflow. The provider can use a conservative
proof or refuse when it cannot cover a relevant view. Hold the relevant unit
authorities for the final proof and publication when other units could change
that proof. Empty concepts can use
ordinary definition and creation under the new schema. The compatible tail
keeps the prior Migration head and materialization epoch. An old record follows
the exact saved edges through that head and reads the tail's additional fields
with normal default semantics. A record already at the head needs no conversion,
marker or write for the tail. A later explicit proposal captures the exact full
source graph including the tail. Path resolution can cross a verified compatible
tail between exact stored edges without reinterpreting the earlier converter's
source or target graphs.

### 7.3 Local copy-on-write migration and merge

A COW child sees its exact creation ancestry plus its own state. Prepare,
check and publish each local transition using that effective child view.
An application may inspect a later parent view and submit equivalent schema or
converter inputs as a fresh proposal. Gyldan resolves the proposal entirely
against the child's visible definitions and dependencies. The committed child
transition refers only to authority visible through its ordinary ancestry and
own journal. Replay requires the child's captured parent prefix and its own
journal. Parent changes after creation provide no migration authority or new
recovery dependency for local publication. Fixed child views keep their
captured schema and values. Inheriting overlays of the child follow §7.2.

Use the [per-hop merge rules](MIGRATION_IMPLEMENTATION_PLAN.md#schema-and-record-rules-for-each-merge-hop).
For transformed maps, compare selected presence, value, placement recipe and
selected subsequence before attaching any local conversion for that record.
The final detached traversal constrains the admitted sequence across every
step in the path. When a receiving conversion consumes a detached child
projection, its input includes the projected values, their producing steps and
their placement intents. These inputs do not become receiving slot effects
unless selection or a receiving conversion admits them. The selected effect
owns its placement when it overrides a local intent for the same key. Final receipts use the published pair after
activation resolution. See the [accepted map-order amendment](MAP_INSERTION_ORDER_REVISED_DESIGN.md).
Validate compatible selected values directly. When conversion is required,
resolve the approved path from the record's actual source to the prospective
destination and validate its authorized mapped outputs. A missing path or
selection dependency refuses `migration_dependency_missing`. An unresolved
divergent path or conflict involving conversion inputs or outputs refuses
`migration_conflict`. Treat schema changes and their required dependencies as
one publication. Each direct-parent hop publishes only its destination and
preserves the child. Bulk-run and merge integration follow the read and
publication gates. If a schema-changing selection requires several new
definitions that cannot be published as one exact receiving transition, refuse
the hop. Already committed edges may form an ordered conversion path within
the hop.

A mapped selection covers the applicable stored inputs declared by each step.
For keyed inputs, it covers the effective keys and any applicable scalar slot.
Declared outputs authorize the receiving writes for the selected complete input.
A retired binding loses its selection authority. A later step can select it again
through a declared producer. An absent old definition does not clear a receiving
field. A child Migration record and its receipts cannot serve as the receiving
parent's authority. A receiving schema upgrade can be published and assessed
separately before retrying a hop that requires it.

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
| G1 old/new/copy | Python class sees old fields through old class, new fields through a distinct target class; compatible scalar/keyed/reference data copies; removed/rebound fields do not; old mutation and aliases are impossible. UUID/concept unchanged. Generated fields `get` and `uuid` and the separate raw view work in one invocation. | A + D |
| Live object and explicit staging | An existing live alias reads an added field after conversion without another lookup. Commit and rollback update aliases as the plan specifies. Staging refuses a replaced same-base attempt, different endpoint, or copied database before changing pending work. Caller rollback discards the schema and Migration record together. A default-only tail preserves both materialized and untouched records through reopen. | A + C + D |
| G2 assessment | Same script executes with detached context; no transaction/writer, journal, marker or recursive current-schema migration, including failure/cancellation and read-only storage. Attempt reentrant writes via a second provider endpoint and via warm scalar and collection buffers in an already active facade transaction. Commit that separate transaction and confirm it contains only its prior legitimate edits. Verify report context, counts and token visibility under both validator policies and callback cancellation. Check byte-identical canonical digests across providers. | A |
| Target projection | Qualify a rebound map with an old-only key and a new assigned key, plus a compatible control field. Qualify A→B→C where B drops a scalar and a keyed name and C reintroduces different definitions. Preflight and attached direct/query/lens reads agree on exclusions, key sets and defaults. Rollback, close, reopen and replay preserve that agreement and the earlier fixed/raw history. An unrepresentable projection refuses without staging. | A + B + D |
| Live overlay fallback | An overlay has local optional string bindings for an empty scalar and map. A parent proposal would add distinct integer bindings at those names. Preflight refuses the newly incompatible fallback even with no values or keys to mask. Check a guarded publication, a compatible-direct-edit attempt and a schema-changing merge. In the compatible control, later parent scalar and new keyed values inherit and an earlier fixed view stays unchanged. | A + B + C |
| G3 transaction | Current read starts none; several migrated reads begin once/reuse; explicit context adopts; no-edit commit persists; rollback and first-read failure cleanup follow section 6. | C + D |
| G4 real Python native bridge | Native predicate on derived field and lens membership/projection invoke the real stored Python class before testing. Shared Py retains runner/proxy lifetime, acquires/releases GIL correctly and reenters source reads without locks deadlocking. A runner double alone does not pass. | B + D |
| G5 capture/batch | Many candidates, filtered-out rows, later target edits in the same attempt, a changed referenced dependency, partial iteration, cancellation and commit/rollback preserve captures and operation atomicity. A resumed cursor reads its captured baseline and cannot overwrite a later edit or add a duplicate marker. Direct/query/lens agree. Lens advance matches fresh evaluation after lazy reference or projection changes on a parent and inheriting overlay, with unchanged COW as control. | B + C + D |
| G6 guards | Two Shared processes race data/schema writes, new/closed children and ancestor commits against final recheck. Reservation prevents stale publication or refuses it. An old-input edit pending before staging and a later graph-diverging edit fail the seal; unrelated pending and valid target writes survive. Only the publishing handle commits. | C |
| G7 persistence | Reopen and journal rebuild retain schema snapshots/source bindings; crash/unknown outcome restores both patch/marker or neither. An open overlay converts against a still-lazy parent using a controlled changing host input. Rollback discards the result and receipt; commit persists both locally. Reopen and replay restore the accepted value without Python and preserve its shadow over later parent assignment and tombstone, including an originally equal assignment. Untouched slots still inherit, and an already-current inherited record needs no overlay writer. Closed overlay and retained failure captures can read transiently without a new writer. | B + C + D |
| Owner replay boundary | Publish after assessing a descendant with a nonzero change. Rebuild only the publisher with the descendant journal absent or damaged. Selecting the descendant requires its actual history and refuses missing required coordinates. With its valid journal, restore the bound source. Repeat for accepted merge provenance with the real merge dependencies present and unrelated evidence-only journals omitted. No replay invokes Python for committed results. | B + C + D |
| G8 closure | Qualify a COW child anchored to its birth view across later parent edits, with a local duration override and at least three separately published exact edges. Convert an old record across all edges in one transaction, fail a late step atomically, and verify historic views, reopen and bounded journal replay. Qualify selected/all merge and nested parent hops with approved paths or atomic refusal. Each publication changes only its receiver. | B + C after G1–G7 |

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

**Phase 0 status:** the operator-authorized redesign supersedes the prior
candidate. A fresh pair of approvals is required before the interface freezes.
G1–G8 remain implementation gates.
