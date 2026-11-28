# The Gyldan repositories and how they relate

Status reviewed **18 November 2026**; map dependencies updated **28 November
2026**. This workspace coordinates **31 member repositories**. Seven were added
after the status survey and carry a grey border. The map includes normal source and documented assembly
contracts; an arrow is not evidence that the whole database is already complete.

- [Open the dependency/status map](repo-map.svg), generated from [repo-map.dot](repo-map.dot).
- [Full repository survey, deferred work and delivery roadmap](REPOSITORY_STATUS_AND_ROADMAP.md).
- [GyldanDB product overview and reference example](../README.md).
- [Member and dev-docs inventory](workspace-inventory.md).
- [C++ environments and repository layout](CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md).
- [C++ coding standards](CPP_CODING_STANDARDS.md).

## How to read the graph

| Visual | Meaning |
| --- | --- |
| **Thick light-green border** | **Complete** component scope; no recorded component feature deferral identified by this survey. |
| **Thick dark-green border** | **Stable, with deferred/open work.** Follow-up can be optional work, downstream qualification or a named remaining requirement. Read the survey for severity. |
| **Thick amber border** | **In progress:** required implementation or assembly/integration remains. |
| **Pale-green fill** | No production dependency on another Gyldan member. This is independent of completion. |
| **A → B** | A directly uses B under the documented architecture/source contract. Some dependencies are supplied transitively by exported CMake targets. |
| **Grey dependency arrows to Base** | Ordinary Base use, visually de-emphasized. |
| **Thick grey border** | Added after the 18 November survey; see that member's own validation record for status. |
| **Labelled optional / external dashed edges** | An optional binding or extra, a release input, or an external runtime/build/tool dependency. |

All status borders have a larger stroke width of four. External tools have their
own styling and are not included in the member status counts. Test-consumer
arrows are omitted to keep the production graph legible.

The three status groups contain **5 complete**, **19 stable with follow-up** and
**0 in-progress** members. A dark-green border does not mean every native
acceptance obligation has passed: Files' unqualified Windows filesystems and
Testing's remaining helper requirements are explicit examples. Windows durable
directory creation is implemented and qualified on local NTFS; ReFS and remote
filesystems remain unsupported. Both tested hosts run Windows 11, so actual
Windows 10 remains unverified. See the [creation validation](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
and [Files rationale](../gyldan-files/dev-docs/WINDOWS_DIRECTORY_DURABILITY.md).

## Implementation status

The survey inspected current source/build definitions and owner validation
reports. It ran no component test matrix and did not run or check GitHub Actions.
Reported results qualify the owner's recorded snapshot, not every concurrently
changing file. Scratch probes do not count as member implementations.

| Repository | Border | Current scope |
| --- | --- | --- |
| [gyldan-base](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-base) | Light green | Typed quantities, UUIDs, bytes, codecs and checksums complete. |
| [gyldan-bigint](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-bigint) | Light green | Exact integer values, interchange and comparison complete within its contract. |
| [gyldan-key-encoding](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-key-encoding) | Dark green | Ordered tuple keys, field-aware comparison and bounds; targetless references deferred. |
| [gyldan-query](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-query) | Dark green | Shared conditions, exact evaluation, planning and traversal; broader physical index lowering remains. |
| [gyldan-store](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-store) | Dark green | Contracts, references, leases and providers; named roots deferred. |
| [gyldan-radix-map](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-radix-map) | Dark green | Persistent map validated; recorded space/time experiments remain optional. |
| [gyldan-bplus-tree](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-bplus-tree) | Dark green | Immutable descriptors, interning and radix/shared-pointer bindings; future model layout/packing. |
| [gyldan-grow-list](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-grow-list) | Dark green | Immutable lists and histories; optional inline-newest representation deferred. |
| [gyldan-object-table](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-object-table) | Dark green | Stable-ID adapter and 125-check integration baseline; qualify later changed bytes. |
| [gyldan-generations](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-generations) | Dark green | Heap and mapped provider checkpoint delivered; native integration is no longer merely planned. |
| [gyldan-files](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-files) | Dark green | Native/memory mechanisms and Log dependency delivered; local NTFS creation qualified, ReFS/remote creation unsupported. |
| [gyldan-catalog](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-catalog) | Dark green | Headers, inventory and creation delivered; provenance/multiple-folder extensions deferred. |
| [gyldan-journal](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-journal) | Dark green | Streaming, two-barrier commits, positions and recovery; group commit deferred. |
| [gyldan-mapped](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-mapped) | Dark green | Native provider, checkpoints and sealed repair; archived provider matrix passed all eleven normal profiles in both modes. Later logging changes need separate qualification. |
| [gyldan-core](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-core) | Dark green | API/values/Query/record package delivered; policy wording and provider acceptance remain separate. |
| [gyldan-engine](../gyldan-engine/dev-docs/VALIDATION.md) | Dark green | Model, transactions, queries, history and merges delivered; qualified Memory checkpoint, later native-provider changes separately tested. |
| [gyldan-memory](../gyldan-memory/dev-docs/VALIDATION.md) | Dark green | Heap database, capture/replay and same-session failure retry delivered; 13 GCI profiles / 24 configurations / 1,360 passed cases jointly with Engine. |
| [gyldan-shared](../gyldan-shared/dev-docs/Validation.md) | Dark green | Native assembly/recovery checkpoint E passed all 13 profiles: 24 configurations / 1,104 cases. Newer logging integration is outside that evidence. |
| [gyldan-log](../gyldan-log/dev-docs/VALIDATION.md) | Dark green | Independent structured logging with owned deferred capture and lazy context; 28 checks across seven Debug/Release profiles plus Clang sanitizers. Database integration remains follow-up. |
| [gyldan-core-py](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-core-py) | Light green | Python contract, values, catalogue/history APIs and reusable suites delivered. |
| [gyldan-test-py](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-test-py) | Light green | Pure Python reference store and memory catalogue delivered. |
| [gyldan-python](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-python) | Dark green | Object/query/folder layer and migrations delivered; the native provider is supplied by gyldan-shared-py. |
| [gyldan-testing](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-testing) | Dark green | Reusable support slice delivered; remaining file/process helpers are explicit. |
| [gyldan-gci](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-gci) | Light green | Installable parallel/sequential source-snapshot runner delivered. |

## Dependencies and architecture

The [inventory](workspace-inventory.md) lists direct member dependencies and all
current member dev-docs. The [full survey](REPOSITORY_STATUS_AND_ROADMAP.md)
explains each repository's delivered, deferred and acceptance scope.

The main layers are:

1. **Values and algorithms:** Base, BigInt, Key Encoding and Query.
2. **Storage structures:** Store, Radix Map, B+ Tree, Grow List, Object Table and Generations.
3. **Native file layer:** Files, Catalog, Journal and Mapped.
4. **C++ model and assemblies:** Core, Engine, Memory and Shared.
5. **Python:** Core Py, Test Py and the object/native-integration package.
6. **Diagnostics and development support:** Log, Testing and GCI.

Core directly uses Query's real condition vocabulary; Query does not depend on
Core. Engine supplies the captured model/schema readers and uses the shared
Query semantics. It does not translate a second condition tree.

B+ Tree's core uses Base/Store; its Radix binding is optional. Grow List uses a
shared Radix slot domain. Object Table uses Base/Store/Radix, with Generations
only in an optional test integration. A test edge must not become a production
cycle.

Python's runtime uses Core Py, YIDL and Astichi. Native Shared reaches it as a
Core Py provider supplied by Shared Py, which links `gyldan::shared` and
`gyldan::fsmon` through the CPython extension API. Test Py is used by
object-layer tests; it is not a hidden production provider for the native path. Core's Taut edge denotes its generated-code and
compiled-foundation ownership, not a runtime Python-package requirement for
ordinary C++ consumers.

The members independent of other Gyldan production packages are **Base,
BigInt, Key Encoding, Core Py, Log, GCI, Validator, Space Probe and Docs**.
Core Py's Validator edge is an optional extra. Log uses the C++ standard library
and threads; GCI also uses external Python/build/SSH tooling.

Files and Shared directly link `gyldan::log`; Shared routes database-scoped
logging. Log has no dependency on Engine, Core, Base or Files. See the
[logging integration proposal](../gyldan-log/dev-docs/GYLDAN_INTEGRATION.md).

The graph is acyclic. Engine and Memory have no production path to Files,
Catalog, Journal or Mapped. Persistent data structures know no model or files.
The pure Python reference path needs no C++ build. Most C++ components are
header-only C++23, with explicit compiled native Files and Taut foundation parts.

## What is needed for a working system

- **Usable now:** the qualified Python reference database/object layer, component
  libraries and the [Engine/Memory working checkpoint](../gyldan-engine/dev-docs/TESTING_CHECKPOINT.md).
  The latter includes real storage bindings, Core conformance, logical
  capture/replay, lifecycle, history, queries, merges and package consumers.
- **Native file database:** Shared's composed model/recovery and standalone
  providers have completed archived qualification: Shared E has 1,104 passing
  cases; providers have 5,918. Pi ext4/Btrfs reused the XFS-built primary artifacts
  for complete runtime filesystem tests. The newer logging integration needs
  separate qualification. Controlled faults do not certify physical power-cut survival.
- **Native Python product:** reconcile native versus Python parent/history/metadata
  contracts, implement the bindings and rerun the object/conformance suites.

Optional migrations, physical query indexes, snapshot accelerators, space
reclamation, automatic larger segments and sealed-tail trimming remain outside
the agreed first Memory milestone. Power-off recovery/rebuild is not a Memory
testing checkpoint gate. Required native acceptance gaps remain
visible rather than being renamed optional deferrals. See the
[delivery milestones](REPOSITORY_STATUS_AND_ROADMAP.md#delivery-plan-to-a-working-gyldandb).

## Test routes and graph regeneration

Fastest to slowest, useful routes are: the Python reference/object suites;
C++ Engine/Memory over real heap structures; file-layer logic over fault-injected
memory files; then Shared with native files and processes. GCI runs matching
project tests across configured machines; it is distinct from reusable C++
Testing helpers. See [the environment standard](CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md).

Regenerate from the workspace root with Graphviz:

```sh
dot -Tsvg dev-docs/repo-map.dot -o dev-docs/repo-map.svg
```

The SVG should be regenerated after editing the DOT source. Keep its member
count, status legend and planned/optional edge distinctions aligned with this
survey. The root workspace itself is not a library node.
