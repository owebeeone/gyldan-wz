# Streaming atomic transactions larger than RAM

**Proposed design for GyldanDB Shared on `main`, next alpha. No backport.**
This is a design for evaluation under the [accepted design plan](BEYOND_MEMORY_TRANSACTIONS_DESIGN_PLAN.md).
The resource bounds and format below are proposals pending measurement. No new
journal encoding is in service.

## Decision

Use a private, disk-backed transaction workspace with a bounded page cache.
Append normal logical operations once. At prepare time, describe their resolved
effects in bounded metadata records and finish with one small commit. Read the
journal through validated ranges, using disk indexes for interleaving and
random access. Build a private generation. Publish exactly one change after
journal durability. Scratch accelerates the process and has no recovery authority.

The contract covers one Shared transaction on a handle, including a stream of
creates, updates, removals and store writes. It preserves the existing semantics
for schema validation, ordered maps, receipts, overlays and merge replay.
It creates no cross-handle transaction facility. In-memory providers remain
semantic oracles for small cases. A caller can feed individual records, use
returned identities immediately, and release each input. A caller that retains
its own entire graph still pays for it. Explicit full-result APIs must document
their materialization cost and have an incremental alternative for this path.

The motivating archive needs at least 510,030 encoded items for watch decisions
alone. Its 102,006 assignment bits need only 12,751 bytes before headers.
A bitmap helps but a single array of creations, a single map activation or a
full replay vector still scales with input. Raising the reader limit leaves all
three. Separate commits expose intermediate versions. A private catalog swap
can serve an isolated import but cannot implement ordinary edits on an existing
handle with pinned readers, ancestry and a single version increment.

## Where memory accumulates today

Paths are relative to the member's `include/gyldan/` directory. The source
baseline is the workspace lock at `0df2c17`.

| Owner and source | What survives a call | Replacement |
| --- | --- | --- |
| Engine `engine/transaction.h`, `model_view.h` | Operation vector, original assignments, immutable pending tries, creation chain and prepared effects | Append stream, paged versioned indexes and ordered cursors |
| Core `core/record_codec.h`, `schema/records.taut.py` in gyldan-core | Preflight, owned bytes, decoded tree and wire objects for one complete document | Bound every document before allocating and release its borrowed fields before advancing |
| Journal `journal/reader.h`, `writer.h` | Pending byte charges and retained record payloads across interleaved attempts | Charge disk and resident state separately, iterate indexed ranges |
| Shared `shared/native_replay.h` and Engine `engine/replay.h`, `database.h` | Decoded record vector, last-write and creation maps, effects and candidate vectors | Validated record references and repeatable ordered scans |
| Shared `shared/native_store.h` | Physical operation log and prefix replay when segment preparation retries | Capacity planning before physical apply, stable private allocation frontier |
| Engine `engine/database.h`, `unit_metadata.h` | Database-lifetime identity set, publication history, touched selectors and index catch-up lists | Exact disk membership and paged change lists, including after commit |

## One writer, bounded state

Keep the existing single-writer authority, lease, base snapshot and complete
ancestor coordinates from begin through outcome resolution or handoff to
recovery. A writer may block competing writers on that handle for the duration.
Do not hold the shared metadata mutex across input, external sorting or disk
waits. Pin reader generations under the lock, perform work outside it and
revalidate identity, frontier and lease before irreversible work. Keep the
existing parent/child lock order. No implicit rebase is allowed.

Use an append file of whole bounded operations with ordinal, kind and length.
Use an ordered, copy-on-write scratch tree for random access. Keys distinguish
instances, property plus key, stores, placement claims, schema links and
high-water counters. A slot contains the original observation, ownership and
latest ordinal with references to payloads. Store creation order separately.
Reusing the current key codecs maintains typed equality. No in-memory array of
page numbers, offsets or all distinct keys is required. Cache misses read one
page at a time. Split oversized index cells into bounded overflow pages.
Pinned pending views keep immutable root references. Reclaim pages only after
all referencing views retire. Cap resident handles and include their roots in
the budget. Scratch capacity accounts for retained versions.

For one API call, construct a prospective root and a rewindable call range.
Preflight the complete call, including counters, admission, scratch writes and
all validations, before exposing any of its changes. Reserve the resources
needed for a no-fail root swap. Stage the range under the current journal
attempt, then install the root. Keep the logical revision separate from the
physical operation ordinal. A clean refusal leaves the prior accepted
prefix usable. Failure after partial journal emission poisons the attempt,
following existing staging I/O rules. A truncated call can never commit.
Direct reads consult the pending root. Collection reads that currently use a
committed snapshot keep that scope. Bound multi-row calls via repeatable
scratch ranges rather than building a vector for the entire call.

At prepare, finish receipts and any required re-prepare before emitting final
metadata. Scan operations in ordinal order against the frozen latest-slot
index. Preserve original ownership, final schema, removal, store and
materialization semantics. Stage potentially equal local rewrites separately.
If no creation or other effective write survives, follow the existing no-change
rollback path. Otherwise include the equal rewrites in their existing live
apply order. Resolve decisions in a second bounded pass. Preserve replay's
authoritative creation order and operation numbers, independent of tree key
order. Use exact external indexes for last writes, uniqueness, references and
placement token consistency against both incoming and baseline collections.
Stream the baseline too. No validator may silently collect one entire hot map.

## Journal contract

Propose a successor to logical record encoding 5, provisionally **6**. Keep the
physical journal 1.0 framing, frame numbering, CRC checks, transaction ordinals,
abort rules and protected durable end. Verify that reuse against every consumer
before assigning a version. This changes the logical journal format even if
the physical bytes surrounding each frame keep their layout.

| Sequence within an attempt | Required contents and checks |
| --- | --- |
| Existing opening and operation records | Preserve the owning handle, base, source and transaction identities. Operations receive consecutive numbers beginning at one. Metadata never consumes an operation number. |
| Decision ranges | First operation, count and packed effective bits in increasing order, low bit first. No overlap, gaps, empty ranges or nonzero spare bits. Exactly one decision per operation. |
| Creation ranges | Consecutive creation ranks and IDs in authoritative order. Exactly the effective creates, each once. |
| Map activation stream | Ordered activation headers and counted binding-source and entry ranges per activation. Split a single large activation across records. Validate placement, canonical ordering, ownership and totals across boundaries. |
| Single physical commit | Small versioned body with attempt identity, change and predecessor, record counts by kind and aggregate operation, creation, activation and nested entry totals. Match the enclosing attempt, opening record and physical chunk count. No unbounded directory or list. |

Use the same grammar for small writes with short ranges. Empty sections have
zero totals and no ranges. Lifecycle records retain their special rules and
cannot carry ordinary effects. A no-change attempt cannot manufacture a
numbered commit. Validate every type, count, sum, ordinal, encoded length and
remaining input before allocation. Preserve canonical checks and reject
unknown or out-of-phase metadata. Check missing, duplicate and misplaced data
even when the physical checksum is sound. Preserve existing non-adversarial
damage detection. This format makes no authentication guarantee.

Retain the 500,000-item, 16 MiB document, 8 MiB string and depth-32 defaults
for individual logical documents. Use smaller metadata pages that satisfy
**all** budgets including envelopes. Validate bounded descriptor fields
individually. A large caller-supplied value, schema descriptor or ancestry
graph that already exceeds a single-record limit remains outside the supported
envelope. The 64 MiB physical payload ceiling still includes chunk overhead.
No journal file rotation or fragmentation of an individual operation is assumed.
Use checked 64-bit logical totals and enforce the tighter physical ordinal,
offset and storage limits first. In particular reserve room for the terminal
chunk before exhausting the 32-bit chunk ordinal.

Journal admission must keep JRN-72. Keep the existing concurrent-attempt
ceiling and define a finite format-wide aggregate charge ceiling for the new
encoding based on representable offsets and counts. For review, select a
ceiling of 2^63 − 1 charged bytes per journal subject to a lower representable
platform limit agreed across supported builds. Use checked accounting for
every pending record including the 64-byte charge, unfinished attempts and
metadata. The old 2 GiB default cannot remain a hard total for this path.
Use a separately bounded resident pool and an explicit local staging quota.
Readers admit the format-wide range by default. Writers may tighten admission
but may never create a dependency on a larger reader override. A deliberately
tighter reader reports a resource refusal, never damage. Do not release
journal charges merely because payloads left RAM. Release on terminal records
or proven tail disposition. Account for abandoned attempts on reopen. Keep
explicit smaller limits binding, including on discard scans. Update
the Python and CLI contracts together. A new writer must include outstanding
on-disk unfinished charges in the shared allowance before admitting a call.

## Replay without retaining a transaction

Select a validation boundary for each source before either pass. A directly
selected journal requires its full captured span and protected-end checks.
For a historical dependency, validate only through the complete commit that
satisfies the required version, including any earlier interleaved records
needed to prove that prefix. Capture the physical identity and available end
once. Extend a dependency cut only when another dependency requires it,
within that capture, reusing the verified prefix and resume state. If the
required cut cannot be established, refuse. Never validate or repair an
unrelated later tail as a condition of using a sound historical prefix.
If the dependency is also selected directly, the full obligation wins.

Use a stable journal prefix and two passes. In the first, validate framing and
write a private index of **ranges**, keyed by journal identity, begin position,
attempt ID and chunk ordinal. The begin position distinguishes reuse after an
attempt ends. For attempts interleaved across a checkpoint, start at the
journal's proven resume boundary, preserve the cutoff and prior-attempt rules,
and emit only eligible commits after the cutoff. Record offsets, never borrowed
views into recycled buffers. Cap the page cache for active assemblies, outcomes,
dependency frontiers and range indexes. Check pending charges in payload,
discard and damaged-tail lookahead modes. Apply the existing JRN-24 and JRN-46
damage rules before any repair. A resource error proves nothing about a tail.

In the second pass, traverse committed attempts in required causal order.
Resolve dependencies from paged descriptors, keeping a resume cursor and a
bounded header per active scheduler slot. Spill queued descriptors. Never pin
the next full change for each blocked journal or rescan all preceding changes
when a dependency becomes ready. Preserve missing-dependency refusal and
lifecycle ordering, including Shared structural publications with zero model
records. Those retain a distinct discriminator and never enter the ordinary
operation grammar. Generic Journal permits attempt ID reuse after completion
and reports the latest observation within the scanned span.

Shared outcome lookup (SHR-99) queries the same physical database and owning
handle at a captured end. Inspect all matching commit evidence with bounded
state, without writing, replaying, retrying or assembling unrelated payloads.
Two matching commits mean `journal_invalid`. A single validated commit with
latest status committed yields its change number, absent for unnumbered
lifecycle events. A later abort or unfinished reuse contradicts that commit
and gives unknown. Only a trusted clean full scan with an explicit abort and
no matching commit proves noncommit. Absent or insufficient evidence stays
unknown. Propagate damage, invalid evidence and resource refusals distinctly.
Never substitute matching UUIDs in a copied catalog.

Pin the source incarnation and immutable byte range for both passes. Verify
frame identity, integrity, offsets and ordinals on reread. If identity or
coverage changes, abandon the private candidate and re-establish a safe
prefix. Re-read bounded records into private indexes. Match decisions to
operations, validate the exact creation set, last-write eligibility, reference
and placement constraints, then traverse creations by recorded rank and writes
by replay order. Reuse the current semantic validators through bounded point
and prefix lookups, including prospective merge state where a referenced
concept can appear later. Never infer historical decisions from current
application logic. Validation may build private state but cannot publish a
partial prefix of the transaction.

This replaces whole-change handoffs in `native_replay.h`, `native_replay_plan.h`,
`structural_publication.h`, `outcome.h`, `native_open.h` and the Engine import
candidate. The same cursor contract covers catch-up, full rebuild, checkpoint
verification, targeted repair and conversion. Keep bounded header/slot open
separate from potentially long preparation and iteration. Under SHR-56 a
read-only open reads inventory headers only, never journal records, and serves
the last published view even if durability leads publication. Explicit later
outcome lookup may read records. Only writable recovery can repair the catalog.

## Private storage and the cost of crossing segments

Today `NativeStore::restore` re-invokes the saved physical operations when
Mapped reports missing preparation. Replaying prefixes of length 1, 2, ...,
S at S similar rollovers is quadratic. Merely spilling that vector moves
the repeated work to disk.

Choose a deterministic capacity pass before final physical apply. Run the
same allocator and store operations on a private scratch-backed shadow of the
pinned starting checkpoint. Use the same tree layout, typed intern ordering,
address arithmetic, sealing boundaries and final metadata allocations. Supply
virtual next segments there, recording extents, assigned IDs and checkpoints
in paged scratch. Prepare the exact missing fixed-size files ahead of final
apply under MAP-20. Retain existing files according to reuse rules. Verify
authority and the unchanged starting publication before replaying the physical
stream once on the real private candidate. Compare intern identities, extents
and final checkpoint against the trace. A mismatch aborts before the durability
hook. Do not retry an ever longer prefix or fall back to a larger segment.
Measure this extra pass against a bounded, advance-prepared segment window.
Adopt the window only with a proof that even finalization cannot run out of
prepared capacity or change layout.

Apply identical canonical physical ordering on live write and rebuild for the
new layout. Fix packing by format and layout parameters, independent of the
memory budget, spill point and reader scheduling. Keep the logical effect
order distinct from physical packing. Cover the fresh scalar optimization,
equal writes and merged creations with byte comparisons. Page activation
entries in derived storage too. Today `engine/model_layout.h` encodes an
activation as one row. A larger activation must not become one oversized
derived allocation. Block creation and touch histories by encoded bytes, with
paged indexes for uniqueness. Preserve deterministic generation and used-end
checks, existing seal ordering and exact repair of an existing incarnation.
If the layout changes, rebuild a new incarnation from journals under exclusive
authority. Never splice incompatible extents into an old sealed generation.

The default 4 MiB segments use 16-bit numbers with zero reserved. At most
65,535 numbered segments per such space provide just under 256 GiB gross
at that setting, before headers, prior data and index expansion. A larger
supported configured size changes that bound. A single allocation still has
to fit usable space. Check remaining numbers, usable bytes and file offsets
before publication. Page extent and certificate data and bound open mappings,
dirty ranges and file handles. Evict only after all borrowed addresses are
released. Replace long-lived raw address dependencies with scoped pins and
stable coordinates. Exact repair compares windows, releasing each pin before
advancing. A sealed mapping never becomes writable again.

## Publication and lifetime

| State | Permitted transition and recovery |
| --- | --- |
| Staging | No new visible change. Reject a bad call before admission. Abort or ignore proven unfinished work under existing tail rules. |
| Finalizing | Freeze the operation stream. Build and validate private storage, final metadata ranges and observer descriptors. Reserve all publication resources. An error after the first final-only range ends this attempt. Never append another logical call to a partial metadata stream. |
| Durability pending | Invoke the single journal commit hook once. On commit I/O failure or unknown outcome, enter the stale state below. Preserve definite failure versus uncertainty. For unknown, report both handle and attempt IDs and resolve against authoritative evidence before retrying. |
| Durable, unpublished | The commit cannot be cancelled or rolled back. Finish publication once or mark the session stale and require recovery. A disk-full recovery reports the resource and resumes from a verified boundary after space is restored. |
| Published | Install one coherent version. Old readers keep their pinned version. Notification, cleanup or client disconnect cannot retract the commit. Recovery recognizes an already installed attempt and never applies it twice. |

Keep physical reader capture, visibility preparation and all fallible index
reservations before the hook. The visibility switch itself must be allocation
free. Preserve the current order of journal durability, mapped publication
and Engine installation. If any observer could otherwise serve stale current
state after a failed handoff, refuse new current reads until reconciliation.
An acknowledged commit remains recoverable. A missing or bad frame inside
the required protected prefix is damage. Apply the historical cuts above.
Preserve untrusted-boundary refusal,
and never classify an uncertain commit as aborted because scratch is missing.

**Stale ownership (CORE-143, SHR-100).** Before entering commit I/O, reserve
read ownership of the pinned base and immutable pending roots, including
their scratch backing. On definite commit I/O failure as well as an unknown
outcome, keep that ownership for existing stale objects and views. Preserve
uncached pending creations, removals, properties, collections, references and
schema over the captured base. Never depend on reusable candidate segments.
Keep other captures fixed. After failure cleanup and writable lease duties,
release writer and shared database-open locks. Retain only read ownership.
Fresh recovery may reuse storage without revoking stale reads. Refuse new
handles, fixed views, in-place reopen, transactions and mutations on the old
session with `stale_after_io_failure`. Do not rebind on fresh open. Preserve
explicit close and fork rules. These live pins are never crash-recovery inputs.

**Staging distinction (CORE-149).** A proven noncommitting staging append
failure restores the entire start view and invalidates tentative creations,
including cached bindings. Latch the failure through the transaction end
call. Preserve previously captured immutable views. A fresh attempt after
that end may reuse the session with a replacement writer. A known non-I/O
refusal follows ordinary rollback rules. Classify by actual failure phase,
including staging during receipt finalization.

Use immutable history roots and counts in each publication. Stream history
blocks through bounded cursors for exact consumers. For the optional read
index, check a conservative byte and mark estimate **before** loading lists.
If the range exceeds budget, restart at the requested change using the existing
`read_index.h` restart semantics. No partial marks survive. Page or bypass
oversized cached query results. Preserve exact change delivery through bounded
version-pinned cursors with backpressure. A slow consumer cannot pin unbounded
RAM. Limit retained generations through explicit admission or a documented
resynchronization outcome where the API permits it. Do not coalesce promised
events or reclassify a committed change as failed.

Move session-lifetime UUID membership (`State::drawn`) to an exact indexed
set with a bounded cache. Preserve the existing treatment of abandoned draws,
recovered identities and new attempts. Release per-attempt stores only when
their last allowed view retires. For Python, replace the strong
`Transaction.created` list in `gyldan-python/src/gyldan/objects.py` with
an attempt-state reference held by surviving wrappers. Check it on every
access, including cached values. Preserve invalidation on definite rollback,
stale reads on either commit I/O failure or unknown outcome and the
closed/forked guard precedence.
Bound typed batching and identity caches. Test discarded wrappers and retained
wrappers separately. Include a key-only ingestion path and a paged lookup for
importers that need cross-record references.

## Resource contract

Budget the process as a whole. For a supported memory cap M, reserve baseline
runtime B, fixed progress reserve R, per-active-worker bounded decode and I/O
windows W, and one shared cache pool C. Admit K workers only if
`B + R + K × W + C <= M`. Charge nested calls and parallel tasks before they
start, including Python, index traversal, sort runs, mapping pins and queued
notifications. Bound frame buffers by processing frame bytes in windows and
expose records only after validating the enclosing frame. Size W for the worst
legal record, including decode expansion and temporary copies. Derive that
maximum from schema and decoder allocation counts or use a bounded direct
decoder. An observed average is insufficient. Reserve at least one recovery
worker at the minimum supported budget. Refuse infeasible configurations
before accepting work. Each process has its own cap. A deployment sharing a
machine must provision their sum and filesystem cache headroom.

Include MAP-18 address-table storage in B for the process lifetime. On 64-bit
builds reserve budget for up to 8,192 permanent 64 KiB leaves per table
(512 MiB) plus owner nodes and the top array. Count this allowance once per
table across workers. This is a conservative admission charge, independent of
how many pages are currently mapped. Unmapping returns no leaf credit.

Use a fixed fan-in for external merges. With N operations, F frames and U
distinct slots, the target is linear sequential journal traffic plus paged
lookup work of order N log(U + 1) and F log(F + 1) for interleaving, plus
the actual work of affected indexes, validation and storage. Range scans
and validation joins need their own cardinality measurements. Bound lookup
paths by stored cursors rather than pinning a root-to-leaf path of arbitrary
depth. The capacity pass adds one shadow apply. The writer lock spans staging
through completion. Report duration and contention, including cancellation
latency between bounded units. Do not claim constant commit time.

| Volume | Peak additional space to budget |
| --- | --- |
| Journal | Encoded operations, metadata, frame overhead, terminal and recovery headroom, retained unfinished attempts |
| Scratch | Staged input, versioned index pages, range directory and validation runs, including simultaneous merge inputs and outputs and shadow allocation pages |
| Derived storage | New fixed-size segments, private replacement and seal work alongside retained generations and pinned reader files |
| Upgrade destination | New journals and optional rebuilt segments while retaining the source and converter scratch |

Account for simultaneous peaks on the same physical volume. Reserve where
supported, track actual writable allocation rather than sparse length, and
check short writes, failed flushes and out-of-space on every volume. Leave
cleanup headroom. Use owner-private scratch with unique attempt and process
identity, exclusive creation and live leases. Reject link substitution and
cross-catalog reuse. Never unlink another live attempt or trust leftover
pages on restart. Reclaim only proven orphaned scratch. Crash cleanup is
idempotent. Mechanical deletion is not a secure erase guarantee.

## Compatibility and proof obligations

The alpha target updates APIs, callers, tests, documentation and derived
layout together. Keep ordinary open current-only. A recognized older encoding
must return upgrade-required before mutation and identify the separate tool.
Unknown versions, damage and resource exhaustion have distinct outcomes.
For every shipped journal format, including old alpha and major lines, test
the complete conversion chain to the new encoding. Ship conversion and user
documentation with the change under the [journal policy](../AGENTS.md) and
[upgrade design](JOURNAL_FORMAT_UPGRADE_DESIGN.md).

The converter writes a new catalog without changing the source. Read the old
representation through version-specific bounded parsers, including for a
single legacy decision array. Preserve source provenance, decisions, ranks,
receipts and ancestry. Use paged rank and history indexes plus source
locations instead of holding old and new catalogs in memory. Replace the
whole-history collections in `gyldan-shared-py/native/journal_upgrade.cpp`
and the fixed encoding selection and eager verification tuple in
`gyldan-shared-py/src/gyldan_shared/journal_upgrade.py`. Verify incrementally
before destination publication. An interruption must leave an unpublished
destination distinguishable from a complete catalog. Normal recovery builds
fresh segments from the converted journals. Test a second clean restart.

### Evidence required before accepting the implementation

These are proposed tests. No beyond-RAM result is claimed.

| Experiment | Failure criterion |
| --- | --- |
| Generate small changes with old and proposed semantics, including no-ops, revived equal writes, receipts, late schema changes, repeated assignments, merges, map activation and transaction abort | Any difference in ordered history, references, query/index results, receipt outcome or visible change count |
| Run ATB's 1,024 × 128 synthetic case and an authorized isolated archive import, reopen and repeat | A decoder-limit refusal for aggregate decisions, partial import or mismatching repeat |
| With swap disabled or charged, stream 1×, 4× and 16× the process cap, including input larger than physical RAM and 2 GiB. Use the same concurrency and cap. Repeat with a smaller supported recovery cap | An input-sized resident structure, cap breach, growth hidden in mapped pages, or dependence on writer scratch or elevated decode settings |
| Force frequent segment changes with a small valid layout. Compare repeated hot-key edits, ordered maps and distinct creates. Check shadow and actual extents, cumulative repeated bytes, flushes, handles and first read after commit | Prefix replay per rollover, pin leaks, nondeterministic intern IDs or seals, or a deferred memory spike |
| Interrupt each frame boundary, data sync, durable-end write and sync, publication, observer handoff, repair and conversion. Inject disk-full and short writes independently. Discard all scratch after process death | A visible partial change, an uncertain result reported as rollback, an acknowledged commit lost, a duplicate after restart, or recovery modifying a damaged source |
| Interleave attempts, abandon and reuse IDs where permitted, corrupt counts, reorder or omit ranges, corrupt a protected prefix, and block a parent dependency | Missing or double-charged ranges, silent skip, premature publication, an unbounded blocked queue or lost refusal diagnostics |
| Resolve commit then abort under the same ID, two commits, and an absent ID | Anything other than unknown, `journal_invalid`, and unknown respectively |
| Parent requires child change one. Lose protected change two, then request two or select the child directly. Separately damage change one. | Failure to read the intact historical prefix, repair of the unrelated tail, or acceptance of any required damaged span |
| Inject definite commit append failure and uncertain sync separately. Recover and allocate in a fresh session while old objects read uncached pending values. Contrast a proven staging failure. | Blocked recovery, revoked stale reads, stale writes, or tentative values surviving staging rollback |
| Register and evict mappings in distinct 32 GiB address windows, then recover in the same process under the fixed cap | Leaf storage credited back on eviction, double-counted on reuse, or cap exceeded |
| Hold old snapshots, a slow subscriber and a competing writer. Retain some Python wrappers and discard others. Repeat commit, abort and uncertain-outcome cases | Stale current reads, invalid historical data, retained discarded wrappers or missing required notifications |

Measure peak private and resident memory, pinned and dirty mapped bytes,
cache and swap charges, scratch by volume, file handles, time under writer
authority, throughput, small-write latency and full rebuild time. Stream the
oracle independently so it cannot mask resource use. Record Windows, Linux
and constrained Raspberry Pi results with filesystem and storage details.
Include an exact repair run and a fresh-process journal-only rebuild.
Test the coalescing Python change path separately. It may advance to the
newest permitted version, but `gyldan-core-py/src/gyldan_core/graph.py`
must intersect dependencies incrementally or conservatively invalidate
instead of building a union of every intervening selector.

### Decisions still requiring evidence

The deterministic shadow pass is the conservative choice until a cheaper
advance-preparation scheme proves the same invariants. Measure its scratch
cost and verify feasibility against actual mapped allocation and seal rules.
Resolve minimum supported budgets, cache partitions, cross-platform counter
limits, permitted small-write overhead and disk amplification before freezing
the format or interfaces. Require measurements for the largest legal single
document and maximum pinned baseline. If either cannot fit its reservation,
revise the representation or narrow the documented envelope before release.
