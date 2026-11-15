# Design review

Status: 16 November 2026. All 21 member designs are written and reviewed.
They define bounded implementation work and acceptance plans. They are not
claims that database code or its tests exist. Shared requirement decisions
below remain open and must be settled before the affected integration is
declared complete.

## Start with one repository

Give an implementation agent its member name, applicable workspace rules,
and that member's requirements and design. Read only the relevant shared
contract entries and direct provider sections as needed. The
[brief](DESIGN_BRIEF.md#small-implementation-context) defines this small reading
set; [shared rationale](DESIGN_RATIONALE.md) contains common reasons once.
No uncommitted reference material is needed.

| Member design | Bounded responsibility |
| --- | --- |
| [base](../gyldan-base/dev-docs/DESIGN.md) | Semantic types, portable fields, identity values, checksums and stored-object admissibility. |
| [bigint](../gyldan-bigint/dev-docs/DESIGN.md) | Exact signed integers, canonical interchange and comparison. |
| [key-encoding](../gyldan-key-encoding/dev-docs/DESIGN.md) | Ordered scalar/tuple bytes and range bounds. |
| [store](../gyldan-store/dev-docs/DESIGN.md) | Allocation/copying capabilities, leases, isolated stores and conformance. |
| [generations](../gyldan-generations/dev-docs/DESIGN.md) | Segment pointers, allocation, immutable generations, roots and heap space. |
| [bplus-tree](../gyldan-bplus-tree/dev-docs/DESIGN.md) | Ordered copy-on-write tree, updates, erase and scans. |
| [grow-list](../gyldan-grow-list/dev-docs/DESIGN.md) | Immutable published lists and keyed history lookup. |
| [radix-map](../gyldan-radix-map/dev-docs/DESIGN.md) | Dense numeric map over fixed allocations. |
| [object-table](../gyldan-object-table/dev-docs/DESIGN.md) | Stable object identity and the copying-store adapter. |
| [files](../gyldan-files/dev-docs/DESIGN.md) | OS files, mapping, locks, durable operations and test stand-ins. |
| [catalog](../gyldan-catalog/dev-docs/DESIGN.md) | Common headers, membership, relationships, creation and independent copies. |
| [journal](../gyldan-journal/dev-docs/DESIGN.md) | Opaque record framing, durable outcomes and validated replay positions. |
| [mapped](../gyldan-mapped/dev-docs/DESIGN.md) | Mapped segment spaces, address registry, protection, seals and trust. |
| [core](../gyldan-core/dev-docs/DESIGN.md) | C++ model contract, values, logical records and semantic conformance. |
| [engine](../gyldan-engine/dev-docs/DESIGN.md) | Model operations, staged transactions and deterministic record application. |
| [memory](../gyldan-memory/dev-docs/DESIGN.md) | File-free native database assembly and capture/replay. |
| [shared](../gyldan-shared/dev-docs/DESIGN.md) | Durable per-unit assembly, opening, recovery, replacement and readers. |
| [core-py](../gyldan-core-py/dev-docs/DESIGN.md) | Python model contract, normalized values and reusable conformance. |
| [test-py](../gyldan-test-py/dev-docs/DESIGN.md) | Independent pure Python reference model. |
| [python](../gyldan-python/dev-docs/DESIGN.md) | Native adapters, YIDL-generated objects and Python query interface. |
| [testing](../gyldan-testing/dev-docs/DESIGN.md) | Generic test worlds, process helpers and full-source syntax checks. |

## Review results

Every design received a requirements, boundary and consistency review separate
from its initial authoring. The review covered dependency direction, contract
ownership, semantic cloning, lifetime, failure atomicity, deterministic replay,
platform boundaries and the complete Python-to-backend route.

Corrections incorporated into the owning designs include:

- Stored-object lifetime ownership and the limits of ID-only provenance checks.
- Exact bigint/key adaptation, text validation and identity normalization.
- Immutable transaction query result views, class identity, pending schema,
  batched reference metadata and atomic compound model helpers.
- Bounded-chunk staged event buffers and the exported stored history reference.
- Closed-segment identity retention, maintenance/sealer exclusion and logical
  journal stream identity across independent copies.
- Dependency receipts finalized before closure, without claiming their format
  alone solves the remaining file-DAG constraint.
- Windows mapping-section growth while retaining existing views, with native
  acceptance checks still required.

The user's updates to the Python query requirements and Python contract's
required additions are incorporated. Condition construction, eager errors,
iteration-start state, dirty-object flush, backend evaluation and retained
result objects agree across the five affected designs.

## Decisions still needed

The [contract record](DEPENDENCY_CONTRACTS.md) owns the full arguments and
acceptance cases; member designs link to the relevant entry.

| Entry | Decision boundary |
| --- | --- |
| S-01 | Same-transaction mutation/abort reuse versus immediate sealing; asynchronous seal backlog versus the one-segment recovery bound. |
| S-02 | Journal checkpoint ordering, one-sync promise, tail ambiguity and the actual bound on reopening work. |
| S-03 | Full discovery/integrity work versus bounded known-file open, and segment-coordinate-to-file lookup. |
| S-04 | Read-only opening when durable state needs repair. |
| S-05 | Permitted same-transaction forward pointers versus an acyclic file-dependency graph. |

These are substantive requirement decisions, not merely API spelling. The
designs state conditional proposals and concrete checks without changing the
requirements. Local algorithms and isolated tests can proceed within their
documented boundaries; affected production integration cannot claim compliance
until the decisions are resolved.

Exact provider signatures, builtin fixtures, Windows boot/namespace guarantees
and C++ object-lifetime mechanisms also require the stated implementation
checks. None authorizes changes to external repositories.

## Verification and scope

The final audit passed: 21 member designs, all 529 numbered requirement
identifiers represented, and all local links and anchors resolving across the
50 Markdown documents. The wording/filename audit found no disallowed source
references; no trailing whitespace was found. The coverage tables specify
acceptance work; identifier presence is not a substitute for technical review
or a passing implementation test.

The released YIDL generation route was exercised successfully in an isolated
environment; [YIDL_FEASIBILITY.md](../gyldan-python/dev-docs/YIDL_FEASIBILITY.md)
contains the complete reproduction and its limits. No database implementation
or cross-platform runtime suite was run during this documentation task.

Changes are documentation only. The user's two requirements edits were
preserved. No production source, build, dependency, workspace configuration or
external repository was changed; no commit was made.

## Separate follow-up findings

| Observation and evidence | Impact and suggested improvement | Blocks this deliverable? |
| --- | --- | --- |
| [Repository map](repo-map.md#what-the-shape-guarantees) says every structure uses only store, while its table correctly lists object-table's radix dependency. | Narrow that sentence to match the explicit graph; the designs already use the table's direction. | No; documentation inconsistency. |
| [Existing start order](open-decisions.md#what-can-start-now) says files/testing wait on nothing, while their requirements name base. | Clarify independently startable design work versus a required provider build contract. | No; documentation ambiguity. |
| Reclamation, query indexes and process-private relocation caches are explicitly deferred in member requirements. | Retained space and scan costs need later measurement; optimize only under separately authorized scope. | No; planned limitations, not newly demonstrated defects. |
