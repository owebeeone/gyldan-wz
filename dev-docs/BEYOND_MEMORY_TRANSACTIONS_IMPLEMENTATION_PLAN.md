# Implementing atomic transactions larger than RAM

Target `main`, next alpha, no backport. This plan executes the
[streaming design](BEYOND_MEMORY_TRANSACTIONS_DESIGN.md) under its
[review decision](BEYOND_MEMORY_TRANSACTIONS_DESIGN-Verdict.md).
The design's invariants and experiment table apply in full. Format numbers,
minimum memory and overhead thresholds are provisional. The first milestone
is a measurement. A successful plan review establishes no runtime result.

One Shared transaction on one handle must accept incremental bounded inputs
larger in aggregate than RAM, with sufficient storage and representable
counts, produce one atomic change if effective, and recover from journals
alone. Keep existing single-record limits. Preserve the no-change path.
ATB's decision overflow is the regression case. Raising decoder defaults,
compressing only decisions or committing visible batches misses the target.

## Delivery order

After dual approval, commit the decision and publish the pinned workspace
and member dependencies. Verify remote reachability before starting phase 0.
Use disposable catalogs. Keep the current production path and format intact
through evaluation. Exercise candidate code through isolated test entry
points. Each phase records revisions, commands, fixtures, measurements,
failures and disposition in dev-docs. Failures block dependent work until
fixed or the affected design decision is revised and reviewed.

### 0. Establish a reproducible baseline

Start with a streaming generator in Shared Python and a separate supervisor.
Record build identity, filesystem, segment configuration, seed and actual
accepted operations separately from attempted input. Compare small successful
commits, aborts and the 1,024 by 128 short-property RC2 failure. Reopen each
catalog and check the old or new version and values. Include first uncached
read. Compare hot rewrites, distinct creates and one growing ordered map.
Use the current pinned build for comparisons and label release-wheel controls
separately. Preserve refusal diagnostics even when a limit prevents scaling.

Add native counters in Shared NativeStore and Mapped for restore calls,
repeated operations and bytes, segments, dirty and pinned bytes, address
leaves, handles and flushes. Force valid small segments and double workload
at fixed layout. Separate logical growth from repeated physical prefixes.
Measure baseline commit latency, writer wait, recovery and first read.
Validate cap enforcement with an over-budget child and validate the crash
harness on a small known change. A killed worker is a failed test unless the
harness deliberately killed it at the requested boundary.

Exit with an executable small semantic oracle and reproducible resource and
rollover traces. Record baseline scaling failures as such. Use these results
to set explicit acceptable small-write and disk amplification thresholds
before comparing candidates. No hardware-specific ratio is a requirement.

### 1. Provide bounded storage and admission

Shared owns process admission and private scratch lifetime. Give Engine and
Journal narrow page, range and cursor interfaces independent of Shared.
Implement checked counters, fixed fan-in runs, paged exact lookup with overflow
cells, copy-on-write roots and scoped pins. Test with deliberately tiny caches,
deep trees, retained versions and injected allocation, read and flush failures.
Reject link substitution, stale leases and cross-catalog reuse. Reclaim only
proven orphans, repeatedly and safely alongside a live writer.

Account for baseline, progress reserve, worker windows and shared cache under
`B + R + K × W + C <= M`. Include Python, nested operations, queues, sort
buffers, bounded frame reads and the maximum pinned baseline. Derive the
worst legal decode expansion or implement a bounded decoder. Exercise limits
and one over each limit. Charge permanent MAP-18 leaf capacity once per table
(512 MiB on the design's 64-bit layout plus overhead). Cross distinct 32 GiB
windows, evict, reuse and recover in process without refund or double charge.
Reserve recovery progress at minimum admission. Reject inadequate budgets
before work. Measure actual allocated peaks and cleanup headroom per physical
volume with simultaneous scratch, journals, retained and replacement segments
and conversion outputs. Exercise shared and separate volumes.

Exit when accounting balances across errors and concurrency, no pinned
address outlives ownership, and worst-case reservations fit a documented
candidate envelope. Revisit layout if constrained hosts cannot qualify.

### 2. Prove deterministic physical application

After 1, Shared NativeStore, Engine model layout and Mapped run a shadow
allocator on a pinned checkpoint. Trace IDs, extents, intern order, seals and
final metadata in pages. Prepare exact missing segments before real apply
under MAP-20. Revalidate lease and starting publication. Apply once privately,
compare the trace before commit I/O and refuse mismatch. Page activation
rows, touch and creation history, certificates and extent directories.
Test fresh scalars, merged creations, equal rewrites and finalization crossing
a segment. Exhaust allocation size, segment numbers and offsets independently.

Repeat phase 0 with smaller recovery caches and different spill schedules.
Require byte-exact sealed repair, unchanged used ends and intern identities,
bounded mappings and zero rollover-induced prefix retries. Compare a prepared
window only if it can cover finalization deterministically. Stop on divergence
or unacceptable amplification. Rebuild incompatible layouts in a fresh
incarnation under exclusive authority.

### 3. Stream live semantics

After 1 this can run alongside 2 using a test sink. Replace Engine transaction
vectors and pending tries with ordered append ranges and indexed original
and latest observations. Preserve revision versus ordinal, creation rank,
schema links and placement claims. Stream baseline collections and multi-row
calls. Preflight a whole call, stage it, then swap its reserved root. Compare
pending point reads and committed collection scope with the current oracle.
Keep immutable captured roots. Freeze after receipts and re-prepare, resolve
effects in bounded passes and retain equal rewrites when another effect wins.

Gate on differential transaction, merge and replay tests including hot keys,
late references, removals, stores, final schema, invalid last row, no-op,
abort and receipts. Verify an admission refusal preserves the accepted prefix.
Partial staging must poison the attempt, restore the start view, invalidate
tentative objects, latch through end and permit a fresh writer afterwards.
Integrate actual journal failures and binding guards in 5.

### 4. Stream journal records and recover validated ranges

After 1, Core and Journal can develop candidate codecs and a scanner in
parallel with 2 and 3. Verify physical framing across consumers before
assigning a version. Keep per-document and physical limits. Split decisions,
creation ranks and nested activation sources and entries. Reserve terminal
ordinal space. Validate a single small commit against identity, predecessor,
counts, ordering and exact coverage. Reject gaps, spare bits, bad placement,
duplicates, invalid phase and overflow even with valid CRC. Preserve lifecycle
and zero-model structural publications separately.

Implement JRN-72 checked aggregate charges including 64 bytes per record,
metadata, abandoned attempts on reopen, discard and lookahead. Keep concurrent
attempt limits. Establish a finite portable format ceiling and separate local
quotas. Require default readers to admit writer output. Test explicit smaller
limits as resource refusals. Release charges only on proven disposition.

Index ranges by source incarnation, begin position, attempt and ordinal.
Test checkpoint interleaving, cutoff eligibility, repeated IDs and blocked
dependencies with paged queues. Pin captured ends and verify bytes on reread.
Test JRN-24/46 before repair. Damage after a required historical cut must
remain untouched. Extend within capture on further demand and reject required
damage or direct full selection of the damaged journal. Refuse changed sources.
Check SHR-99 read-only lookup on the owning physical catalog. Two commits
are invalid, commit then abort or unfinished reuse is unknown, as are absence
and abort then unfinished reuse. Only trusted explicit final abort evidence
without commit proves noncommit. Check numbered and lifecycle successes.

Exit after bounded two-pass replay agrees with ordered history and semantic
validators on generated and malformed fixtures. Cover catch-up, checkpoint,
repair and rebuild with actual private storage in 5.

### 5. Integrate durability, publication and first use

Join 2–4 in Shared and Engine. Preserve single-writer authority, parent lock
order and reader pins. Keep long work outside metadata locks. Revalidate
before irreversible work. Reserve observer, visibility and stale read state
before the single commit hook. End the attempt on final metadata errors.
Order durability, mapped publication and allocation-free Engine installation.
Block stale current reads until reconciliation. Never retry unknown commits
without resolution. Preserve handle and attempt identifiers.

Exercise definite commit I/O failure and uncertain sync separately. Under
CORE-143 and SHR-100 keep old uncached pending and base reads valid while
fresh recovery reuses storage. Release writer and open locks, reject stale
mutations and new captures, and test close and fork precedence. Contrast
CORE-149 staging failures including receipt finalization. Check SHR-56 header-only
read-only open while durability leads visibility. Test competing writers,
cancellation, pinned readers, slow consumers and exactly-once installation.

Page drawn identities including abandoned draws, history and notifications.
Check read-index admission before loading lists and restart without partial
marks. Test exact cursors with backpressure separately from permitted Python
coalescing and incremental dependency invalidation. Update Python wrapper
ownership, cached guards, key-only ingestion and paged references. Check
retained and discarded wrappers on all outcomes. Gate on bounded first and
repeated reads, exact change count, observer order and unchanged query results.

### 6. Convert and qualify before activation

Prototype legacy parsing after 4. Integrate with 5. Inventory every shipped
journal version including alpha and earlier major lines. In Shared Python's
separate upgrade tool stream old arrays and whole-history indexes into a new
catalog. Verify incrementally before destination publication. Compare ranks,
decisions, ancestry, provenance and receipts. Preserve source bytes on success,
interruption and retry. Distinguish incomplete destinations. Require normal
open to refuse recognized old input before mutation and point to the tool.
Distinguish unknown formats, damage and resource errors. Run each conversion
chain, ordinary fresh segment recovery and a second restart.

Run the matrix below on the isolated candidate. Once evidence supports the
chosen limits, finalize the format and repeat affected tests on the release
build. Switch production writers and readers together with conversion,
bindings, CLI, callers, derived layout rebuild, tests and user docs covering
budgets, full-result costs, failures and upgrade. Block release on missing
evidence. Before activation discard isolated candidates to revert. After
writing new journals preserve them and use compatible recovery, never open
them with an old writer or silently fall back.

## Qualification matrix and decision record

- Per change, extend Journal journal_test, Core model_api_test, Engine
  transaction, merge, replay and read_index_layer tests, Shared native_store,
  native_replay_plan, journal_adapter, native_open, engine_recovery and outcome
  tests as applicable. Run affected native suites through their release builds
  and CTest, plus binding pytest and test_journal_upgrade.py. Keep reduced
  rollover, malicious-count and crash fixtures in routine CI.
- For qualification, stream 1×, 4× and 16× a fixed process budget at constant
  concurrency. Add a run exceeding both physical RAM and 2 GiB if necessary.
  Count logical input bytes independently of journal and derived sizes. Disable
  or charge swap, enforce the cap externally and sample private and resident
  peaks, mappings, cache, worker reservations and disk by volume. Reject
  input-sized retention even below cap. Include a separate streaming oracle.
  Compare the same and a smaller supported recovery budget. Repeat the ATB
  synthetic case and an authorized isolated archive twice on fresh catalogs.
- Interrupt at every frame boundary on reduced fixtures and representative
  boundaries at scale, including data sync, durable-end write and sync,
  publication, observer handoff, repair and conversion. Inject short writes,
  disk full and flush errors independently on each volume. After process death
  remove scratch, rebuild from journals alone and restart again. Before commit
  require the prior version. For uncertain outcomes reconcile with authoritative
  evidence. After durability require the whole change once, even if recovery
  first runs out of space and must resume after space is restored. Never expose
  partial state, lose an acknowledged commit or repair protected damage.
- Record Windows, Linux and constrained Raspberry Pi Release results. For Pi
  Shared Python use external XFS for build, wheels and fixtures, four pytest
  processes with isolated directories and shared installed wheels. Report
  throughput, writer occupancy, cancellation, small-write latency, rebuild
  time, repeated bytes, handle peaks and resource traces against phase 0.
  Publish actual supported envelopes and remaining single-value, offset,
  segment and disk boundaries. A skipped platform or unavailable archive
  remains an explicit evidence gap.
