# Workspace repository and dev-docs inventory

As inspected on 16 November 2026. The workspace root is `gyldan-wz`; it
coordinates 23 active member repositories. The inactive `gyldan-wz` entry
in the workspace configuration is not an additional checked-out member.

## Member repositories

Dependencies below are direct production dependencies on Gyldan members,
taken from each member's `dev-docs/REQUIREMENTS.md`, or query's CMake target.
The established members have both `REQUIREMENTS.md` and `DESIGN.md`; query is a
probe documented in its README and has no dev-docs yet. Python also has `YIDL_FEASIBILITY.md`,
and gci and key-encoding have `VALIDATION.md`.

| Repository | Direct Gyldan dependencies | Dev-docs files |
| --- | --- | --- |
| [gyldan-gci](../gyldan-gci/) | None — independent development tooling | [REQUIREMENTS.md](../gyldan-gci/dev-docs/REQUIREMENTS.md), [DESIGN.md](../gyldan-gci/dev-docs/DESIGN.md), [VALIDATION.md](../gyldan-gci/dev-docs/VALIDATION.md) |
| [gyldan-base](../gyldan-base/) | None — independent | [DESIGN.md](../gyldan-base/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-base/dev-docs/REQUIREMENTS.md) |
| [gyldan-bigint](../gyldan-bigint/) | None — independent | [DESIGN.md](../gyldan-bigint/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-bigint/dev-docs/REQUIREMENTS.md) |
| [gyldan-bplus-tree](../gyldan-bplus-tree/) | gyldan-base, gyldan-store | [DESIGN.md](../gyldan-bplus-tree/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md) |
| [gyldan-catalog](../gyldan-catalog/) | gyldan-base, gyldan-files | [DESIGN.md](../gyldan-catalog/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-catalog/dev-docs/REQUIREMENTS.md) |
| [gyldan-core](../gyldan-core/) | gyldan-base, gyldan-bigint | [DESIGN.md](../gyldan-core/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-core/dev-docs/REQUIREMENTS.md) |
| [gyldan-core-py](../gyldan-core-py/) | None — independent | [DESIGN.md](../gyldan-core-py/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-core-py/dev-docs/REQUIREMENTS.md) |
| [gyldan-engine](../gyldan-engine/) | gyldan-base, gyldan-bplus-tree, gyldan-core, gyldan-generations, gyldan-grow-list, gyldan-key-encoding, gyldan-object-table, gyldan-radix-map, gyldan-store | [DESIGN.md](../gyldan-engine/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-engine/dev-docs/REQUIREMENTS.md) |
| [gyldan-files](../gyldan-files/) | gyldan-base | [API.md](../gyldan-files/dev-docs/API.md), [DESIGN.md](../gyldan-files/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-files/dev-docs/REQUIREMENTS.md) |
| [gyldan-generations](../gyldan-generations/) | gyldan-base, gyldan-store | [DESIGN.md](../gyldan-generations/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-generations/dev-docs/REQUIREMENTS.md) |
| [gyldan-grow-list](../gyldan-grow-list/) | gyldan-base, gyldan-store | [DESIGN.md](../gyldan-grow-list/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-grow-list/dev-docs/REQUIREMENTS.md) |
| [gyldan-journal](../gyldan-journal/) | gyldan-base, gyldan-catalog, gyldan-files | [DESIGN.md](../gyldan-journal/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-journal/dev-docs/REQUIREMENTS.md) |
| [gyldan-key-encoding](../gyldan-key-encoding/) | None — independent | [DESIGN.md](../gyldan-key-encoding/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md), [VALIDATION.md](../gyldan-key-encoding/dev-docs/VALIDATION.md) |
| [gyldan-mapped](../gyldan-mapped/) | gyldan-base, gyldan-catalog, gyldan-files, gyldan-generations | [DESIGN.md](../gyldan-mapped/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-mapped/dev-docs/REQUIREMENTS.md) |
| [gyldan-memory](../gyldan-memory/) | gyldan-base, gyldan-core, gyldan-engine, gyldan-generations | [DESIGN.md](../gyldan-memory/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-memory/dev-docs/REQUIREMENTS.md) |
| [gyldan-object-table](../gyldan-object-table/) | gyldan-base, gyldan-radix-map, gyldan-store | [DESIGN.md](../gyldan-object-table/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-object-table/dev-docs/REQUIREMENTS.md) |
| [gyldan-python](../gyldan-python/) | gyldan-core, gyldan-core-py, gyldan-memory, gyldan-shared | [DESIGN.md](../gyldan-python/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-python/dev-docs/REQUIREMENTS.md), [YIDL_FEASIBILITY.md](../gyldan-python/dev-docs/YIDL_FEASIBILITY.md) |
| [gyldan-radix-map](../gyldan-radix-map/) | gyldan-base, gyldan-store | [API.md](../gyldan-radix-map/dev-docs/API.md), [DESIGN.md](../gyldan-radix-map/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-radix-map/dev-docs/REQUIREMENTS.md), [DESIGN_READINESS.md](../gyldan-radix-map/dev-docs/DESIGN_READINESS.md), [VALIDATION.md](../gyldan-radix-map/dev-docs/VALIDATION.md) |
| [gyldan-query](../gyldan-query/) | gyldan-base, gyldan-key-encoding | No dev-docs yet; [probe findings](../gyldan-query/README.md). Planned engine integration. |
| [gyldan-shared](../gyldan-shared/) | gyldan-base, gyldan-catalog, gyldan-core, gyldan-engine, gyldan-files, gyldan-generations, gyldan-journal, gyldan-mapped | [DESIGN.md](../gyldan-shared/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-shared/dev-docs/REQUIREMENTS.md) |
| [gyldan-store](../gyldan-store/) | gyldan-base | [API.md](../gyldan-store/dev-docs/API.md), [DESIGN.md](../gyldan-store/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-store/dev-docs/REQUIREMENTS.md) |
| [gyldan-test-py](../gyldan-test-py/) | gyldan-core-py | [DESIGN.md](../gyldan-test-py/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-test-py/dev-docs/REQUIREMENTS.md) |
| [gyldan-testing](../gyldan-testing/) | gyldan-base | [DESIGN.md](../gyldan-testing/dev-docs/DESIGN.md), [REQUIREMENTS.md](../gyldan-testing/dev-docs/REQUIREMENTS.md) |

## Workspace dev-docs files

- [CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md](CPP_ENVIRONMENTS_AND_REPO_LAYOUT_STANDARD.md)
- [CPP_CODING_STANDARDS.md](CPP_CODING_STANDARDS.md)
- [DEFERRED_STORAGE_FEATURES.md](DEFERRED_STORAGE_FEATURES.md)
- [DEPENDENCY_CONTRACTS.md](DEPENDENCY_CONTRACTS.md)
- [DESIGN_BRIEF.md](DESIGN_BRIEF.md)
- [DESIGN_RATIONALE.md](DESIGN_RATIONALE.md)
- [DESIGN_REVIEW.md](DESIGN_REVIEW.md)
- [SEGMENT_SEALING_PROPOSAL.md](SEGMENT_SEALING_PROPOSAL.md)
- [open-decisions.md](open-decisions.md)
- [repo-map.dot](repo-map.dot)
- [repo-map.md](repo-map.md)
- [repo-map.svg](repo-map.svg)
- [workspace-inventory.md](workspace-inventory.md)

## Dependency graph and independence

The [SVG graph](repo-map.svg) and its [Graphviz source](repo-map.dot) show
all direct production dependencies, including external `taut`, `yidl` and
`pybind11`. An arrow **A → B** means **A depends on B**. Green nodes have no
Gyldan production dependencies: **gyldan-base**, **gyldan-bigint**,
**gyldan-key-encoding**, **gyldan-core-py** and **gyldan-gci**. The first four
use only their language's standard library; gci uses external development tools.

All 22 member nodes participate in the graph; none is completely isolated when
external dependencies are included. Gci has no edge to another workspace member.
The production graph is acyclic. The C++ engine and its dependency closure
have no path to the file layer. The pure-Python reference implementation
uses only core-py and has no C++ dependency.

Test-consumer edges are omitted from the SVG. The documented C++ test plan
uses gyldan-testing and GoogleTest; testing support itself uses base and
GoogleTest. Python object-layer tests also use gyldan-test-py, and concrete
backends run the reusable core/core-py conformance suites. Production
independence therefore does not imply independence from test tooling.

The graph describes required architecture; thick light-green borders identify
mostly-done implementations, including testing's initial support slice. A thick
yellow border marks query's proven probe, which still needs planning.
See [the repository map](repo-map.md) for responsibilities and test routes,
and [dependency contracts](DEPENDENCY_CONTRACTS.md) for provider boundaries.

To regenerate the SVG with Graphviz, run from the workspace root:

```powershell
dot -Tsvg dev-docs/repo-map.dot -o dev-docs/repo-map.svg
```
