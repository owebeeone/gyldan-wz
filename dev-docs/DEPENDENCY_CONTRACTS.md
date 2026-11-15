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
| Transaction-aware allocation and copying store concepts | gyldan-store | Generations and data structures; plain/checking stores and store conformance live here. |
| Segment-space contract, fixed allocation, generations and roots | gyldan-generations | Heap space here; mapped implements space; engine uses roots directly in the first build. |
| B+ tree | gyldan-bplus-tree | Engine; stable copied references via CopyingStore. |
| Immutable list/history structure | gyldan-grow-list | Engine; published reachable bytes cannot be appended into. |
| Dense numeric map | gyldan-radix-map | Object table and engine; use AllocationStore to avoid recursion. |
| Stable object IDs and copying-store adapter | gyldan-object-table | Engine; radix map over fixed allocations beneath the copying adapter. |
| Files, locks, mappings, durable sync, staged creation, boot identity | gyldan-files | Catalog/journal/mapped/shared; no model knowledge. |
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

- **Publication and references:** STORE-6 through STORE-27 require transaction
  arguments for object access/assignment, immutable published states, one copy
  per copied object per open transaction, and invisible abandoned work. GEN
  stored segment pointers are a lower-level representation; their parameterless
  dereference does not replace the store's transaction-aware interface.
- **Roots:** STORE's named roots are deferred. Engine roots use generations;
  this is not a reason to add an unauthorized store API or invert dependencies.
- **Object-table layering:** the adapter consumes an allocation-only store and
  radix-map; the radix-map cannot consume the adapter it implements.
- **Visibility:** CORE-4 and CORE-5 require one pinned state for a fixed handle
  and a fresh state per live-handle operation. PYC/PY additions must expose a
  practical fixed-handle/snapshot path through Python too.
- **Writer scope:** SHR-60 through SHR-64 and ENG-42 establish per-unit writer
  locks/publication. The design interprets the older core phrase “database's
  writer lock” as the target independently written unit's lock. A single client
  storage session may still prohibit nested transactions; it must not prohibit
  other sessions/processes from writing independent units.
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
| Big integers | Bigint exposes canonical least-significant-first magnitude as required by BIGINT-8. Core owns surrounding record lengths/tags. Engine reverses magnitude and maps signs for the dependency-free key encoder. Big-endian numeric fields do not reverse the specified opaque magnitude byte sequence. | Core codec golden vectors and engine key adapter comparisons. |
| UUID sources | Base defines identity value and injectable source contract; FILES supplies production OS randomness (BASE-24). | Base remains dependency-free; files tests deterministic source replacement and fork behavior. |
| Read-view identity | Unit-local change numbers are insufficient for live overlays. An opaque read-version token identifies the complete captured ancestry vector. Fixed views use validated double collection of monotone publication identities; historical local changes restore recorded ancestor states. | Core/core-py own semantics; engine implements; Python cache includes full token. Retry under concurrent changes is allowed; no wait-free claim. |
| Tier links | One explicit link identifies a lower unit and exact immutable generation; ordinary stored pointers remain within a tier. Live overlay ancestry is resolved above generations into a pinned view, never by mutating an old tier link. | Generations defines link representation; engine/assemblies own lower lifetime and view capture. |
| Segment number scope | Proposed segment numbers are local to each independently committed tier space. An open aggregates spaces; address lookup determines owning space, and runtime pointers retain space identity. | Mapped/shared must validate deterministic concurrent-unit allocation and reject cross-space misuse. |
| File capabilities | Positional writes for seal/end-slot metadata are a separate mutable-file capability; journal payload append remains append-only. Mapping protection and durable flush are explicit OS services. | Files provides; catalog/journal/mapped consume; fault tests include partial writes and sync errors. |
| Test-only OS calls | FILES-1's production OS boundary coexists with TEST-20/30 process/temp-file helpers through isolated test-only platform adapters. | Testing depends on base, not files; no production dependency cycle. This textual interpretation remains visible. |
| Stored-object lifetime | Base owns admissibility/schema and byte encoding. Store owns semantic initialization/cloning protocol. Generations owns establishing typed object lifetime for fresh and mapped storage, with a concrete language-validity feasibility check before implementation relies on it. | Noncopyable stored fields, atomic word, read-only remap and fresh-process reopen tests; sanitizer success alone is not a language proof. |
| Reference diagnostics | Checking store retains domain provenance and fulfills STORE-41. An ID-only object-table reference cannot infer its original table when another table contains the same ID. Generic conformance checks available provenance and owner lifetime, not nonexistent origin bits. | Two-table/same-ID fixture plus strong supplied-test-store diagnostics. |
| Native memory entropy | Memory's public factory accepts an injected UUID source and never imports files. Python may supply a binding-owned source backed by standard-library UUID generation, with explicit GIL/lifetime handling. | Memory target remains file-free; no deterministic counting source as production default. |
| Factory and root lookup | Factory creates one bootstrapped root, proposed default name `main`; `get_handle(name)` only looks up and never creates a root as a read side effect. | Core/assemblies/reference agree unknown-name error and optional factory root-name setting. |
| History coordinates | Scalar changes are local to one unit. Core's proposed `HistoryPosition` qualifies a change by unit and its read view; inherited overlay history must not feed a foreign scalar into child-local `at`. | Core/core-py conformance covers diverging parent/child sequences. |
| Python identities and text | Normalize built-in aliases and their UUID spellings to one identity before equality/hash. Text values, keys and names reject lone Unicode surrogates consistently before native encoding. | Shared Python/native fixtures; no silent text normalization or identity duplication. |
| Batch keyed reads | Core/core-py provide a proposed `entries(instance, property)` operation from one view; Python keyed attributes cannot use keys plus N individual calls and still meet PY-24. | Call-count and mixed bool/integer/float keyed-entry tests. |
| Object property read batch | `read_property_contents` supplies one-view scalar/entries, definition, referenced target types and a finite logical schema graph. Per-node schema stamps omit already cached definitions; no recursive target-instance loading. | Core/core-py define; engine/reference implement; Python prepares even cold referenced classes without another store read. |
| Compound model helpers | Provider-owned create-with-values, define-property and attach-property calls stage one atomic logical delta. Failure restores prior staged work and revision; consumed UUID entropy need not rewind. | PY-3 fixed-call-count and helper failure tests; no low-level store savepoint dependency. |
| Prepared journal marks | Shared obtains a frozen prepared append endpoint under the unit lock before engine descriptor finalization. Durable append consumes exactly those bytes and returns the same opaque position. | Engine/journal/shared fault injection asserts mark equality; abort on failed apply, poison on unknown durable outcome. |
| Publication protection | All fallible mapping protection/revoke preparation occurs before durable recording. Visibility is logical finalization plus the nonthrowing release store. Failure after a known durable outcome requires poisoning/recovery, never treating it as an ordinary abort. | Generations/mapped/shared transition fault matrix. |
| Reconstructed closed-file identity | Exact repair of a closed segment preserves its FileId, logical coordinates and content digest so immutable dependencies still resolve; its new OS physical file identity is distinct. Mutable/control replacements use the explicitly specified fresh-identity path. | Catalog/mapped/shared replacement tests, including readers holding old mappings. |
| Journal copy identity | Saved positions name logical stream and validated prefix; runtime capabilities additionally bind physical file/open identity. Independent copy changes mutable FileIds while preserving stream content and compatible saved positions. | Journal/catalog/shared validate prefix digest on rebinding, reject diverged positions and preserve closed segment bytes. |
| Maintenance exclusion | Acquire sorted unit writer locks, then sorted nonwaiting seal-job/maintenance leases; release all on contention before mutation. Sealers never request writer locks; ordinary commits do not request seal-job leases. | Paused-sealer tests against rebuild/copy/activation; one lock order in mapped/shared/catalog. |
| Dependency finalization | Fixed identity/header lengths reserve mutable checksummed dependency banks. Catalog finalizes dependency identity/digests before closure; kind seal and common closure bind the exact finalized receipt. | Precreate successor before predecessor closes, fill references, finalize/sync receipts and body, then seal/closure and sync. Graph completeness remains S-05 below. |

## Python query update incorporated during authoring

The user changed `gyldan-python/REQUIREMENTS.md` (PY-27 and new PY-37 through
PY-41 plus the query interface) and `gyldan-core-py/REQUIREMENTS.md` (condition
trees and condition-based finding promoted to required interface additions)
during this task. These user edits are preserved and supersede the earlier
draft context.

- The object API exposes `query(cls)`, property terms, comparison and named
  tests, `where`, iteration and `first`. Conditions retain generated-class and
  originating-view identity. Construction validates names/types/key use and
  refuses reference ranges and foreign class/view conditions using already
  harvested descriptors, without database reads.
- The object layer flushes its dirty transaction objects into the storage
  transaction before beginning a query. It sends a condition tree to storage;
  it does not filter results in Python. An unfiltered query uses concept
  instance listing through the same snapshot mechanism.
- Each iterator run captures its state when iteration starts. The core-owned
  result view includes immutable committed ancestry plus an owned snapshot of
  staged transaction effects/schema/creations at that revision. A proposed
  `cursor.result_view()` lets wrappers retain that exact view; later edits,
  commit or rollback cannot change yielded objects. This session-only view is
  not a committed historical change and does not redefine committed `fixed()`.
- Core/core-py own the condition AST and value/key semantics. The wrapper owns
  ergonomic term construction; engine and pure Python reference independently
  evaluate the AST. Native bindings translate it without a second evaluator.
- Core's proposed choices are inclusive `between` and inequality expressed as
  negated equality (therefore matching an absent slot); tests make these
  choices explicit rather than borrowing Python container coercions.
- Query method/property name collisions need an explicit term lookup escape;
  a valid schema is not silently forbidden because a field is named `where`.
  The additive escape's exact spelling remains the wrapper's API proposal.

Acceptance runs every comparison/named test and every eager-error case across
the pure Python and native backends; exercises no-condition listing, repeated
iteration and `first`; counts construction-time store reads; and mutates,
commits and rolls back a transaction after iteration starts while retaining
the original results and objects.

## S-01: allocation rollover, mutation and sealing

**Confirmed conflict between the stated requirements.**
STORE-21, TABLE-22 and RADIX-21 allow a transaction to change its own copy again
without copying it again. GEN-90/91/92 say only the newest segment can be
written, rollover seals the preceding segment, and sealed segments never
change. GEN-34/64 also require rewinding and reusing abandoned allocation space.

Counterexample: change object A in segment S, allocate enough to move to S+1,
then change A again before commit. Returning A's same copy requires writing S;
the literal rollover rule forbids it. Aborting after rollover also cannot
reuse a permanently sealed suffix. Reserving one operation's allocations does
not solve a later operation revisiting A, and an arbitrary transaction-size
cap is not authorized.

**Proposed resolution for review:** rollover closes a segment to further
allocation, but transaction-owned bytes remain mutable until the transaction
is finalized. Finalization freezes completed segments; immutable segments can
then be made durably sealed in the specified body-sync/seal-sync order.
Published bytes never change. Abandonment before finalization restores the
published mark. This requires clarifying GEN-90/91, not merely renaming an API.

There is a second consequence: MAP-26 allows durable sealing to lag commits,
whereas SHR-47 promises recovery of only one unsealed segment. A transaction
can span many segments and an asynchronous sealer can have a backlog. The
design must not claim a one-segment recovery bound without a bound on that
backlog, synchronous waiting, or another demonstrated protocol. These choices
affect requirements and remain explicit for user resolution; no source or
requirements have been changed in this pass.

Affected owners: generations, mapped, shared; consumers: store adapters,
object-table, radix-map, grow-list, engine. Required acceptance: repeated
same-transaction mutation across rollover, abort/reuse across rollover,
publication failure, crash at every seal transition, and slow/failed sealer
with a multi-segment transaction. Designs must distinguish independently
implementable algorithms from this unresolved durable-integration gate.

## S-02: journal checkpoint proof and bounded reopening

Journal owns the detailed protocol in
[its design](../gyldan-journal/dev-docs/DESIGN.md#recovery-proof-and-open-cost-gate).
A checksummed end slot written before the same sync as its referenced commit
can survive out of order with missing payload bytes. Its own checksum and a
valid commit frame do not prove the complete transaction was durable.

The coordinated single-sync proposal checkpoints a prefix whose sync has
already succeeded, then scans/validates the subsequent suffix. The checkpoint
may lag the newest committed record. Interleaved open transactions can make
the resume suffix arbitrarily long (JRN-22/52), so JRN-50 cannot promise
constant total reopening work without defining a bounded workload or a
different protocol. Ordered data sync then slot sync is a concrete alternative
with a second barrier; it does not meet a literal one-sync requirement.

Arbitrary corruption of a previously acknowledged tail and an incomplete
unacknowledged tail may have indistinguishable bytes without an independently
durable witness. The design refuses ambiguity instead of silently discarding
possible committed data. Failure model, checkpoint wording and the strict
open-cost/tail promises require an explicit decision. No requirement is
silently weakened to make the proposed protocol appear proved.

## S-03: discovery, locators and integrity costs

CAT-35/52 define membership from file headers and permit exhaustive discovery.
A folder-only open must discover database uniqueness; full discovery necessarily
scales with directory entries. A known validated root token permits bounded
direct metadata lookup, but is not evidence that arbitrary folder discovery
or whole-database integrity validation is constant-cost (SHR-11/13).

There is also a concrete segment locator gap: generation pointers carry a
tier-local segment number, while catalog lookup uses a random FileId and kind.
An implementation needs a mapping between them. Full scan is supported but
does not prove a bounded cold attach. A nonauthoritative keyed locator or a
specified deterministic identity scheme is a proposal requiring reconciliation
with CAT-35 and random identity rules; neither is assumed to exist.

Header-only catalog validation compares declared digests and relationships.
The journal/mapped owner validates actual bodies. These are complementary
checks, not interchangeable claims of full integrity from bounded header reads.
Closed-segment checksum validation can be lazy, but its first-use cost must be
reported separately from the trusted metadata path.

## S-04: read-only open and repair

SHR-40 requires recovered journal state; SHR-50 requires read-only callers to
take no locks and write nothing shared. The proposed read-only path uses trusted
current data and otherwise returns named `recovery_required`, allowing a
writable opener to recover before retry. This is an explicit clarification of
the automatic-open promise. Private replay is a potential alternative, but a
coherent lock-free journal snapshot protocol and its cost have not been
demonstrated by the current design; it is not an assumed prerequisite.

## S-05: same-transaction forward references and the file DAG

CAT-21 requires an acyclic file-dependency graph. GEN-71 permits a stored
pointer to another segment in the same tier, and transaction-owned nodes can
be updated after allocation advances. Thus a node in S can acquire a pointer
to S+1, while another node in S+1 refers to S. Both references may be valid at
the object level, but recording both physical file dependencies creates a cycle.

A conservative predecessor chain covers older targets only. Its two-entry
bound (predecessor plus lower-tier anchor) is not a complete solution for the
permitted forward-reference case. Reserving more dependency entries also does
not remove a cycle. Mutable dependency receipts solve when metadata is known;
they do not prove the graph constraint.

Catalog, generations, mapped and shared must agree the dependency semantics
or a demonstrated allocation/finalization scheme that preserves the required
store behavior. Neither topological relocation, transaction size limits nor
redefining dependencies is silently authorized. The integration fixture places
references in both directions across a rollover and checks catalog closure,
repair and completeness. This is a shared requirement decision; it does not
prevent isolated data-structure or receipt-format implementation.

## Remaining implementation handshakes

Exact builtin UUID/manifest fixtures, semantic wire tags, APIs marked proposed,
platform-specific Windows boot identity and namespace durability, and source
checker parser selection need implementation verification. They do not
authorize external-repository changes. Python's released YIDL route has a
separate [feasibility record](../gyldan-python/dev-docs/YIDL_FEASIBILITY.md).

## Other questions to close during integration

Entries added here must name provider, consumers, required semantics, proposed
resolution and a closing check. No entry authorizes external repository edits
or an unrecorded requirement change.
