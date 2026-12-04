# Dependency contracts

Status: 16 November 2026. Coordination record for the design pass. Requirement
semantics below are binding where cited; exact new signatures remain design
proposals until provider and consumer implementation validates them.

Read [the authoring brief](DESIGN_BRIEF.md) for authority and scope. Each
provider's design is the single detailed definition of its contract.

## Contract ownership

| Contract | Owner | Consumers / boundary |
| --- | --- | --- |
| Semantic quantities, UUIDs, errors, stored fields, StoreObject | gyldan-base | Base has no Gyldan dependency; quantities cross boundaries with named meaning. |
| Arbitrary signed integers | gyldan-bigint | gyldan-core; key encoding uses its own dependency-free input representation. |
| Ordered key bytes, tuples and bounds | gyldan-key-encoding | gyldan-engine adapts core values; no core/bigint dependency in the encoder. |
| What a condition means; index specs, plans and index search | gyldan-query | Core depends on Query and directly exposes its configurable condition/operator API; Engine consumes that same AST and binds indexes through `IndexTraits`. Query uses only key-encoding and base, never Core (QRY-1, QRY-2). |
| Transaction-aware allocation and copying store concepts | gyldan-store | Generations and data structures; plain/checking stores and store conformance live here. |
| Segment-space contract, fixed allocation, generations and roots | gyldan-generations | Heap space here; mapped implements space; engine uses roots directly in the first build. |
| B+ tree and canonical key pool | gyldan-bplus-tree | Engine; immutable descriptors with versioned field slots, direct/adopt byte-key policies and a shared preparation boundary. |
| Immutable list/history structure | gyldan-grow-list | Engine; explicit shared slot domain, immutable branches/reserved child IDs; published reachable bytes cannot be appended into. |
| Dense numeric map | gyldan-radix-map | Object table and engine; use AllocationStore to avoid recursion. |
| Stable object IDs and copying-store adapter | gyldan-object-table | Engine; radix map over fixed allocations beneath the copying adapter. |
| Files, locks, mappings, durable sync, staged creation, boot identity | gyldan-files | Catalog/journal/mapped/shared; no model knowledge. |
| Activity hints for one directory | gyldan-fsmon | Shared Py change handles, which watch the catalog's `.gyldan` folder. Depends on Files for paths, identity and errors. It makes native change-notification calls, the only member besides Files that does. It doesn't interpret names, journals or databases. |
| Common file identity/header, membership and relationships | gyldan-catalog | Journal/mapped/shared; catalog does not interpret model payloads. |
| Framing, append outcome, replay cursor and tail validation | gyldan-journal | Shared; model record payload is opaque. |
| Mapped segment space, seals and address registry | gyldan-mapped | Shared; implements generations' space contract. |
| C++ model API, values, record codec and conformance | gyldan-core | Engine/memory/shared/python; no storage implementation concepts. |
| Model operations and deterministic record application | gyldan-engine | Memory/shared; no filesystem dependency. |
| Heap-backed database assembly | gyldan-memory | Python/native clients; same engine semantics as shared. |
| Durable database assembly and per-unit coordination | gyldan-shared | Python/native clients; journal-before-publication and recovery owner. |
| Python storage API, values, errors and conformance | gyldan-core-py | Test-py/python; no C++ or YIDL requirement. |
| Pure Python reference database | gyldan-test-py | Python object-layer tests; no native build. |
| Native bindings and YIDL object facade | gyldan-python | Public `gyldan` package; released YIDL and pybind11 are external and reference-only. |
| C++ test worlds, process helpers and syntax-check plan | gyldan-testing | Test-only dependency on base; never import database components into its production support API. |

## Semantics fixed for this design pass

- **Shared condition API (17 November):** Core -> Query is an approved direct
  production dependency. Query owns Condition/Look/Test/Bound and their tags;
  Core re-exports/configures them rather than duplicating or translating an AST.
  Query supports model-independent value/key traits so Core retains its Value/Key
  ownership without a cycle. The precise template API and full value/keyed-look
  implementation remain work, with no claim the current probe already covers them.

- **Publication and references:** STORE-6 through STORE-27 require transaction
  arguments for object access/assignment, immutable published states, one copy
  per copied object per open transaction, and invisible abandoned work. GEN
  stored segment pointers are a lower-level representation; their parameterless
  dereference does not replace the store's transaction-aware interface.
- **Roots:** STORE's named roots are deferred. Engine roots use generations;
  this is not a reason to add an unauthorized store API or invert dependencies.
- **Object-table layering:** the adapter consumes an allocation-only store and
  radix-map; the radix-map cannot consume the adapter it implements.
- **B+ tree redesign (17 November):** one engine supports transactional key
  interning and canonical-reference adoption. Nodes reserve stable IDs for all
  mutable fields; ordinary edits change slot bindings, not descriptor bytes.
  Splits/merges redistribute references without copying canonical key bytes.
  Pool and target updates share one preparation/session and publish together.
  Reads accept borrowed byte probes without interning; query receives complete
  keys and owns field-aware traversal. The generic core consumes allocator/slot
  traits, not a mandatory copied-node object-table facade. Radix and shared_ptr
  adapters must implement that same protocol before compatibility is claimed.
  See [the consolidated design](../gyldan-bplus-tree/dev-docs/DESIGN.md).
- **Grow-list slot binding (17 November):** the implemented list/history API
  takes an explicit shared slot-domain reference and a substitutable binding.
  Its default standalone binding uses radix-map over the supplied store's fixed
  allocations; it does not consume object-table or generations. A production
  object-table provider should bind its existing directory rather than stack
  another directory on top. Immutable first-entry IDs support partition/history
  search, and stored physical leaf locators provide constant-access newest
  reads. Radix adds atomic multi-set preparation, prepared stored-root assignment
  and physical leaf access; Store adds validated nested field selection only,
  not a new publication/root API. See [the implemented API](../gyldan-grow-list/dev-docs/API.md).
- **Visibility:** CORE-4 and CORE-5 require one pinned state for a fixed handle
  and a fresh state per live-handle operation. PYC/PY additions must expose a
  practical fixed-handle/snapshot path through Python too.
- **Writer scope:** SHR-60 through SHR-64 and ENG-42 establish per-unit writer
  locks/publication. The design interprets the older core phrase “database's
  writer lock” as the target independently written unit's lock. One transaction per handle is permitted; CORE-14 also permits transactions
  on different handles of the same database at once, including one client
  session.
- **Durability ownership:** core encodes logical records, engine applies them,
  journal frames opaque bytes, files supplies durable OS operations, mapped
  owns segment seals, and shared orders durable append before publication.
- **Test isolation:** core/core-py own reusable semantic suites; concrete stores
  execute them. Testing support depends only on base plus test libraries, so
  base's test use of testing is not a production dependency cycle.

## Coordinated design proposals

These interpretations make the drafts agree; they do not amend requirements.
Provider and consumer conformance fixtures must ratify exact APIs before
independent implementations depend on their spelling.

| Seam | Design agreement | Acceptance / owner |
| --- | --- | --- |
| Fixed versus copied storage | AllocationStore owns immutable fixed allocations; CopyingStore adds stable object identity and per-transaction copies. Object table adapts the former to the latter. | Store conformance is split by capability; store/generations/object-table owners. |
| Stored values and cloning | Runtime references cannot be copied verbatim into persistent objects. Pointer-bearing objects clone field by field and re-encode references for the destination. Radix value policies load/store/clone canonical values, including stored fixed references. | Radix/object-table fixtures at different addresses; no process address in bytes. |
| Checked mutable access | Lease/callback access validates transaction epoch and ownership; illustrative raw reference APIs are not sufficient to detect arbitrary escaped C++ aliases. Prepared valid-field installation is nonthrowing after all allocation/validation. | Store owns leases; structures use the same source with checked/unchecked stores. Explicit source rules and negative tests, not a claim to detect arbitrary undefined behavior. |
| Structure failure versus replay | A failed operation leaves logical structure contents unchanged but may leave unreachable private allocations. If native engine application fails, abandon the entire unpublished generation before retrying; never publish unjournaled allocation holes. | Engine normalizes records before apply; shared replay and failure-injection compare exact canonical segment bytes. |
| Root installation | Caller prepares writable access to the object owning a structure root before mutation. Install the returned root without a later allocation/failure; otherwise abandon the transaction. | Engine/structure adapters test allocation failures before root installation. |
| Big integers | BIGINT-8 exports least-significant-first magnitude for language/key interchange; KEY-2 accepts it unchanged. BIGINT-13 separately exports/imports most-significant-first magnitude for records and stored values. Callers reorder neither boundary. | Core validates canonical record input before normalizing factories; engine passes interchange bytes directly to key encoding. Golden vectors cover both boundaries. |
| UUID sources | Base defines identity value and injectable source contract; FILES supplies production OS randomness (BASE-24). | Base remains dependency-free; files tests deterministic source replacement and fork behavior. |
| Read-view identity | The read-version token is the canonical byte encoding of the complete captured graph. Each node names a local publication and its ordered parent subviews with their link modes. Opening a full `Version` restores that exact graph. Opening a local change restores the ancestry recorded at publication. | Core and Core Py define version identity. Engine captures and validates the graph. Python caches use the complete token. |
| Tier ancestry | GEN-73 keeps only plain tier/generation data between tiers; stored pointers and data structures stay within one tier. Engine/assembly resolves the required lower states and owns their lifetimes. | The representation and location of that plain data remain proposed; no mandatory generations-owned TierLink resolver or global registry is assumed. |
| Segment number scope | Proposed segment numbers are local to each independently committed tier space. An open aggregates spaces; address lookup determines owning space, and runtime pointers retain space identity. | Mapped/shared must validate deterministic concurrent-unit allocation and reject cross-space misuse. |
| File capabilities | FILES-17 requires bounded positional writes on File; JRN-54 uses them for two alternating end-record slots. JRN-31 orders data sync before slot write and slot sync; JRN-55 refuses unsafe recovery. Mapping protection and durable flush are explicit OS services. | Files provides; journal consumes; fault tests include partial writes and sync errors. |
| Closed-file checksums and lifetime | CAT-16 and MAP-23 select CRC-32C. CAT-23/24 require kind owners to interpret their own headers and return lifetime and closed-content checksum facts; shared supplies these readers to each catalogue instance. Catalog validates common headers, checks relationships and reports inconsistencies. | Journal owns its reader; mapped owns segment/root readers and body verification; catalog defines the generic result contract. No catalog dependency on consumers or global registry. |
| Test-only OS calls | FILES-1's production OS boundary coexists with TEST-20/30 process/temp-file helpers through isolated test-only platform adapters. | Testing depends on base, not files; no production dependency cycle. This textual interpretation remains visible. |
| Stored-object lifetime | Base owns admissibility/schema and byte encoding. Store owns semantic initialization/cloning protocol. Generations owns establishing typed object lifetime for fresh and mapped storage, with a concrete language-validity feasibility check before implementation relies on it. | Noncopyable stored fields, atomic word, read-only remap and fresh-process reopen tests; sanitizer success alone is not a language proof. |
| Reference diagnostics | Checking store retains domain provenance and fulfills STORE-41. An ID-only object-table reference cannot infer its original table when another table contains the same ID. Generic conformance checks available provenance and owner lifetime, not nonexistent origin bits. | Two-table/same-ID fixture plus strong supplied-test-store diagnostics. |
| Native memory entropy | Memory's public factory accepts an injected UUID source and never imports files. Python may supply a binding-owned source backed by standard-library UUID generation, with explicit GIL/lifetime handling. | Memory target remains file-free; no deterministic counting source as production default. |
| Factory and root lookup | CORE-24 and ENG-81 require the first root request to create/name the model root; later requests validate that name. Precreated physical database identity/files do not impose a model root called main. | Core/engine/memory/shared/reference align first request, bootstrap, unknown-name and read-only refusal tests. |
| History coordinates | A `LayerChange` names a source handle and local change. Effective history admits each source change once within the capture bounds. Recorded observations order events, and link precedence resolves unordered events. Snapshots belong to the receiver. | Core defines the coordinates and selection contract. Providers preserve the captured occurrence for an ID path and report ambiguity when an ID names distinct subviews. |
| Python identities and text | Use specified builtin UUID text and exact model value/key identities. Path UTF-8 validation is PY-59; native text preserves arbitrary bytes under ENG-114. | Non-UTF-8 native text conversion and code-point ordering need an explicit boundary policy; no new reserved aliases or blanket native-text rejection are assumed. |
| Keyed-property reads | Existing keys and per-entry operations must use one required view. Any bulk entries spelling remains a proposal coordinated with core-py additions. | Python tests same-state collection behavior and actual call counts; do not promote an optional batching API merely because a design names it. |
| Scalar property read boundary | Core reading already returns a value with available required/default metadata in one view. It does not currently return a full reference-target schema or captured Version. | Python must prove PY-23/24 and cache coherence for cold reference resolution and version-check misses; a compound envelope is an optional resolution, not an accepted requirement. |
| Compound model helpers | CORE-91 supplies atomic initial creation. Core-py definition/attachment helpers use a fixed few existing core calls; requirements govern their atomicity. | Test successful and failed initial creation, helper call counts and prior staged-state preservation before proposing new provider operations. |
| Published journal coordinates | ENG-33 records the prior durable journal mark before the state’s change; ENG-36 records the attempt identity. Shared compares those with the journal end to determine whether replay is needed. | Journal exposes existing durable facts, not a prepared future endpoint. Initial empty-child identity is an explicit remaining contract edge. |
| Publication protection | All fallible mapping protection/revoke preparation occurs before durable recording. Visibility is logical finalization plus the nonthrowing release store. Failure after a known durable outcome requires poisoning/recovery, never treating it as an ordinary abort. | Generations/mapped/shared transition fault matrix. |
| Reconstructed closed-file identity | Exact repair of a closed segment preserves its FileId, logical coordinates and content checksum; its new OS physical file identity is distinct. Mutable/control replacements use the explicitly specified fresh-identity path. | Catalog/mapped/shared replacement tests, including readers holding old mappings. |
| Copied database identity | Ordinary folder copies preserve database, unit and file UUIDs. These describe logical relationships; they do not identify one runtime database instance across folders. Opening requires no identity-adoption pass. Runtime identity may be ephemeral; its representation and lifetime remain open. | CAT-34/62 and CORE-28; catalogue/shared keep folder scopes separate, and C++/Python membership checks cannot rely on persisted UUID equality alone. |
| Maintenance exclusion | Acquire sorted unit writer locks, then sorted nonwaiting seal-job/maintenance leases; release all on contention before mutation. Sealers never request writer locks; ordinary commits do not request seal-job leases. | Paused-sealer tests against rebuild/copy/activation; one lock order in mapped/shared/catalog. |
| Header ancestry | Each common header records the logical database UUID, owning handle UUID and ordered direct-parent UUIDs. A root has no parents. A child has one or more distinct same-database parents. The first owns the child. Links are immutable and the handle graph is acyclic. | Catalog validates membership, acyclicity and exact parent order across headers. Core defines link modes and creation captures. Shared checks headers against the committed owner record. |

## Database instances and directory selection

Stored database UUIDs group related files within a directory. Copying that
directory preserves all stored UUIDs, including unit and file UUIDs. Opening
the copy needs no reidentification operation; the two folders remain distinct
runtime database instances. CORE-28 and Python membership checks must not
equate them solely from stored UUIDs. Runtime identification may be ephemeral;
its representation, lifetime and treatment of repeated opens remain open.

Several logical databases may share a directory. CAT-25 identifies each
root-handle journal by common-header role; its filename stem is the symbolic
database name. Directory-only open selects exactly one database; several
require an explicit stem or root-journal filename, never directory order.
Two root journals claiming the same database are a conflict. Catalogue and
shared retain damaged-set diagnostics.

All newly created related files use the database stem with distinguishing
suffixes. Journals and mapped files have different extensions. The catalogue
owns the detailed naming proposal; headers and UUID relationships retain
membership authority. Root handle labels in the model are separate from
these database names. Shared and Python expose this selection contract.

## Per-handle transaction outcome

A handle is a branch-like database view with its own journal. A transaction
on that handle and the transaction recorded by its journal are the same
operation. CORE-140 through CORE-142 require unknown-outcome errors to carry
the handle UUID and transaction UUID. After reopening the same database
instance, callers can look up that attempt within its handle.

The result is committed, not committed on sufficient evidence, or unknown.
A committed numbered operation returns its handle-local change number;
unnumbered lifecycle operations have none. No-change transactions are journal
rollbacks. Lookup does not retry or write, and partial or unavailable evidence
cannot silently become proof of non-commit. Provider I/O errors are retained.

After a confirmed non-commit, a retry gets a fresh transaction UUID. It can
take the same next change number only if no intervening change on that handle
took it. Parent and child change numbers are independent.

## Stale objects after commit I/O failure

CORE-143 requires the same stale-object behavior in C++ and Python. A commit
I/O failure or unknown outcome permanently stales the session, its handles
and existing concept instances. Existing reads retain the captured base and
pending edits, including previously unread properties, collections, references
and schema. They do not assert that those edits committed or show later live
state. New handle/fixed-view opening, in-place reopening, transaction operations
and mutations refuse with a named state error; the proposed reason is
`stale_after_io_failure`.

Engine owns the retained logical view; shared preserves its backing and
releases writable capabilities after required cleanup so old objects do not
block fresh-session recovery. Core-py and Python preserve the same behavior,
without a cached-only reading restriction. A fresh session never revives or
rebinds existing objects. Recovery, rebuild and reuse of unpublished storage
must leave retained reads intact. Explicit close, destruction, fork and
ordinary non-I/O rollback retain their separate contracts.

## Ordinary rollback

PY-89 guarantees no published or committed effects from an ordinary rollback.
CORE-68 and query flushing under PY-40 allow records to have reached the store
or journal before rollback; those uncommitted records never replay as committed
changes. No requirement claims that no bytes were emitted or that the journal
is physically empty afterward. Ordinary body exceptions and definite non-I/O
commit refusals discard object edits under the existing wrapper rule, including
its rollback-error cleanup. Commit I/O failure and unknown outcome instead
retain readable stale edits under PY-107; this clarification does not turn them
into automatic rollback.

## Required Python query boundary

PY-27 and PY-37 through PY-46 require the generated-class query interface:
property terms, comparisons and named tests, boolean combinations, `where`,
iteration and `first`. PY-42 through PY-45 fix shape/type restrictions,
eager construction errors, inclusive ranges and negation/absence behavior;
these are requirements, not optional semantic choices. PY-87's reserved query
names retain their specified rejection rule; no lookup escape is assumed.

PYC-42 now requires the provider listing/finding calls and Python condition
values corresponding to the existing core query algebra. Exact spellings are
proposed. The wrapper flushes pending object edits before execution (PY-40),
sends the condition tree, and performs no filtering or query evaluation.
Core, engine and the independent Python reference execute the same semantics.

CORE-122/146 and ENG-69 require each result to carry its instance and actual
concept identities plus complete owned metadata sufficient to construct the
concept instance without extra identity/schema reads. A cursor may share a
finite deduplicated schema graph among results; it does not eagerly gather
all values of every instance. Pending query state and the schema view used
for class construction have separate identities. Transaction classes use the
starting committed schema under PY-98. An uncommitted concept absent from
that schema is reported explicitly for PY-86's materialization refusal.

Cursor membership and metadata stay captured. Wrapping uses the original
ObjectHandle's canonical object/class registries under PY-79/80/81, without
creating sibling handles or permanently rebinding an object on each run.
Subsequent object reads follow their owning handle's established rules.

Acceptance covers the complete operator/type matrix, no-condition listing,
repeated runs and first, eager invalid-condition refusal, pending-edit flush,
actual derived concepts, uncached class creation without extra lookups,
recursive metadata, distinct schema/matching views and canonical identity.
The scalar property getter's call-budget questions remain separate.

Scan queries suffice for alpha. Query indexes and an optional per-concept
instance index are a near-term post-alpha priority, expected before production
release; exact release criteria are not fixed. Indexes must preserve this
query/result contract and do not replace required ordered slot/history storage.

## S-01: allocation rollover, mutation and sealing

**Settled by current requirements.** GEN-90 through GEN-96 seal completed
segments at publication, not at allocation rollover. An open transaction may
still mutate and rewind within its writable segments. Abandonment leaves that
space reusable. MAP-26/27 separate logical sealing from its durable completion.
SHR-47 bounds restart work by journal history since the newest durable seal;
it does not promise recovery of only one unsealed segment.

Ordinary abort restores the allocation mark and leaves segment files already
created available for reuse. A later transaction starts at that mark and uses
the earlier segment's contiguous free space. Several transactions may commit
there before an allocation needs to advance. At that point the next segment
is reused if it exists and created only if absent; reused allocations are
zeroed. A file is not removed or recreated merely because its creating
transaction aborted. GEN-30/34/95 establish this sequence. Automatic variable-size segments and
their retained-capacity compatibility are deferred; the first build preserves
one configured capacity and deterministic replay placement.

The accepted [sealing sequence](SEGMENT_SEALING_PROPOSAL.md) keeps the whole
data mapping read-only while the kind-owned seal record is completed through
the existing file handle. Make the body durable, write the bounded seal
record, then sync the file before reporting durable sealing. Apply filesystem
read-only protection afterward through the files provider. This last operation
requires a files capability; the seal write itself uses existing calls.

Filesystem read-only status expresses intended immutability, not proof of a
valid checksum or durable seal. It never substitutes for required body
verification, and it does not revoke existing writable mappings or file
handles. A permission failure is reported without invalidating an already
durable seal or undoing publication. An invalid seal remains unsealed even
when filesystem permissions are read-only. Other writers discover logical
sealing from the published allocation frontier before the asynchronous seal
exists; mutable seal records are read through the file API.

The first build keeps a handle's configured segment capacity fixed. Single
allocations above its advertised usable limit are refused atomically; many
supported allocations may still span many segments in one transaction. No
automatic larger segment is created for an oversized object. Uniform capacity
lets ordinary rollback retain and reuse the next file without a variable-size
replacement protocol.

All sealed files retain their original full physical length. The seal's exact
used-content extent still controls its checksum, but there is no sealed-tail
truncate task, shorter-file admission or mapping-quiescence prerequisite.
Journal-tail recovery retains its existing truncate contract. Larger automatic
segments and sealed-tail trimming are recorded in
[deferred storage features](DEFERRED_STORAGE_FEATURES.md), with future safety
constraints rather than first-build requirements.

Acceptance covers repeated mutation and abort across rollover, retained-file
reuse across later commits, oversize refusal without state changes, publication
failure, interrupted seals, a slow sealer with a multi-segment transaction,
permission failures and required body verification. It asserts that sealed
segment files remain full length and unused pages are not swept.

## Creation and cleanup failures

FILES-27 and MAP-83 attempt cleanup after failed creation. Successful cleanup
retains the no-leftover guarantee. If cleanup also fails, report the original
and cleanup causes with the known paths, physical identities and observed
namespace state; preserve uncertainty where inspection itself fails. A named
file can already be complete, so a leftover is not automatically damaged.
No false success or guaranteed absence is reported. Retry inspects and validates
an existing entry under its normal ownership before deciding what can proceed,
and never blindly overwrites another creator's file. This is creation-state
diagnosis, separate from journal transaction-outcome lookup.

## Handle mapping and exception propagation

Mapping full segment files reserves address-space views without an application
sweep over unused body pages. Creation uses files' zero-readable preallocated
storage and writes required headers; allocation initializes only its actual
ranges and required padding. Abort/rewind retains files without scrubbing them.
Explicit seal and first-use verification read their required extents. Disk
preallocation and resident RAM are different resources; OS read-ahead/cache
behavior is not an exact per-page guarantee.

Opening a handle maps all of that handle's existing segment files in its
selected working set before returning a usable handle. This does not require
mapping unrelated handles or databases, and does not replace the directory
header inventory or the existing body-verification/recovery rules. Failed
opening reports the error and releases resources acquired for that failed
open; it never exposes a partly initialized handle.

Later handle growth can introduce a segment that another open has not mapped.
MAP-15 demand attachment establishes and validates its mapping before returning
a dereferenceable address, while retaining the operation's captured generation.
This first-use path may allocate resources and throw in either checking mode;
it is not hidden inside an unconditional nonthrowing wrapper. STORE-13 and
GEN-22/23 retain their cheap, allocation-free access guarantees once the needed
segments are mapped and their required first-use validation is complete.
Physical mapping alone does not establish trust: MAP-41's existing checksum
check after restart must finish before exposing body pointers. This adds no
blanket checksum scan to handle opening; first-use validation keeps its own
cost and provider-error path.

MAP-71 preserves files' I/O exception and its cause for system failures such
as opening or mapping failure. Missing, damaged, mismatched or replaced file
refusals keep their own classification. Storage propagates the failure and
the Python boundary translates it through the existing exception interface,
including failures during lazy iteration. A failure never becomes an empty
query result, a null object or a successful operation. A read I/O failure alone
does not imply the commit-I/O stale-session policy.

Tests distinguish handle-open mapping, later growth, first-use validation and
reads of already admitted segments,
cover direct stored/runtime pointer and store-reference access, inject
attachment failures, and verify the Python exception. No signal-handler
recovery is introduced. Native behavior remains to be implemented and verified.

## S-02: journal checkpoint proof and bounded reopening

**Settled:** acknowledged commits must be protected, even at the cost of
two syncs or refusing automatic recovery. JRN-54 places two alternating
end-record slots inside the journal; FILES-17 supplies bounded writes and
their memory durability/failure model. JRN-31 orders data sync, end-slot
write, then slot sync before success. SHR-74 uses this journal contract.

JRN-35 permits commit-start cleanup only after a failed data sync, before
the slot update begins. Failure of the slot write or second sync preserves
all frames and stops the writer with unknown outcome. A slot can protect a
durable commit even if the process dies before returning success.

JRN-53 through JRN-55 distinguish a bad slot from a valid slot identifying
missing or damaged data. The latter is evidence of damage and must not be
discarded in favour of an older boundary. A damaged slot may conceal a newer
acknowledged commit; scanning does not always recover that information.
Unproven truncation is refused by name, with no mutation.

Journal owns the protocol and its
[acceptance proof](../gyldan-journal/dev-docs/DESIGN.md#recovery-proof-and-open-cost-gate).
Slot selection and interrupted recovery still require tests. JRN-50's
opening-cost bound remains unchanged: tests must account for both metadata
opening and any suffix or active-transaction scan (JRN-22/52). This decision
does not establish a bounded-work implementation or authorize weakening that
requirement.

## S-03: full-directory catalogue on opening

**Settled:** every database open scans all files in its database directory
and builds the catalogue from headers. This includes opens selecting a
symbolic database name or a root-journal filename. The observation records
file UUIDs, database UUIDs, owning handle/unit UUIDs, roles and relationships,
preserving damaged-set and conflict diagnostics. Existing unrelated-file and
temporary-file rules still apply. Filename prefixes do not decide membership.

Opening therefore includes work proportional to directory contents and the
headers examined; it has no size-independent whole-open guarantee. Names
select among the discovered databases. Direct lookup of a known file after
discovery remains useful, but a root token, cached manifest or name-based
shortcut cannot replace the required opening scan.

This is catalogue metadata discovery, not replay of every journal record or
verification of every file body. Kind owners supply their header facts and
retain body-verification responsibility. Journal recovery and its own work
bounds remain separate. A scan is an observation under the existing concurrent
creation/removal rules, not an atomic snapshot of a changing directory.

Acceptance opens by directory, stem and root-journal filename with renamed
members, multiple handles and damaged/conflicting sets. Every path must scan
the directory and report the same header-authoritative inventory for a stable
directory; counters distinguish scan work from recovery and body checks.

## S-04: read-only open and repair

**Settled by current requirements.** SHR-40 distinguishes lock-taking writable
recovery from opens that return the last published state. SHR-50/55/56 require
read-only opening to hold the existing database format lock shared with read
access and to limit journal inspection to header metadata.
It refuses by name when the working copy is missing, damaged or untrusted;
a writable opener must repair it before the reader retries. Private replay
is not required. Acceptance must exercise these distinct opening paths.

## S-05: logical database membership and handle ancestry

**Settled:** each file has its own UUID and names the logical database UUID
shared by the complete database's file set, its owning handle/unit UUID and
that handle's list of direct parent handle UUIDs. The database UUID does not
identify the containing directory or a runtime open. The root handle may use
the database UUID as its own; this is valid across the two identity roles.

The root has no parents. A child has one or more distinct same-database parents
in semantic link order. The first parent owns the child, records its unnumbered
birth and lists it in creation order. Its committed `Child` record gives the
UUID, mode and exact creation capture for each link. Secondary links create no
listing entry. Every file of the child repeats the same ordered parent UUIDs.
Catalog compares the order as stored. Shared checks agreement with the committed
owner record before exposing the child and restores dependencies from every
referenced parent capture. Creation and replay reject missing or foreign
parents, self-parenting and indirect cycles.

An overlay link follows its parent's live view at capture time. A copy-on-write
link retains its full birth capture. `Version` preserves separate occurrences
of one handle at different revisions or with different captured ancestry.
A multi-parent merge names its direct destination and records both endpoint
captures. [Core requirements](../gyldan-core/dev-docs/REQUIREMENTS.md) and
[Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md).

At birth and structural publication, admission requires compatible bindings
along every affected live path through final recheck and publication. The race
between first attachment of a definition and a concurrent edit to its detached
representation remains open. [Deferred attachment race](DETACHED_DEFINITION_ATTACHMENT_RACE.md).

These header relationships name handles, not files or arbitrary object
references. They replace the generic common-header file-dependency graph and
its incoming-reference/orphan and expected-target-checksum rules. Each file's
common-header checksum and kind-owned content CRC-32C remain. Journal's own
previous-file link is a separate kind-owned chain. No checksum is attached
to a parent-handle UUID, and later handle changes cannot require rewriting
immutable common headers. Object pointers retain their existing store rules.

Acceptance covers empty root, singleton and mixed-mode multi-parent lists,
root UUID equal to database UUID, copied directories and consistent headers
across files. Cases include reordered or duplicate parents, missing or foreign
parents, cycles, owner-only listing and recovery of distinct captures of a
shared ancestor.

## Rebuild availability and writable-session exclusion

**Settled:** keep SHR-28's exclusion of rebuild while another healthy session
retains writing capability, even between transactions. Existing stale sessions
release that capability after required cleanup and keep only their retained
read views, so they do not block recovery.

A state being rebuilt is unavailable for new current reads or transactions
until the complete state and its final handle-local change number are
established and published. The proposed shared/Python refusal reason is
`rebuilding`. Intermediate replay roots and change numbers are never exposed.
Shared and mapped coordinate an observable per-unit readiness state; read-only
callers detect unavailability without taking locks or performing repair.

A read that captured a complete immutable view before rebuilding began may
finish on that view. Previously retained stale snapshots remain readable and
never silently switch to rebuilt state. New current captures check readiness
around capture and refuse if rebuilding has intervened. The barrier applies
to the affected unit and reads depending on it, preserving independent-unit
operation where the existing requirements allow it. A crash during rebuild
leaves no partially usable state; a subsequent writable open completes recovery.

## Remaining implementation handshakes

Consistency with the specified builtin UUID/manifest fixtures, generated
record-schema integration, APIs marked proposed,
platform-specific Windows boot identity and namespace durability, and source
checker parser selection need implementation verification. They do not
authorize external-repository changes. Python's released YIDL route has a
separate [feasibility record](../gyldan-python/dev-docs/YIDL_FEASIBILITY.md).

## Other questions to close during integration

Entries added here must name provider, consumers, required semantics, proposed
resolution and a closing check. No entry authorizes external repository edits
or an unrecorded requirement change.
