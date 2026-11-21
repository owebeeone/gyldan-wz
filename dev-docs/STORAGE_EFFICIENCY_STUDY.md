# Gyldan storage efficiency study

Status: final study for the owner (22 Nov 2026). It is a read-only analysis of `E:\projects\limbo\gyldan-wz`: no source was edited, built or committed. Every prototype was built from header copies in scratch directories.

Labels on figures:
- **M**: measured on the native release build (NTFS, Windows 11, shared 24-core host, about ±20-30% timing noise; ratios are paired inside a run).
- **C**: computed exactly from the stored allocation census or a calibrated replay of real operation streams.
- **E**: estimated.

Code anchors are repo-relative `path:line`.

## Scope as applied

This is an efficiency study. Today's behaviour is the specification. Every recommendation keeps the following unchanged:
- every committed revision stays readable through `at(version)` with identical results;
- commit returns at today's durability point, and crash recovery yields the same states;
- a commit becomes visible exactly when it does today, in this process and in others;
- the public C++/Python API, error kinds and their timing, and all user-visible identity values stay the same.

Only the implementation and the physical encoding change. Where a faster variant of an idea would change any of the above, including which error a damaged file raises or when, the study recommends the exact variant.

One assumption needs your explicit confirmation (D1 in §6). The caches recommended here are exact for every execution in which published bytes are not modified underneath the process. That is the existing immutability contract (GEN-33, STORE-15). Today's reader contexts already validate a sealed mapping once and do not re-CRC it per read.

---

## 1. Executive summary

### Where the bytes go today (M)

A one-property update commit writes 296 B of journal and 10,189 B of segment space at 1 instance, rising to 15,372 B at 10k instances. That is 34-52x the journal record. At 1 instance the 10,189 B break down as follows:

- **5,829 B (57%): interning the commit's fresh attempt UUID.** `Layout::publication` calls `intern_uuid` on every commit (`gyldan-engine/include/gyldan/engine/model_layout.h:357-365`). This causes two random-position B+ inserts and one append, which copy 7.3 of the 9.3 slot-directory radix leaves the commit writes. 125 of the 129 changed directory slots come from this intern.
- 1,418 B: per-commit metadata rows.
- 1,216 B: fixed objects (Root copy through the object table 256 + 616, Anchor 112, descriptor 232).
- 904 B: the changed property itself.
- 822 B: shared directory nodes.
- About 30%, cutting across the items above: allocation framing (64 B header on all ~30.6 allocations, plus a 40 B envelope on ~27.6 of them).

Bulk insert costs 4,801 B per one-property instance against 169 B of journal. 76.6% of that is framing, and 28% is objects that the same transaction already superseded.

Nothing is reclaimed:
- 4,000 tiny commits occupy 48.8 MB of segments against a 1.19 MB journal.
- An empty database is 4.27 MB, of which 4.09 MB is untouched preallocation.

### Where the time goes today (M)

- **Commit and begin grow with history.** Commit goes from 2.85 to 51.2 ms as one instance's history grows from 1 to 12 segments. Every write transaction builds a fresh writer context that does four expensive things:
  - rescans AllocationIndex prefixes in ascending order (50-65% of commit time at 3-7 sealed segments);
  - re-CRCs every sealed segment it touches (2.6-2.75 ms each);
  - zero-fills a 4 MiB index per segment;
  - scans the whole catalog folder N+3 times per begin.
- **Reads are pure CPU.** `try_get` costs 52-94 µs, about 6 B+ lookups. Under the checked policy each lookup takes roughly 80 radix-node opens and re-validates the same structure several times. `instance_reading` costs 15-100x a `try_get` because it re-walks the schema on every call.
- **Equality `find` is a linear scan:** 1.9 s at 10k instances.
- **A 2,000-instance transaction takes 28.4 s.** About 10 s of that is a quadratic operation log and 9-10 s is segment-rollover replays.

### The changes that matter most

1. **Stop interning the attempt UUID** (attempt-uuid-inline, S, behind a layout-version gate): -57% bytes per small commit at 1 instance, -46% at 10k, -64% over a 4,000-commit history (C). It removes the history-driven growth of bytes per commit.
2. **Remove per-transaction cold-context work on the commit path:**
   - resume AllocationIndex scans (S; measured -34% on begin+set+commit at 10k);
   - hardware CRC-32C (S);
   - scan the catalog once per open (S);
   - later, a persistent writer context (L).
3. **Remove per-commit metadata, Root copies and dead in-transaction objects, then trim framing:** anchor-commit-record, in-txn-dead-object-reuse, compact-allocation-framing (exact V1).
4. **Memoise immutable read-path facts:** the schema-definition cache (`instance_reading` 7.5-78x, using the measured hit floor), plus stored-ref fast path, structural read memo and intern cache together (`try_get` about 3-8x, modelled from measured storage-level ratios).
5. **Grow the bulk operation log geometrically:** a one-line change, -35 to -44% on a 2,000-instance transaction (C from measured parts).

A cheap memory fix also belongs on this list: a lazily committed address registry, -512 MiB of commit charge per process on Windows (M).

### Expected combined effect

Space effects compound until they hit the same allocation class, and then they overlap:
- attempt-uuid-inline, Pool removal, node-image binding and the hashed dictionary all shrink the intern trees;
- anchor-commit-record and in-txn reuse both remove metadata-row count churn;
- framing savings scale with however many allocations remain;
- W16 nodes and delta chains both shrink directory copies;
- compression shrinks exactly the zeros and headers that framing work removes.

The chain below applies each step to the previous result. It does not add percentages.

| Metric | Today (M) | Phase 1 (no format change) | Phase 2 (new working sets) | Phase 3 option |
|---|---|---|---|---|
| Segment bytes per one-property commit, 1 instance | 10,189 B | identical | 10,189 → 4,368 (inline, C) → ~2.4-2.6 KB (anchor record, C, corrected for the infeasible Root fold) → **~1.95-2.15 KB** (framing V1, E) | delta chain on top: ~0.70-0.77 KB (C) |
| Same, 10k instances | 15,372 B | identical | 15,372 → 8,261 → ~3.7-3.9 KB → **~3.0-3.3 KB** | ~1.9-2.2 KB (C) |
| Bulk insert, per 1-property instance | 4,801 B | identical | 3,455 (dead-object reuse, C) → ~2.5-2.6 KB (+anchor record, E, overlap removed) → **~1.7-1.8 KB** (+V1, E) | node-image binding overlaps with these |
| 4,000-commit history, used bytes | 48.8 MB, 12 files | identical | 17.5 MB (inline, C) → 9.2-11.6 MB (+anchor record, C) → ~8-10 MB (E) | WOF compression of sealed files: ~2-4x physical, to be re-measured after Phase 2 |
| Empty database on disk | 4.27 MB | identical | 0.27 MB (geometric capacity, C) | |
| begin+set+commit, 10k instances | 105.7 ms (empirical) / 157.6 ms (bench) | 104.5 ms with resume-scan alone (M, bench); ~50-60 ms with CRC, catalog and index fixes (E) | fewer sealed segments touched per commit | persistent writer context: ~14-21 ms end state (E; overlaps the Phase 1 items) |
| `try_get`, 10k | 94-100 µs | ~27-35 µs (fast path + memo, model on M ratios) → ~11-13 µs (+ intern cache, model) | | |
| `instance_reading`, 10k | 1,478 µs | ~141 µs (schema cache alone, M hit floor) → ~20-40 µs (E) | | |
| Equality `find`, 10k | 1.9 s | ~0.7 s (query path, E) → ~0.3-0.45 s with the read stack (E) | | process-private value index: ~6 ms on an indexed generation (E) |
| 2,000-instance transaction | 28.4 s | 16-18 s (log fix, C) → ~10-12 s (+ early segment preparation, E) | | |
| Private commit per process at first open | 518-610 MiB | -512 MiB (M) | | |
| History catalog RAM | ~865 B per revision | 68-140 B per revision (C) | | |

Phase 2 changes the on-disk format. By default it applies only to working sets created after the release: new databases, new child units, and sets re-created by today's recovery rebuild. Existing sets keep today's bytes and growth unless you approve a migration path (D2).

---

## 2. Where the space goes

### 2.1 One-property update commit, 1 instance (M; c_k1_p1_same_number_one, 200 commits)

| Component | Bytes | Count per commit | Source |
|---|---|---|---|
| Slot-directory radix copies: 9.32 leaves × 656 + 1 branch × 648 | 6,762 (66%) | 10.3 | `gyldan-radix-map/include/gyldan/radix_map/radix_map.h:622-654` (whole-node copy-on-write) |
| B+ value and count Boxes, ~123 B each | 1,252 | 10.16 | `gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h:40-44, 388-394`; `bplus_tree.h:280-287, 715-728` |
| Intern keys: byte key 73 + fixed key 64, with headers | 265 | 2 | `gyldan-engine/include/gyldan/engine/storage.h:444-466` |
| Row blobs: publication 217, descriptor 210, touched 129, value 122 | 678 | 4 | `unit_metadata.h:205-259`; `model_layout.h:357-365` |
| Root copy through the object table: engstate 256 + table leaf 616 | 872 | 2 | `storage.h:406-411`; `gyldan-object-table/include/gyldan/object_table/table_store.h:490-530` |
| Anchor 112 + GenerationDescriptor 232 | 344 | 2 | `storage.h:536-545` |
| bptnode splits | 16 | 0.1 | |
| **Total** | **10,189** | 30.6 | journal +296 B |

The same commit grouped by cause, with the 10k-instance figures from the same attribution (C):

| Cause | 1 instance | 10k instances |
|---|---|---|
| Attempt-UUID intern (Pool, Forward, Reverse inserts plus the directory they alone touch) | 5,829 | 7,120 |
| Metadata rows (publication, descriptor, touched) | 1,418 | 2,919 |
| Changed property | 904 | 1,542 |
| Fixed objects | 1,216 | 1,216 |
| Shared directory nodes | 822 | 2,576 |
| Total | 10,189 | 15,373 |

Framing cuts across all rows: 30.6 × 64 B of headers plus 27.6 × 40 B of envelopes is 3,060 B, 30% of the commit.

History drift (M): bytes per commit rise from 10,247 to 12,637 over 4,000 commits. The cause is the intern trees alone. They grow by one entry per commit, from 33 to 4,032 entries, which pushes the directory from height 2 to 3 at about commit 340.

### 2.2 Bulk insert (M; b_one_txn_1000_p1)

| Item | Per instance |
|---|---|
| Total segment bytes | 4,801 B (journal 169 B) |
| Allocations | 35.4 |
| Headers | 2,264 B (47.1%) |
| Envelopes | ~1,410 B (29%) |
| Objects already superseded inside the same transaction: 9.25 count Boxes, plus 1 next_creation Box and 1 blob | 1,350 B (28.1%) |
| Live intern structures per key: key 137, Pool Box 127, Forward Box 120, Reverse fixed key 128, Reverse Box 120 | ~632 B |
| Directory | ~371 B |
| Marginal cost per additional property value | ~937 B |

### 2.3 Bytes that belong to no revision (M)

| Item | Bytes |
|---|---|
| Empty database | 4,267,872 B: journal 8,032, root 65,536 (~8.4 KB used), one non-sparse 4 MiB segment (104,024 B used) |
| 10-unit Shared mock | 42.8 MB on disk for 4.5 MB used |
| Frontier free tail of a large unit | on average ~C/2 of preallocated space |
| Replaced working sets | never deleted (`gyldan-shared/include/gyldan/shared/native_open.h:1053-1069, 1683-1686`). With per-boot identity (Linux, macOS), each reboot followed by a read-write open of a unit with no sealed segment leaks 4,259,840 B (M, simulated reboot) |

### 2.4 Process memory (M)

- First open in a process commits 512 MiB for the address registry (`gyldan-mapped/include/gyldan/mapped/address_table.h:20-56`; Windows `VirtualAlloc(MEM_RESERVE|MEM_COMMIT)`, `gyldan-files/platform/windows/native_operations.cpp:712-723`). Only one page of it is resident.
- AllocationIndex: 1 B of RAM per byte of segment capacity, held in the reader context and again in every writer transaction (`gyldan-generations/include/gyldan/generations/allocation_index.h:15-18`; `segment_files.h:76, 86`).
- History catalog: ~865 B retained per revision in every process that opens the database (`database.h:70-115, 209-300`).

---

## 3. Where the time goes

### 3.1 Address resolution under the checked policy

Production runs checked:
- `gyldan-generations/include/gyldan/generations/default_check.h:5`
- `gyldan-shared/include/gyldan/shared/native_store.h:60`
- `table_store.h:14`

The registry lookup itself is cheap: 0.5-1.3 ns, 1.0-1.5% of a storage get (M). The cost lies in repeated validation and repeated structure descents.

**Per stored-reference hop:**
- 2 locates: `validate_holder` and `home()` (`store.h:450-485`; `segment_pointer.h:202-228`);
- about 5-6 `SegmentFiles::view()` constructions, each chasing Segment → Mapping → State (`segment_files.h:817-857`);
- 1 `allocation_at`.

A TableStore hop does about 5 locates, 3 `allocation_at` and 11 views (`table_store.h:338-368, 715-758`).

**Per B+ point lookup at height 3 (M counters, 30k rows):**
- 26 directory finds, 27 radix descents, 80 radix opens;
- 7 descriptor opens, 7 count-Box reads, 16 key reads.

Each lookup runs these checks repeatedly:
- `UnitStorage::View::get` re-reads the Root through the object table and validates the tree root twice (`storage.h:304-380`; `bplus_tree.h:108-113, 525`);
- every slot read is a full `RadixMap::find` (`binding.h:149-152, 344-351`);
- `Cursor::current()` re-opens the leaf on every `key()`/`value()`/`next()` (`bplus_tree.h:466-519`).

**Engine level.** `try_get` is concept_of (3 lookups) plus slot (3 lookups); 4 of the 6 are intern lookups (`model_view.h:197-230`; `model_layout.h:238-257, 414-426`).

For reference only: the unchecked policy runs a storage get in 0.39-0.44x the checked time. It is not proposed, because it changes error behaviour.

### 3.2 Begin and commit scaling

Measured begin/commit times: 7.6/2.7, 10.2/3.3, 15.0/6.0 and 49.4/55.3 ms at 1, 100, 1k and 10k instances. Shared opens a fresh writer `Space` on every transaction (`native_store.h:264-313`). That is the root of most costs below.

| Cost | Anchor | Measured size |
|---|---|---|
| Ascending AllocationIndex prefix rescans: every miss restarts at `first_object` and re-stores ~420k entries | `allocation_index.h:35-66` | 44.6 of 81.6 ms of commit at 10k; 58% of the history-driven commit growth |
| Re-admission CRC of touched sealed segments, software slicing-by-8 | `segment_files.h:432-471`; `gyldan-base/include/gyldan/base/crc32c.h:68-98` | 2.63-2.75 ms per segment (CRC 1.40-1.49 + faults ~1.1); ~8 per commit and ~5 per begin at 10k |
| N+3 full catalog scans per begin (2N+6 per open); each opens every file in the shared `.gyldan` folder | `segment_files.h:208-247, 313, 595-640`; `native_open.h:246-253` | 0.12 ms + 43-96 µs per file per scan; 12-18 ms per begin at N=12, 15-23 ms at N=14 |
| Zero-fill of the 4 MiB index per segment, plus 1 MiB of slots and bases per context | `allocation_index.h:15-18`; `segment_files.h:86, 115-116` | 0.87-1.42 ms per 4 MiB + 0.27-0.37 ms; 14.5-19.9 ms per begin at 14 segments |
| Attempt-intern random inserts read every sealed segment | `model_layout.h:357-365` | 11 of 11 sealed segments at 4,000 commits (C, simulation) |
| Journal fsyncs | | ~0.9 of 4.0 ms at N=1, so commit is CPU-bound |
| Off-CPU stall on the first open of the just-written journal after each commit | environment, probably the AV filter | 5-6 ms per begin |

### 3.3 Bulk commits

A 2,000-instance transaction takes 28.37 s (M). It decomposes into:
- 9.8-10.4 s: the operation log grows by exactly one slot per operation (`native_store.h:372`), 14 logged operations per instance;
- 7.0-8.0 s: a single storage pass;
- 8.7-10.4 s: replays after two segment rollovers (`native_store.h:336-366`).

Single-pass work per instance is flat at about 4 ms, so the apparent n^1.7 comes from the log plus the replays.

B+ write amplification per one-property commit: ~2,500 Mutation finds, 1,240 `set_if_changed` probes over 130 positions per node, and 366-972 radix child mirror loads (`bplus_tree.h:280-299, 715`; `radix_map.h:206-217, 632-652`).

### 3.4 Read paths, open and recovery (M)

| Operation | Time | Cause |
|---|---|---|
| `instance_reading` | 832 / 981 / 1,478 µs; 9.5-13.2 ms at 50 properties | about 29 lookups per read for a 2-property concept: ancestor walk, property refs, 9-slot definition decode (`schema.h:98-146, 167-213, 335-352, 420-429`) |
| `read_record` at 50 properties | 50.7 ms | `try_get` plus `keys` per definition (`gyldan-shared-py/native/model_bridge.h:160-178`) |
| Equality `find` | 13 / 128 / 1,909 ms | about 12 lookups per candidate; O(n²) dedup (`query.h:75-97, 280-299`; `model_view.h:320-338`); 2.7-5.6 ms fixed per query |
| Open at 4,000 commits | 341 ms | ~52-71 µs per generation (6 lookups in hydrate, `database.h:219-234`), plus ~1-2.5 ms per MiB, plus CRC of sealed segments |
| Recovery full rebuild (SHR-43) | 1,000 commits: 138-170 s and 15.2 GB peak commit; 4,000 commits: validation pass alone 596 s, projected ~24 min and ~113 GiB | the replay planner rescans the journal from the start twice per transaction (`native_replay_plan.h:415-451, 590-606`); the rebuild retains every writer context until `drain_seals` (`native_open.h:1572-1573, 1667`) |

---

## 4. Recommendations

### 4.0 At a glance

| # | Item | Effort | Format | Headline gain | Verdict |
|---|---|---|---|---|---|
| 1.1 | Resume AllocationIndex scans | S | none | 10k begin+set+commit -34% (M) | confirmed, corrected |
| 1.2 | Geometric operation-log growth | S | none | 2,000-instance txn -35 to -44% (C) | confirmed, corrected |
| 1.3 | Hardware CRC-32C | S | none | 4 MiB CRC 1.45 → 0.18 ms (M) | derived, measured component |
| 1.4 | Catalog scan once per `Space::open` | S | none | begin at N=12: 47 → 32-37 ms (C) | confirmed, corrected |
| 1.5 | Lazily committed address registry | S | none | -512 MiB commit charge per process (M) | confirmed, corrected |
| 1.6 | Schema-definition cache (read path) | M | none | `instance_reading` 7.5-78x (M floor) | confirmed, corrected |
| 1.7 | Stored-ref fast path | M | none | storage get 1.26-1.6x (M) | confirmed, corrected |
| 1.8 | Writer mutation, exact B+ subset | M | none, bytes identical | small commit B+ CPU 1.46x, bulk 2.5x (M, heap) | confirmed, corrected |
| 1.9 | Query candidate path, exact | M | none | equality find 2.7x (E) | confirmed, corrected |
| 1.10 | Unit intern cache | M | none | `try_get` 1.8-3.6x (E/model) | confirmed, corrected |
| 1.11 | Structural read memo | M→L | none | get 2.8-4.1x, scan 3.5-5.5x (M prototype) | confirmed, corrected |
| 1.12 | Page-start index plus bitmap | M | none | writer-txn index 57 → 1.4 MiB; begin -13 to -16 ms at 10k (C) | confirmed, corrected |
| 1.13 | Compact history catalog | M | none | 865 → 68-140 B per revision (C) | confirmed, corrected |
| 1.14 | Linear rebuild replay plus bounded memory | M | none | rebuild O(n²) → O(n) (E) | derived, measured problem |
| 1.15 | Retire replaced segments, boot-gated | M | none | -4.26 MB per reboot per small unit (M, Linux/macOS) | confirmed, corrected |
| 1.16 | Shrink the per-context arrays | S | none | -0.3 ms per `Space::open` (M) | derived, measured |
| 2.0 | Layout-version gate | L | additive | enabler | confirmed, corrected |
| 2.1 | Attempt UUID inline | S | breaking (gated) | -57% / -46% per small commit (C) | confirmed, corrected |
| 2.2 | Anchor commit record | L | breaking | ~-45% on top of 2.1 (C) | confirmed, corrected |
| 2.3 | In-transaction dead-object reuse | M | allocation sequence | bulk -28% (C) | confirmed, corrected |
| 2.4 | Compact framing, exact V1 | L | breaking | -17% update, -35% bulk on today's mix (E) | confirmed, corrected |
| 2.5 | Geometric segment capacity | L | breaking | empty database -94% (C) | confirmed, corrected |
| 3.1 | Persistent writer context, exact | L | none | 10k begin+commit → ~14-21 ms (E) | confirmed, corrected |
| 3.2 | B+ binding redesign (node images) | XL | breaking | -37% / -33.5% per small commit; bulk -53% (C) | confirmed, corrected; needs decision |
| 3.3 | Hashed intern dictionary | L | breaking | mostly overlaps 2.1 | confirmed, corrected; needs decision |
| 3.4 | Delta-chain materialisation | XL | breaking | ~0.7-2.2 KB per commit after 2.1/2.2 (C) | confirmed, corrected |
| 3.5 | Narrow (W16) directory nodes | M | breaking | -30% to -41% after framing; bulk +1-5% (C) | confirmed, corrected; trade-off |
| 3.6 | WOF compression of sealed segments | M | none (filesystem attribute) | sealed history 4.1x / 7.6x physical (M) | confirmed, corrected; blocked on power-loss qualification |
| 3.7 | Process-private equality index | L | none | find ~330-470x on an indexed generation (E) | confirmed, corrected; needs decision |

### Phase 1: no format change, output bytes identical

**1.1 Resume AllocationIndex cold scans from a high-water mark** (allocation-index-resume-scan)

- **Change** (`gyldan-generations/include/gyldan/generations/allocation_index.h:20-68` only):
  - Add `std::atomic<uint64_t> scanned_`.
  - On a null entry, acquire-load `scanned_`. If `at < scanned_`, re-load the entry with acquire and return it; the re-load is required, because otherwise a concurrent scan can produce a false nullptr.
  - Otherwise resume parsing at `max(first_object, scanned_)` with today's exact checks and exceptions. Advance `scanned_` with a release CAS-max after each insert, and never past a header that failed validation.
  - `insert()` below the mark lowers it. This covers `BumpAllocator::rewind`, which exists today (`allocation.h:146-158`; `writer.h:198-202`).
  - `clear()` resets the mark (`segment_files.h:905`).
- **Gain** (M; production assembly `gyldan::shared::create`, checked, scratch header overlay):
  - 10k one-property commit: headers parsed 1.69M → 0.32M; miss path 49.1 → 10.0 ms; commit 81.6 → 38.5 ms; begin+set+commit 157.6 → 104.5 ms.
  - 3 sealed segments: commit 21.6-33.8 → 10.8-13.5 ms. 7 sealed segments: 39.2-43.7 → 18.9-23.0 ms.
  - 4,000-commit history: last-window commit 72.1 → 31.5 ms; total time 274.5 → 208.5 s.
  - Reopen at 10k: open miss path 44.3 → 17.3 ms; first cold read 1.30 → 0.27 ms.
  - About 0 for bulk and 1-instance databases.
- **Exactness:** the first failure on a damaged header is unchanged, because the resumed scan parses exactly the not-yet-validated headers, in the same order. The generations (53) and mapped (80) suites pass with the overlay.
- **Effort:** S (~30-40 lines plus tests: ascending lookups, below-mark miss, damaged first failure, rewind then reallocate, concurrent finds, clear).
- **Verdict:** confirmed with corrections. Lookups in commit are ascending, so the real gain is larger than the candidate claimed.

**1.2 Geometric growth of the Shared operation log** (bulk-commit-linear, part a)

- **Change:** `gyldan-shared/include/gyldan/shared/native_store.h:372`. Replace `reserve(size()+1)` with: when `size()==capacity()`, reserve `max(16, 2*capacity())`. It still happens before `invoke`, so the strong guarantee holds.
- **Gain:** measured in-process on the same UCRT heap, the log costs 9.8-10.4 s at 28k operations and 2.2 ms after. Applied to the measured 2,000-instance decomposition: 28.4 → 16.0-18.3 s (C); 1,000 instances 8.73 → 6.5-7.4 s; batches of 250: -4 to -9% per commit; small commits: no change.
- **Optional (b), M, needs D5a:** best-effort preparation of the next segment inside the live candidate when the tail has less than H (~64 KiB) free. It needs a read-only live-mark accessor (`gyldan-generations/include/gyldan/generations/store.h:90-92`) and an "is prepared" query. Failures are swallowed, and it is disabled under `private_spaces` so recovery stays byte-identical. It removes both replays: ~10-12 s at 2,000 instances (E). Placement and canonical bytes are unchanged (`allocation.h:81-134`, GEN-32). One file can appear up to H bytes of allocation earlier than today.
- **Rejected:** 2^r over-preparation, which leaves up to 2x unused 4 MiB files kept across aborts (MAP-28), and `prepare_for` (`segment_files.h:1012-1047`), which has no caller, needs a plan the writer lacks and CRC-scans all history.
- **Verdict:** confirmed with corrections. The log is 14 operations per instance (not 8), and it is the dominant cost.

**1.3 Hardware CRC-32C**

- **Change:** in `gyldan-base/include/gyldan/base/crc32c.h:68-98`, add an SSE4.2 path (3-way interleaved) and an ARMv8 CRC path, selected at run time. Keep an `if consteval` software fallback, because `Crc32c::of` is constant-evaluated in `gyldan-base/tests/checksum_test.cpp:98,107`. The polynomial is the same (`crc32c.h:36`), so values are identical, and the 27 call sites are unchanged.
- **Gain** (M microbenchmark on a real sealed segment):
  - 4 MiB resident: 1.40-1.49 → 0.16-0.21 ms;
  - admission through a fresh mapping: 2.63-2.75 → 1.28-1.34 ms (then bound by page faults);
  - head decode: ~75 → ~10 ns.
  - E: about -16 ms per begin+commit at 10k (about 13 admissions) until 3.1 lands; ~-14 ms per open of the 4,000-commit history; background seal of 4 MiB ~1.4 → 0.2 ms.
- **Effort:** S.
- **Verdict:** split out of persistent-writer-context by that candidate's verification. Measured component; not separately adversarially verified.

**1.4 One catalog scan per `Space::open`** (catalog-scan-once, variant A)

- **Change** (`gyldan-mapped/include/gyldan/mapped/segment_files.h:208-247, 363-430, 595-640`):
  - Factor `refresh_bindings` into `build_bindings(inventory)`, keeping every `wrong_number` and duplicate check.
  - Build the bindings once, at the point where the first per-attach refresh happens today. Attach the listed segments without rescanning.
  - Fall back to today's full refresh on `NotFound`, or when the physical identity does not match. Check identity before `read_header`.
  - Keep the `attach_root` scan and the inventory scan, and leave every other `attach_locked` caller as it is.
  - Do **not** skip `catalog.inspect` in `before_write` (`native_open.h:246-253`): that would move begin-time refusals.
- **Gain** (C from measured scan costs; scans per begin N+3 → 3):
  - begin at N=12: 47.3 → 31.6-37.0 ms; at 10k (N=14): 66.3 → 45.8-52.8 ms; at N=1: -0.4 to -0.6 ms;
  - open: -21 to -48 ms;
  - 4,000-commit run: -17 to -27 s of 96 s total begin time.
  - Per-begin scan work becomes O(F) instead of O(N·F). Today every extra file in a shared folder costs every begin (N+3) × 70-96 µs.
- **Exactness:** with a quiescent folder, results are identical. Within one `open()` race window, every outcome is one that today's code can also produce under some legal interleaving. `mapped_test.cpp:345-361` (renamed files, later growth) must keep passing.
- **Effort:** S, plus a scan-counting folder fixture and rename/replace fault injection.
- **Verdict:** confirmed with corrections. The candidate's 20-40 ms per begin was 2-4x too high.

**1.5 Lazily committed address registry** (registry-lazy-commit)

- **Change** (`gyldan-mapped/include/gyldan/mapped/address_table.h:20-69` only; no Files change):
  - A constant-initialised static top array of 8,192 leaf pointers (64 KiB in .bss).
  - 64 KiB leaves obtained through the existing `Reservation::reserve`, created inside `install()` under `mutex_` before any entry is published, and never freed (lock-free readers).
  - `find()` returns nullptr for an absent leaf. `remove()` skips absent leaves.
  - Lookup depth is unchanged: the load of the static `table_` pointer (`address_table.h:21`) is replaced by the top-array load.
  - Amend the wording of MAP-17/19 and `gyldan-mapped/dev-docs/DESIGN.md:335-342, 359-363, 698`, `API.md:170-172` and `VALIDATION.md:240`, plus the vendored copies.
- **Gain** (M):
  - first create raises PrivateUsage by 514 MiB, of which one 512.0 MiB region holds a single resident page; afterwards the registry costs 128 KiB (every measured database fits one 32 GiB window);
  - 8 concurrent readers: +518 MiB private each today;
  - misses get faster (≈9 ns → <1 ns); working set unchanged.
- **Exactness:** the error type and path are unchanged. A reserve failure can now happen at a later attach (for 64 KiB) instead of at first open (for 512 MiB). Attach already allocates today (a 4 MiB AllocationIndex, `segment_files.h:86`), so this adds no new failure point.
- **Effort:** S.
- **Verdict:** confirmed with corrections.

**1.6 Schema-definition cache, read path** (schema-definition-cache, phase 1)

- **Change:**
  - A process-private, bounded (LRU), mutex-guarded cache in `BasicDatabase::State` (`gyldan-engine/include/gyldan/engine/database.h:107-122`).
  - Key: DatabaseIdentity, plus each layer's (handle, change, generation), plus concept id. Including generation is the conservative choice.
  - Separate entries for ancestry, `definition_refs`/`own_refs` and each decoded `PropertyDefinition`, so a damaged sibling definition does not fail a single-property read.
  - Successful results only; recompute on every miss or exception; swallow insertion failures.
  - `Handle::reading` keeps today's call order: `current()`, `concept_of`, `require_property_name`, cache lookup, `try_get` (`database.h:1548-1557`).
  - Bypass the cache when the pending delta touches schema. This needs a new flag on `PendingDelta` (`model_view.h:72-131`).
  - Optional: memoise `prepare_validator` by (text, PropertyType) (`schema.h:258-289`); cache the descriptor graph used by `core_schema`/`core_describe` (`gyldan-shared-py/native/core_provider.h:331-428`).
- **Gain** (M decomposition and measured hit floor of `concept_of` + `try_get`):
  - `instance_reading` 832/981/1,478 → ~80/93/141 µs; 50 properties 13.2 → 0.17 ms;
  - `read_record` 5-7x (the `keys` call per property remains);
  - ORM `reading` op: schema part 0.66-51 ms → ~0.07-0.2 ms (E).
  - Write path: about 0 without phase 2 (epoch carry-forward), which would give -3% per commit at 1 instance and -7.6% at 50 properties.
- **Needs:** a wording amendment of ENG-48/ENG-73 (`gyldan-engine/dev-docs/REQUIREMENTS.md:271-275, 426-431`) and of the `schema.h:1-2` comment. `DESIGN.md:139-142` already allows process-private schema caches.
- **Effort:** M.
- **Verdict:** confirmed with corrections. Exception caching was dropped; the read_record gain is 6x, not 10x.

**1.7 Stored-reference fast path** (stored-ref-fast-path)

- **Change:**
  - (a) `validate_holder` returns its `Located` result, and `StoredFixedRef::load` decodes through a private `decode_in(located, word)` instead of `home()` (`store.h:450-485, 607-610`; `segment_pointer.h:202-228`). The raw `StoredSegmentPtr` operations stay unchanged (GEN-24).
  - (b) `read`/`read_bytes`/`write`/`write_bytes` take the payload address from `resolve()`'s header instead of a second `location_.get()` view (`store.h:306-345, 430-431`). Both `visible()` calls stay in place, and the `alignof(T) > 8` check is kept.
  - (c) A stateless `bounds(context, n)` provider hook reading `bases[n]` and the registration, instead of chasing Segment → Mapping → State (`segment_files.h:817-869`).
  - Do not add a per-view SegmentView cache keyed on `Sealing::sealed`: `refresh_seals` shrinks `end` later (`segment_files.h:1454-1468`), which would change the error kind.
- **Gain** (M; production composition `UnitStorage<GenerationStore<SegmentFiles>>`, checked, real mapped files):
  - reader get ratio (a) 0.88-0.92; (a)+(b) 0.75-0.80;
  - with the measured per-view cache variant of (c), 0.62-0.68, i.e. 1.45-1.6x. The stateless hook is unmeasured; expect part of that gap.
  - writer put (a)+(b) ≈ 0.80;
  - counts at 7k rows: 876 views + 334 locates per get → 0-7 views + 167 locates.
  - E: `try_get` 94 → ~65 µs.
- **Exactness:** relies on `allocation_at` never returning a header before `first_object`; pin this with a test. Generations (53), mapped (80) and 5 Shared standalone tests pass with the overlay.
- **Effort:** M.
- **Verdict:** confirmed with corrections.

**1.8 Writer mutation amplification, exact B+ subset** (writer-mutation-amplification)

- **Change** (`gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h`):
  - Reuse `path()` images: drop the discarded call at :715 and the re-imaging at :330-352. Do not write ancestors whose child did not split; today they issue no set anyway.
  - `lower()` binary-searches the image keys instead of re-reading through the Mutation (:308-322).
  - `write()`/`retire()` diff against the image bindings and issue exactly today's `set()` sequence (:280-305).
  - Erase and merge keep the old write.
- **Gain:**
  - Allocations and bytes are identical (C/M: allocation-sequence and content hashes equal across 9 heap workloads; segment bytes equal on `TableStore<GenerationStore<HeapSegments>>`).
  - B+-only ablation (M, heap, checked): one-property commit k=1 4.16 → 2.84 ms; bulk 9.15 → 3.64 ms per instance.
  - For context, the native assembly with the full patch, including the excluded radix parts: commit 3.70 → 2.36 ms at k=1; 4,000 commits 269 → 242 s.
- **Excluded:** the radix lazy mirror, radix clone-on-copy and lazy branch descent. They skip validation of untouched sibling words at write time, so a commit on a damaged file could succeed where today it fails.
- **Effort:** M.
- **Verdict:** confirmed with corrections. The `set` latency symptom was misattributed: `set` does not touch the B+ tree.

**1.9 Query candidate path, exact variant** (query-candidate-path)

- **Change:**
  - Dedup with the existing order vector plus an `unordered_set<Uuid>`, consulted only for layers ≥1 and pending (`model_view.h:320-338`). Use hash sets in `keys()`/`committed_keys` (`model_view.h:232-259`; `transaction.h:114-139`).
  - Memoise the concept InternId decode during a creation scan.
  - Keep `concept_of`'s nearest-layer semantics. At the candidate's own layer, reuse the instance record when `find_uuid` returns the row's id (`query.h:280-299`).
  - A ModelView-only query reader skips `try_get`'s redundant `concept_of` and resolves each leaf's property name once per cursor, memoised in the Provider. Failures are not cached.
  - Keep the instance-row get, `Damaged("creation index and instance")`, the instance UUID decode and one InternForward probe per candidate.
- **Gain** (E from measured lookup costs):
  - lookups per candidate 12 → 4;
  - `find(p0==x)` at 10k ~1.9 s → ~0.71 s (2.7x); 1k 128 → 48 ms; 100 13.2 → 6.8 ms (the fixed 2.7-5.6 ms per query dominates small databases).
  - Dedup alone (M): 15 → 0.7 ms at 10k; 1,689 → 12 ms at 100k.
  - Separately and identically: share the descriptor graph per cursor in `core_provider.h:313-316` (14-24 µs per returned row today).
- **Rejected:** taking the concept from the creation row. It changes results when a nearer layer defines the same UUID under another concept.
- **Effort:** M (dedup alone: S).
- **Verdict:** confirmed with corrections.

**1.10 Unit intern cache** (identity-and-view-caches, part A)

- **Change:**
  - A bounded, thread-safe cache in `UnitStorage::Context` (`storage.h:174-182`): forward bytes → InternId and reverse InternId → bytes.
  - Validity for view V: exact when `id < V.next_intern`, because interns are append-only (`storage.h:444-466`). A forward hit with `id ≥ next_intern` proves absence. Misses go to the tree.
  - Fill only from published views; never from Writer methods, `private_spaces` or rebuild access. Return by value.
  - Do not fill from `Layout::publication`: attempt UUIDs never recur (until 2.1).
  - Decode Root once per View.
  - Optional: an instance-row cache (instance id → concept, CreationNumber), valid when `order < next_creation`.
  - Optional, low value (~1.2 µs per call): replace the per-read `latest()` probe with a head-slot guard-word compare that keeps every check.
- **Gain** (E):
  - `try_get` 1.8-2.2x (verified lookup split) to 2.5-3.6x (fitted model); at 10k ~100 → 29-61 µs.
  - Long-history slowdown mostly removed (38 → 61 µs today at 4,003 commits).
  - Open at 4,000 commits 333 → ~220 ms.
  - Overlaps 1.6 and 1.9 on the same lookups.
- **Do not:** cache root heads keyed by the epoch word: the head slot is written before the epoch word, so such a cache can hide a durable head left by a writer that died between the two stores (§5).
- **Effort:** M.
- **Verdict:** confirmed with corrections.

**1.11 Structural read memo** (structural-read-memo)

- **Change, phase 1 (M, no shared state):**
  - A borrowed-leaf RadixMap API, `find_leaf`/`read_entry` (`radix_map.h:408-458`).
  - An 8-16 entry leaf finger keyed by `slot>>6` in `SlotBinding::Reader`, `Writer::View` and `Mutation`; never keyed by address (BPT-33). `Mutation` checks `pending_` first and clears the finger on commit.
  - Validate the root once per find.
  - A per-operation descriptor and occupancy record; the Cursor keeps its leaf pointer and occupancy after `check()`.
  - Decoded Root, directory and tree roots per View, built lazily (`storage.h:304-380`).
- **Phase 2 (L):** a bounded per-View memo with the try-claim-or-bypass pattern (`address_index.h:187-229`) and a process-wide byte budget. It is never populated from the retained candidate view (`native_store.h:497-510`) and never keyed by location alone.
- **Gain** (M prototype with a per-View memo, checked, mapped files):
  - warm get 3.0-4.1x (300-7k rows), 2.8-3.0x (30k rows); scan per row 3.5-5.5x; cold get 1.4-1.9x;
  - bulk put 2.0-2.6x; small assign 1.45-1.5x;
  - hydration walk 2.1-2.6x per generation;
  - combined with 1.7: get 3.6-3.9x.
  - Allocation marks are byte-identical across all 16 variants.
  - E: phase 1 alone about 2.5-3x per lookup.
- **Risks:** memory (29 KB per View memo; retained per checkpoint that would be 116 MB at 4,000 commits, hence the bound); thread safety (MEM-10, PY-68); test expectations that count provider calls.
- **Effort:** M for phase 1, L overall. A soft dependency on 1.7.
- **Verdict:** confirmed with corrections.

**1.12 Page-start allocation index with a header-start bitmap** (page-start-allocation-index)

- **Change:**
  - Replace the dense index (`allocation_index.h:10-69`; `segment_files.h:76, 86`; `heap_segments.h:29-45`) with a per-page start table plus a 1-bit-per-8-B header-start bitmap (68 KiB per 4 MiB).
  - Allocate it eagerly at attach (GEN-22) and fill it lazily through the resumable contiguous scan of 1.1.
  - Fetch-min entry updates.
  - A `truncate_allocations` provider hook called from `BumpAllocator::rewind` and at heap writer begin (`allocation.h:146`; `writer.h:35-37`).
  - Rule: a null answer or cold walk is returned only after the contiguous walked prefix reaches the address.
- **Gain:**
  - M: writer transaction private 57.3 → 1.4 MiB at 10k; registration 1,030-1,610 → 33-42 stores per commit.
  - C: begin at 10k -13.4 to -16 ms; commit -1.6 to -2.1 ms; 64 MiB-segment database begin 31-34 → 12-15 ms.
  - Warm hits stay O(1) (hot 2.0-9.9 ns, random 5.5-36 ns), so about +1-4 µs per `try_get` (E).
  - 35.0M offsets checked against today's index with 0 mismatches.
- **Do not ship** the plain u32-per-4-KiB form: +14 to +87 µs per checked `try_get`.
- **Effort:** M.
- **Verdict:** confirmed with corrections. It is a prerequisite for 3.1.

**1.13 Compact in-memory history catalog** (compact-history-catalog)

- **Change** (`database.h:70-115, 148-158, 209-313`; `storage.h:238-301`):
  - A ~48-56 B locator per revision plus an engine-local `View::compact()` and `View::with(carrier, Compact)`. This is the same copy `previous()` already performs.
  - Drop the retained `prior` and `attempt`; they are never read after install.
  - One snapshot carrier per hydrate batch, and one per in-session commit or refresh batch, so CHECKED number/mark bounds stay identical.
  - An outcomes/drawn wrapper with exact precedence and both locks.
  - A two-pass hydrate with a compact Saved record, keeping the same check order.
  - Dedup base sets by exact view.
  - Reserve all capacity before the durability hook (`database.h:302-303`).
- **Gain:**
  - M: today 848-870 B per revision.
  - C: ~68 B for open-time revisions; ~125-140 B for in-session revisions; peak at open 1.6-1.7 → 0.17-0.31 KB per revision; 1M revisions 0.81-0.88 GiB → ~0.06 GiB per process.
  - Open time -0.7 to -2.7%.
- **Effort:** M.
- **Verdict:** confirmed with corrections; no LRU needed.

**1.14 Linear rebuild replay and bounded rebuild memory** (derived from verification of layout-version-gate)

- **Change:**
  - A streaming cursor in `gyldan-shared/include/gyldan/shared/native_replay_plan.h:415-451, 501-547, 590-606, 659-662` and `native_replay.h:145-153`.
  - Inline sealing or context reuse during the rebuild, instead of holding the seal-job lock until `drain_seals` (`native_open.h:1572-1573, 1667`; `seal_executor.h:97-101`).
  - Application order is unchanged, so rebuilt bytes stay byte-identical (SHR-45).
- **Gain:** today (M) 1,000 commits take 138-170 s and 15.2 GB; 4,000 commits are projected at ~24 min and ~113 GiB. After (E): ~160 s and <1 GB for 4,000 commits. This shortens today's crash/damage recovery path (SHR-43) and is a prerequisite for any future offline migration.
- **Effort:** M (E).

**1.15 Retire replaced segment files, boot-gated** (retire-replaced-working-sets, exact variant)

- **Change:**
  - Only inside existing exclusive windows (`native_open.h:1545`, `:1251`, `:1108`), and only when the then-active root's recorded boot differs from the current boot (`gyldan-mapped/include/gyldan/mapped/types.h:237-246`).
  - Remove the `unit_segment` files of every replaced set in the lineage, best-effort and nothrow, after activation.
  - Keep every replaced root (64 KiB each), so selection and lineage are unchanged (`working_set.h:186-246`).
  - Same-boot rebuild leftovers wait for the next reboot, because lock-free readers (SHR-50) may still attach old segments lazily (`segment_files.h:826-842`).
- **Gain** (M with simulated reboot): today 4,259,840 B per reboot per unit with no sealed segment (8 reboots: 4.33 → 38.4 MB). After: flat, plus 64 KiB per kept root. Also -0.3 to -0.5 ms per begin per avoided file. No effect on Windows: the boot identity read there (`NtQuerySystemInformation(90)`) appeared constant across restarts on the test host, which also contradicts FILES-50 (`gyldan-files/dev-docs/REQUIREMENTS.md:272-274`) and is worth checking separately.
- **Effort:** M.
- **Verdict:** confirmed with corrections. The open-lock-based proof was unsafe.

**1.16 Shrink the per-context arrays**

- **Change:** `segment_files.h:115-116`. Allocate `bases[]` separately, or size `slots`/`bases` by the unit's segment count. Today `sizeof(context)` is 1,050,200 B, which crosses the NT heap's direct-VirtualAlloc threshold.
- **Gain** (M): `Space::open` -0.28 to -0.33 ms, ~4% of begin at 1 instance. Subsumed by 3.1.
- **Effort:** S.

### Phase 2: format and allocation-sequence changes, gated

These items apply to working sets created after the release unless D2 says otherwise.

**2.0 Layout-version gate** (layout-version-gate, gate only)

- **Change:**
  - An immutable layout number in the root kind header, next to capacity and tier, covered by the root's immutable CRC (`ROOT_FORMAT_V2.md:17-18`; `types.h:183-260`).
  - Bump the root and segment catalog kind majors, because readers match on the major only (`gyldan-catalog/include/gyldan/catalog/header.h:24-28, 230`). Old binaries then get `unsupported_format` instead of misdecoding or triggering DerivedRepair (`native_open.h:866-870`). Keep the old majors registered, as segment v1/v2 already are (`segment_header.h:195-238`).
  - Carry the layout through UnitSpec into SegmentFiles, generations, store, B+, radix and object table, with dispatch once per unit, not per node.
  - Replay, restart, repair and resume use the set's recorded layout. New sets use the newest; `prepare_replay` picks the newest (`native_open.h:1076-1077`).
  - Restate SHR-45 as "same segment size and layout".
  - Do not use the boot record, lineage slots, a minor version or `UnitMetadataVersion` for this.
- **Gain:** 0 bytes by itself. It is the enabler for 2.1-2.5 and 3.2-3.5.
- **Costs:** old encoders must stay byte-exact for as long as old sets are supported, and the SHR-45/47/48 suites must run per layout.
- **Effort:** L.
- **Verdict:** confirmed with corrections. The migration half is moved to D2.

**2.1 Store the attempt UUID inline in the publication row** (attempt-uuid-inline)

- **Change** (`model_layout.h:357-384`):
  - New row layout `[word 0][16-byte UUID][prior]`. A first word of 0 is a safe discriminator, because InternId 0 is invalid (`storage.h:29-33`).
  - A dual decoder. Every caller is unchanged (`database.h:228, 389`; `engine_recovery.h:109, 174, 213`; `native_open.h:448`; `native_factory.h:325`).
  - `PublicationLink` returns the same UUID. Later InternIds skip the attempt numbers; their relative order is preserved, and no API exposes them.
- **Gain** (C; two independent attributions agree to the byte):
  - 1 instance 10,189 → 4,368 B (-57.1%); 100: 12,381 → 6,320 B; 1k: 13,911 → 6,793 B; 10k: 15,372 → 8,261 B (-46.3%);
  - 4,000 commits 48.69 → 17.47 MB (-64%), 12 → 5 files, flat 4,368 B per commit;
  - allocations per commit 30.6 → ~15; bulk ~0.
  - E: a commit then reads only segment 1 instead of every sealed segment, and open drops ~40-100 ms at 4,000 commits. These time effects overlap 1.1, 1.3 and 3.1.
- **Effort:** S plus the gate.
- **Verdict:** confirmed with corrections. The 10k saving is 46%, not 36-40%.

**2.2 One Anchor-linked record per commit** (anchor-commit-record)

- **Change:**
  - Keep Root as an object-table object. Folding its store-typed fields into the Base Anchor fails `validate_holder(writing)` (`table_store.h:716-737`; `ENGINE_MEMORY_IMPLEMENTATION_PLAN.md:150-163`).
  - Cut the 616 B table-leaf copy with one of two options:
    - (C) a narrow map width for the 3-entry table (`table_store.h:20`), -448 to -480 B;
    - (B) a fresh store Root plus a new public `admit_fixed` seam (`table_store.h:685-697`; `reference.h:59-64`), -616 B.
  - Anchor v2 (a new type) carries a ref to a per-commit Base record: change, identity InternIds, base coordinates, inline attempt, prior, creations, touched in today's order.
  - Chunk the record at or below `largest_object` (`gyldan-generations/include/gyldan/generations/store.h:220-222`), so no new transaction-size limit appears.
  - The descriptor row keeps only static and lifecycle fields. `UnitMetadata::read/require/history_metadata` and `ModelLayout::publication` keep their signatures. The record must be reproduced on native retry (`native_store.h:486-540`).
  - Hydrate keeps today's per-generation validations (exact).
- **Gain** (C):
  - on top of 2.1: 1 instance 4,368 → ~2.4-2.6 KB; 10k 8,261 → ~3.7-3.9 KB;
  - alone: -18.6% (1 instance) and -22.1% (10k);
  - bulk in one transaction 4,801 → 3,676 B (-23%); 50 properties -35%;
  - 4,000 commits with 2.1: 9.2-11.6 MB.
- **Effort:** L.
- **Verdict:** confirmed with corrections. The Root fold is infeasible, and the record must be chunked.

**2.3 Reuse objects superseded inside the same transaction** (in-txn-dead-object-reuse)

- **Change:**
  - (B, S) `Layout::create` reads `next_creation` once per apply and puts it once (`model_layout.h:262-288`; `transaction.h:570-572`; `database.h:2216-2218`). Creation numbers are the same.
  - (A, M) B+ count-Box reuse:
    - a Writer-local registry of count Boxes created in this transaction;
    - in-place writes through `write_fixed` leases (`table_store.h:580-595`, TABLE-6 checks kept);
    - a Mutation-local overlay of prepared writes consulted by `load`/`occupancy`. This is required: without it the `prepare_erase` merge chain can lose a child (`bplus_tree.h:816-855`);
    - install in `Mutation::commit`.
  - Generic value-Box and blob reuse is dropped: span aliasing (`storage.h:468-492`), and it only ever hits `next_creation`.
- **Gain** (C, exact census over 14 databases):
  - one transaction of 1,000: 4,805 → 3,455 B per instance (-28.1%); batches of 250: -18 to -21%; 50 properties -17%;
  - single-update commits: 0 (0 dead allocations in 5,200 commits);
  - the 10k database 58.2 → 48.0 MB;
  - every committed generation then holds zero unreachable bytes.
- **Effort:** M.
- **Verdict:** confirmed with corrections.

**2.4 Compact allocation framing, exact V1** (compact-allocation-framing)

- **Change:**
  - 32 B prefix instead of 64 (`gyldan-generations/include/gyldan/generations/types.h:279-286`): the 64-bit kind magic unchanged; size48 | log2 alignment | valid packed; full 64-bit ObjectType; generation.
  - 24 B envelope instead of 40 (`gyldan-object-table/include/gyldan/object_table/detail/layout.h:9-43`): type, created, size48 | offset16. Drop `encoded_self` only for bases that declare a position-independent stored form through a new gyldan-store trait.
  - 16 B radix node header (`radix_map/detail/nodes.h:35-49`).
  - Variable 40-48 B in-segment GenerationDescriptor, while Checkpoint keeps its 168 B image, so root records are unchanged (`checkpoint.h:61-103`).
  - Pin `TableStore::largest_object` and `value_payload_limit` (`table_store.h:277-282`; `storage.h:67-84`), so ValueTooLarge is unchanged.
  - Every named error kind is kept.
- **Gain** (E from the census):
  - on today's mix: -1.73 KB per update commit (-17%) and -1.70 KB per bulk instance (-35%);
  - keeping `encoded_self`: ~-1.5 KB and -1.4 KB;
  - after 2.1 and 2.2: about -0.45 KB per small commit.
- **Effort:** L (XL if old sets must be read in place).
- **Verdict:** confirmed with corrections. The candidate's 16+8 B form weakens damage detection, so the exact V1 form is recommended.

**2.5 Geometric segment capacity** (geometric-segment-capacity)

- **Change:**
  - cap(n) = min(B << (n-1), C), with B = 128 KiB (or ×4 growth to cap the extra files at 3).
  - Per-segment `Space::capacity(context, n)` in the allocator (`allocation.h:43-44, 62-66, 87-105`), the writer checks and the snapshot.
  - Admission checks cap(n) (`segment_files.h:375-380, 909, 961-963, 986`).
  - Skipped-but-retained segments get empty seals; `prepare_through` stops creating every number (`segment_files.h:996-1000`).
  - Objects larger than cap(n)-8192 skip forward (GEN-37), and the C-8192 limit is unchanged.
  - Optional root shrink to 16 KiB; this needs a gyldan-files mapping-unit change (`files.h:91-104`).
- **Gain** (C):
  - empty database 4,267,872 → 270,176 B (-93.7%), or 155,488 B with a 128 KiB first segment and a 16 KiB root;
  - 100 instances 4.29 → 1.07 MB; 10-unit mock 42.8 → 7.3 MB;
  - long run: no change (4,000 commits -0.13%).
- **Costs:** +5 files per large unit adds begin +10-22 ms and open +19-32 ms unless 1.4 lands first (then +0.6-0.8 ms). The per-unit byte ceiling drops by at most 20 MiB of ~256 GiB (D5d).
- **Effort:** L.
- **Verdict:** confirmed with corrections. The reserve-ahead option is impossible on NTFS and is dropped.

### Phase 3: structural and history-preserving work

**3.1 Persistent writer context, exact variant** (persistent-writer-context)

- **Change** (`native_store.h:92-134, 211-313, 336-366`):
  - Keep one `SegmentFiles` writer context per unit. Build GenerationStore, Backend and TableStore fresh per transaction; a persistent TableStore would grow without bound (`address_index.h:10-23`).
  - At each writer-lock acquisition:
    - the process, replaced, ready, trust and lineage checks;
    - `refresh_seals` for every segment without an observed durable seal (SHR-96);
    - tail preparation;
    - an identity-and-length revalidation of attached files, with fallback to a fresh open so begin refusals are identical.
  - Keep the tail's RW mapping (`gyldan-shared/dev-docs/DESIGN.md:484-489`).
  - Clear index entries at or above the floor on a clean abort. Discard the context on any unclean exit, quarantine, replacement, fork or activation.
  - Rollover: prepare in the live context, then do a full replay on the same Space (deterministic layout is kept).
  - Re-CRC the sealed segments each transaction touches, using 1.3, so detection timing stays identical (+0.16-0.21 ms per segment).
  - LRU or idle drop for retained contexts.
- **Gain** (E from measured components):
  - 10k begin+commit 135 → ~14-21 ms;
  - 4,000-commit run 199 → ~49-56 s including the re-CRC;
  - rollback teardown 4.4 → 0.05 ms at 14 segments.
  - After 1.1-1.4, 1.12 and 1.16, what remains unique to this item is fault-free admission on resident pages, the avoided remap and attach I/O, and teardown.
- **Risks:**
  - `seal_next` would run beside a live writer on the same context, which is new; it needs an audit and stress tests;
  - `native_store_test.cpp:163-178` must change;
  - file descriptors and mappings are held between transactions (peak is unchanged).
- **Effort:** L. Depends on 1.12 (memory) and 1.3; complements 1.4.
- **Verdict:** confirmed with corrections. The per-operation retry and the protection downgrade/restore are dropped.

**3.2 B+ binding redesign, if you reopen the binding decision** (node-image-slot-binding preferred; bplus-slot-binding-v2 as a fallback)

- **Change (node images):**
  - Two slots per node instead of 130 (`bplus_tree.h:28-34, 155-172`). Leaves get a key image {count, next, key refs} and a value image; branches get one combined image.
  - Keys stay interned refs (BPT-22/25), and descriptors and stable node identity are unchanged.
  - Images are fixed-size typed objects in size classes, with an adaptive capacity policy. Exact sizing triples bulk bytes.
  - In-place edits of same-transaction images are staged as prepared writes with a Mutation overlay (BPT-75).
  - Damage checks move into the image header and must map to today's Damage kinds.
- **Gain** (C, replay of the real op streams):
  - 1 instance 10,189 → 6,405 B (-37%); 10k 15,372 → 10,229 B (-33.5%);
  - per-instance create commits -29.5%; bulk 4,801 → 2,275 B (-52.6%);
  - 4,000 commits 48.7 → 32.3 MB;
  - on top of 2.1: 4,368 → 3,142 and 8,261 → 5,787 B (-28 to -30%);
  - E: reads ~2.5-3.5x fewer validated accesses.
  - It subsumes 2.3(A), slot-binding-v2 (a)(b), most of 1.8 and the B+ half of 1.11.
- **bplus-slot-binding-v2 alternative:**
  - (a) unboxed refs: -753 B today, -506 B after 2.1, bulk -23%. It changes the Damage kind on a corrupt value unless mapped.
  - (b) capacity-63, 128-aligned interleaved ranges with the count at the end.
  - (c) stop maintaining the write-only Pool tree: reader-compatible; -18.5% at 1 instance today, ~1.5 KB per fresh UUID after 2.1.
- **Effort:** XL (node images) / L (v2).
- **Needs:** D3.

**3.3 Hashed intern dictionary** (hashed-intern-dictionary)

- **Change:**
  - A CHAMP trie (16-32-way) replaces Pool and InternForward. It uses one frozen, platform-independent 64-bit hash over all key bytes (not raw UUID bits; adversarial v7 keys degrade raw-bit indexing) and per-transaction deferred node emission.
  - InternReverse becomes `RadixMap<InternId, Ref, Width16>`, optionally with a 32-entry tail.
  - InternId issue order and the canonical key allocations are unchanged.
- **Gain** (C):
  - today: -45% at 1 instance, -35% at 10k;
  - after 2.1, only -0.7 to -1.35 KB per update commit (directory height effect);
  - bulk -19 to -30%; live intern bytes 619-652 → 57-74 B per key;
  - E: `try_get` 1.8-2.7x.
- **Order:** after 2.1 and 3.2(c), then re-measure.
- **Effort:** L.
- **Needs:** D3.

**3.4 Delta-chain materialisation** (delta-chain-materialization; it absorbs cold-history-rebase's representation)

- **Change** (inside `UnitStorage`, `storage.h`):
  - Buffer the writer's put/intern set. The engine already applies writes at commit (`database.h:1082-1084`), so no public error moves between calls; ValueTooLarge is still checked at put.
  - Each Anchor gets a cumulative, mapped, immutable delta, probed in place: O(1) view construction and no decoded value overlay (ENG-48).
  - A deterministic inline fold when the delta exceeds B bytes or K commits, with the fold state stored in the published header (ENG-21, SHR-47). The Root lease is taken only at fold (`storage.h:410`).
  - Deltas are per publication, including lifecycle publications.
- **Gain** (C):
  - with 2.1 and 2.2, at K=16-64: 1 instance 697-771 B per commit; 10k 1,915-2,214 B;
  - 4,000 commits 2.7-3.1 MiB;
  - standalone only 2-5x.
- **Costs:**
  - fold commits are spikes (with dependencies ~2 ms at 1 instance, ~16-20 ms at 10k, E);
  - no bulk gain;
  - the commit that hits a full disk can differ, since a fold needs more space at once (total bytes are far lower).
- **Effort:** XL.
- **Needs:** D5c.

**3.5 Narrow (W16) directory nodes** (narrow-directory-nodes)

- **Change:** `radix_binding.h:7-8` Width64 → Width16; object table W16 or W8 (`table_store.h:20`); width recorded in the node Kind (RADIX-40).
- **Gain** (C, trace-driven, validated against 9,800 real commits):
  - small commits with today's framing: -10.4% (1 instance) to -22.6% (10k);
  - on compact framing: -29.7% to -40.9%;
  - bulk +5% one-transaction (+1-5% on compact framing).
  - Reads: +1 radix level, measured get 1.12-1.59x slower without a memo.
- **Order:** after 2.4 and 1.11.
- **Effort:** M.
- **Needs:** D5b.

**3.6 Filesystem compression of sealed segments, Windows NTFS** (sealed-segment-compression)

- **Change:**
  - A best-effort Files operation `compress_immutable` allowed on a read-only handle (`basic_file.h:200-205` refuses today). It issues `FSCTL_SET_EXTERNAL_BACKING` (WOF, XPRESS16K default, LZX opt-in).
  - It runs as a separate idempotent step after the seal is durable and the read-only attribute is set, on the idle seal executor (`seal_executor.h:110-125`), never in `seal_next`/`drain_seals`. It also runs after frozen-replay install and repair outputs (`frozen_replay.h:566-572, 583-589, 637-643`).
  - All failures are swallowed.
  - Not used: LZNT1 (needs a write handle, 2.6x), APFS, and removing preallocation.
  - Logical bytes, length, CRCs, certificates and FileId are unchanged (M).
- **Gain** (M on the real filesystem):
  - sealed segments 4.06x (XPRESS16K) / 7.6x (LZX);
  - 4,000-commit database 51.6 → 16.8 / 11.5 MB;
  - hot reads unchanged; cold random 4 KiB 64 → 124 µs; cold open +0-25 ms for 11 segments (XPRESS); 8-13 ms of background CPU per segment.
- **Blockers:**
  - Power-loss qualification. Gyldan cannot flush the compressed representation, and a torn transition would surface as CRC damage on committed history.
  - Any GENERIC_WRITE open rehydrates the file. The guard-retry path does exactly that (`segment_files.h:1358`).
  - No benefit on ReFS. This workspace's E: volume reports no file compression.
- **Effort:** M.
- **Needs:** D4.

**3.7 Process-private equality value index** (equality-value-index, step 1 only)

- **Change:**
  - A per-layer derived index on the process-private Publication, built lazily and derived incrementally through the touched and creation lists.
  - It reproduces exactly: result order (`model_view.h:306-338`), `QueryMetadata::concepts()`, numeric equality per `BasicQueryBinding::compare` (Int 1 == Real 1.0, -0.0 == 0.0, NaN matches nothing; `gyldan-core/include/gyldan/core/query_binding.h:36-92`), and lazy residual evaluation.
  - Any build exception falls back to the scan.
  - Planning goes through gyldan-query with an engine-supplied exact interval policy.
- **Gain** (E): selective find on an indexed generation ~5.7 ms at 10k (~330-470x); the first query per generation is a full scan; ~60-100 B of RAM per (instance, property).
- **Effort:** L.
- **Needs:** D6. Step 2 is in Appendix A.

---

## 5. Caching address computations

**The principle.** Bytes below a view's mark never change (GEN-33, STORE-15). Any fact derived from them is therefore safe to reuse within that view, provided the cache:
- stores only successes;
- never crosses views by location alone;
- never fills from unpublished state.

### What to cache, where, and what it buys

| Cache | Memoises | Where | Validity | Gain | Item |
|---|---|---|---|---|---|
| Holder context | the `Located` result of `validate_holder`, so the decode needs no second `locate` | `store.h:450-485, 607-610` | the same call | (a) 1.09-1.14x on storage get (M) | 1.7 |
| Segment view inside one resolve | one SegmentView shared by header check and payload address | `store.h:306-345` | the same call | (a)+(b) 1.26-1.33x (M) | 1.7 |
| Segment bounds | base, first_object, end read directly from `bases[n]` and the registration (no Segment → Mapping → State chase) | `segment_files.h:817-869` | stateless; re-read on every follow (GEN-28) | part of (c)'s 1.45-1.6x (unmeasured as stateless) | 1.7 |
| Address → allocation header | the existing AllocationIndex, built once instead of by quadratic rescans; later as page starts plus a bitmap | `allocation_index.h:35-66` | contiguous scanned prefix; lowered on rewind | 10k commit -34% (M); -56 MiB per context (C) | 1.1, 1.12 |
| Radix leaf for slot>>6 | a validated, borrowed leaf handle | `SlotBinding::Reader/View/Mutation`, `radix_map.h:408-458` | per operation (phase 1); per View, bounded (phase 2) | get 2.8-4.1x, scan 3.5-5.5x (M) | 1.11 |
| B+ node descriptor and occupancy | NodeRef → (Node*, count), plus the cursor's current leaf | `bplus_tree.h:173-202, 466-519` | per operation or View; Mutation clears it | included above | 1.11 |
| Decoded Root, directory and tree roots | removes the object-table descent and the double root validation per get | `storage.h:304-380` | per View, lazily | included above | 1.11 |
| UUID/name ↔ InternId | forward and reverse intern lookups | `UnitStorage::Context` (`storage.h:174-182`) | id < view's next_intern; filled from published views only | removes 4 of 6 lookups per `try_get` (E 1.8-3.6x) | 1.10 |
| Schema definitions | ancestry, refs, decoded definitions | `BasicDatabase::State` | per-layer (handle, change, generation); success-only | `instance_reading` 7.5-78x (M floor) | 1.6 |
| Registry storage | no speed change; commit only the 64 KiB leaves in use | `address_table.h` | process lifetime | -512 MiB commit charge (M) | 1.5 |

Combined read estimate (model built on measured storage-level ratios): `try_get` at 10k goes from ~94-100 µs to ~27-35 µs with fast path plus memo, and to ~11-13 µs with the intern cache. Registry lookups themselves are only 1-2% of a get, so faster translation has almost nothing left to win. The gain comes from not repeating validation and descents.

### What not to do, and why

- **Pointer swizzling** (LeanStore/Umbra style rewriting of stored words into native pointers). Stored words live in shared, sealed, CRC-certified, read-only mappings used by several processes (`segment_files.h:432-471`). Rewriting them breaks other processes, seals and certificates. A process-private swizzled shadow of the upper levels duplicates the structural memo.
- **A contiguous per-unit VA arena for arithmetic translation** (tier-va-arena). Measured ≈0% read gain after 1.7. Its memory win is the same as 1.5. Its only other win comes from 1.16. FrozenReplay needs two live mappings per segment number (`frozen_replay.h:391-414`).
- **Caching root heads keyed by the epoch word.** The head slot is written before the epoch word (`segment_files.h:716-720`). A writer that dies between the two stores leaves a durable head that an epoch-keyed cache would hide, which changes visibility. If anything, compare the two head-slot guard words.
- **Caching segment views keyed on `Sealing::sealed`.** `end` shrinks later, when `refresh_seals` records the durable seal (`segment_files.h:1454-1468`). Key on a recorded seal only, or use the stateless bounds hook.
- **Caching failures or I/O errors.** That would replay a transient error for the life of the view.
- **Caching values** (ENG-48) or filling from unpublished views. Abandoned interns get reissued, and failed candidates' bytes get reused (`native_store.h:132-145`).
- **Keys made of native address alone, or of ChangeNumber alone** (`PROBE_REVIEW.md:136-139`). Address keys alias reused bytes, and change-only keys collide across layers and republications.
- **Eager per-View caches on every retained historical View.** At 29 KB × 4,000 checkpoints that is 116 MB. Use a budget and LRU.
- **Process-wide checksum caches.** Forbidden (`SEGMENT_SEALING_PROPOSAL.md:24-28`).
- **Running the unchecked policy.** It changes error behaviour.

---

## 6. Decisions needed from the owner

| # | Decision | Default in this study | Affects |
|---|---|---|---|
| D1 | Confirm that out-of-band modification of an already-mapped, already-validated published file is outside the error contract. Caches then skip re-validating immutable bytes they have already checked, just as reader contexts admit a sealed mapping once today. | assume yes; if no, 1.6, 1.7 (holder reuse is unaffected), 1.9-1.11 must re-validate and lose most of their gain | 1.6, 1.9-1.11, 3.2 |
| D2 | Format policy: (a) new layouts only for new working sets, with old sets kept byte-regenerable forever; (b) additionally an explicit, offline migration operation (an API addition; needs 1.14 and segment retirement); or (c) design a per-generation switch point recorded outside segments, so existing sets' *new* commits use the new layout. Automatic migration at open is excluded: lock-free readers would see `rebuilding`/`replaced`. Also: is it acceptable that old binaries refuse new sets? | (a) | 2.x, 3.2-3.5 |
| D3 | Reopen the 17 Nov 2026 B+ binding and interning decision ("every mutable field through its own versioned slot", the canonical-key Pool; `gyldan-bplus-tree/dev-docs/INTERNED_REFERENCE_KEYS.md:31-43, 72-90`; engine `DESIGN.md:117`). This is an internal design record, not semantics. | not reopened; 3.2/3.3 wait | 3.2, 3.3, slot-binding-v2 (c) |
| D4 | May physical savings rely on NTFS WOF compression, after power-loss qualification? If yes, which codec: XPRESS16K (~4x, cheap) or LZX (~7.6x, ~80 ms CPU per segment, slower cold reads)? | not until qualified | 3.6 |
| D5 | Trade-offs that affect only resources or performance: (a) one segment file created up to ~64 KiB of allocation early during bulk transactions; (b) W16 nodes: smaller small commits against +1-5% bulk bytes and one more read level; (c) delta-chain fold size K/B against fold-commit tail latency; (d) geometric capacity lowers each unit's lifetime byte ceiling by at most 20 MiB of ~256 GiB (16-bit segment numbers). This is the only item that moves a limit earlier per byte stored. | ask before each | 1.2b, 3.5, 3.4, 2.5 |
| D6 | Equality index placement: a process-private derived index in the engine (needs an ENG-48 vs ENG-62/63 ruling) or in the provider layer; or none. Persisted and declared indexes are outside this study. | none until query path (1.9) lands | 3.7 |
| D7 | Internal requirement wording to amend (process only): ENG-48/ENG-73 for process-private identity and schema caches; MAP-17/19 for the registry; GEN-35/MAP-12 for a single capacity; SHR-45 "same layout". | amend via the review loop | 1.5, 1.6, 1.10, 2.x |
| D8 | Per-process budgets: private memory and commit charge per open database and per million revisions. These set the cache LRU sizes and the history-catalog target. | propose: caches ≤ 64 MiB per process | 1.6, 1.10-1.13 |

---

## 7. Suggested experiments

The scripts below are copied into [storage-efficiency-study/](storage-efficiency-study/), with the C++ header overlays the benchmarks build against and the measured results in `storage-efficiency-study/empirical/results/`. The test databases (about 480 MB) were not kept; the experiment scripts recreate them under `empirical/dbs/`, which is git-ignored. Build the benchmarks from their header overlays outside the member repositories. Use the venv interpreter `E:\projects\limbo\gyldan-wz\.gwz\gyldan-docs-check\Scripts\python.exe`. Judge space by allocation marks and census bytes, not file sizes, which move in 4 MiB steps.

| # | Confirms | Scripts | Pass criterion |
|---|---|---|---|
| X1 | 2.1 really removes ~57% (1 instance) and ~46% (10k), and removes the drift | `storage-efficiency-study/empirical/c_updates.py`, `storage-efficiency-study/empirical/g_history.py`, `storage-efficiency-study/empirical/inspect_db.py`, `storage-efficiency-study/design/attempt-uuid-inline/causal_leaves.py`, `storage-efficiency-study/design/quant-attempt-uuid-inline/attribute.py`, `storage-efficiency-study/design/quant-attempt-uuid-inline/sim_touch.py` | census within ±3% of 4,368 / 8,261 B; flat bytes per commit over 4,000 commits; commits read 1 sealed segment |
| X2 | Commit-path stack 1.1 + 1.3 + 1.4 + 1.12 | `storage-efficiency-study/design/quant-allocation-index-resume-scan/bench.cpp` (with its `build.bat`, `run.sh`), `storage-efficiency-study/design/quant-persistent-writer-context/exp_phases.py`, `storage-efficiency-study/design/quant-catalog-scan-once/trace_txn.py` | headers parsed per transaction, scans per begin (3), faults per commit, and begin/commit medians against the estimates in §1 |
| X3 | Attribution of the ~4 ms per sealed segment (never profiled) | ETW CPU sampling around `c_updates.py` at 10k, plus `storage-efficiency-study/design/quant-persistent-writer-context/bench/ctx_bench.cpp` | the split between CRC, index rescans, faults and scans adds up to the measured commit time |
| X4 | Bulk: 1.2(a), then (b) | `storage-efficiency-study/empirical/b2_insert_scaling.py`, `storage-efficiency-study/design/quant-bulk-commit-linear/marks.py`, `storage-efficiency-study/design/quant-bulk-commit-linear/model.py` | 2,000-instance commit ≤ 18 s with (a), ≤ 12 s with (b); identical allocation marks |
| X5 | Read stack 1.7 + 1.10 + 1.11 + 1.6 end to end | `storage-efficiency-study/empirical/f_reads.py`, `storage-efficiency-study/design/quant-stored-ref-fast-path/bench2.cpp`, `storage-efficiency-study/design/quant-structural-read-memo/bench.cpp`, `storage-efficiency-study/design/quant-identity-and-view-caches/m_decompose.py`, `storage-efficiency-study/design/quant-schema-definition-cache/expA_read_decomposition.py` | `try_get` at 10k ≤ 35 µs; `instance_reading` ≤ 150 µs; identical result checksums |
| X6 | Query path 1.9 | `storage-efficiency-study/design/quant-query-candidate-path/m_paired.py`, `storage-efficiency-study/design/quant-query-candidate-path/m_robust.py` | find at 10k ≤ 0.8 s; identical order and metadata in a randomised equivalence test |
| X7 | Memory items 1.5, 1.12, 1.13 | `storage-efficiency-study/design/quant-registry-lazy-commit/mem_attrib.py`, `storage-efficiency-study/design/quant-page-start-allocation-index/live_memory.py`, `storage-efficiency-study/design/quant-compact-history-catalog/heap_probe.py` | private memory at open falls ≥ 500 MiB; writer-txn delta ≤ 2 MiB at 10k; ≤ 150 B per revision |
| X8 | Writer mutation 1.8 is byte-identical | `storage-efficiency-study/design/quant-writer-mutation-amplification/make_overlays.py`, `storage-efficiency-study/design/quant-writer-mutation-amplification/run_ablation.sh` | equal allocation-sequence and content hashes; B+ CPU per commit ≤ 0.7x |
| X9 | Recovery rebuild 1.14 | `storage-efficiency-study/design/layout-version-gate/rebuild_cost.py`, `storage-efficiency-study/design/layout-version-gate/compare_at.py` | 4,000-commit rebuild in minutes and under 1 GB; every `at(change)` equal; bytes equal to the original |
| X10 | Dead-object census after 2.3 and framing after 2.4 | `storage-efficiency-study/design/quant-in-txn-dead-object-reuse/dead_census.py`, `storage-efficiency-study/design/quant-compact-allocation-framing/quant.py` | 0 dead allocations in bulk generations; framing bytes as computed |
| X11 | Compression qualification (only if D4 = yes) | `storage-efficiency-study/design/quant-sealed-segment-compression/measure_real.py`, `storage-efficiency-study/design/quant-sealed-segment-compression/cold_read.py`, plus a VM hard-reset loop with a CRC sweep of every sealed segment | zero CRC failures over many forced resets; cold reads measured with an evicted cache |
| X12 | Open time after 2.1 and 2.2 | `storage-efficiency-study/empirical/e2_open_time.py`, `storage-efficiency-study/design/quant-anchor-commit-record/m_open.py` | per-generation slope and error order equal to today's on damaged fixtures |

For every format-changing item, also run the SHR-45/47/48 suites once per supported layout, and add a live-vs-replay byte-equality check (ENG-21).

---

## Appendix A. Refuted, doubtful or withdrawn

- **cold-history-rebase (refuted).** It is delivered as a rebuild into a successor incarnation, which sets `ready=0` and later `replaced` in the shared root (`native_open.h:1086`; `segment_files.h:1527-1530`). Lock-free read-only processes, which take no lock (SHR-50; `native_open.h:1753-1755`), would see `rebuilding` and `replaced` on a healthy database, and concurrent read-write opens would get `busy`. Deleting the predecessor cannot be proven safe. Variant J reads the journal on the history read path, violating SHR-56. Step 2 needs cross-set addressing that does not exist. Its sparse-checkpoint and delta representation is folded into 3.4.
- **tier-va-arena (doubtful).** Measured ≈0% read gain after 1.7; registry lookups are 1-2% of a get. The 512 MiB win belongs to 1.5, and the 0.3 ms open win belongs to 1.16. The FrozenReplay pin swap needs two mappings per segment number.
- **layout-version-gate, migration half (withdrawn).** Migrating by full rebuild is infeasible today (O(n²) time, tens of GB of RAM), and any automatic trigger changes reader refusals. See D2 and 1.14.
- **equality-value-index step 2.** A persisted automatic index adds +11 to +37% to every update commit, against the space goal. Declared indexes are an API addition.
- **retire-replaced-working-sets, original condition.** An exclusive open lock does not prove that no lock-free reader has the files mapped. Replaced by the boot-gated variant (1.15).
- **persistent-writer-context: per-operation retry and protection downgrade/restore.** The retry is unsound, because TableStore state and Access records advance mid-operation (`table_store.h:476-481, 515-519`). Files has no protection restore (`gyldan-files/include/gyldan/files/files.h:191-200`).
- **bulk-commit-linear: 2^r over-preparation and `prepare_for`.** Both leave unused preallocation or scan all history.
