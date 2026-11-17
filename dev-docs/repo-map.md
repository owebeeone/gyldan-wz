# The gyldan repositories and how they relate

Status: 17 November 2026. gyldan is a database built from the repositories
below. Each is a member of this workspace and has its requirements in its own
`dev-docs/REQUIREMENTS.md`.

- Picture: [repo-map.svg](repo-map.svg), drawn from [repo-map.dot](repo-map.dot).
- Repository and dev-docs inventory: [workspace-inventory.md](workspace-inventory.md).
- C++ rules: [CPP_CODING_STANDARDS.md](CPP_CODING_STANDARDS.md).
- C++ build environments and layout: [CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md](CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md).
- What is still undecided: [open-decisions.md](open-decisions.md).
- Systems: macOS, Linux and Windows, from the first build.
- Tests: `pytest` for Python, GoogleTest for C++.

## How to read this

- **Thick light-green borders mean mostly done within the delivered scope:**
  gyldan-base, gyldan-bigint, gyldan-key-encoding, gyldan-store,
  gyldan-radix-map, gyldan-object-table, gyldan-grow-list, gyldan-bplus-tree, gyldan-query,
  gyldan-catalog, gyldan-journal, gyldan-gci, gyldan-core-py, gyldan-test-py, the pure object/query/folder layer
  of gyldan-python and the initial gyldan-testing support slice. This is not
  acceptance of every future feature or native Python bindings.
- **Thick yellow borders mean in progress, not done:** required implementation,
  API, integration or acceptance work remains. This currently
  includes gyldan-files, gyldan-core, gyldan-generations,
  gyldan-engine and gyldan-memory.
- **Grey borders mean design/planned work**, including reviewed probes that
  have not become a current member implementation.
- **Green fill means independent of other Gyldan production libraries** and
  is separate from completion. GCI uses external development tools.
- **Dashed arrows indicate external tools or an explicitly labelled optional binding.**
- **"Uses" means uses directly.** A repository reached only through another
  is not listed.
- **gyldan-core uses gyldan-query directly** for its condition tree and
  operator/test/look/bound types; it re-exports/configures the shared API.
  Query remains independent of Core. **gyldan-engine uses gyldan-query** for
  evaluation without translating another AST and, once it
  has indexes, how one is searched. The meaning of conditions moved there from
  gyldan-core and gyldan-engine; its
  [requirements](../gyldan-query/dev-docs/REQUIREMENTS.md) and
  [design](../gyldan-query/dev-docs/DESIGN.md) come from the probe it began as.
  It uses only gyldan-key-encoding and gyldan-base, not gyldan-core.
- **Dependencies point one way.** Nothing a repository uses may use it back,
  directly or through others.
- **The groups are rules, not labels.** A building block names no idea of the
  model (concept, instance, property, layer) and touches no file. A
  repository of the files group names no idea of the model.

## Implementation status

Inspected the normal member sources, build definitions, READMEs and validation
reports on 17 November 2026. Scratch probes do not count as delivered member
implementations. Existing reports are evidence for their stated scope; no test
matrix or GitHub Actions was run or checked for this map refresh.

| Repository | Border | Evidence and remaining scope |
| --- | --- | --- |
| gyldan-base | Green | Header-only package, tests and consumers; [README](../gyldan-base/README.md). |
| gyldan-bigint | Green | Header-only BigInt package and tests; [README](../gyldan-bigint/README.md). |
| gyldan-key-encoding | Green | Implemented ordered keys and field-aware comparison; [validation](../gyldan-key-encoding/dev-docs/VALIDATION.md). |
| gyldan-store | Green | Plain/checking providers and shared-pointer allocation test binding; [validation](../gyldan-store/dev-docs/VALIDATION.md). |
| gyldan-radix-map | Green | Implemented persistent map, width policies and model worlds; [validation](../gyldan-radix-map/dev-docs/VALIDATION.md). |
| gyldan-grow-list | Green | Implemented lists/history and shared radix slots; seven-platform Debug/Release and sanitizer report; production generations binding remains owner integration; [validation](../gyldan-grow-list/dev-docs/VALIDATION.md). |
| gyldan-testing | Green | Delivered reusable support slice; file/process helpers remain planned; [validation](../gyldan-testing/dev-docs/VALIDATION.md). |
| gyldan-gci | Green | Installable parallel/sequential cross-host runner; [validation](../gyldan-gci/dev-docs/VALIDATION.md). |
| gyldan-files | Yellow | Native/memory implementation and public temporary inspection; 47 checks across eleven environments; documented durability/platform acceptance gates and provider integration remain; [validation](../gyldan-files/dev-docs/VALIDATION.md). |
| gyldan-query | Green | Completed delivered scope: shared condition/value binding, keyed-entry readers, planning, traversal and safe fallbacks; 39 checks across seven-platform Debug/Release and sanitizer builds; [validation](../gyldan-query/dev-docs/VALIDATION.md), [binding API](../gyldan-query/dev-docs/CORE_INTEGRATION_API.md). |
| gyldan-core | Yellow — in progress | Foundation, shared Query binding, provider API, owned cursors/metadata, generated record codec and reusable conformance suite implemented. Concrete Engine/Memory acceptance remains; [status](../gyldan-core/dev-docs/IMPLEMENTATION_STATUS.md), [provider API](../gyldan-core/dev-docs/PROVIDER_API.md), [record encoding](../gyldan-core/dev-docs/RECORD_ENCODING.md). |
| gyldan-catalog | Green | Header-only implementation and Files integration pass all 37 checks across eleven environments in Debug/Release, plus sanitizers; [validation](../gyldan-catalog/dev-docs/VALIDATION.md), [Files integration](../gyldan-catalog/dev-docs/FILES_INTEGRATION.md). |
| gyldan-bplus-tree | Green | Committed implementation (`f73aa5c`): interned reference keys, immutable descriptors, radix/shared_ptr bindings, splits/merges and atomic pool/index preparation. All 30 checks pass in seven-platform Debug/Release and sanitizers; [validation](../gyldan-bplus-tree/dev-docs/VALIDATION.md). |
| gyldan-generations | Yellow — in progress | Heap-backed AllocationStore, pointers, snapshots and writer implemented; 75 checks pass across seven-platform Debug/Release and sanitizers. Sealing, native mapped/cross-process and downstream integration gates remain; [validation](../gyldan-generations/dev-docs/VALIDATION.md). |
| gyldan-object-table | Green — mostly done | Committed stable-ID CopyingStore adapter, first-write copying, independent checking and owner-held state. All 69 checks pass across eleven environments in Debug/Release, plus Clang sanitizers. Generations rollover and engine publication remain consumer integration checks; [validation](../gyldan-object-table/dev-docs/VALIDATION.md), [API](../gyldan-object-table/dev-docs/API.md). |
| gyldan-journal | Green — delivered scope complete | Header-only transactional log, two-barrier commits, replay, checkpoints and conservative recovery pass all 48 checks across eleven environments in Debug/Release, plus sanitizers. Shared/engine publication integration remains downstream; [validation](../gyldan-journal/dev-docs/VALIDATION.md), [probe assessment](../gyldan-journal/dev-docs/PROBE_REVIEW.md). |
| gyldan-mapped | Green — stable checkpoint | Fixed-capacity mapped spaces, integrity admission, address lookup and sealing implemented. All 54 checks pass across eleven environments in Debug/Release, plus GCC/Clang sanitizers. Shared's alternating-head and persistent activation-lineage integration remains; [validation](../gyldan-mapped/dev-docs/VALIDATION.md), [handoff](../gyldan-mapped/dev-docs/SHARED_HANDOFF.md). |
| gyldan-engine | Yellow — in progress | Being implemented by another agent, as confirmed by the user; no completed provider acceptance is claimed here. |
| gyldan-memory | Yellow — in progress | Being implemented alongside Engine by another agent; concrete Core conformance remains the completion gate. |
| gyldan-shared | Grey | Design; no normal-source implementation/build. |
| gyldan-core-py | Green - Python contract complete | Values, shared Query, object/folder APIs, explicit per-layer history, ordered parents and reusable conformance delivered; 169 cases qualified across five GCI environments. Native-provider implementation/acceptance remains separate; [API](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md), [implementation](../gyldan-core-py/dev-docs/IMPLEMENTATION.md). |
| gyldan-test-py | Green — delivered scope complete | In-memory reference store, public object-facing APIs and shared Query evaluation implemented; installed-wheel qualification passes all ten configurations on five environments. Memory catalogue, explicit history and ordered-parent support included; native filesystem/durability remain separate; [validation](../gyldan-python/dev-docs/VALIDATION.md), [implementation](../gyldan-test-py/dev-docs/IMPLEMENTATION.md). |
| gyldan-python | Green — pure object layer complete | YIDL-generated objects, transactions, references, shared-AST queries and folders qualified on Test Py: 169 cases in ten configurations across five environments (one fork skip on Windows). Native bindings, filesystem providers and richer declaration synchronization remain separate; [validation](../gyldan-python/dev-docs/VALIDATION.md), [scope](../gyldan-python/dev-docs/IMPLEMENTATION.md). |

## What to implement next

**Engine and Memory are already being implemented by another agent**, as
confirmed by the user. The recommended next task for this workstream is
**object-table integration over generations**, using the completed exported
suites. This supplies evidence to the Engine/Memory owner without duplicating
their implementation. Core's provider API, generated logical-record codec
and reusable backend conformance suite are available.

1. **Prove the heap assembly first:** run object-table's exported model and
   store conformance over the generations heap provider, with rollover,
   abandonment and complete root/next-ID publication. Connect the grow-list
   and B+ tree bindings in that same allocation/ID domain. This is a small
   integration milestone, not a new storage abstraction.
2. **Support the existing Engine/Memory work:** provide the integration fixture
   and its results to that owner when coordinated. Their work supplies captured
   views, model reads, scan-based queries, transactions, histories, record
   application and replay. Memory's execution of Core's exported conformance
   suite closes the concrete-backend gate. Index optimization need not block
   that first working database.
3. **Complete the native path, then Shared:** generations sealing and mapped
   segment reopening/protection/integrity, followed by Shared's journal,
   recovery and durable-before-visible publication. Journal now has a
   [48-check validation report](../gyldan-journal/dev-docs/VALIDATION.md);
   Mapped has a [54-check native validation report](../gyldan-mapped/dev-docs/VALIDATION.md)
   and a [checkpoint handoff](../gyldan-mapped/dev-docs/SHARED_HANDOFF.md).
   Files' native durability gaps remain explicit acceptance work. Finish
   native Python bindings once Memory/Shared expose working Core providers.

These are recommendations, not claims that the integration tests have run.
The [generations report](../gyldan-generations/dev-docs/VALIDATION.md) identifies
its remaining downstream/sealing checks; [Core's status](../gyldan-core/dev-docs/IMPLEMENTATION_STATUS.md)
identifies the missing concrete Engine/Memory provider. No implementation is
started by this map update.

## The repositories


### Building blocks

No model and no files.

| Repository | What it is | Uses | Used by |
| --- | --- | --- | --- |
| **gyldan-base** | Typed numbers, errors, UUIDs, bytes and checksums | Nothing | gyldan-shared, gyldan-engine, gyldan-core, gyldan-mapped, gyldan-journal, gyldan-catalog, gyldan-files, gyldan-generations, gyldan-store, gyldan-testing, gyldan-bplus-tree, gyldan-grow-list, gyldan-radix-map, gyldan-object-table, gyldan-memory, gyldan-query |
| **gyldan-bigint** | Signed integers of any size | Nothing | gyldan-core |
| **gyldan-key-encoding** | Byte forms of values whose byte order is the values' order | Nothing | gyldan-engine, gyldan-query |
| **gyldan-query** | Conditions, value bindings, index specifications, planning and zig-zag traversal | gyldan-base, gyldan-key-encoding | gyldan-core, gyldan-engine |
| **gyldan-store** | The definition a data structure is written against: a pointer, a reader and a commit. Also a store in plain memory and a store for tests | gyldan-base | gyldan-engine, gyldan-generations, gyldan-bplus-tree, gyldan-grow-list, gyldan-object-table, gyldan-radix-map |
| **gyldan-generations** | One store: segment pointers, allocation, immutable generations, snapshots and the writer, over any segment space; and a segment space in ordinary memory | gyldan-store, gyldan-base | gyldan-memory, gyldan-engine, gyldan-mapped, gyldan-shared |
| **gyldan-bplus-tree** | Immutable-descriptor B+ tree with transactional interning and versioned slots | gyldan-store, gyldan-base; optional gyldan-radix-map binding | gyldan-engine |
| **gyldan-grow-list** | Immutable grow-only lists and keyed histories; default radix-slot binding | gyldan-store, gyldan-base, gyldan-radix-map | gyldan-engine |
| **gyldan-radix-map** | A copy-on-write map keyed by a dense number, over any store | gyldan-store, gyldan-base | gyldan-engine, gyldan-object-table, gyldan-grow-list; optional gyldan-bplus-tree binding |
| **gyldan-object-table** | The table from an object id to where the object is, and the pointer that resolves through it | gyldan-store, gyldan-radix-map, gyldan-base | gyldan-engine |

### Files and shared memory

No model.

| Repository | What it is | Uses | Used by |
| --- | --- | --- | --- |
| **gyldan-files** | The operating-system layer: files, mapping, locks, durable sync, staged creation, the system's boot identity; and in-memory stand-ins for tests | gyldan-base | gyldan-shared, gyldan-mapped, gyldan-journal, gyldan-catalog |
| **gyldan-catalog** | The common header at the front of every file; which files make up a database, how they relate, and what is missing | gyldan-files, gyldan-base | gyldan-shared, gyldan-mapped, gyldan-journal |
| **gyldan-journal** | The append-only record log: frames, checksums, reading back, and finding the end | gyldan-catalog, gyldan-files, gyldan-base | gyldan-shared |
| **gyldan-mapped** | Segment files as a segment space: collections, tiers, growth, and the lookup from an address to its segment | gyldan-generations, gyldan-catalog, gyldan-files, gyldan-base | gyldan-shared |

### The database in C++

These know the model.

| Repository | What it is | Uses | Used by |
| --- | --- | --- | --- |
| **gyldan-core** | The model's C++ interface, value types, errors, record encoding and conformance tests | gyldan-bigint, gyldan-base, gyldan-query, `taut` | gyldan-python, gyldan-shared, gyldan-memory, gyldan-engine |
| **gyldan-engine** | The model's operations, written against a store: reading a generation, building a transaction, applying a record | gyldan-core, gyldan-store, gyldan-generations, gyldan-bplus-tree, gyldan-grow-list, gyldan-object-table, gyldan-radix-map, gyldan-query, gyldan-key-encoding, gyldan-base | gyldan-shared, gyldan-memory |
| **gyldan-memory** | The database with nothing on disk: the engine on heap segments | gyldan-engine, gyldan-core, gyldan-generations, gyldan-base | gyldan-python |
| **gyldan-shared** | The database on files, shared by processes: the engine on segment files, with the journal, recovery, rebuild and readers | gyldan-engine, gyldan-core, gyldan-mapped, gyldan-journal, gyldan-catalog, gyldan-files, gyldan-base, gyldan-generations | gyldan-python |

### Python

| Repository | What it is | Uses | Used by |
| --- | --- | --- | --- |
| **gyldan-core-py** | The Python interface: the base class, value types, errors and conformance tests | Nothing | gyldan-python, gyldan-test-py |
| **gyldan-test-py** | A pure-Python in-memory store and catalogue, for tests and as the reference the other stores are checked against | gyldan-core-py | Nothing |
| **gyldan-python** | The native Python module over the C++ database, and the object layer built with `yidl` | gyldan-core-py, gyldan-shared, gyldan-memory, gyldan-core, `yidl`, `pybind11` | Nothing |

### Test support

| Repository | What it is | Uses | Used by |
| --- | --- | --- | --- |
| **gyldan-testing** | Delivered worlds, error assertions, allocation controls and build/source checks; file/process helpers planned | gyldan-base | The tests of every C++ repository |

### Development tooling

| Repository | What it is | Uses | Used by |
| --- | --- | --- | --- |
| **gyldan-gci** | Installable Python CLI: snapshot current source, run CMake/CTest on local/SSH/WSL hosts in parallel, collect logs | No Gyldan member; Python, PyYAML, Git and host build/SSH tools | Developers and local validation; not a database production dependency |

## What the shape guarantees

**Independent** means no production dependency on another Gyldan repository.
The four independent libraries are **gyldan-base**, **gyldan-bigint**,
**gyldan-key-encoding** and **gyldan-core-py**. Each uses only its language's
standard library. **gyldan-gci** is also independent of Gyldan members, but uses
external Python/build tooling. These five are green in the graph. Test tooling is a separate
dependency: the C++ test plan uses gyldan-testing and GoogleTest.

Dependencies record the architecture specified by the member requirements;
highlighted borders record the implementation/planning status above,
not completion of every future requirement. The workspace root,
gyldan-wz, coordinates the members and is not a library node.

- **The engine has no path to a file.** Nothing gyldan-engine uses reaches
  gyldan-files, gyldan-catalog, gyldan-journal or gyldan-mapped. So the whole
  model can be built and tested in process memory.
- **One engine, two databases.** gyldan-memory and gyldan-shared are the same
  engine on the same store. They differ only in where the segments are: in
  ordinary memory, or in files that several processes map.
- **Data structures need no database or file layer.** They use gyldan-store
  and gyldan-base; gyldan-object-table and the default grow-list binding also
  use gyldan-radix-map. They can
  be tested over a plain in-memory store, but are not dependency-free.
- **gyldan-key-encoding and gyldan-bigint use nothing.**
- **The Python tests need no C++.** gyldan-test-py and gyldan-core-py have no
  path to any C++ repository.

## Dependencies used only by tests

These are not in the tables above.

| Tests of | Also use |
| --- | --- |
| Every C++ repository | gyldan-testing, and GoogleTest from outside gyldan |
| gyldan-python (the object layer) | gyldan-test-py |
| gyldan-memory, gyldan-shared, gyldan-python | The conformance tests of gyldan-core and gyldan-core-py |

The same conformance tests run against gyldan-test-py, gyldan-memory and
gyldan-shared. That keeps the three from drifting apart.

## Four ways to run tests, fastest first

1. **Python callers and the object layer:** on gyldan-test-py. No build.
2. **C++ callers and the native module:** on gyldan-memory. The real engine,
   no files.
3. **File-layer logic** (catalogue, journal, recovery): the real code over the
   in-memory files of gyldan-files.
4. **Everything:** real files and real processes.

## Open

- **Names.** gyldan-base, gyldan-generations, gyldan-radix-map and
  gyldan-testing are working names. gyldan-files is the whole
  operating-system layer, which is more than its name says.
- **Whether gyldan-engine can use gyldan-store alone,** leaving the choice of
  store to gyldan-memory and gyldan-shared.
- **When indexes arrive.** gyldan-query plans and searches them; gyldan-engine
  keeps them up to date over gyldan-bplus-tree (ENG-62, ENG-63). Indexes are
  deferred past the first alpha, and what one means for a fixed handle or a
  child layer is still open in both repositories.
