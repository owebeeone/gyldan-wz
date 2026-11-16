# Design review

Status: 16 November 2026. All 21 member designs have been reconciled with
the current requirements and the shared decisions below. Their acceptance
plans describe work to implement and verify; no database implementation or
runtime conformance result is claimed. Remaining integration questions are
explicit, with their owners and practical limits.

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
| [query](../gyldan-query/dev-docs/DESIGN.md) | What a condition means; index specs, plans and the zig-zag index search. |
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

The review compared each design with its current requirements, checked
responsibility and dependency boundaries, and reconciled provider/consumer
contracts. Independent follow-up checks covered core/catalogue and the
storage/query integration. Changes remain documentation only.

The shared decisions are recorded in
[DEPENDENCY_CONTRACTS.md](DEPENDENCY_CONTRACTS.md):

- Acknowledged commits survive recovery; journal success follows two ordered
  syncs, and an unproven recovery cut is refused.
- CRC-32C protects the specified content and records. Kind owners interpret
  their headers and verify their bodies.
- Copies preserve stored UUIDs. Root-journal stems name databases, and every
  open scans the directory's headers for file and handle membership.
- Header ancestry is a parent-handle UUID list: root empty, child singleton
  for alpha, multiple-parent handles deferred, cycles forbidden.
- Commit outcomes are looked up by handle and transaction identity. After
  commit I/O failure, existing C++ and Python objects stay readable but
  permanently stale; fresh opening never revives them.
- Healthy writable sessions exclude rebuild. New current reads/transactions
  cannot use rebuilding state before complete publication; already captured
  views and retained stale snapshots keep their separate read guarantees.
- Storage executes queries and supplies the metadata needed to construct
  actual concept instances without extra identification/schema reads.
  Canonical Python object identity and class-schema rules remain intact.
- Scans suffice for alpha. Query indexing is a near-term post-alpha priority,
  expected before production release, with exact release criteria still open.

Other corrected design assumptions include bigint's separate interchange and
storage byte orders, position/integer key identity, schema-generated CBOR,
first-request root naming, streaming journal records, prior durable marks,
publication-time sealing, oversize-allocation refusal, fixed mapping contracts,
borrowed locks and current error categories. Exact new API spellings remain
proposals where requirements leave them open.

## Integration gates and local decisions

The shared decision list is settled. The following are narrower contract
questions or implementation proofs; they do not authorize source, dependency
or infrastructure changes. Member requirements retain their own explicitly
open model/API choices, including history ordering, bootstrap numbering,
merge/schema policy and threads. Those are not silently decided by an example.

| Evidence / owners | Impact and next action | Completion limit |
| --- | --- | --- |
| MAP-21/25/26 and FILES-48 require asynchronous durable sealing and read-only data. | Complete the body sync, bounded seal write, seal sync and filesystem guard while retaining full segment-file length. Exact used-content extents still define CRC-32C input. | Required native mixed-I/O/protection/recovery proof remains. Tail truncation and its mapping-exclusion mechanism are deferred beyond the first build. |
| MAP-15/41 and STORE-13/GEN-22/23/29 distinguish mapping and first-use validation from subsequent access. | Handle opening maps its existing segments; later growth can require another open to attach a segment. Attachment and required first-use validation may propagate provider errors in both checking modes; Python translates the exception. Once admitted, access retains its cost bounds. No blanket body scan is added to opening. | Policy settled; direct pointer/store access, cleanup/retry, first-use integrity and Python exception conformance still need implementation tests. |
| GEN-30/32/34/37/95 define fixed configured capacity and ordinary retained-file reuse. | Refuse requests above the advertised usable allocation limit atomically; keep multi-segment transactions of supported allocations and deterministic replay. | Automatic larger segments and variable-size retained-file handling are deferred. Mixed-space bounded address resolution remains an implementation handshake. |
| STORE-18, BPT-34/50 and RADIX-5 leave specific representation/validation questions described in their designs. | Fix the ObjectType name domain; reconcile lazy long-key access with target validation; specify logical emptiness with retained radix nodes. | These specific contract claims need resolution; no runtime defect is asserted. |
| FILES-27 and MAP-83 cover creation followed by failed cleanup. | Report both failures and observed namespace/path/identity facts. Preserve uncertainty where inspection fails; retry revalidates existing entries rather than overwriting or assuming absence. | Policy settled; fault-injection proof remains for original failure plus cleanup or cleanup-sync failure. |
| ENG-112/28/21 and ENG-36 initial state. | Distinguish logical creation ordering from replayed storage ordinals, and prove initial empty-child state without inventing an own-journal commit. | Representation proofs remain; contradictions are not assumed inevitable. |
| PY-23/24/97 with current scalar reading metadata. | Account for cold non-query reference-class construction and a cache miss that needs both version and value. Rich query results do not automatically add a scalar batch API. | Exact scalar read-budget compliance still needs a supported route or explicit interface decision. |
| ENG-114, CORE-75/76 and Python `str`. | Verify a taut schema preserving native byte text and float bits, and define non-UTF-8 text conversion/code-point behavior at the Python boundary. | Codec/conversion integration requires proof; no lossy normalization is authorized. |
| PY-89, CORE-68 and PY-40 define ordinary rollback with prior record flushing. | No changes become published/committed; uncommitted journal records may remain and are never replayed as committed effects. Preserve ordinary edit discard separately from commit-I/O retained stale objects. | Wording settled; query-flush-then-rollback and rollback-error cleanup require verification. |
| Memory's current source/identity open questions and provider interfaces. | Complete file-free UUID/process-source injection and distinguish owner identity from repeated test UUID sequences. | Default factory and identity edge conformance remain conditional. |

## Verification and scope

The final documentation audit passed: 21 member designs, all 1,140 numbered
requirements represented, including explicit deferred dispositions, and local
links/anchors resolving across 51
documents. No duplicate requirement declarations, trailing whitespace or
disallowed source-context references were found. Provider/consumer checks
also corrected remaining journal-coordinate and query-object assumptions.
A focused review confirms agreement on the accepted seal/file-permission
sequence, initial handle mapping, later growth and exception propagation.
Automatic oversized segments and sealed-tail truncation are deferred beyond
the first build. [Deferred storage features](DEFERRED_STORAGE_FEATURES.md)
preserves their future design constraints without making them current gates.
Identifier coverage supports review; it does not prove an algorithm or replace
implementation testing. The integration gates above remain explicit.

The released YIDL generation route has its separate
[feasibility record](../gyldan-python/dev-docs/YIDL_FEASIBILITY.md), including
reproduction and limits. That exercise does not validate the new query result
contract or a complete database. No database or cross-platform runtime suite
was run during this documentation pass.

The user's requirement revisions were preserved, with later approved semantic
changes recorded in their owning requirements. No production source, build,
dependency, workspace configuration or external repository was changed; no
commit was made. Implementation agents read their own requirements/design and
only the relevant provider contract sections, following the small-context brief.
