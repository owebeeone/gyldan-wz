# The gyldan repositories and how they relate

Status: 16 November 2026. gyldan is a database built from the repositories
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

- **Thick light-green borders mean mostly done:**
  gyldan-base, gyldan-bigint, gyldan-key-encoding, gyldan-store, gyldan-radix-map, gyldan-gci and
  the initial gyldan-testing support slice. Testing's file/process helpers
  remain planned. Green fill separately means production independence.
- **Thick yellow borders mean proven, but planning remains:** gyldan-query's
  probe is working; requirements/design still need settling. Grey borders
  indicate planned work without a mostly-done/proven status.
- **"Uses" means uses directly.** A repository reached only through another
  is not listed.
- **gyldan-engine uses gyldan-query** for what a condition means and, once it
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

## The repositories


### Building blocks

No model and no files.

| Repository | What it is | Uses | Used by |
| --- | --- | --- | --- |
| **gyldan-base** | Typed numbers, errors, UUIDs, bytes and checksums | Nothing | gyldan-shared, gyldan-engine, gyldan-core, gyldan-mapped, gyldan-journal, gyldan-catalog, gyldan-files, gyldan-generations, gyldan-store, gyldan-testing, gyldan-bplus-tree, gyldan-grow-list, gyldan-radix-map, gyldan-object-table, gyldan-memory, gyldan-query |
| **gyldan-bigint** | Signed integers of any size | Nothing | gyldan-core |
| **gyldan-key-encoding** | Byte forms of values whose byte order is the values' order | Nothing | gyldan-engine, gyldan-query |
| **gyldan-query** | Probe: index specifications, query planning and zig-zag/skip-scan traversal | gyldan-base, gyldan-key-encoding | gyldan-engine |
| **gyldan-store** | The definition a data structure is written against: a pointer, a reader and a commit. Also a store in plain memory and a store for tests | gyldan-base | gyldan-engine, gyldan-generations, gyldan-bplus-tree, gyldan-grow-list, gyldan-object-table, gyldan-radix-map |
| **gyldan-generations** | One store: segment pointers, allocation, immutable generations, snapshots and the writer, over any segment space; and a segment space in ordinary memory | gyldan-store, gyldan-base | gyldan-memory, gyldan-engine, gyldan-mapped, gyldan-shared |
| **gyldan-bplus-tree** | A copy-on-write B+ tree over any store | gyldan-store, gyldan-base | gyldan-engine |
| **gyldan-grow-list** | Grow-only lists and keyed histories over any store | gyldan-store, gyldan-base | gyldan-engine |
| **gyldan-radix-map** | A copy-on-write map keyed by a dense number, over any store | gyldan-store, gyldan-base | gyldan-engine, gyldan-object-table |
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
| **gyldan-core** | The model's C++ interface, value types, errors, record encoding and conformance tests | gyldan-bigint, gyldan-base, `taut` | gyldan-python, gyldan-shared, gyldan-memory, gyldan-engine |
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
| **gyldan-testing** | Test support for the C++ repositories: the harness, temporary folders, helper processes | gyldan-base | The tests of every C++ repository |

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
  and gyldan-base; gyldan-object-table also uses gyldan-radix-map. They can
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
