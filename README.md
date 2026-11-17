# GyldanDB

GyldanDB is a transactional database built around **concepts, instances and
properties**, with typed references, versioned views and layered working
branches. Its schema is ordinary database data: applications define concepts
and property definitions, then create instances of those concepts.

This workspace contains the C++ libraries, database assemblies, Python API and
development tools. **The pure Python reference database and object layer work
today. The native Engine/Memory database is being integrated, and the durable,
multiprocess Shared database is the next assembly.** This checkout is a
development workspace, rather than a completed native database release.

Status reviewed on **17 November 2026**. See the
[repository survey and roadmap](dev-docs/REPOSITORY_STATUS_AND_ROADMAP.md) for
the evidence, limitations and work remaining in every member.

## What GyldanDB provides

- **Schema as data.** The built-in `concept` and `property` vocabulary lets
  applications describe their own model. Concepts support inheritance, and
  property definitions describe accepted values and reference targets.
- **Typed values and keys.** Text, booleans, integers, arbitrary-size integer
  values, binary64 floating-point values, explicit nulls and references keep
  their meanings. Boolean, integer, floating-point and text keys remain distinct.
- **Explicit transactions.** Applications commit or roll back groups of changes.
  Rejected operations preserve earlier pending work. No-change transactions
  have their own defined behavior.
- **Captured views.** A fixed view retains the state it captured. A transaction
  captures its complete ancestry at its start and sees its own pending writes.
- **Layered handles.** An overlay follows inherited parent values until it
  overrides them. A copy-on-write handle retains the ancestry captured when it
  was created. Changes can be merged back under the model's merge rules.
- **History and provenance.** Changes retain their originating handle and local
  change number. Historical views, removals and inherited values have explicit
  semantics. The C++ and Python history surfaces still need final native-binding
  alignment, as explained in the survey.
- **Queries and Python objects.** The Python layer provides generated classes,
  attributes, references, collections, transaction contexts, fluent queries and
  folders. C++ supplies a shared Query condition/evaluation library and captured
  result metadata.

The Python reference path demonstrates these model and object behaviors without
building C++. It does not establish native file durability or interprocess
recovery. Native first-build handles have one direct parent; the Python reference
contract already supports richer ordered-parent operations.

## The implementations

| Part | Current position |
| --- | --- |
| **Python reference system** | Installable Core Py, Test Py and the pure Python object/query/folder layer have joint installed-wheel validation. Useful now for model tests and application experiments. |
| **C++ components** | Typed values, ordered keys, stores, radix maps, B+ trees, grow-only histories, object tables and query algorithms have implemented packages and recorded validation. |
| **Memory database** | Engine and Memory now have normal source, façades and conformance fixtures. Integration, public capture/replay and final current-source qualification remain in progress. |
| **Native storage components** | Files, Catalog, Journal, Mapped and Generations have implemented and tested interfaces. Their documented native acceptance limits remain visible. |
| **Shared database** | The durable, multiprocess assembly is specified but still needs its implementation and end-to-end recovery qualification. It reuses the same Engine model. |

Shared's design makes journals authoritative and segment files a reconstructible
working copy. A commit must become durable in the journal before its new state
becomes visible. Recovery, rebuild, background sealing, replacement and
read-only process behavior belong to this native assembly.

## Try the Python reference path

Requires Python **3.12 or later**. From an existing populated workspace:

```sh
python -m pip install -e ./gyldan-core-py -e ./gyldan-test-py -e ./gyldan-python
```

The object package declares its released YIDL and Astichi dependencies. This
example uses the pure Python reference provider:

```python
from gyldan import ObjectHandle, instance_id, query
from gyldan_testing import MemoryStorage

database = MemoryStorage()
handle = ObjectHandle(database.get_handle("example"))

with handle.transaction():
    book = handle.create("concept", name="Book")
    book.properties["title"] = handle.create(
        "property", name="title", property_type="string", required=False
    )

with handle.transaction():
    dune = handle.create("Book", title="Dune")

q = query(handle.get_class("Book"))
assert q.where(q.title == "Dune").first() is dune
```

See [the Python package](gyldan-python/README.md),
[the reference provider](gyldan-test-py/dev-docs/IMPLEMENTATION.md), and
[the Python model contract](gyldan-core-py/README.md).

## Repository structure

The workspace coordinates **23 member repositories**. Each member owns its
requirements, build and validation. The workspace root is not a monolithic
CMake project.

| Layer | Members |
| --- | --- |
| Values and algorithms | Base, BigInt, Key Encoding, Query |
| Storage structures | Store, Radix Map, B+ Tree, Grow List, Object Table, Generations |
| Native files | Files, Catalog, Journal, Mapped |
| C++ database | Core, Engine, Memory, Shared |
| Python | Core Py, Test Py, Python |
| Development support | Testing, GCI |

Most semantic and container libraries are header-only C++23. Files also has a
compiled native adapter, and Core links one compiled Taut foundation owner.
The native target platforms are Linux, macOS and Windows.

[Open the dependency map](dev-docs/repo-map.svg) or read
[the map guide](dev-docs/repo-map.md). Border colours mean:

- **Light green:** complete component scope.
- **Dark green:** stable delivered scope with deferred or open follow-up work.
- **Amber:** implementation or integration in progress.

Green node fill separately identifies members without another Gyldan production
dependency. Planned native Python dependencies are distinguished from the
delivered Python runtime dependencies.

## Build and validation

Implemented C++ members use CMake **3.25+**, C++23 and their own presets. Run the
following from the member being built, following its dependency instructions:

```sh
cmake --preset debug
cmake --build --preset debug
ctest --preset debug
```

[GCI](gyldan-gci/README.md) snapshots current working source and runs builds and
tests in parallel over local, SSH and WSL environments. It does not require a
commit or Git push. Host logins, compiler versions and machine paths belong in
the controller's private `~/.gci/config.yml`. Use the member's documented source
bundle or dependency arguments when running it outside the workspace.

```sh
gyldan-gci list
gyldan-gci --repo gyldan-radix-map --dependency gyldan-base=gyldan-base --dependency gyldan-store=gyldan-store --dependency gyldan-testing=gyldan-testing --parallel
```

The survey links existing validation reports; it did not rerun the suites or
inspect GitHub Actions. Those reports qualify their recorded source and scope,
not every concurrently changing file in this checkout.

Windows fresh database creation is now implemented and qualified on **local
NTFS**, including missing ancestors and an existing-path retry. ReFS and remote
Windows filesystems remain unsupported for this strict directory barrier.
Both tested Windows hosts run Windows 11; actual Windows 10 qualification remains
unverified. See the [creation validation](gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
and [Files implementation rationale](gyldan-files/dev-docs/WINDOWS_DIRECTORY_DURABILITY.md).

## Getting to the native database

1. Finish and qualify Engine/Memory: real Core conformance, rollback, sessions,
   captured history, logical journal capture/replay and package consumers.
2. Assemble Shared: Catalog discovery, per-unit locks, native journal adaptation,
   durable-before-visible publication, recovery, rebuild and retained readers.
3. Close the native acceptance gaps, including the agreed transaction-head
   layout and failure-state coordination. Preserve the local NTFS creation
   boundary and qualify additional Windows environments separately.
4. Bind Memory/Shared to the Python contract and run the full object/conformance
   suites against those real backends.

Migrations, query-index acceleration, replay snapshot files, reclamation,
automatic larger segments and sealed-tail trimming have separate deferred
scope. They should not delay the agreed first working Memory milestone.

## Documentation

- [Repository status, deferred work and delivery roadmap](dev-docs/REPOSITORY_STATUS_AND_ROADMAP.md)
- [Dependency map and status guide](dev-docs/repo-map.md)
- [Member and dev-docs inventory](dev-docs/workspace-inventory.md)
- [C++ environments and layout standard](dev-docs/CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md)
- [C++ coding standards](dev-docs/CPP_CODING_STANDARDS.md)
- [Deferred storage features](dev-docs/DEFERRED_STORAGE_FEATURES.md)
- [Agreed Engine/Memory decisions](gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md)

Workspace operations use GWZ. Read [the workspace instructions](AGENTS_GWZ.md)
before changing member registration, staging or commits.
