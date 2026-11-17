# Workspace repository and dev-docs inventory

Survey snapshot: **18 November 2026**. The `gyldan-wz` root coordinates
**24 active member repositories**. It is a workspace and documentation root,
not a twenty-fifth database library. An inactive `gyldan-wz` configuration
entry does not add a checked-out member.

- [GyldanDB overview](../README.md).
- [Repository status, deferred work and database roadmap](REPOSITORY_STATUS_AND_ROADMAP.md).
- [Repository map and dependency notes](repo-map.md), [SVG](repo-map.svg), [Graphviz source](repo-map.dot).

This inventories the current normal-source trees, including work in progress.
It does not treat scratch probes as delivered implementations or turn an
uncommitted file into a released/qualified package. Member changes continue
in parallel; validation scope and the path to a working database are recorded
in the survey report, rather than duplicated as stale test counts here.

## Status borders

| Border | Meaning | Members |
| --- | --- | --- |
| **Light green — Complete** | The surveyed delivered scope is complete. | gyldan-base, gyldan-bigint, gyldan-core-py, gyldan-test-py, gyldan-gci |
| **Dark green — Stable, with deferred/open work** | A stable implementation is available; the report distinguishes future enhancements, acceptance limits and remaining support/integration work. This is not a claim that every written requirement or the assembled database is complete. | The other nineteen stable packages, including Engine, Memory, Shared and Log |
| **Amber — In progress** | Database assembly and required implementation or integration are active. | None at the qualified checkpoint level; new logging integration remains unqualified |

The green **fill** is a separate signal: it means no production dependency
on another Gyldan member. Border colour describes status, not independence.

## Member repositories

Dependencies below describe direct architectural/source relationships, not
every transitive CMake target. Planned native edges are labelled explicitly.
Core directly consumes Query-owned conditions; Query does not depend on Core.
B+ tree's radix adapter is optional. Grow-list's delivered default binding uses
radix-map. Object-table tests over Generations do not make Generations a
production dependency of Object-table.

The final column lists **every current top-level file** under each member's
`dev-docs/`, including reports, decisions, API notes and experiment data.

| Repository | Status | Direct dependencies | Dev-docs files |
| --- | --- | --- | --- |
| [gyldan-base](../gyldan-base/) | Complete | None — independent | [DESIGN.md](../gyldan-base/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-base/dev-docs/REQUIREMENTS.md) |
| [gyldan-bigint](../gyldan-bigint/) | Complete | None — independent | [DESIGN.md](../gyldan-bigint/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-bigint/dev-docs/REQUIREMENTS.md) |
| [gyldan-bplus-tree](../gyldan-bplus-tree/) | Stable — deferred/open work | gyldan-base, gyldan-store; optional gyldan-radix-map binding | [API.md](../gyldan-bplus-tree/dev-docs/API.md), [DESIGN.md](../gyldan-bplus-tree/dev-docs/DESIGN.md), [INTERNED_REFERENCE_KEYS.md](../gyldan-bplus-tree/dev-docs/INTERNED_REFERENCE_KEYS.md), [PROBE_REVIEW.md](../gyldan-bplus-tree/dev-docs/PROBE_REVIEW.md), [REQUIREMENTS.md](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-bplus-tree/dev-docs/VALIDATION.md) |
| [gyldan-catalog](../gyldan-catalog/) | Stable — deferred/open work | gyldan-base, gyldan-files | [API.md](../gyldan-catalog/dev-docs/API.md), [COMMON_HEADER.md](../gyldan-catalog/dev-docs/COMMON_HEADER.md), [DESIGN.md](../gyldan-catalog/dev-docs/DESIGN.md), [FILES_INTEGRATION.md](../gyldan-catalog/dev-docs/FILES_INTEGRATION.md), [HEADER_EXAMPLES.md](../gyldan-catalog/dev-docs/HEADER_EXAMPLES.md), [REQUIREMENTS.md](../gyldan-catalog/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-catalog/dev-docs/VALIDATION.md) |
| [gyldan-core](../gyldan-core/) | Stable — deferred/open work | gyldan-base, gyldan-bigint, gyldan-query; generated Taut foundation | [DESIGN.md](../gyldan-core/dev-docs/DESIGN.md), [FOUNDATION_API.md](../gyldan-core/dev-docs/FOUNDATION_API.md), [HISTORY_API.md](../gyldan-core/dev-docs/HISTORY_API.md), [IMPLEMENTATION_STATUS.md](../gyldan-core/dev-docs/IMPLEMENTATION_STATUS.md), [PACKAGE_VALIDATION.md](../gyldan-core/dev-docs/PACKAGE_VALIDATION.md), [PROBE_REVIEW.md](../gyldan-core/dev-docs/PROBE_REVIEW.md), [PROVIDER_API.md](../gyldan-core/dev-docs/PROVIDER_API.md), [QUERY_BINDING_API.md](../gyldan-core/dev-docs/QUERY_BINDING_API.md), [QUERY_BINDING_VALIDATION.md](../gyldan-core/dev-docs/QUERY_BINDING_VALIDATION.md), [RECORD_ENCODING.md](../gyldan-core/dev-docs/RECORD_ENCODING.md), [REQUIREMENTS.md](../gyldan-core/dev-docs/REQUIREMENTS.md), [STAGING_IO_RECOVERY.md](../gyldan-core/dev-docs/STAGING_IO_RECOVERY.md), [VALIDATION.md](../gyldan-core/dev-docs/VALIDATION.md) |
| [gyldan-core-py](../gyldan-core-py/) | Complete | None — independent Python contract | [CATALOG_AND_HISTORY_API.md](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md), [DESIGN.md](../gyldan-core-py/dev-docs/DESIGN.md), [IMPLEMENTATION.md](../gyldan-core-py/dev-docs/IMPLEMENTATION.md), [OBJECT_LAYER_API.md](../gyldan-core-py/dev-docs/OBJECT_LAYER_API.md), [REQUIREMENTS.md](../gyldan-core-py/dev-docs/REQUIREMENTS.md) |
| [gyldan-engine](../gyldan-engine/) | Stable — deferred/open work | gyldan-base, gyldan-bplus-tree, gyldan-core, gyldan-generations, gyldan-grow-list, gyldan-key-encoding, gyldan-object-table, gyldan-query, gyldan-radix-map, gyldan-store | [CHILD_ADOPTION_METADATA.md](../gyldan-engine/dev-docs/CHILD_ADOPTION_METADATA.md), [DESIGN.md](../gyldan-engine/dev-docs/DESIGN.md), [ENGINE_MEMORY_DECISIONS.md](../gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md), [ENGINE_MEMORY_IMPLEMENTATION_PLAN.md](../gyldan-engine/dev-docs/ENGINE_MEMORY_IMPLEMENTATION_PLAN.md), [PROVIDER_CAPABILITIES.md](../gyldan-engine/dev-docs/PROVIDER_CAPABILITIES.md), [REQUIREMENTS.md](../gyldan-engine/dev-docs/REQUIREMENTS.md), [TESTING_CHECKPOINT.md](../gyldan-engine/dev-docs/TESTING_CHECKPOINT.md), [VALIDATION.md](../gyldan-engine/dev-docs/VALIDATION.md) |
| [gyldan-files](../gyldan-files/) | Stable — deferred/open work | gyldan-base, gyldan-log | [API.md](../gyldan-files/dev-docs/API.md), [DESIGN.md](../gyldan-files/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-files/dev-docs/REQUIREMENTS.md), [STAGED_REPLACEMENT_API.md](../gyldan-files/dev-docs/STAGED_REPLACEMENT_API.md), [VALIDATION.md](../gyldan-files/dev-docs/VALIDATION.md) |
| [gyldan-gci](../gyldan-gci/) | Complete | None — independent development tooling | [DESIGN.md](../gyldan-gci/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-gci/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-gci/dev-docs/VALIDATION.md) |
| [gyldan-generations](../gyldan-generations/) | Stable — deferred/open work | gyldan-base, gyldan-store | [API.md](../gyldan-generations/dev-docs/API.md), [CHECKPOINT_API.md](../gyldan-generations/dev-docs/CHECKPOINT_API.md), [DESIGN.md](../gyldan-generations/dev-docs/DESIGN.md), [HEAP_LIFETIME_ARGUMENT.md](../gyldan-generations/dev-docs/HEAP_LIFETIME_ARGUMENT.md), [IMPLEMENTATION_PLAN.md](../gyldan-generations/dev-docs/IMPLEMENTATION_PLAN.md), [MAPPED_INTEGRATION.md](../gyldan-generations/dev-docs/MAPPED_INTEGRATION.md), [REQUIREMENTS.md](../gyldan-generations/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-generations/dev-docs/VALIDATION.md) |
| [gyldan-grow-list](../gyldan-grow-list/) | Stable — deferred/open work | gyldan-base, gyldan-store, gyldan-radix-map (default slot binding) | [API.md](../gyldan-grow-list/dev-docs/API.md), [DESIGN.md](../gyldan-grow-list/dev-docs/DESIGN.md), [IMMUTABLE_BRANCH_RADIX_SLOTS.md](../gyldan-grow-list/dev-docs/IMMUTABLE_BRANCH_RADIX_SLOTS.md), [RADIX_SLOT_EXPERIMENT.md](../gyldan-grow-list/dev-docs/RADIX_SLOT_EXPERIMENT.md), [radix_slots_65536.csv](../gyldan-grow-list/dev-docs/radix_slots_65536.csv), [REQUIREMENTS.md](../gyldan-grow-list/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-grow-list/dev-docs/VALIDATION.md) |
| [gyldan-journal](../gyldan-journal/) | Stable — deferred/open work | gyldan-base, gyldan-catalog, gyldan-files | [API.md](../gyldan-journal/dev-docs/API.md), [DESIGN.md](../gyldan-journal/dev-docs/DESIGN.md), [PROBE_REVIEW.md](../gyldan-journal/dev-docs/PROBE_REVIEW.md), [REQUIREMENTS.md](../gyldan-journal/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-journal/dev-docs/VALIDATION.md) |
| [gyldan-key-encoding](../gyldan-key-encoding/) | Stable — deferred/open work | None — independent | [DESIGN.md](../gyldan-key-encoding/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-key-encoding/dev-docs/VALIDATION.md) |
| [gyldan-log](../gyldan-log/) | Stable — deferred/open work | None — independent; C++ standard library and threads | [API_USAGE_SKETCH.md](../gyldan-log/dev-docs/API_USAGE_SKETCH.md), [DESIGN.md](../gyldan-log/dev-docs/DESIGN.md), [GYLDAN_INTEGRATION.md](../gyldan-log/dev-docs/GYLDAN_INTEGRATION.md), [VALIDATION.md](../gyldan-log/dev-docs/VALIDATION.md) |
| [gyldan-mapped](../gyldan-mapped/) | Stable — deferred/open work | gyldan-base, gyldan-catalog, gyldan-files, gyldan-generations | [API.md](../gyldan-mapped/dev-docs/API.md), [DESIGN.md](../gyldan-mapped/dev-docs/DESIGN.md), [PROBE_REVIEW.md](../gyldan-mapped/dev-docs/PROBE_REVIEW.md), [REQUIREMENTS.md](../gyldan-mapped/dev-docs/REQUIREMENTS.md), [ROOT_FORMAT_V2.md](../gyldan-mapped/dev-docs/ROOT_FORMAT_V2.md), [SEALED_REPLAY.md](../gyldan-mapped/dev-docs/SEALED_REPLAY.md), [SEALED_RESTART_API_PROPOSAL.md](../gyldan-mapped/dev-docs/SEALED_RESTART_API_PROPOSAL.md), [SHARED_HANDOFF.md](../gyldan-mapped/dev-docs/SHARED_HANDOFF.md), [VALIDATION.md](../gyldan-mapped/dev-docs/VALIDATION.md) |
| [gyldan-memory](../gyldan-memory/) | Stable — deferred/open work | gyldan-base, gyldan-core, gyldan-engine, gyldan-generations | [DESIGN.md](../gyldan-memory/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-memory/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-memory/dev-docs/VALIDATION.md) |
| [gyldan-object-table](../gyldan-object-table/) | Stable — deferred/open work | gyldan-base, gyldan-radix-map, gyldan-store | [API.md](../gyldan-object-table/dev-docs/API.md), [DESIGN.md](../gyldan-object-table/dev-docs/DESIGN.md), [FIX_VALIDATION.md](../gyldan-object-table/dev-docs/FIX_VALIDATION.md), [GENERATIONS_INTEGRATION.md](../gyldan-object-table/dev-docs/GENERATIONS_INTEGRATION.md), [PROBE_COMPARISON.md](../gyldan-object-table/dev-docs/PROBE_COMPARISON.md), [REQUIREMENTS.md](../gyldan-object-table/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-object-table/dev-docs/VALIDATION.md) |
| [gyldan-python](../gyldan-python/) | Stable — deferred/open work | Current runtime: gyldan-core-py, plus external YIDL and Astichi. Planned native binding: gyldan-core, gyldan-memory, gyldan-shared and external pybind11 | [DESIGN.md](../gyldan-python/dev-docs/DESIGN.md), [IMPLEMENTATION.md](../gyldan-python/dev-docs/IMPLEMENTATION.md), [REQUIREMENTS.md](../gyldan-python/dev-docs/REQUIREMENTS.md), [STAGING_ROLLBACK_VALIDATION.md](../gyldan-python/dev-docs/STAGING_ROLLBACK_VALIDATION.md), [VALIDATION.md](../gyldan-python/dev-docs/VALIDATION.md), [YIDL_FEASIBILITY.md](../gyldan-python/dev-docs/YIDL_FEASIBILITY.md) |
| [gyldan-query](../gyldan-query/) | Stable — deferred/open work | gyldan-base, gyldan-key-encoding | [CORE_INTEGRATION_API.md](../gyldan-query/dev-docs/CORE_INTEGRATION_API.md), [CORE_INTEGRATION_REQUEST.md](../gyldan-query/dev-docs/CORE_INTEGRATION_REQUEST.md), [DESIGN.md](../gyldan-query/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-query/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-query/dev-docs/VALIDATION.md) |
| [gyldan-radix-map](../gyldan-radix-map/) | Stable — deferred/open work | gyldan-base, gyldan-store | [API.md](../gyldan-radix-map/dev-docs/API.md), [DESIGN.md](../gyldan-radix-map/dev-docs/DESIGN.md), [DESIGN_READINESS.md](../gyldan-radix-map/dev-docs/DESIGN_READINESS.md), [OPTIMIZATION_AND_REPLAY.md](../gyldan-radix-map/dev-docs/OPTIMIZATION_AND_REPLAY.md), [REQUIREMENTS.md](../gyldan-radix-map/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-radix-map/dev-docs/VALIDATION.md) |
| [gyldan-shared](../gyldan-shared/) | Stable — deferred/open work | Current assembly: gyldan-base, gyldan-catalog, gyldan-core, gyldan-engine, gyldan-files, gyldan-generations, gyldan-journal, gyldan-mapped | [API.md](../gyldan-shared/dev-docs/API.md), [DESIGN.md](../gyldan-shared/dev-docs/DESIGN.md), [IMPLEMENTATION_DECISIONS.md](../gyldan-shared/dev-docs/IMPLEMENTATION_DECISIONS.md), [REQUIREMENTS.md](../gyldan-shared/dev-docs/REQUIREMENTS.md), [Validation.md](../gyldan-shared/dev-docs/Validation.md) |
| [gyldan-store](../gyldan-store/) | Stable — deferred/open work | gyldan-base | [API.md](../gyldan-store/dev-docs/API.md), [DESIGN.md](../gyldan-store/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-store/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-store/dev-docs/VALIDATION.md) |
| [gyldan-test-py](../gyldan-test-py/) | Complete | gyldan-core-py | [DESIGN.md](../gyldan-test-py/dev-docs/DESIGN.md), [IMPLEMENTATION.md](../gyldan-test-py/dev-docs/IMPLEMENTATION.md), [REQUIREMENTS.md](../gyldan-test-py/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-test-py/dev-docs/VALIDATION.md) |
| [gyldan-testing](../gyldan-testing/) | Stable — deferred/open work | gyldan-base; external GoogleTest (test-support package) | [DESIGN.md](../gyldan-testing/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-testing/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-testing/dev-docs/VALIDATION.md) |

## Dependency and build boundaries

- **Independent of Gyldan production members:** Base, BigInt, Key Encoding,
  Core Py, Log and GCI. Log uses the C++ standard library and threads;
  GCI additionally needs external Python/build/SSH tools.
- **No file-layer dependency in Engine:** its production dependency closure
  does not reach Files, Catalog, Journal or Mapped. Memory supplies heap
  services; Shared supplies the native journal/mapped assembly.
- **Current Python runtime:** `gyldan-python` installs Core Py, YIDL and
  Astichi. `gyldan-test-py` is a test dependency. Core/Memory/Shared and
  pybind11 are the intended native-provider path, not current wheel runtime
  dependencies. A working pure-Python reference backend is distinct from
  completion of that native path.
- **External C++ code:** Core owns the generated Taut foundation; Files owns
  the compiled native adapter. Most public C++ algorithms are header-only
  C++23 templates, but the complete native system has compiled owners.
- **Tests:** GoogleTest and gyldan-testing support C++ validation; pytest
  supports Python. Object-table/Generations integration, concrete Core
  conformance worlds and Test Py object-layer tests are test-consumer
  relationships. They do not reverse production dependencies.
- **GCI:** remains independent tooling for source snapshots and parallel
  CMake/CTest or Python qualification. Private host/compiler/login settings
  belong outside the tree. Source surveys do not count as fresh test runs.

## Workspace dev-docs files

- [CPP_CODING_STANDARDS.md](CPP_CODING_STANDARDS.md)
- [CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md](CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md)
- [DEFERRED_STORAGE_FEATURES.md](DEFERRED_STORAGE_FEATURES.md)
- [DEPENDENCY_CONTRACTS.md](DEPENDENCY_CONTRACTS.md)
- [DESIGN_BRIEF.md](DESIGN_BRIEF.md)
- [DESIGN_RATIONALE.md](DESIGN_RATIONALE.md)
- [DESIGN_REVIEW.md](DESIGN_REVIEW.md)
- [REPOSITORY_STATUS_AND_ROADMAP.md](REPOSITORY_STATUS_AND_ROADMAP.md)
- [SEGMENT_SEALING_PROPOSAL.md](SEGMENT_SEALING_PROPOSAL.md)
- [UUID_INTERNING_FUTURE.md](UUID_INTERNING_FUTURE.md)
- [open-decisions.md](open-decisions.md)
- [repo-map.dot](repo-map.dot)
- [repo-map.md](repo-map.md)
- [repo-map.svg](repo-map.svg)
- [workspace-inventory.md](workspace-inventory.md)

## Regenerating the graph

The SVG is generated from the DOT source. With Graphviz available, run
from the workspace root:

```sh
dot -Tsvg dev-docs/repo-map.dot -o dev-docs/repo-map.svg
```

The same command works from the workspace root in WSL or another supported
development environment when Graphviz is not installed in the Windows shell.
Keep the DOT/SVG legend and the report's status classifications consistent.
Test-consumer arrows are omitted from the production map; optional and
planned/external edges are labelled by the map.
