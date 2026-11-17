# GyldanDB: repository status and delivery roadmap

Survey date: **18 November 2026**. This is a survey of all **24 active member
repositories**, their normal sources, build definitions, requirements, API
documents and recorded validation. `gyldan-wz` coordinates them and is not a
25th library. Scratch probes do not count as delivered implementations.

Engine and Memory are changing concurrently. The survey includes their visible
working-tree sources, including new files, without treating those files as a
completed release. No component builds, test matrices or GitHub Actions were
run or checked for this documentation update. Test results below are evidence
reported by their owners for the recorded source snapshots. A subsequent
uncommitted correction does not automatically inherit that qualification.

Related documents: [product overview](../README.md),
[dependency map](repo-map.svg), [map guide](repo-map.md),
[member/dev-docs inventory](workspace-inventory.md), and
[agreed Engine/Memory decisions](../gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md).

## Working-checkpoint refresh

This update supersedes the earlier implementation/qualification assertions in
this survey's detailed profiles and milestones. Consult the linked owner records
for exact tested sources; later working-tree edits do not inherit earlier results.

- **Engine and Memory are usable for regular testing.** Their pinned working
  checkpoint passed 13 GCI profiles, 24 configurations and 1,360 CTest cases,
  including capture/replay, Core conformance, lifecycle, queries, history,
  merges and consumers. Power-off recovery/rebuild is outside this Memory gate.
  See [checkpoint](../gyldan-engine/dev-docs/TESTING_CHECKPOINT.md) and
  [validation](../gyldan-engine/dev-docs/VALIDATION.md).
- **Shared's frozen checkpoint E is qualified.** All 13 profiles passed:
  24 configurations / 1,104 cases, zero failures, errors or skips. Standalone
  provider qualification passed 88 XML reports / 5,918 cases. Pi ext4/Btrfs used
  the XFS-built primary artifacts for complete runtime filesystem tests; these
  are not separate primary compilations. Newer logging/dependency changes are
  excluded. A later Files fix implements and qualifies Windows durable directory
  creation on local NTFS; ReFS and remote filesystems remain unsupported, and
  actual Windows 10 remains unverified because both tested hosts run Windows 11.
  See the [creation validation](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
  and [Files rationale](../gyldan-files/dev-docs/WINDOWS_DIRECTORY_DURABILITY.md).
  Controlled faults do not certify physical power-cut survival. See
  [Shared validation](../gyldan-shared/dev-docs/Validation.md).
- **Log is the new independent member.** Structured logging, owned deferred
  capture and lazy context passed 28 checks on seven profiles in both modes
  plus Clang sanitizers. Files now directly links Log; Engine integration is
  planned. See [Log validation](../gyldan-log/dev-docs/VALIDATION.md) and
  [integration proposal](../gyldan-log/dev-docs/GYLDAN_INTEGRATION.md).

The current map has **5 light-green, 19 dark-green and 0 amber** member nodes.
The older detailed discussion below remains background for deferred work, not
an assertion that Memory or Shared lack implementations.

## Overall position

The foundations are substantially implemented. Values, ordered keys, store
contracts, persistent structures, native files, cataloguing, journals and mapped
generations have normal packages and validation evidence. There is no reason
to restart those libraries to build the database.

The **pure Python reference database and object layer are usable now**. They
exercise the model without C++, native files or durable recovery. Engine and
Memory also provide a qualified C++ testing checkpoint. Shared has a working
native assembly and recovery checkpoint, with qualification complete for its
frozen source. Later logging integration is separately unqualified. The native Python bridge follows those concrete
backends and must reconcile the remaining C++/Python contract differences.

This yields three distinct delivery targets:

| Target | Position | What establishes it |
| --- | --- | --- |
| Python reference database and object layer | Delivered reference/package scope | Core Py, Test Py and Python installed-wheel qualification |
| First native C++ database in memory | Qualified working checkpoint | Engine/Memory: 13 profiles, 24 configurations, 1,360 passing cases |
| Durable multiprocess database and native Python product | Assembly/integration remains | Shared recovery/process acceptance, native durability limits, then Python binding conformance on Memory/Shared |

A component's completion is not proof that the assembled database has passed
its end-to-end tests. Conversely, Shared's remaining qualification does not make a
completed generic B+ tree or Journal implementation unfinished.

## Map status and evidence rules

The SVG and its [Graphviz source](repo-map.dot) use the following borders:

| Border | Meaning |
| --- | --- |
| **Light green — Complete** | The surveyed component scope is delivered, with no recorded component feature deferral or outstanding implementation identified here. |
| **Dark green — Stable, with deferred/open work** | A usable delivered component has documented follow-up. This can be optional future work, downstream qualification or an explicitly identified remaining requirement. It does not mean every requirement has passed. |
| **Amber — In progress** | Required implementation, assembly or current-source integration is actively incomplete. |

There are **5 light-green**, **19 dark-green** and **0 amber** member nodes.
Green **fill** independently means no production dependency on another Gyldan
member. Status borders and dependency independence are different facts.

The report distinguishes four kinds of remaining work:

- **Deferred:** deliberately outside the agreed first build, such as migrations
  or sealed-tail trimming.
- **Integration:** implemented components still need to be assembled and tested
  together, such as the native journal-to-Engine adapter.
- **Required acceptance:** a current requirement remains unproven or unsupported,
  such as device power-loss survival. Local NTFS recursive directory
  creation is now qualified; ReFS/remote support and actual Windows 10 coverage
  are not established. Required acceptance is not relabelled an optional enhancement.
- **Out of scope:** another component owns the feature, or the product does not
  promise it. BigInt arithmetic operators outside its stated contract are an
  example; they are not an unfinished database milestone.

CTest counts, Python cases and runner probes measure different things. A small
CTest count can contain large randomized or typed suites; the counts are not
comparable product-completeness scores. Rosetta x86 execution is not native
Intel Mac hardware coverage.

## Repository overview

Dependencies here are direct architectural/source dependencies. Exported CMake
targets can obtain some of them transitively. Test-only integrations and planned
native bindings are identified separately in the graph and profiles.

| Repository | Border | Delivered position | Principal follow-up |
| --- | --- | --- | --- |
| gyldan-base | Complete | Semantic types, UUIDs, bytes, codecs and checksums | No recorded component deferral |
| gyldan-bigint | Complete | Exact arbitrary-size integer values, interchange and comparison | Arithmetic outside the stated contract is out of scope |
| gyldan-key-encoding | Stable | Ordered tuples, field-aware comparison and bounds | Targetless-reference encoding; future index policies |
| gyldan-query | Stable | Shared conditions, exact evaluation, planning and traversal | Broader physical interval/index lowering |
| gyldan-store | Stable | Store contracts, references, leases and test providers | Named-root abstraction deferred |
| gyldan-radix-map | Stable | Persistent dense-number map and independent test binding | Optional replay-measured space/time optimizations |
| gyldan-bplus-tree | Stable | Ordered tree, immutable descriptors and canonical key interning | Model identity-layout and packing/reclamation work |
| gyldan-grow-list | Stable | Immutable lists, keyed histories and radix slots | Optional inline-newest representation |
| gyldan-object-table | Stable | Stable-ID copying adapter and Generations integration | Location cache; qualification of latest integration edits |
| gyldan-generations | Stable | Heap and native mapped provider checkpoint | Future capacity/tail features; assembled recovery qualification |
| gyldan-files | Stable | Native/memory file, mapping, lock and durability mechanisms; local NTFS creation qualified | ReFS/remote creation unsupported; actual Windows 10 unverified; other native acceptance limits remain |
| gyldan-catalog | Stable | Common headers, inventories, relationships and staged creation | Provenance families, multiple folders/parents |
| gyldan-journal | Stable | Streaming transactions, two barriers, replay and recovery | Group commit and Shared integration |
| gyldan-mapped | Stable | Native segment provider, admission, sealing and readiness | Shared format coordination; deferred storage features |
| gyldan-core | Stable | C++ model/API, Query binding, records and conformance package | Policy wording alignment and concrete provider acceptance |
| gyldan-engine | Stable | Qualified model/provider checkpoint over real storage structures | Deferred indexes/migrations; later native-provider changes qualified separately |
| gyldan-memory | Stable | Qualified heap database with public capture/replay | Deferred enhancements; no native power-off recovery gate |
| gyldan-shared | Stable | Frozen E native assembly/recovery checkpoint qualified on all 13 profiles | Qualify later logging integration; retain native capability limits |
| gyldan-log | Stable | Independent structured logging and lazy context, seven-profile qualification | Database routing/Engine integration; current Files wiring |
| gyldan-core-py | Complete | Python contract, values, query algebra and reusable suites | Native providers must implement the delivered contract |
| gyldan-test-py | Complete | Pure Python reference database and memory catalogue | Native durability is outside its scope |
| gyldan-python | Stable | Pure object/query/folder layer with generated classes | Native bindings and richer declaration support |
| gyldan-testing | Stable | Reusable C++ test worlds, assertions and build checks | Remaining file/process helpers |
| gyldan-gci | Complete | Installable parallel cross-host test runner | Current test-source/report evidence needs to stay aligned |

## Earlier detailed survey

The profiles and delivery milestones below were recorded before the working
checkpoint and Log integration. Their implementation/evidence statements are
historical; the refresh above and each owner's current validation record take
precedence. Deferred-feature discussions remain useful planning background.

## Values, query algorithms and persistent structures

### gyldan-base

**Purpose and delivery.** Header-only, standard-library-only semantic quantities,
UUIDs and counting sources, byte buffers/codecs, canonical big-endian fields,
checksums, stored-object admissibility and shared damage errors. It supplies the
common vocabulary without importing the model or operating-system services.
Direct Gyldan production dependencies: none.

**Evidence.** The [README](../gyldan-base/README.md) records 79 checks in Debug
and Release on seven configured platforms, consumers and sanitizer checks,
plus minimum-CMake and generated-code inspection evidence.

**Remaining scope.** No explicit deferred feature or open decision was found in
the [requirements](../gyldan-base/dev-docs/REQUIREMENTS.md). OS entropy belongs
to Files, and model-specific types belong to their owners. Base is ready for
the first database assembly.

### gyldan-bigint

**Purpose and delivery.** Independent header-only signed integer values of
arbitrary size, decimal and sign/magnitude interchange, int64 conversion,
canonical output, negation and exact comparison with binary64. Both
least-significant-first interchange magnitudes and most-significant-first
stored magnitudes are supplied.

**Evidence.** The [README](../gyldan-bigint/README.md) records the 43-check
real-machine baseline, Debug/Release and non-Windows sanitizers, followed by
seven-environment GCI qualification.

**Remaining scope.** The [requirements](../gyldan-bigint/dev-docs/REQUIREMENTS.md)
have no open decision or explicit feature deferral. Addition, multiplication
and division are outside this library's stated contract. The database has an
exact integer value/interchange/comparison component; this report does not
claim a complete Python `int` arithmetic operator implementation in C++.

### gyldan-key-encoding

**Purpose and delivery.** Independent ordered tuple encoding with eight part
kinds, per-part ascending/descending direction, canonical arbitrary integers,
escaped binary text, decoding, unsigned byte comparison, allocation-free
field-aware match information and prefix/range bounds. BigInt is adapted
through primitive sign/magnitude inputs, without a production dependency.

**Evidence.** [Validation](../gyldan-key-encoding/dev-docs/VALIDATION.md) reports
17 CTest entries across seven-platform Debug/Release and Clang sanitizers,
including golden vectors, two allocator bindings, randomized comparisons and
large magnitude transitions.

**Deferred and first-build effect.** KEY-27's distinct targetless-reference
encoding is deferred. Index policy may later revisit mixed numeric order,
null placement and owner representation. Boundary caches are optional. Current
ordinary keys are sufficient for the first model; query execution and zigzag
search belong to consumers. A future index requiring another part kind should
make that need explicit. See [requirements](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md).

### gyldan-query

**Purpose and delivery.** Header-only conditions, exact value comparison,
captured readers, tagged keys, predicate evaluation, index specifications,
complete-candidate/superset planning and zigzag traversal. Core configures the
actual Query-owned condition tree. Production dependencies: Base and Key
Encoding; arbitrary integers are supplied by the consumer.

**Evidence.** [Validation](../gyldan-query/dev-docs/VALIDATION.md) records 39
checks in seven-platform Debug/Release plus Clang sanitizers. This includes
mixed integer/BigInt/float vectors, keyed and independent existential looks,
scan/index agreement, isolated headers and consumers. The
[Core binding API](../gyldan-query/dev-docs/CORE_INTEGRATION_API.md) is delivered.

**Deferred and first-build effect.** Broader full-domain, keyed and heterogeneous
numeric physical interval policies remain future work. Correct scans and
residual filtering already preserve their predicate meanings. Engine still
owns the real model's schema/view binding. Physical model query indexes are
not required to make the agreed first alpha answer queries correctly.

### gyldan-store

**Purpose and delivery.** AllocationStore/CopyingStore contracts, runtime and
stored references, leases, prepared writes, plain/checking providers and an
independent shared-pointer allocation binding. The test binding constructs and
destroys real C++ objects while persistent-node restrictions remain intact.
Production dependency: Base.

**Evidence.** The latest [validation section](../gyldan-store/dev-docs/VALIDATION.md)
records 54 checks across seven-platform Debug/Release and Clang sanitizers.
Earlier 37- and 53-check sections describe historical snapshots.

**Deferred and first-build effect.** Named roots are deferred; the selected
Engine assembly gets roots from Generations. Reclamation and native durability
are provider/owner responsibilities. The exported conformance suites can
qualify concrete stores now. See [requirements](../gyldan-store/dev-docs/REQUIREMENTS.md).

### gyldan-radix-map

**Purpose and delivery.** Persistent dense-number mapping with top-down
first-write copying, shared retained subtrees, typed roots, width policies,
removal tombstones and atomic batches. It works through real supplied-store
references and has an independent shared-pointer correctness binding.
Production dependencies: Base and Store.

**Evidence.** [Validation](../gyldan-radix-map/dev-docs/VALIDATION.md) reports
44 registered checks: Clang/MSVC run all 44; GCC reports 43 passed and one
explicit immovable-`bit_cast` capability skip. Seven-platform Debug/Release and
Clang sanitizers are covered. The skip must remain visible in summaries.

**Recorded optimization work.** The
[optimization and replay note](../gyldan-radix-map/dev-docs/OPTIMIZATION_AND_REPLAY.md)
discusses smaller widths, compact/adaptive nodes, path compression, pruning,
bounded delta buffers, and B+ base/overlay or replacement designs. Logical
journal replay should compare memory, throughput, latency and retained
snapshots. These are optional experiments, not missing baseline correctness.
An older paragraph awaiting a Generations fixture predates later integration.

### gyldan-bplus-tree

**Purpose and delivery.** One unique-key ordered tree with immutable node
descriptors, versioned fields, fixed/full-byte keys, transactional canonical
key interning, joint pool/index preparation, leaf-linked scans and split/merge
operations. Base and Store are production dependencies; Radix Map is an
optional binding. A separate shared-pointer binding supports independent tests.

**Evidence.** [Validation](../gyldan-bplus-tree/dev-docs/VALIDATION.md) reports
30 checks across seven-platform Debug/Release and sanitizers, including model
oracles, tiny capacities, failure sweeps, stored roots/reference values and
source/installed consumers.

**Future work and ownership.** Generic byte-key interning is implemented.
[Further model UUID/object-identity layout work](UUID_INTERNING_FUTURE.md) is a
separate future note. Small metadata packing and reclamation are not baseline
blockers. An owner must preserve the domain identity and publish its directory,
reservation cursor and tree roots together; that is consumer integration.

### gyldan-grow-list

**Purpose and delivery.** Immutable grow-only lists and strictly increasing
keyed histories over reserved radix slots, captured prefixes, partition and
predecessor searches, inline small entries, immutable external payloads and a
shared slot domain. Production dependencies: Base, Store and Radix Map.

**Evidence.** [Validation](../gyldan-grow-list/dev-docs/VALIDATION.md) reports
six registered checks across seven-platform Debug/Release and Clang sanitizers.
Those entries contain substantial model/failure coverage, including
65,536-entry growth, widths 2–256 and allocation-free reads.

**Deferred and first-build effect.** Keeping newest entries directly in the
head is deferred; the current physical locator already supports newest reads.
Reference-holder allocation overhead is an optimization cost. Engine must
connect domains and heads to the same allocation/publication transaction.
The old allocation experiment is not the delivered representation.

### gyldan-object-table

**Purpose and delivery.** Stable-ID copied references, first-write relocation,
fixed-reference forwarding, semantic fields, owner-held radix-root/next-ID
state, independent checking and repeated allocation-free resolution.
Production dependencies: Base, Store and Radix Map. Generations is an optional
test integration, not a production dependency.

**Evidence.** The [validation report](../gyldan-object-table/dev-docs/VALIDATION.md)
records the 69-check baseline and newer **125-check Generations integration**
across eleven Debug/Release environments plus sanitizers. The
[integration report](../gyldan-object-table/dev-docs/GENERATIONS_INTEGRATION.md)
covers real segment pointers, rollover, abandonment/reuse, frozen publication
retry and complete root/next-ID publication.

**Evidence boundary and deferred work.** A location cache is deferred. Current
working edits also include Engine-driven null-field initialization and stale
interior-address corrections after differently sized reuse. The recorded
125-check baseline does not explicitly identify every later correction; the
final source bundle must qualify the changed bytes. Complete Engine roots,
native recovery and reclamation remain owner responsibilities.

## Native files and segment providers

### gyldan-files

**Purpose and delivery.** Public file/folder operations, durable barriers,
staged/no-replace creation, physical identities, locks, mappings/reservations,
entropy and process/boot services. It supplies Linux/macOS/Windows native
adapters and memory/fault/crash-image bindings. Production dependency: Base.
Its native target contains compiled platform code.

**Evidence.** [Validation](../gyldan-files/dev-docs/VALIDATION.md) records 47
checks across eleven Debug/Release environments plus Clang sanitizers,
covering operations, locks, mappings, partial failures, staging, retained
ownership and consumers. The later directory-creation regression matrix passed
15 effective profiles in Debug/Release: 2,598 checks and 48 expected filesystem
profile skips. Fresh installed-Python creation acceptance passed 448 cases
across eight profiles in both modes. See the
[creation validation](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
for the exact sources, retry evidence and qualification limits.

**Native acceptance boundary.** Windows durable recursive directory creation
is implemented and qualified on local NTFS, including fresh missing ancestors
and existing-path repair. ReFS and remote filesystems remain unsupported for
the strict directory barrier. Both Windows hosts run Windows 11 25H2 build
26200.9974; legacy `win10` profile names do not qualify actual Windows 10.
The [Files rationale](../gyldan-files/dev-docs/WINDOWS_DIRECTORY_DURABILITY.md)
explains the documented API composition and filesystem guard. Windows
reboot/hibernation/Fast Startup boot identity and actual device power-loss
survival remain separate acceptance concerns. Passing creation tests does not
establish physical power-cut survival.

**Deferred.** Sealed-tail truncation and cross-process mapping-lifetime
coordination are deferred; ordinary truncate/sync primitives exist. Memory has
no Files dependency, so these native gates must not hold up Memory completion.

### gyldan-catalog

**Purpose and delivery.** Common headers, typed identities and working-set
coordinates, portable names, immutable inventories, relationship/role checks,
staged creation and leftover administration. It contains no model, recovery or
OS calls. Production dependencies: Base and Files.

**Evidence.** [Validation](../gyldan-catalog/dev-docs/VALIDATION.md) records 37
checks across eleven Debug/Release environments plus sanitizers. Temporary-file
inspection and the documented Files naming/publication gaps are resolved; see
[Files integration](../gyldan-catalog/dev-docs/FILES_INTEGRATION.md).

**Deferred and integration.** Copied-database family/provenance identity,
multi-folder catalogues and multiple-parent native handles remain future
work. Shared must register Journal/Mapped kind readers, select working sets
and execute recovery. Catalogue file naming and staged installation alone do
not implement a complete multi-file rebuild protocol.

### gyldan-journal

**Purpose and delivery.** Header-only opaque transactional logging: canonical
frames/chunks, alternating checkpoint slots, streaming/interleaved records,
borrowed writer authority, process checks, explicit tail preparation, rollback,
captured-end readers, saved positions and reader-side outcome evidence.
Production dependencies: Base, Files and Catalog.

**Evidence.** [Validation](../gyldan-journal/dev-docs/VALIDATION.md) records 48
checks across eleven Debug/Release environments plus sanitizers. Coverage
includes both ordered durability barriers, surviving slot prefixes, damage/torn
classification, failed-sync cleanup, unexpected provider exceptions, native and
memory bindings, fork behavior and consumers. The selected
[API](../gyldan-journal/dev-docs/API.md) is implemented.

**Deferred and integration.** Group commit is deferred. Rotation,
fragmentation and historical indexes are not supplied by the current scope.
Shared must adapt Engine records, retain lock/process/reopener lifetimes and
store the actual opaque journal position with the unit publication. A logical
capture counter is not a native recovery position. Actual device guarantees
remain bounded by Files and the final assembled tests.

### gyldan-mapped

**Purpose and delivery.** Native per-unit segments and control files,
Catalog-backed creation/opening, selected working sets, pinned read/writer/
rebuilding contexts, address registration, lazy integrity admission, demand
attachment, allocation-plan preparation, frozen extents, asynchronous sealing,
boot trust, readiness and replacement controls. Production dependencies:
Base, Files, Catalog and Generations.

**Evidence.** The new [validation report](../gyldan-mapped/dev-docs/VALIDATION.md)
records **54 checks on eleven Debug/Release environments**, plus WSL GCC and
Clang sanitizers. It covers native mapping faults, independent mappings,
process publication/crash points, creation races, rollback/reuse, seal and
protection failures, and exported provider/allocation suites. The old map's
“design/no normal source” status is obsolete.

**Handoff and deferred work.** The
[Mapped handoff](../gyldan-mapped/dev-docs/SHARED_HANDOFF.md) offers a flag-based
selector: exactly one sound, ready, non-replaced root trusted in this boot may
win; multiple eligible roots conflict. The newer
[Shared implementation decisions](../gyldan-shared/dev-docs/IMPLEMENTATION_DECISIONS.md)
choose stronger durable predecessor/incarnation evidence. That additional
root-format/API coordination is active work for Shared's selected contract;
the earlier generic checkpoint does not already implement it.
Oversized/variable-capacity allocation, EOF trimming, background integrity
sweeps, size optimization, reclamation and multiple-parent handles are deferred.

**Format coordination remains.** The accepted two-4-KiB transaction-head
decision is not Mapped's current wire layout. It currently has one publication
word and a root body beginning at 4096. That must be reconciled before declaring
the agreed native head format complete; placing the second block there would
collide with the current initial descriptor. See
[API layout](../gyldan-mapped/dev-docs/API.md) and the
[accepted decision](../gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md).

### gyldan-generations

**Purpose and delivery.** Deterministic allocation, typed segment pointers,
fixed allocations/stored references, immutable descriptors, snapshots,
writer exclusion, rewind/reuse and atomic publication over a supplied space.
Production dependencies: Base and Store. Heap remains OS-free; Mapped supplies
native storage and durable sealing.

**Evidence reconciliation.** The older
[validation report](../gyldan-generations/dev-docs/VALIDATION.md) records the
75-check, seven-environment heap milestone. The newer
[mapped checkpoint](../gyldan-generations/dev-docs/MAPPED_INTEGRATION.md)
explicitly supersedes its “mapped integration pending” wording: 87 standalone
checks pass in Debug/Release on WSL GCC, Windows 11 MSVC, ARM macOS and Pi,
with native provider coverage also exercised in Mapped's eleven-environment
matrix. Sealing integration is implemented rather than awaiting a redesign.

**Deferred and integration.** Automatic larger/varying segment capacities and
sealed-tail truncation remain future work. Native durability policy and
reclamation belong to owners. The current `GenerationStore::publish` performs
publication and then calls potentially fallible `latest()`; native integration
must preserve a known published outcome if later admission/readiness fails.
It must not handle that case as an unpublished rollback.

## C++ model and database assemblies

### gyldan-core

**Purpose and delivery.** Model-only values/keys/errors, builtin identities,
complete version coordinates, the Query-owned condition binding, provider
interfaces, guarded owning query metadata/results, canonical generated logical
records/commit decisions and 14 exported backend conformance cases.
Production dependencies: Base, BigInt and Query. Taut-generated code includes
one compiled foundation owner; normal consumers do not run the schema generator.

**Evidence.** [Package validation](../gyldan-core/dev-docs/PACKAGE_VALIDATION.md)
records 50 checks in each of 15 configurations. The
[implementation status](../gyldan-core/dev-docs/IMPLEMENTATION_STATUS.md)
distinguishes delivered package functionality from concrete backend execution.
Running Core's exported suite through Memory/Shared is downstream acceptance.

**Follow-up.** Apply the latest recorded bootstrap numbering and the accepted
history, merge and creation-order rules consistently across consumers. Native multiple-parent
handles and index-backed query execution remain future scope. These are not
reasons to describe Core's already delivered value/API/codec package as absent.

### gyldan-engine

**Purpose and delivery so far.** The reusable model implementation over supplied
storage and services. Normal source now includes real structure composition and
interning, indexed model layout, captured layered reads, pending deltas, value
encoding, schema checks, transactions, queries, merges, history, logical journal
capture, replay helpers and a new `BasicDatabase`/Core provider façade.

Architectural direct dependencies are Core, Store, Generations, Object Table,
Radix Map, B+ Tree, Grow List, Key Encoding, Query and Base. Exported targets
obtain several of these transitively; the model's dependency closure stays
file-free.

**Evidence boundary.** Module/composition tests and package definitions exist,
but no final stable full Engine/Memory validation report was found. The
[implementation plan](../gyldan-engine/dev-docs/ENGINE_MEMORY_IMPLEMENTATION_PLAN.md)
is a work plan, not acceptance evidence. Source appearing during the survey
does not prove that all nondeferred behavior is complete.

**Required now.** Finish façade/lifecycle/history integration and the common
live/replay application path. Run actual Core conformance, independent model
oracles, no-op/rollback/failure/cost tests, retained views, source/installed
consumers and the full configured GCI matrix on the final source bundle.

**Deferred.** Migrations and migration-aware merges, physical query indexes,
multiple-parent native handles, reclamation, oversized/larger segments and
sealed-tail trimming. Native Shared durability is not an Engine/Memory
completion gate. Preserve the future provider interfaces without pretending
Memory proves native crash survival.

### gyldan-memory

**Purpose and delivery so far.** A real file-free heap assembly of the same
Engine. Normal source now contains `memory::Database`, creation and repeated
opening, custom UUID/journal overloads, the heap-unit factory, file-free native
entropy/process services, fork checking, packaging and conformance/consumer/
process fixtures. It does not implement another model.

Architectural dependencies: Engine, Core, Generations and Base; the target
currently obtains these through Engine and selects a platform entropy service.
It does not depend on Files, Catalog, native Journal or Mapped.

**Required now.** Complete and qualify real Core conformance, independent
sessions/writers, rollback, retained lifetime/fork/resource failures and logical
capture/replay equality at every retained Version. A public replay factory was
not yet present in the surveyed `memory.h`; the Engine dispatcher alone is not
that public assembly. Finish package consumers and current-source GCI evidence.

**Scope.** The [requirements](../gyldan-memory/dev-docs/REQUIREMENTS.md) and
[accepted decisions](../gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md) keep
disk durability, power-loss recovery, sealing and multiprocess validation in
Shared. They must not become artificial blockers for completing Memory.

### gyldan-shared

**Purpose and current state.** The native durable, multiprocess assembly is
specified in [requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md),
[design](../gyldan-shared/dev-docs/DESIGN.md) and the new
[implementation decisions](../gyldan-shared/dev-docs/IMPLEMENTATION_DECISIONS.md).
No normal implementation/CMake
package was found. Planned dependencies are Engine, Core, Generations, Mapped,
Journal, Catalog, Files and Base. Shared reuses Engine's model unchanged.

**Required implementation.** Database selection and mandatory inventory;
per-unit writer authority and writable-open exclusion; a native journal adapter;
durable-before-visible publication; catch-up, rebuild, activation and seal-aware
repair; read-only/following readers; child adoption and merge locks; outcome
lookup; stale/fork lifetime handling. This is substantial orchestration work,
even though the underlying providers now have usable tested interfaces.

**Contracts to close.** Persist opaque native journal positions with the same
unit publication, preserve known-published failure outcomes, coordinate the
two-block head layout and durable replacement-lineage operations, restore exact
seal jobs and qualify replacement/readiness with real failures. The new Shared
decision record follows the later Core decision: builtins are ordinary recorded
root bootstrap change 1. It explicitly supersedes the earlier conversation's
direct, unjournalled-baseline choice; no extra baseline marker is added.
Mapped's earlier flag-based selector does not alone satisfy the stronger
replacement evidence chosen by the new Shared record.

**Deferred.** Snapshot files as replay accelerators, multiple-parent native
handles, larger/oversized segments and sealed-tail trimming. Journal reclamation
and sharing a database between machines are outside the stated scope. Complete
crash/process/platform acceptance remains required for the durable database.

## Python contract, reference provider and object layer

### gyldan-core-py

**Purpose and delivery.** Installable Python 3.12+ standard-library-only values,
keys/errors, ABCs, immutable query algebra, metadata/cursor and catalogue
selection contracts, object-facing access, explicit layer-qualified history,
ordered-parent APIs and reusable pytest suites. It contains no database
implementation and has no Gyldan production dependency.

**Evidence.** Joint installed-wheel qualification with Test Py and Python reports
169 cases per Unix configuration and 168 plus one real-fork skip on Windows,
across five GCI environments in Debug/Release-labelled configurations, plus
minimum-Python checks. See [implementation](../gyldan-core-py/dev-docs/IMPLEMENTATION.md)
and [joint validation](../gyldan-test-py/dev-docs/VALIDATION.md).

**Native integration obligation.** The delivered contract now requires ordered
multiple parents and explicit merge destinations. Its history is explicitly
per layer. Native C++ first-build scope is single-parent and adds captured
view-relative item history. A bridge must reconcile those differences and test
them; they are not already proven equivalent. See
[catalogue/history API](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md).

### gyldan-test-py

**Purpose and delivery.** The in-memory reference implementation over Core Py:
typed slots/tombstones, schema and inheritance, transactions, fixed versions,
overlay/COW layers, selected/full merges, queries and owned metadata. Its
`MemoryCatalog` models inventory/selection, independent and read-only sessions,
writer contention and diagnostics. Ordered multiple parents and explicit
per-layer history are implemented. Production dependency: Core Py only.

**Evidence.** [Validation](../gyldan-test-py/dev-docs/VALIDATION.md) records the
joint five-environment installed-wheel qualification, independent seeded query
and layered-model traces, typed collisions and failure atomicity.

**Scope.** Native directory scanning, physical durability, interprocess locks,
rebuild and power-loss recovery are outside this reference provider. Their
absence is not an unfinished Test Py feature. Its public interfaces and oracle
are available to test the real backends.

### gyldan-python

**Purpose and delivery.** Pure Python generated objects, per-view classes and
inheritance, scalar/collection/reference attributes, canonical identities,
change tracking and transaction flush/no-ops, metadata-driven query objects,
weak caches, folders and fluent shared-AST queries. It is qualified on Test Py.

**Actual runtime dependencies:** Core Py, `yidl==0.1.4`, and
`astichi==1.1.5`. Test Py/pytest are test dependencies. C++ Core, Memory, Shared
and pybind11 are planned native integration edges; they are not imports of the
delivered pure package. See [package metadata](../gyldan-python/pyproject.toml).

**Evidence.** [Validation](../gyldan-python/dev-docs/VALIDATION.md) records the
joint 169-case Unix / 168-plus-fork-skip Windows qualification in isolated real
wheels, dependency/import checks and generated-artifact regeneration. This
does not build or qualify a native extension.

**Required product work and deferrals.** Implement native providers/bindings,
factory and lifecycle behavior, GIL/error/fork handling, and run the object
suite over real Memory/Shared. Richer annotations/decorators and two-way
declaration synchronization remain follow-up work. Migration declarations,
evaluation/chains and richer object conveniences are explicitly deferred.
An older implementation tail describing history as unresolved predates the
new explicit Python per-layer contract.

## Test support and orchestration

### gyldan-testing

**Purpose and delivery.** Header-only typed-world registration, named-reason
assertions, failure-injectable byte allocators/accounting, lexical source checks,
isolated-header compilation and source/installed consumer checks. Dependencies:
Base and external GoogleTest. It supports tests and is not a database runtime
dependency.

**Evidence.** [Validation](../gyldan-testing/dev-docs/VALIDATION.md) records ten
checks on seven Debug/Release environments plus Clang sanitizers and consumers.

**Remaining requirements.** Temporary-folder ownership/cleanup, corruption and
truncation/file-writing helpers, process spawn/kill/timed waits, barriers and
output parsing remain support work. They are written as requirements rather
than a formal Deferred section, so the complete original wish list is not
delivered. Existing suites/fixtures allow Memory to proceed. Shared needs
these helpers or equivalent harnesses for its native/crash qualification.
The lexical checker is not proof of every semantic coding rule.

### gyldan-gci

**Purpose and delivery.** Installable argparse CLI with private host/compiler
profiles, verified working-source snapshots, scratch/build exclusion,
SSH/local/WSL workers, parallel/sequential operation, incremental caches,
compiler verification, CMake/CTest/install execution and aggregate reports.
Repository collections and explicit dependency bundles are supported. No Git
push is required to transfer the same source snapshot to every worker.

**Dependencies and evidence.** No Gyldan production dependency. Runtime is
Python 3.9+ and PyYAML; workers need the documented Git/SSH/Python/build tools.
[Validation](../gyldan-gci/dev-docs/VALIDATION.md) records four controllers,
seven platforms, 28 probes and 28 platform smoke runs / 56 Debug+Release build
configurations. That proves runner mechanics, not database correctness.

**Evidence caveat.** The report describes eight original regression tests;
current source has 18 test methods. This survey did not execute those 18 or
claim that the old report qualifies every later change. No formal product
feature deferral was found. Machine/CI profile compatibility and each member's
own tests remain the corresponding owners' responsibility.

## Integration contracts that matter now

### Preserve the common Engine and the agreed model

The current [Core requirements](../gyldan-core/dev-docs/REQUIREMENTS.md),
[Engine decision record](../gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md) and
[Shared decisions](../gyldan-shared/dev-docs/IMPLEMENTATION_DECISIONS.md) record
the active policy. They were being reconciled during this survey:

- The later Core decision uses ordinary recorded builtin creation and writes
  as **root bootstrap change 1**, after unnumbered root creation. Expose the
  ready root only after bootstrap completes; the first changing caller commit
  is **2**. Children inherit the baseline, start locally at 0 and first change
  at 1. Replay applies the recorded bootstrap operations. This supersedes the
  earlier direct, unjournalled-baseline discussion. No separate baseline-version
  marker is added; missing required UUIDs fail ordinary validation.
- Capture the complete ancestry at transaction start and retain it with the
  change/replay input. Later ancestor commits do not retarget the transaction.
- Validate merges against the prospective destination schema and reject the
  whole incompatible merge. Preserve ordinary child-wins overwrite semantics.
  Migration-aware reconciliation remains deferred.
- Enforce reference target concepts, accepting the target or any transitive
  derived concept and refusing unrelated targets.
- Use the agreed local creation presentation and append new merge identities
  in their child-relative order. Do not introduce a global creation counter.
- Keep local transaction navigation separate from owned, captured item-history
  traversal. Historical item entries preserve source provenance and the correct
  mixed overlay state; a COW handle keeps its inherited cutoffs.

This survey records the latest owner documents; it does not change member
contracts or implementation on other agents' behalf. The bootstrap decision
changed while the audit was running, and the Engine ledger and plan were then
updated to match Core/Shared. Final conformance must prove that same policy in
the actual assembled capture/replay path.

### Native journal position and outcome handling

The current Engine capture/replay helper uses a logical `JournalMark` counter.
Journal's real `JournalPosition` is an opaque saved resume/commit position.
Shared's bounded recovery check needs the actual position, its preceding commit
identity where present, and the represented attempt's identity, published
consistently with the unit's roots.

The assembly needs a public opaque owner-metadata or trait-based position seam;
an independently updated side file or a history-sized ordinal lookup is not a
substitute. Current logical capture replay is also not automatically native
suffix catch-up. Preserve existing record bytes, decisions and causal bases.

Journal errors retain stage, primary cause and cleanup cause. A commit failure
after mutation may be unknown even if cleanup succeeds. Shared must stale the
affected session while retaining its safe logical read state and releasing
writing capability when safe. A failure after confirmed durability or visible
publication cannot be reclassified as an ordinary aborted transaction.

### Mapped publication, activation and sealing

The mapped checkpoint already supplies preparation, exact frozen extents,
readiness, replacement and independent seal jobs. Its handoff permits a safe
flag-based selector. During this survey, Shared's new implementation record
selected stronger durable predecessor/incarnation evidence and assigned the
root-codec operations to Mapped. Those selected interfaces now need coordinated
implementation; ready/replaced flags alone do not complete the newer contract.

The accepted two alternating 4-KiB head blocks remain a separate format item.
Coordinate it with Mapped/Generations/Catalog header bounds and bootstrap
placement; current root-body offset 4096 conflicts with a second head there.
Four-KiB alignment alone is not an atomic-write guarantee.

On recovery, retain exact sealing generation/used-end information. The final
allocation frontier alone cannot reconstruct every seal request. Independent
seal/protection failure does not roll back an acknowledged model commit. Old
snapshots keep their backing rather than silently rebinding to replacement
files. Shared must exercise these rules through its own failure/process tests.

### C++ and Python conformance alignment

The reference Python contract is ahead of native first-build policy in ordered
multiple parents and explicit destination selection. The two history surfaces
also have distinct scopes. The native binding must either support the required
Python contract or explicitly agree and test capability/versioned scope before
claiming complete Python provider conformance. Quietly omitting cases or making
the reference implementation's results stand in for native evidence is not a
completion route.

Query metadata must carry the actual derived concept's complete supported
descriptor graph with stable view ownership. Check all metadata required by
generated Python classes against the C++ DTOs; a query yielding the right UUIDs
alone does not qualify the object bridge.

## Delivery plan to a working GyldanDB

### Milestone 1 — qualify the real Memory database

Finish the existing Engine/Memory workstream using the real Generations →
Object Table → B+/Grow structure assembly. Keep the normal model implementation
in Engine and the heap/process/source/session services in Memory.

Acceptance should include:

1. Core's exported backend conformance through the actual provider.
2. Create/open/reopen, recorded root bootstrap and numbering, independent sessions and
   per-unit writers, child modes, fixed/captured views and logical close.
3. Schema/name/inheritance/reference refusals, atomic calls and whole-merge
   rejection, no-op commits, rollback and retained previous snapshots.
4. Shared Query semantics and complete captured metadata, including pending
   queries surviving later mutation/rollback.
5. Public logical capture/replay with the same apply path, recorded identities,
   decisions and ancestry, equal readings at every retained Version and exactly
   the ordinary recorded bootstrap, without an additional baseline marker.
6. History examples covering parent/child changes, COW cutoffs, hidden values,
   tombstones, non-touch transaction bases and pre-child ancestor projection.
7. Fault/cost/oracle and lifecycle/fork checks, source and installed consumers,
   followed by GCI Debug/Release and applicable sanitizers on the final bundle.

Native file durability, power-loss recovery and cross-process mapped behavior
are not Milestone 1 gates.

### Milestone 2 — implement Shared over the stable providers

Build the thin native assembly: public factories and selectors, complete
Catalog inventory on every open, per-unit journal/working-set ownership,
borrowed unit writer authority, the writable-open exclusion, and native journal
adaptation. First prove an ordinary create/commit/reopen against the unchanged
Engine; then implement catch-up, child adoption and replacement/rebuild.

Close the native mark/head/failure-state interfaces before relying on durable
recovery. Keep readers lock-free under the chosen model, check ready/replaced
state around capture, retain stale/fixed ownership, and schedule seals under
their separate authority. No duplicated model, journal decoder or OS layer is
needed in Shared.

### Milestone 3 — qualify durable and multiprocess behavior

Run the Shared tests over fault-injected in-memory file/segment worlds and real
processes. Stop writers at the named commit, creation, catch-up, rebuild and
activation boundaries. Reopening must expose exactly the validated committed
state and never a partial candidate. Verify interprocess writer exclusion,
read-only no-mutation behavior, independent unit concurrency, outcome lookup,
retained stale views, fork detach, exact sealed repair and canonical replay.

Files' Windows durable ancestor creation is now qualified on local NTFS using
fresh paths, rather than a precreated-directory workaround. Preserve the strict
unsupported refusal for ReFS and remote filesystems; actual Windows 10 coverage
remains unverified. Follow the [creation validation](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
and keep actual device/boot/filesystem claims within the evidence established.

### Milestone 4 — deliver the native Python product

Implement the native factory/provider bindings over Memory and Shared, then
run Core Py and the generated-object/query/folder suites against both actual
backends. Cover catalogue selection, independent sessions, native error and
unknown-outcome propagation, object metadata, GIL/lifetime/fork behavior and
installation in isolated wheels. Reconcile ordered-parent, merge and history
contract differences before declaring parity with Test Py.

The reference provider remains the fast oracle, rather than becoming a hidden
fallback for a missing native database feature.

## Work that can remain deferred

| Work | Why it can wait for the agreed first build |
| --- | --- |
| Migrations and migration-aware merges | Basic schema/transactions work first; incompatible merges fail atomically. Existing historical data is not silently converted. |
| Physical model query indexes and richer interval policies | Correct scan/residual semantics exist. Performance indexing is a separate post-alpha priority. |
| Replay snapshot files | They shorten recovery; full journals remain authoritative without them. |
| Group commit | Per-transaction two-barrier commits already provide the selected contract. |
| Radix packing, path compression, delta buffers and alternate trees | Optional optimizations should earn their cost in representative journal replays. |
| Inline newest entries and metadata packing | Current locators/representations meet baseline semantics. |
| Automatic larger segments for an oversized object | Named too-large refusal is the selected first-build behavior; total transactions can still span segments. |
| Sealed unused-tail truncation | Full physical capacity remains valid; safe cross-process mapping exclusion needs later design. |
| Allocation reclamation, provenance families and multiple folders | Separate lifetime/identity work, not substitutes for current correctness. |
| Multiple-parent native handles | Deliberately deferred in C++; reconcile the already richer Python contract at the binding boundary. |

See [deferred storage features](DEFERRED_STORAGE_FEATURES.md),
[UUID interning future work](UUID_INTERNING_FUTURE.md) and each member's owning
requirements for the exact boundaries. A future note does not undo already
delivered generic interning or mandate a new first-build feature.

## What this survey changed

The root overview, map source/SVG, map guide and member/dev-docs inventory were
refreshed. The old grey Mapped node, heap-only Generations claim, 69-only Object
Table status and ambiguous Python dependency edges were updated. Component
implementation, member requirements, existing agent work and workspace
registration were not changed by this survey.

The next status refresh should use owner completion reports and a final
current-source GCI bundle, rather than infer acceptance from newly appearing
headers or reuse an older report's totals for later working edits.
