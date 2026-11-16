# Open decisions

Status: 16 November 2026. What has been decided, what was settled by taking
the choice that already works, what has been put off until after the first
build, and what is still open.

A requirements file is the authority for its own wording; this document only
gathers and orders. Each entry links to where it is stated.

## Decided

| Decision | What was decided | Now stated in |
| --- | --- | --- |
| Names of the repositories | They are the names of the member folders. | — |
| Ordinary rollback | No edits become published or committed. Previously flushed uncommitted records may remain in the journal; recovery never applies them as committed changes. Ordinary edit discard and commit-I/O retained stale objects keep their separate rules. | [Python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-89, PY-107; [core](../gyldan-core/dev-docs/REQUIREMENTS.md) CORE-68 |
| Sealing | Publication freezes completed segment bodies and their used-content extents. Make the body durable, write/sync its header seal through the file handle, then apply filesystem read-only protection. Permissions never replace verification. The first build keeps sealed files at full original length; unused-tail truncation is deferred. | [gyldan-generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-90 to GEN-94; [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-20 to MAP-26, MAP-41, MAP-91; [gyldan-files](../gyldan-files/dev-docs/REQUIREMENTS.md); [gyldan-shared](../gyldan-shared/dev-docs/REQUIREMENTS.md) SHR-47, SHR-48, SHR-103 |
| Tests in C++ | GoogleTest. A test that applies to several worlds is a typed test over them. | [gyldan-testing](../gyldan-testing/dev-docs/REQUIREMENTS.md) TEST-1 to TEST-6 |
| Python package names | Three separate import roots: `gyldan-core-py` is imported as `gyldan_core`, `gyldan-test-py` as `gyldan_testing`, and `gyldan-python` as `gyldan`. | [gyldan-core-py](../gyldan-core-py/dev-docs/REQUIREMENTS.md) PYC-13; [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md) TPY-12; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-15 |
| Tests in Python | `pytest`. | [gyldan-core-py](../gyldan-core-py/dev-docs/REQUIREMENTS.md) PYC-12; [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md) TPY-11; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-14 |
| Byte order | Big-endian: in file headers, in the journal, and for the words a structure keeps in store memory. | [gyldan-base](../gyldan-base/dev-docs/REQUIREMENTS.md) BASE-40; [gyldan-generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-11 |
| Systems | macOS, Linux and Windows, from the first build. | [gyldan-files](../gyldan-files/dev-docs/REQUIREMENTS.md) FILES-4; [gyldan-testing](../gyldan-testing/dev-docs/REQUIREMENTS.md) TEST-40; [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-4; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-13 |
| How a stored pointer finds its segment | From its own address, through a table from an address to its segment. A stored pointer is one word, cannot be copied, and is followed with no parameter. A separate runtime form is held outside segments. | [gyldan-generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-10 to GEN-18; [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-17 to MAP-19 |
| Handle mapping and failures | Opening a handle maps all its existing segments. Later growth may require another open to attach a new segment; this may allocate and raise a provider I/O error in either pointer-checking mode. Storage preserves its cause and Python raises an exception. Fast read costs apply after mapping and existing required first-use validation; opening adds no blanket checksum scan. Validation refusals retain their own classification. | [gyldan-generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-22, GEN-23, GEN-29; [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-15, MAP-41, MAP-71; [gyldan-store](../gyldan-store/dev-docs/REQUIREMENTS.md) STORE-13 |
| How an object id is resolved | Not a decision between repositories. The reference's interface hides it, so nothing outside gyldan-object-table can tell. It stays open there, as a local matter. | [gyldan-store](../gyldan-store/dev-docs/REQUIREMENTS.md) STORE-2; [gyldan-object-table 1](../gyldan-object-table/dev-docs/REQUIREMENTS.md#open-decisions) |
| The unit of writing | Each handle that is written independently is a unit: its own journal, its own writer's lock and its own published state. Writers in different units can commit at the same time. | [gyldan-shared](../gyldan-shared/dev-docs/REQUIREMENTS.md) SHR-60 to SHR-64; [gyldan-journal](../gyldan-journal/dev-docs/REQUIREMENTS.md) JRN-5; [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md) ENG-42 |
| Which files make a database | The files in one folder, named `.gyldan`, whose headers carry the database's UUID. | [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md) CAT-35, CAT-36 |
| Kinds of child handle | Two: an overlay, and a copy-on-write child. | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md) ENG-45; [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md) `HandleMode` |
| When a migration is needed | A change to a definition is compared with the old one. If existing instances already satisfy it, nothing more is needed; if not, a migration is required. A migration is declared by a call on the class that says how each missing property is found from the old instance. | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md) ENG-51; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-35, PY-36 |
| Change numbers | Each handle numbers its own changes, independently of every other. A view takes the change number of every layer it reads when it starts; that set, one number per layer from the handle to the root, is its version. Every change records the change numbers of the layers it read. A merge is one new change in the parent, at the parent's own number. | [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md) CORE-130 to CORE-138; [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md) |

## Settled choices

Choices recorded in a requirements file under "Settled choices". They are defaults, not rulings: an earlier or later decision overrides them.

| Repository | Choice |
| --- | --- |
| [gyldan-base](../gyldan-base/dev-docs/REQUIREMENTS.md#settled-choices) | New UUIDs are random |
| [gyldan-base](../gyldan-base/dev-docs/REQUIREMENTS.md#settled-choices) | One error is shared |
| [gyldan-bplus-tree](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#settled-choices) | A leaf links forwards only |
| [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#settled-choices) | The family signature |
| [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#settled-choices) | A file in the folder that is not gyldan's is ignored |
| [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#settled-choices) | A missing file that no header names |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | A handle is a value |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | A concept is made with the ordinary calls |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | The database applies neither `required` nor `default` |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | A merge overwrites |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | A closed handle still reads |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | Concept names are unique |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | A store property may be keyed |
| [gyldan-files](../gyldan-files/dev-docs/REQUIREMENTS.md#settled-choices) | A lock is taken on a lock file |
| [gyldan-files](../gyldan-files/dev-docs/REQUIREMENTS.md#settled-choices) | Mapping has no implementation in memory |
| [gyldan-journal](../gyldan-journal/dev-docs/REQUIREMENTS.md#settled-choices) | A journal is one file |
| [gyldan-journal](../gyldan-journal/dev-docs/REQUIREMENTS.md#settled-choices) | The largest payload is 64 MiB |
| [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md#settled-choices) | A slice of the address table is 4 MiB |
| [gyldan-object-table](../gyldan-object-table/dev-docs/REQUIREMENTS.md#settled-choices) | An id is resolved through a table that is itself copied on write |
| [gyldan-object-table](../gyldan-object-table/dev-docs/REQUIREMENTS.md#settled-choices) | Ids are never given up |
| [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md#settled-choices) | One package |
| [gyldan-radix-map](../gyldan-radix-map/dev-docs/REQUIREMENTS.md#settled-choices) | A node has 64 entries |
| [gyldan-radix-map](../gyldan-radix-map/dev-docs/REQUIREMENTS.md#settled-choices) | A node that removal empties stays |
| [gyldan-store](../gyldan-store/dev-docs/REQUIREMENTS.md#settled-choices) | The plain store reclaims nothing |
| [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md#settled-choices) | History is indexed by a sorted structure |

## Deferred

Not in the first build. Each is an addition that can be made later without
undoing what is built first. Their owning requirements explicitly record the
deferred disposition and first-build alternative.

| What | The first build does this instead | Stated in |
| --- | --- | --- |
| Automatic larger segments for oversized objects | One configured capacity per handle; refuse a single allocation above its advertised usable limit before changing state. Multi-segment transactions remain supported. | [Deferred storage features](DEFERRED_STORAGE_FEATURES.md#automatic-larger-segments-for-oversized-objects), [generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-37 |
| Sealed unused-tail truncation | Keep every sealed segment file at its full original physical length. No trim scheduling, shorter-file support or mapping-exclusion protocol is needed for the first build. | [Deferred storage features](DEFERRED_STORAGE_FEATURES.md#sealed-unused-tail-truncation), [mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-91, [shared](../gyldan-shared/dev-docs/REQUIREMENTS.md) SHR-103 |
| Named roots in the store's definition | The engine keeps the roots of its structures through gyldan-generations | [gyldan-store](../gyldan-store/dev-docs/REQUIREMENTS.md#deferred), [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md#deferred), [gyldan-memory](../gyldan-memory/dev-docs/REQUIREMENTS.md#deferred) |
| The additions to the Python interface | The interface is as written. They are settled when work on the Python repositories starts, which is still before those repositories can be finished | [gyldan-core-py](../gyldan-core-py/dev-docs/REQUIREMENTS.md#deferred), [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md#deferred), [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md#deferred) |
| Migrations | A change to a concept's definition is not checked against the instances that exist. The engine's read path leaves room for them | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md#deferred), [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md#deferred) |
| Indexes | Every query evaluates its condition for each instance of the concept. The key encoding's three questions are fixed at their simplest answer | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md#deferred), [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#deferred), [gyldan-key-encoding](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#deferred), [gyldan-query](../gyldan-query/dev-docs/REQUIREMENTS.md#open-decisions) |
| A database made from a copy remembering where it came from | Making an independent database from a copy works without it | [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#deferred) |
| A database spanning folders | Every file of a database is in its one folder | [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#deferred) |
| Keeping a list's newest entries in its head | Reading the last entry is already as cheap as required | [gyldan-grow-list](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#deferred) |
| Tuning the size at which a segment is sealed | It is a parameter with a default | [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md#deferred) |
| Checking a sealed segment's checksum in the background | It is checked when the segment is first used after a restart | [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md#deferred) |
| Saving a database in memory to a journal file | A database in memory is gone with its process | [gyldan-memory](../gyldan-memory/dev-docs/REQUIREMENTS.md#deferred) |
| A process's private record of where objects are | Every read goes through the table | [gyldan-object-table](../gyldan-object-table/dev-docs/REQUIREMENTS.md#deferred) |
| A snapshot file | A journal is kept whole | [gyldan-shared](../gyldan-shared/dev-docs/REQUIREMENTS.md#deferred) |

Not deferred, though they serve indexes: tuples and scan bounds in
gyldan-key-encoding, and erase in gyldan-bplus-tree.

## Shared decisions and release phases

The [shared contract record](DEPENDENCY_CONTRACTS.md) settles acknowledged
commit protection, CRC-32C and header ownership, copied identities, symbolic
names, full-directory inventory, transaction outcome lookup, retained stale
objects, acyclic parent-handle lists and rebuild availability. Those decisions
are not reopened by older local numbering.

Query execution and complete result metadata are required for alpha. Query
indexing is a near-term post-alpha priority, expected before production;
multiple-parent handle inheritance remains deferred despite list-shaped
ancestry. Exact deferred feature designs do not become alpha prerequisites.

## Still open

Every item under "Open decisions" in a requirements file. Each is stated, with its options, in the file named.

| Repository | Question | Stated in |
| --- | --- | --- |
| gyldan-bplus-tree | What happens to an underfull leaf | [gyldan-bplus-tree 1](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core-py | Whether `get_concept_instance` accepts an instance of a concept that extends the named one | [gyldan-core-py 1](../gyldan-core-py/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | How the history calls order the changes of a child against those of its parents | [gyldan-core 1](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | A property's name is held in two places | [gyldan-core 2](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | What a merge does with a definition the child added to a concept the parent already sees | [gyldan-core 3](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Whether a merge checks what it writes as an ordinary write is checked | [gyldan-core 4](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | The change number of the transaction that creates the built-in concepts and definitions | [gyldan-core 5](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Whether an instance can be deleted | [gyldan-core 6](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Which calls on a handle and a storage may be made from several threads at once | [gyldan-core 7](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Whether a child handle can be made while its parent has a transaction open | [gyldan-core 8](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Whether to expose the properties a given change touched | [gyldan-core 9](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Where a listing puts instances of a child and of its parents | [gyldan-core 10](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Which versions a handle can be fixed at | [gyldan-core 11](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-core | Whether a reference is held to its definition's target concept | [gyldan-core 12](../gyldan-core/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-engine | Keeping instance UUIDs apart across units | [gyldan-engine 1](../gyldan-engine/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-engine | Whether a merge is checked | [gyldan-engine 2](../gyldan-engine/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-engine | Creation order across handles | [gyldan-engine 3](../gyldan-engine/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-engine | Whether the engine holds a reference to the definition's target concept | [gyldan-engine 4](../gyldan-engine/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-files | Which operation rewrites a small record that is already in a file | [gyldan-files 1](../gyldan-files/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-generations | How a tier names the tiers it is built on | [gyldan-generations 1](../gyldan-generations/dev-docs/REQUIREMENTS.md#open-decisions) |

| gyldan-generations | Whether a segment space holds one tier or several | [gyldan-generations 3](../gyldan-generations/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-generations | How a stored pointer finds its table when one process has segment spaces of more than one kind | [gyldan-generations 4](../gyldan-generations/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-grow-list | How an append meets GROW-19 | [gyldan-grow-list 1](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-memory | How it comes by the two things only gyldan-files supplies | [gyldan-memory 1](../gyldan-memory/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | An object kept from before its concept's definition changed | [gyldan-python 1](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | Repeated views of one change | [gyldan-python 2](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | A stored reference that no longer fits its property | [gyldan-python 4](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | How a property declares the kind of its map's keys | [gyldan-python 5](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | A required property with no value | [gyldan-python 6](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | A reference to an object of another handle | [gyldan-python 7](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | Threads | [gyldan-python 8](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | Folders | [gyldan-python 9](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-python | Whether generated code is kept between processes | [gyldan-python 10](../gyldan-python/dev-docs/REQUIREMENTS.md#open-decisions) |
