# Designing transactions larger than available memory

**Draft design plan · GyldanDB Shared · main · next alpha · no backport proposed**

## Decision to make

How can a caller write one transaction whose encoded operations exceed physical
RAM, commit it as one change, and recover it on a machine with the same or a
smaller supported memory budget? The caller can supply records incrementally.
Enough storage must exist for the journal, derived state and temporary work.
Recovery must succeed without the writer's scratch files or private settings.

The design review should select a resource model, a representation for large
commits and a recovery protocol. The alternatives below are proposals. No
encoding, API, numeric budget or implementation schedule is approved here.

### Why this matters

The ATB campaign import on Windows exposed a limit in 0.1.0rc2. The importer
checks keys and references across tables and rejects the whole batch on a
conflict. Its largest archive contains 17,001 watch records with six assignments
each. Those 102,006 decisions require at least 510,030 CBOR items in the commit
document. The default reader permits 500,000. A control with 17,001 single-field
records succeeded. A disposable reproduction with 1,024 rows of 128 short
fields failed at commit and reopened empty. These are observations for those
shapes, not universal row counts.

Use this case to check the original failure. It is too small to demonstrate
bounded memory. The decisive workload must also exceed RAM and the existing
pending journal allowance. Include both many tiny edits and large aggregate
payloads, with each individual operation within supported bounds.

## Boundaries to preserve or reconsider

| Boundary today | Consequence for the design |
| --- | --- |
| A derived segment defaults to 4 MiB. One allocation must fit the usable space in a segment. | A transaction already crosses segments. Exercise rollover and sealing during one change. A single oversized allocation is a separate problem. |
| Core defaults per document are 500,000 CBOR items, 16 MiB of encoded data, 8 MiB per string and depth 32. | Keep defensive checks before allocation. Shared refuses a new write that a default reader would reject. A recovery override cannot authorize a larger write. |
| A journal frame carries up to 64 MiB of payload including chunk metadata. A record or commit body must fit with its envelope. | Many record frames can belong to one transaction. The final commit body currently occupies one frame. File rotation is a separate question. |
| The journal defaults to 2 GiB of pending record charges across unfinished transactions, including 64 bytes per record, and one million pending transactions. | Distinguish resident memory from total staged bytes and concurrent attempts. A larger frame or a packed decision list alone leaves this admission limit intact. |
| Writer, replay and publication retain collections proportional to the change. | Count simultaneous live representations, including retained snapshots and host-language objects. A streaming parser only bounds one of them. |

Scope the guarantee to durable Shared transactions. Specify the behavior of
Memory and Python reference providers on small equivalent workloads. Keep
single-value limits, durable counter widths, filesystem limits and explicit
quotas visible. Exclude unbounded caller-owned lists and arbitrary-sized
individual values from the guarantee. Document an incremental caller path so
an application need not build the entire input or retain every generated ID.

## Questions the design must resolve

### 1. What memory and disk does one admitted change require?

Define a supported minimum working set and a configurable resident budget.
Account separately for fixed process overhead, bounded record decoding,
scratch index pages, sort buffers, mapped pages, pinned reader state, Python
wrappers and concurrent work. For each owner, identify what can be evicted,
what pins it, and what happens when the next reservation fails. Specify the
aggregate bound for a process and for concurrent writers on separate handles.
Holding a reference to every spilled page or offset still grows with input.

Require a peak-space estimate **per volume and per phase**. Include the
existing catalog, journal growth including abandoned attempts, private derived
segments, old generations pinned by readers, index sort runs, scratch copies
and any simultaneous recovery or conversion destination. Distinguish physical
allocation from sparse file length. Explain which peaks overlap. A free-space
check can guide admission but cannot guarantee later writes or flushes.
Specify reservations or incremental accounting, quotas, cleanup headroom and
the result of a disk-full error at each durability boundary.

### 2. Which state must remain queryable during the write?

Trace a repeated write, a create followed by a reference, a superseded value,
an invalid final reference and a late conflict. Preserve existing read scopes,
schema checks, operation order, generated identities, receipts and the base
version including handle ancestry. Compare an ordered operation log plus a
disk-backed lookup index with externally sorted runs plus a bounded recent
write cache. Determine which queries must be random access before commit and
which checks can wait for an ordered pass. Include rollback and cancellation.

Explain how long writer authority is held, whether readers keep their existing
snapshots, and how preparation outside a lock would revalidate its base.
Account for sorting and index work when nearly every operation targets a
different property and when millions target one property.

### 3. What is the smallest sufficient durable description?

Compare these designs against the same atomicity and resource requirements.

| Candidate | Decision criterion |
| --- | --- |
| Compact one commit body using consecutive operation numbers and a decision bitmap | Useful baseline for ordinary commits. Creation order, map activations and the bitmap itself still grow. Identify its crossover and remaining caps. |
| Ordered bounded metadata records followed by a small final commit | Leading candidate. Define how operation ranges, effective decisions, ordered creations, activations and version coordinates are bound to one attempt. Bound the final marker independently of chunk count. |
| Reconstruct decisions from the operation stream | Accept only with evidence that replay reproduces every historical decision without rerunning mutable application logic or changing merge and creation order. |

Decide whether the existing physical journal framing suffices. Specify how a
reader distinguishes metadata from operations, validates completeness across
interleaved attempts, and detects missing, duplicate, reordered or mismatched
pieces. Identify which existing ordinal, count and checksum checks suffice.
State the maximum supported counts, overflow behavior and whether a transaction
may ever cross a journal file boundary. Do not assume rotation exists.

### 4. How does recovery stay bounded and authoritative?

Compare two passes over a stable journal prefix with a single scan that
spools private work to disk. A two-pass reader needs bounded lookup state for
interleaved transactions and a stable view of the bytes it will reread.
Spooling needs a disk budget, private access and restart cleanup. For each,
show how to validate references, last-write decisions, unique creations and
authoritative creation order without recreating a full in-memory graph.

Trace the same transaction through normal commit, writable reopen, catch-up,
full rebuild, sealed-segment repair, outcome lookup and journal conversion.
Identify which paths can skip payloads and which must validate or replay them.
Read-only open must preserve its no-mutation contract. Scratch is disposable,
must never become the only copy of a committed fact, and needs ownership and
lease rules that prevent one process from deleting another's live work.

### 5. What can an observer see after each failure?

| Boundary | Required observation |
| --- | --- |
| Before a valid durable commit, including rollback or a torn unfinished tail | No partial change is visible. Resolve incomplete attempts under the journal's existing tail rules. |
| Commit write or sync returns an uncertain result | Preserve the transaction identity and unknown outcome. Resolve through the journal before retrying. |
| Durable marker exists but derived publication failed or the process died | Recover one complete change from the journal alone. If disk is exhausted, report the resource failure and allow recovery after space is restored. |
| A required piece of a committed change is damaged | Diagnose corruption. Never silently downgrade a committed change to an aborted import. |
| Publication succeeds, then notification or cleanup fails | Preserve the committed outcome. Readers see a coherent version. Cleanup is safe to repeat. |

Describe how the publication's created IDs and touched properties, historical
queries, indexes and subscriber invalidations remain bounded. A consumer
requesting the complete change needs a bounded traversal or an explicit
materialization contract. Preserve one logical change and consistent old views
across all internal processing boundaries.

## Evidence required for a design decision

- **Memory proof.** Give a bound for each phase as a function of the budget,
  largest permitted item, concurrency and retained views. Identify every
  input-sized structure and its backing store. Show scratch and I/O growth
  separately, including the number of passes and worst-case lock duration.
- **Scale experiment.** Stream deterministic input from a generator. Run with
  a hard memory cap and controlled swap, then grow encoded input through 1, 4
  and 16 times that cap, including a case larger than physical RAM and 2 GiB.
  Hold cache settings fixed. Record peak private memory, resident mapped pages,
  system cache pressure, scratch and journal high-water marks, elapsed time and
  bytes reread. Repeat recovery in a fresh constrained process with only the
  authoritative catalog and journals. Reject a design that relies on paging
  an input-sized heap or a larger recovery machine.
- **Correctness oracle.** Compare small runs with existing behavior. For large
  runs use a streaming independent check of values, links, ordering, history,
  indexes, version count and transaction outcome. Include the synthetic ATB
  case, archive reopen and repeat import. Keep campaign data out of fixtures.
- **Failure matrix.** Inject interruptions at metadata boundaries, segment
  rollover, sync, publication and cleanup. Exhaust scratch, journal and derived
  volumes separately. Include missing scratch, constrained recovery, competing
  writers, a pinned reader and a slow subscriber. Check the table above after
  each restart and again after a second restart.
- **Trade-offs.** Compare small-transaction latency and throughput with the
  current path. Agree on acceptable regression, memory headroom and disk
  amplification before selecting a design. Record Windows and Linux results
  and a constrained Raspberry Pi case with its actual filesystem and RAM.

## Compatibility and review outcome

Classify physical framing, logical record encoding and derived segment layout
separately. Any journal format change requires a tested conversion path from
every shipped format, including alpha and earlier major lines. Normal open of
a recognized older format reports upgrade required and names the separate
tool. The tool writes a new catalog, preserves the source and history, and
ships with user documentation in the same release. Normal recovery rebuilds
segments from the converted journals. Include the converter's resource bounds
and interruption behavior in the decision. Update alpha APIs, callers,
derived formats, tests and documentation together.

The review should produce a chosen representation with rejected alternatives,
a resource budget by phase, a transaction and recovery state diagram, a
compatibility matrix and measured evidence against the acceptance cases.
Keep unresolved limits explicit. A larger decoder allowance or a successful
campaign import alone cannot establish the beyond-memory guarantee.

## Source map

Paths below are relative to a materialized GWZ workspace.

| Responsibility | Where to inspect |
| --- | --- |
| Decode preflight and ownership | `gyldan-core/include/gyldan/core/record_codec.h`, `gyldan-core/dev-docs/RECORD_ENCODING.md` |
| Framing and pending accounting | `gyldan-journal/dev-docs/DESIGN.md`, `gyldan-journal/include/gyldan/journal/reader.h`, `gyldan-journal/include/gyldan/journal/writer.h` |
| Pending operations, publication and replay validation | `gyldan-engine/include/gyldan/engine/transaction.h`, `gyldan-engine/include/gyldan/engine/database.h`, `gyldan-engine/include/gyldan/engine/replay.h` |
| Admission and retained recovery documents | `gyldan-shared/include/gyldan/shared/journal_adapter.h`, `gyldan-shared/include/gyldan/shared/native_replay.h` |
| Segment capacity and rollover | `gyldan-generations/include/gyldan/generations/types.h`, `gyldan-shared/tests/native_store_test.cpp` |
| Related design decisions | [Bulk writes](BulkWriteOptimization-Plan.md), [Journal upgrades](JOURNAL_FORMAT_UPGRADE_DESIGN.md), [Release policy](../AGENTS.md) |
