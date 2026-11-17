# The Gyldan repositories and how they relate

Status reviewed **17 November 2026**. This workspace coordinates **23 active
member repositories**. The map includes normal source and documented assembly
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
| **Amber dashed native edges** | Planned native Python integration, separate from the delivered pure Python package. |
| **Labelled optional / external dashed edges** | An optional binding or an external runtime/build/tool dependency. |

All status borders have a larger stroke width of four. External tools have their
own styling and are not included in the member status counts. Test-consumer
arrows are omitted to keep the production graph legible.

The three status groups contain **5 complete**, **15 stable with follow-up** and
**3 in-progress** members. A dark-green border does not mean every native
acceptance obligation has passed: Files' Windows durable directory creation
and Testing's remaining helper requirements are explicit examples.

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
| [gyldan-files](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-files) | Dark green | Native/memory mechanisms delivered; required native durability acceptance limits remain. |
| [gyldan-catalog](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-catalog) | Dark green | Headers, inventory and creation delivered; provenance/multiple-folder extensions deferred. |
| [gyldan-journal](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-journal) | Dark green | Streaming, two-barrier commits, positions and recovery; group commit deferred. |
| [gyldan-mapped](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-mapped) | Dark green | Implemented native provider with 54-check platform evidence; Shared format coordination remains. |
| [gyldan-core](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-core) | Dark green | API/values/Query/record package delivered; policy wording and provider acceptance remain separate. |
| [gyldan-engine](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-engine) | Amber | Model modules and new façade exist; integration and full qualification are active. |
| [gyldan-memory](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-memory) | Amber | Heap assembly and conformance sources exist; capture/replay and final qualification remain. |
| [gyldan-shared](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-shared) | Amber | Native database assembly and end-to-end recovery implementation remain. |
| [gyldan-core-py](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-core-py) | Light green | Python contract, values, catalogue/history APIs and reusable suites delivered. |
| [gyldan-test-py](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-test-py) | Light green | Pure Python reference store and memory catalogue delivered. |
| [gyldan-python](REPOSITORY_STATUS_AND_ROADMAP.md#gyldan-python) | Dark green | Pure object/query/folder layer delivered; native binding and richer declarations remain. |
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
6. **Development support:** Testing and GCI.

Core directly uses Query's real condition vocabulary; Query does not depend on
Core. Engine supplies the captured model/schema readers and uses the shared
Query semantics. It does not translate a second condition tree.

B+ Tree's core uses Base/Store; its Radix binding is optional. Grow List uses a
shared Radix slot domain. Object Table uses Base/Store/Radix, with Generations
only in an optional test integration. A test edge must not become a production
cycle.

Python's **delivered runtime** uses Core Py, YIDL and Astichi. The arrows from
Python to native Core/Memory/Shared and pybind11 represent planned integration.
Test Py is used by object-layer tests; it is not the hidden production provider
for the future native package. Core's Taut edge denotes its generated-code and
compiled-foundation ownership, not a runtime Python-package requirement for
ordinary C++ consumers.

The five members independent of other Gyldan production packages are **Base,
BigInt, Key Encoding, Core Py and GCI**. The first four use their language's
standard library; GCI also uses external Python/build/SSH tooling.

The graph is acyclic. Engine and Memory have no production path to Files,
Catalog, Journal or Mapped. Persistent data structures know no model or files.
The pure Python reference path needs no C++ build. Most C++ components are
header-only C++23, with explicit compiled native Files and Taut foundation parts.

## What is needed for a working system

- **Usable now:** the qualified Python reference database/object layer and the
  component libraries.
- **First native database:** finish the current Engine/Memory integration and
  qualify actual Core conformance, logical capture/replay, lifecycle and consumers.
- **Durable multiprocess database:** assemble Shared with native journal marks,
  publication/recovery, rebuild/readiness, retained readers and fault/process tests.
- **Native Python product:** reconcile native versus Python parent/history/metadata
  contracts, implement the bindings and rerun the object/conformance suites.

Optional migrations, physical query indexes, snapshot accelerators, space
reclamation, automatic larger segments and sealed-tail trimming remain outside
the agreed first Memory milestone. Required native acceptance gaps remain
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
