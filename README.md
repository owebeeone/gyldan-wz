# GyldanDB

GyldanDB is a transactional database built around **concepts, instances and
properties**, with typed references, versioned views and layered working
branches. Its schema is ordinary database data: applications define concepts
and property definitions, then create instances of those concepts.

This alpha workspace contains three database paths. The Python reference database
runs in memory. Native C++ Memory uses the common Engine with heap storage, and
native Shared uses the same Engine with durable files and multiprocess access.
The Python object layer works with the reference provider and with native Shared
through the Shared Python plugin.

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
  semantics.
- **Queries and Python objects.** The Python layer provides generated classes,
  attributes, references, collections, transaction contexts, fluent queries and
  folders. C++ supplies a shared Query condition/evaluation library and captured
  result metadata.

Native child handles support one direct parent. The Python reference provider
also supports ordered multiple-parent operations.

## The implementations

| Part | Current position |
| --- | --- |
| **Python reference database** | Core Py, Test Py and the object layer have joint installed-wheel validation. Test Py runs the in-memory model and uses Validator for schema rules. |
| **C++ Memory database** | Shares Engine's model and exposes the Core API over heap storage. Supports logical journal capture and replay, with Core provider conformance tests. [Memory usage and build](gyldan-memory/README.md) |
| **C++ Shared database** | Provides native creation, catalog discovery, mapped working state, per-unit journals, recovery and read-only access across processes. [Shared usage and build](gyldan-shared/README.md) |
| **Shared Python** | Implements Core Py over Shared. Supports catalog creation and reopen, generated objects, queries, folders and history, plus a CLI. [Shared Python user guide](gyldan-shared-py/docs/README.md) |

Shared uses journals as the source of record and mapped segment files as a
reconstructible working copy. A commit becomes durable in the journal before
its new state becomes visible.

## Try the Python reference path

Use Python **3.12 or later**. From the root of a populated workspace, install
the local packages:

```sh
python -m pip install ./gyldan-validator ./gyldan-core-py ./gyldan-test-py ./gyldan-python
```

Building Validator from source requires a C++ toolchain for its regex and
Unicode primitives. The object package installs its YIDL and Astichi runtime
dependencies. This example uses the Python reference provider:

```python
from gyldan import ObjectHandle, query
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

## Try the native Shared path

The Shared Python guide covers wheel installation, source builds, creating and
reopening a database through `gyldan_shared.Catalog`, and running the
`gyldan-shared` CLI. See the [user guide](gyldan-shared-py/docs/README.md) and
[Python examples](gyldan-shared-py/docs/getting-started.md).

C++ applications use `gyldan::shared::create` and `gyldan::shared::open`.
See the [C++ example and CMake package](gyldan-shared/README.md).

## Repository structure

The [workspace lockfile](gwz.conf/gwz.lock.yml) pins **27 member repositories**.
Each member owns its requirements, build and validation.

| Layer | Members |
| --- | --- |
| Values and algorithms | Base, BigInt, Key Encoding, Query |
| Storage structures | Store, Radix Map, B+ Tree, Grow List, Object Table, Generations |
| Native files | Files, Catalog, Journal, Mapped |
| C++ database | Core, Engine, Memory, Shared |
| Python | Core Py, Test Py, Python, Shared Python |
| Schema validation and logging | Validator, Log |
| Development support | Testing, GCI |
| Product documentation | Docs |

Most semantic and container libraries are header-only C++23. Files also has a
compiled native adapter, and Core links one compiled Taut foundation owner.
The native target platforms are Linux, macOS and Windows.

The [dependency map](dev-docs/repo-map.svg) and [map guide](dev-docs/repo-map.md)
describe the 18 November workspace survey snapshot.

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

The multi-platform [Shared](gyldan-shared/dev-docs/Validation.md) and
[Shared Python](gyldan-shared-py/dev-docs/VALIDATION.md) results qualify the
source snapshots recorded in those reports. Round Four recorded focused
verification of its published fixes. Its broader Shared native-open suite hit
a timeout, and four long Shared Python stress cases fell outside the focused
run. See the [Round Four summary](dev-docs/ROUND4-SUMMARY.md).

Strict fresh database creation on Windows is qualified on **local NTFS**,
including missing ancestors and an existing-path retry. The qualification used
Windows 11 hosts. Strict creation refuses ReFS and remote Windows filesystems.
Local ReFS supports an explicit best-effort option with unconfirmed directory
persistence. See the [creation validation](gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
and [creation options](gyldan-shared-py/docs/README.md).

## Documentation

- [Repository status and delivery roadmap from the 18 November survey](dev-docs/REPOSITORY_STATUS_AND_ROADMAP.md)
- [Member and dev-docs inventory from the same survey](dev-docs/workspace-inventory.md)
- [C++ environments and layout standard](dev-docs/CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md)
- [C++ coding standards](dev-docs/CPP_CODING_STANDARDS.md)
- [Deferred storage features](dev-docs/DEFERRED_STORAGE_FEATURES.md)
- [Agreed Engine/Memory decisions](gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md)

Workspace operations use GWZ. Read [the workspace instructions](AGENTS_GWZ.md)
before changing member registration, staging or commits.
