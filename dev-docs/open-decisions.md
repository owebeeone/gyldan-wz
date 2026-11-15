# Open decisions

Status: 16 November 2026. What has been decided, what was settled by taking
the choice that already works, what has been put off until after the first
build, and what is still open.

A requirements file is the authority for its own wording; this document only
gathers and orders. Each entry links to where it is stated.

Nothing here has to be decided before work starts.

## Decided

| Decision | What was decided | Now stated in |
| --- | --- | --- |
| Names of the repositories | They are the names of the member folders. | — |
| Sealing | A full segment is closed for good. Its contents are made durable, then a seal record is written in the segment's own header, then the file is made durable again. A sealed segment is read-only and is trusted after a restart if its contents match its checksum. Segments are made whole at a fixed size; nothing writes into published memory; the publication word is in a place of its own. | [gyldan-generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-90 to GEN-94; [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-20 to MAP-26, MAP-41; [gyldan-shared](../gyldan-shared/dev-docs/REQUIREMENTS.md) SHR-47, SHR-48; [gyldan-grow-list](../gyldan-grow-list/dev-docs/REQUIREMENTS.md) GROW-19 |
| Tests in C++ | GoogleTest. A test that applies to several worlds is a typed test over them. | [gyldan-testing](../gyldan-testing/dev-docs/REQUIREMENTS.md) TEST-1 to TEST-6 |
| Python package names | Three separate import roots: `gyldan-core-py` is imported as `gyldan_core`, `gyldan-test-py` as `gyldan_testing`, and `gyldan-python` as `gyldan`. | [gyldan-core-py](../gyldan-core-py/dev-docs/REQUIREMENTS.md) PYC-13; [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md) TPY-12; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-15 |
| Tests in Python | `pytest`. | [gyldan-core-py](../gyldan-core-py/dev-docs/REQUIREMENTS.md) PYC-12; [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md) TPY-11; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-14 |
| Byte order | Big-endian: in file headers, in the journal, and for the words a structure keeps in store memory. | [gyldan-base](../gyldan-base/dev-docs/REQUIREMENTS.md) BASE-40; [gyldan-generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-11 |
| Systems | macOS, Linux and Windows, from the first build. | [gyldan-files](../gyldan-files/dev-docs/REQUIREMENTS.md) FILES-4; [gyldan-testing](../gyldan-testing/dev-docs/REQUIREMENTS.md) TEST-40; [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-4; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-13 |
| How a stored pointer finds its segment | From its own address, through a table from an address to its segment. A stored pointer is one word, cannot be copied, and is followed with no parameter. A separate runtime form is held outside segments. | [gyldan-generations](../gyldan-generations/dev-docs/REQUIREMENTS.md) GEN-10 to GEN-18; [gyldan-mapped](../gyldan-mapped/dev-docs/REQUIREMENTS.md) MAP-17 to MAP-19 |
| How an object id is resolved | Not a decision between repositories. The reference's interface hides it, so nothing outside gyldan-object-table can tell. It stays open there, as a local matter. | [gyldan-store](../gyldan-store/dev-docs/REQUIREMENTS.md) STORE-2; [gyldan-object-table 1](../gyldan-object-table/dev-docs/REQUIREMENTS.md#open-decisions) |
| The unit of writing | Each handle that is written independently is a unit: its own journal, its own writer's lock and its own published state. Writers in different units can commit at the same time. | [gyldan-shared](../gyldan-shared/dev-docs/REQUIREMENTS.md) SHR-60 to SHR-64; [gyldan-journal](../gyldan-journal/dev-docs/REQUIREMENTS.md) JRN-5; [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md) ENG-42 |
| Which files make a database | The files in one folder, named `.gyldan`, whose headers carry the database's UUID. | [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md) CAT-35, CAT-36 |
| Kinds of child handle | Two: an overlay, and a copy-on-write child. | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md) ENG-45; [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md) `HandleMode` |
| When a migration is needed | A change to a definition is compared with the old one. If existing instances already satisfy it, nothing more is needed; if not, a migration is required. A migration is declared by a call on the class that says how each missing property is found from the old instance. | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md) ENG-51; [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md) PY-35, PY-36 |

## Settled choices

Choices where what already works was taken. Each is recorded in its
requirements file under "Settled choices".

| Repository | Choice |
| --- | --- |
| [gyldan-base](../gyldan-base/dev-docs/REQUIREMENTS.md#settled-choices) | New UUIDs are random |
| [gyldan-base](../gyldan-base/dev-docs/REQUIREMENTS.md#settled-choices) | One error is shared |
| [gyldan-bplus-tree](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#settled-choices) | A leaf links forwards only |
| [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#settled-choices) | The family signature |
| [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#settled-choices) | A file in the folder that is not gyldan's is ignored |
| [gyldan-catalog](../gyldan-catalog/dev-docs/REQUIREMENTS.md#settled-choices) | A missing file that no header names |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | A handle is a value |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | Records are encoded by hand |
| [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#settled-choices) | A concept is made with the ordinary calls |
| [gyldan-files](../gyldan-files/dev-docs/REQUIREMENTS.md#settled-choices) | A lock is taken on a lock file |
| [gyldan-files](../gyldan-files/dev-docs/REQUIREMENTS.md#settled-choices) | Mapping has no implementation in memory |
| [gyldan-journal](../gyldan-journal/dev-docs/REQUIREMENTS.md#settled-choices) | A journal is one file |
| [gyldan-journal](../gyldan-journal/dev-docs/REQUIREMENTS.md#settled-choices) | The largest payload is 64 MiB |
| [gyldan-object-table](../gyldan-object-table/dev-docs/REQUIREMENTS.md#settled-choices) | An id is resolved through a table that is itself copied on write |
| [gyldan-object-table](../gyldan-object-table/dev-docs/REQUIREMENTS.md#settled-choices) | Ids are never given up |
| [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md#settled-choices) | One package |
| [gyldan-radix-map](../gyldan-radix-map/dev-docs/REQUIREMENTS.md#settled-choices) | A node has 64 entries |
| [gyldan-radix-map](../gyldan-radix-map/dev-docs/REQUIREMENTS.md#settled-choices) | A node that removal empties stays |
| [gyldan-store](../gyldan-store/dev-docs/REQUIREMENTS.md#settled-choices) | The plain store reclaims nothing |
| [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md#settled-choices) | History is indexed by a sorted structure |

## Deferred

Not in the first build. Each is an addition that can be made later without
undoing what is built first. The requirements they concern are marked *Later*
in their files, and each file has a "Deferred" section.

| What | The first build does this instead | Stated in |
| --- | --- | --- |
| Named roots in the store's definition | The engine keeps the roots of its structures through gyldan-generations | [gyldan-store](../gyldan-store/dev-docs/REQUIREMENTS.md#deferred), [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md#deferred), [gyldan-memory](../gyldan-memory/dev-docs/REQUIREMENTS.md#deferred) |
| The additions to the Python interface | The interface is as written. They are settled when work on the Python repositories starts, which is still before those repositories can be finished | [gyldan-core-py](../gyldan-core-py/dev-docs/REQUIREMENTS.md#deferred), [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md#deferred), [gyldan-test-py](../gyldan-test-py/dev-docs/REQUIREMENTS.md#deferred) |
| Migrations | A change to a concept's definition is not checked against the instances that exist. The engine's read path leaves room for them | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md#deferred), [gyldan-python](../gyldan-python/dev-docs/REQUIREMENTS.md#deferred) |
| Indexes | Every query evaluates its condition for each instance of the concept. The key encoding's three questions are fixed at their simplest answer | [gyldan-engine](../gyldan-engine/dev-docs/REQUIREMENTS.md#deferred), [gyldan-core](../gyldan-core/dev-docs/REQUIREMENTS.md#deferred), [gyldan-key-encoding](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#deferred) |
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

## Still open

Four questions, each inside one repository. Each exists because something
decided above is new, so there is no working answer to take. None holds up
another repository; each is settled when its repository is designed.

| Repository | Question | Why it is new | Stated in |
| --- | --- | --- | --- |
| gyldan-bplus-tree | What happens to an underfull leaf | Erase is new; a tree that only grows never met the question | [gyldan-bplus-tree 1](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-generations | The form of the one link between tiers | Tiers that are independent are new | [gyldan-generations 1](../gyldan-generations/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-grow-list | How an append meets GROW-19 | Sealing rules out appending into a chunk a published transaction can reach | [gyldan-grow-list 1](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#open-decisions) |
| gyldan-journal | How the end is recorded | Opening a journal without reading all of it is new | [gyldan-journal 1](../gyldan-journal/dev-docs/REQUIREMENTS.md#open-decisions) |

## What can start now

Everything, bottom-up in the order of [the repository map](repo-map.md):

- first gyldan-base, gyldan-bigint, gyldan-key-encoding, gyldan-testing and
  gyldan-files, which wait on nothing;
- then gyldan-store, and with it the plain store and the test store;
- then the structures and gyldan-generations, which are written against it.
