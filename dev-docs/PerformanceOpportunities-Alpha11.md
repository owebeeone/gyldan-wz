# GyldanDB Performance Improvement Plan — Precursor Specification (Post-Alpha 11)

**Status:** Phases A, B, C, and D-4a implemented, benchmarked, and pushed on `main`; Phase E (#6a/#6b) and follow-ups remaining. See [`PerformanceWorkStatus-003-PhaseABC.md`](PerformanceWorkStatus-003-PhaseABC.md) for measured results and newly discovered items.
**Target branch:** `main`
**Release line and level:** GyldanDB alpha (per workspace release compatibility policy in [`AGENTS.md`](../AGENTS.md)).
**Date:** 2026-12-03

---

## 1. Purpose, Scope, and Baseline

This document specifies six independent, non-format-breaking optimization workstreams identified on `main` after the Alpha 10/11 bulk-write, leaf-batching, root-writer reuse, and fixed-view read-reuse landings. It serves as the technical precursor to formal implementation plans: each section nominates the exact repositories, files, symbols, data structures, algorithms, invariants, failure/replay semantics, and expected gains.

### 1.1 Constraints

- **No journal wire-format changes** (normal open, replay, and recovery remain byte-compatible with Alpha 11 journals).
- **No model-semantics changes** (identical UUIDs, `InternId` assignment order, `CreationNumber` order, historical `at(version)` views, validation errors, and durability points).
- **No weakening of durability or authority guarantees** (`FlushFileBuffers` / `fsync`, exclusive writer leases, and process/fork guards stay intact).

### 1.2 Inspected Workspace Baseline

| Repository | Revision | Role in This Plan |
| --- | --- | --- |
| Workspace root (`gyldan-wz`) | `cf64f3d` (Alpha 11) | Lock and benchmark baselines |
| `gyldan-journal` | `0246714` | Workstream 1 (staging buffer) |
| `gyldan-engine` | `92ee053` | Workstreams 2, 3, 5 (validation, batch intern/instance, create staging) |
| `gyldan-bplus-tree` | `ee9a2ff` | Workstream 3 (sorted batch insert for `AdoptedByteKeys` & `FixedKeys`) |
| `gyldan-shared` | `9db92dc` | Workstream 3 (native writer replayable `intern_batch`) |
| `gyldan-store` | `8feaba2` | Workstream 4a (Release checking policy) |
| `gyldan-object-table` | `bfb89f2` | Workstream 4b (`AddressIndex::Cache` selective invalidation) |
| `gyldan-generations` | `22d76c9` | Workstream 4b (per-transaction segment-view / target memo) |
| `gyldan-mapped` | `39be3d1` | Workstream 4b (`SegmentFiles::view()` memoization) |
| `gyldan-shared-py` | `e1236d1` | Workstream 6 (native `create_typed_instances` & chunked scan cursor) |
| `gyldan-python` | `99a377e` | Workstream 6 (`ObjectHandle.create_many` & chunked scan adapter) |

### 1.3 Reference Measurements

All gain estimates are grounded in workspace Windows x64 Release measurements:

- Checked vs. unchecked commit profiles: [`PerformanceWorkStatus-001/prof/r6/report.txt`](PerformanceWorkStatus-001/prof/r6/report.txt) (1,409 commit samples; 2,725 total) vs. [`PerformanceWorkStatus-001/prof/r6u/report.txt`](PerformanceWorkStatus-001/prof/r6u/report.txt) (1,119 commit samples; 2,285 total).
- Staging vs. commit breakdown on 1,000 two-field typed inserts: [`BulkWriteOptimization-Plan.md`](BulkWriteOptimization-Plan.md) (~150 ms staging after typed-staging reuse; ~500 ms commit prior to Alpha 10/11 leaf batching).
- Warm read and LMDB comparison baselines: [`FixedRowMetadataReuse-Verdict.md`](FixedRowMetadataReuse-Verdict.md) (1,000 warm shuffled point reads: 7.52 ms vs. 0.29 ms LMDB = 26×; 1,000 warm scan rows: 13.33 ms vs. 0.24 ms LMDB = 56×; 1,000 inserts in one durable commit: 1,082 ms pre-bulk-opt vs. 2.26 ms LMDB; 128 single-row durable commits: 2,030 ms vs. 224 ms LMDB = 9.1×).

---

## 2. Executive Comparison & Expected Gains

| # | Workstream | Primary Phase | Est. Phase Reduction | Est. 1k-Insert Total Impact | Warm / Cold Read Impact | Effort / Risk | Evidence Basis |
| :- | :--- | :--- | ---: | ---: | ---: | :--- | :--- |
| **1** | Journal `add_batch` $O(1)$ append (fix $O(N^2)$ copy) | Staging | **10–23%** (~15–35 ms) | **5–12%** | — | Low / Low | ~320k redundant heap alloc/free pairs & ~30–40 MB copies per 1k inserts |
| **2** | Transaction-scoped schema validation cache | Staging | **10–18%** (~15–25 ms) | **5–10%** | — | Low–Med / Low | Removes ~40k–60k `PendingTrie` lookups; scales with field count |
| **3** | Batched `Index::instance` rows + UUID `intern_batch` | Commit | **35–50%** | **20–30%** | — | Med / Low–Med | `intern_uuid` + unbatched `instance` are ~45–55% of remaining commit CPU |
| **4a** | Release `Checking::unchecked` | Commit + Cold Read | **~21% commit** *(measured)* | **~12–16%** | **~1.5–2×** cold reads | Low / Policy | Directly measured (`r6` 1,409 → `r6u` 1,119 commit samples) |
| **4b** | *Alt:* Selective `AddressIndex::Cache` + tx segment-view memo *(keeps `checked`)* | Commit + Cold Read | **15–22% commit** | **9–15%** | **~1.4–1.8×** cold reads | Med / Med | `AddressIndex` ~6–10% + `SegmentView`/ref memo ~10–15% in `r6` |
| **5** | Eliminate redundant `PendingDelta` copies in `Transaction::create` | Staging | **5–10%** (~8–15 ms) | **2–5%** | — | Very Low / Very Low | ~15-line guard; scales linearly with scalar field count |
| **6a** | Batched `create_many` across Python↔C++ bridge | Staging (Python) | **25–40%** (~40–60 ms) | **15–20%** | — | Med / Low | Collapses 2,000+ CPython↔C++ crossings + UUID formatting into 1 |
| **6b** | Chunked raw-row scan cursor | Warm Scans (Python) | **60–80%** scans | — | **3–5×** warm scans (56× → ~10–20× LMDB) | Med / Low | Warm scans incur 0 storage fetches; ~100% CPython bridge/wrapper cost |

### Compound Effect Summary

Staging and commit costs add linearly while improvements within the same phase compound:

- **1,000-row single durable commit:**
  - **C++ only (#1–#5, zero public API change):** **~45–60% total reduction (~2×–2.5× faster)**.
  - **C++ + `create_many` (#1–#6a):** **~55–70% total reduction (~2.5×–3.3× faster)**.
- **Warm 1,000-row scans:** **#6b** yields **~3×–5×** (13.3 ms → ~2.5–5 ms).
- **128 single-row durable commits:** Dominated by NTFS `FlushFileBuffers` (~1.7 ms/fsync); CPU workstreams recover **~10–20%**.
- **Structural floor vs. LMDB:** Even after these workstreams, LMDB writes one raw `bytes -> bytes` entry into 4 KiB pages (~100–200+ keys/leaf) with no schema, UUID interning, per-field indexing, or journal history. Closing the remaining gap requires format-level work documented in [`STORAGE_EFFICIENCY_STUDY.md`](STORAGE_EFFICIENCY_STUDY.md) (higher default `bplus_node_size` above 14, in-transaction dead-object reuse, compact allocation framing, and reduced per-record index fanout).

---

## 3. Detailed Workstream Specifications

---

### Workstream 1: Eliminate $O(N^2)$ Buffer Cloning in Journal Staging

#### Problem Statement

In [`gyldan-journal/include/gyldan/journal/writer.h:222-292`](../gyldan-journal/include/gyldan/journal/writer.h#L222-L292), every call to `WriterState::add_batch` begins with:

```cpp
Pending candidate = state;
```

`Pending::buffer` is a `std::vector<base::Bytes>` accumulating staged records up to `WriterOptions::buffer` (default 64 KiB in [`types.h:340-342`](../gyldan-journal/include/gyldan/journal/types.h#L340-L342)). For two-field typed inserts (~3 records / ~270 B per create), a chunk holds ~220 creates (~660 `base::Bytes` vectors). Deep-copying `state.buffer` on every `add_batch` executes $\sum_{k=1}^{220} 3k \approx 72{,}000$ heap allocations/frees per 64 KiB chunk (~320,000 per 1,000 inserts).

#### Nominated Files & Symbols

- [`gyldan-journal/include/gyldan/journal/format.h:105-128`](../gyldan-journal/include/gyldan/journal/format.h#L105-L128) — `encode_records(...)`
- [`gyldan-journal/include/gyldan/journal/writer.h:40-47, 222-292`](../gyldan-journal/include/gyldan/journal/writer.h#L222-L292) — `detail::Pending`, `detail::WriterState::add_batch(...)`
- `gyldan-journal/tests/` — add fault-injection & large-batch regression tests

#### Data Structures

1. **Generalize `encode_records` input** in `format.h`:
   - Add an overload (or templated range helper) `encode_records(TransactionId id, ChunkIndex index, std::span<const base::ByteView> records)` and keep `encode_records(..., const std::vector<base::Bytes> &)` delegating or sharing the exact same body.
2. **Keep `detail::Pending` unchanged in layout**, or optionally store a single contiguous byte slab plus record-length table in a future pass; for this minimal fix, keeping `std::vector<base::Bytes> buffer` avoids touching `flush()`/`commit()`.

#### Algorithm (`WriterState::add_batch`)

1. **Up-front size validation:** Reject any `record.size() > payload_limit - 32` with `TooLarge(Oversize::record)` before touching state.
2. **Compute total incoming framed bytes:** `std::size_t added = 0; for (auto r : records) added += 4 + r.size();` (with overflow-safe check).
3. **Fast path — no flush required** (`state.buffered <= payload_limit - added` and `(state.buffered - 28) + added < raw(options.buffer)`):
   - Allocate `std::vector<base::Bytes> owned;` with `owned.reserve(records.size())` and copy only the new `records` (typically 1–3 items).
   - Call `state.buffer.reserve(state.buffer.size() + owned.size());` (only fallible step on `state.buffer`; if it throws, `state` is untouched).
   - Commit in a `noexcept` block: move-append `owned` into `state.buffer` (`std::make_move_iterator`) and set `state.buffered += added;`.
   - Complexity: **$O(k)$** where $k = \text{records.size()}$ (typically 1–3), **0 copies of existing `state.buffer`**.
4. **Slow path — at least one flush triggered** (occurs once per ~64 KiB):
   - Maintain a lightweight `std::vector<base::ByteView> chunk_views` seeded with non-owning views of `state.buffer` (no byte copies!).
   - Track local scalar copies `index = state.index`, `count = state.count`, `buffered = state.buffered`, `first = state.first`, `first_frame = state.first_frame`, `frame = next_frame`, and `std::vector<base::Bytes> frames`.
   - Walk `records`: whenever `buffered > payload_limit - 4 - r.size()` flush `chunk_views` into `frames` via `encode_frame(frame, encode_records(id, ChunkIndex::of(index), chunk_views))`, clear `chunk_views`, reset `buffered = 28`, advance `index`/`count`/`frame`; append `r` to `chunk_views`, update `buffered`, and flush again if `buffered - 28 >= raw(options.buffer)`.
   - Materialize only the remaining post-flush tail (`std::vector<base::Bytes> tail`) from the surviving `chunk_views` (guaranteed strictly smaller than `options.buffer`, and empty when flushed on boundary).
   - Emit `file.append(encoded)` for each frame in `frames` (setting `health = WriterHealth::stopped` on I/O failure).
   - On success, install `state.buffer = std::move(tail)` and the updated scalar fields (`noexcept`).

#### Invariants & Verification

- **Exception safety:** Any `std::bad_alloc` or `TooLarge` before `file.append` leaves `state` and `next_frame` bitwise unchanged. Any `file.append` failure transitions `health` to `WriterHealth::stopped`.
- **Tests:** Inject allocation failure during `add_batch` (fast path and flush path), verify byte-identical journal output vs. baseline on 1,000-record commits, and verify `Oversize::record` mid-batch leaves prior buffered records intact.

---

### Workstream 2: Transaction-Scoped Schema Validation Cache

#### Problem Statement

During staging, [`Transaction::create`](../gyldan-engine/include/gyldan/engine/transaction.h#L646-L660) and [`Transaction::set`](../gyldan-engine/include/gyldan/engine/transaction.h#L584-L592) call `schema::validate_slot(...)` → [`schema::validate_value(...)`](../gyldan-engine/include/gyldan/engine/schema.h#L505-L529). Because `Transaction::SchemaReader` does not provide `read_index::derived_of(...)`, `validate_value` recomputes:

1. `detail::definition_refs(view, concept_id, Purpose::reading)` — walks `ancestry_direct` + `own_refs` + sorts `extends`/`properties` keys;
2. `detail::definition(view, reference->second, reference->first, true)` — executes 9 `try_get` lookups against `Transaction`'s `PendingTrie` caches, reparsing `property_type`, `default`, `shape`, `element_type`, `value_type`, and `validator`.

For 1,000 two-field inserts, this performs ~40,000–60,000 `PendingTrie` lookups plus repeated string parsing and validator construction for the exact same immutable concept schema.

#### Nominated Files & Symbols

- [`gyldan-engine/include/gyldan/engine/transaction.h:57-76, 171-254, 431-450, 581-685`](../gyldan-engine/include/gyldan/engine/transaction.h#L57-L76) — `Transaction`, `Transaction::SchemaReader`, `Transaction::create`, `Transaction::set`
- [`gyldan-engine/include/gyldan/engine/schema.h:239-310, 504-530`](../gyldan-engine/include/gyldan/engine/schema.h#L504-L530) — `validate_value`, `detail::validate_definition_value`, `detail::read_validator`

#### Data Structures

Add a transaction-private validation cache on `Transaction`:

```cpp
struct CachedPropertyValidation {
    core::PropertyDefinition definition;
    std::optional<validator::CompiledRule> compiled_validator; // if validator text is present
};

struct CachedConceptValidation {
    // Sorted vector or flat hash map by property name (small N: typically 2–32 properties).
    std::unordered_map<std::string, CachedPropertyValidation, StringHash, std::equal_to<>> properties;
};

struct ValidationCache {
    bool schema_dirty = false;
    std::unordered_map<core::Uuid, CachedConceptValidation> concepts;
};
mutable ValidationCache validation_cache_;
```

*(Note: Verify the exact compiled validator type in `gyldan-validator/include/gyldan/validator/validator.h` during implementation planning; caching `PropertyDefinition` alone already removes all 9 `try_get`s and `ancestry`/`own_refs` walks, and caching the compiled validator removes regex/rule recompilation on validated fields.)*

#### Algorithm

1. **Dirty tracking (conservative and exact):**
   - Set `validation_cache_.schema_dirty = true` and `validation_cache_.concepts.clear()` whenever `accept(...)` admits any operation that:
     - creates a `core::builtins::concept_id` or `core::builtins::property_id` instance, OR
     - writes/removes a slot on an instance whose concept is `concept_id` or `property_id`, OR
     - installs `staged_schema_` (`set_staged_schema`).
2. **Lookup on `validate_slot` / `validate_value` for ordinary records (`!validation_cache_.schema_dirty`):**
   - Check `concept_id != core::builtins::concept_id && concept_id != core::builtins::property_id`.
   - Look up `concept_id` in `validation_cache_.concepts`.
   - On miss: resolve once from `base_` (using `base_`'s `DerivedSet` via `schema::all_property_definitions` if healthy, or falling back to `detail::definition_refs` + `detail::definition(..., for_write=true)` so damaged sibling definitions preserve exact single-property error behavior!). Only cache a concept if all its definitions resolve cleanly; otherwise fall through to the ordinary per-property `validate_value`.
   - On hit: look up `property` by `std::string_view` (zero string allocation via transparent hash). If absent, throw `ValueFault::wrong_value_kind`. Run `detail::validate_definition_value(cached.definition, value)`. If `value` is a non-null reference, still check target existence and `concept_is_a` against the current `SchemaReader` (since target instances may be newly created in `pending_`).
3. **Fallback when `schema_dirty == true`:** Run the existing `schema::validate_slot` unchanged.

#### Invariants & Verification

- **Damaged-schema fidelity:** If a concept has a damaged sibling property that is *not* being written, a failed whole-concept populate must not throw prematurely; it falls back to per-property resolution, matching [`schema.h:475-492`](../gyldan-engine/include/gyldan/engine/schema.h#L475-L492).
- **Tests:** Same-transaction schema edit + data create (verifies invalidation), rollback of a failed schema edit (verifies cache doesn't retain unaccepted schema), reference targets created earlier in the same transaction, damaged sibling property test, and wide-schema (20-property) benchmark.

---

### Workstream 3: Batch Fresh `Index::instance` Rows and UUID `intern()` on Commit

#### Problem Statement

Alpha 10/11 batched `Index::creation`, `Index::concept_creation`, and fresh scalar `Index::slot` rows through `put_fresh` / `BPlusTree::insert_sorted`, and skipped `Pool` updates (`92ee053`). Two major unbatched paths remain in [`ModelLayout::try_create_batch`](../gyldan-engine/include/gyldan/engine/model_layout.h#L434-L479) and [`UnitStorage::Writer::intern`](../gyldan-engine/include/gyldan/engine/storage.h#L465-L488):

1. Every new UUID in `try_create_batch` calls `writer.intern(...)` individually → one `InternForward::find`, one `Pool::prepare_unpooled`, one `InternForward::prepare_insert`, one `InternReverse::prepare_insert`, and **one `Binding::Mutation::commit()`** (allocating/updating radix directory nodes) *per UUID*. For 1,000 inserts, that is 1,000 separate B+ tree mutations and 1,000 radix directory commits.
2. Every record in `try_create_batch` still calls `require_absent_instance_key(writer, id)` (one B+ `writer.get()`) and `write_instance_row(writer, ...)` (one unbatched `writer.put()`). Yet a brand-new `InternId` is guaranteed absent from `Index::instance`, and sequential `InternId`s produce strictly ascending `Index::instance` keys.

#### Nominated Files & Symbols

- [`gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h:825-895, 1016-1044`](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L825-L895) — generalize `prepare_sorted_prefix` / add `prepare_sorted_batch` for `AdoptedByteKeys<B>` and `FixedKeys<B, K>`
- [`gyldan-engine/include/gyldan/engine/storage.h:97-101, 465-530`](../gyldan-engine/include/gyldan/engine/storage.h#L465-L530) — `UnitStorage::Writer::intern_batch(...)`
- [`gyldan-engine/include/gyldan/engine/model_layout.h:434-479`](../gyldan-engine/include/gyldan/engine/model_layout.h#L434-L479) — `ModelLayout::try_create_batch(...)`
- [`gyldan-shared/include/gyldan/shared/native_store.h:213-223, 389-412, 541-585`](../gyldan-shared/include/gyldan/shared/native_store.h#L213-L223) — `NativeUnitStorage::Writer::OperationKind::intern_batch`, `intern_batch(...)`, replay verification
- [`gyldan-shared/include/gyldan/shared/native_factory.h`](../gyldan-shared/include/gyldan/shared/native_factory.h) — forward `intern_batch(...)`

#### Data Structures

1. **In `UnitStorage::Writer` (`gyldan-engine/include/gyldan/engine/storage.h`):**
   ```cpp
   struct InternResult {
       InternId id;
       bool created; // true iff newly assigned by this batch (cannot already exist in Index::instance)
   };
   ```
   Method signature:
   ```cpp
   std::vector<InternResult> intern_batch(std::span<const KeyView> keys);
   ```
2. **In `NativeUnitStorage::Writer` (`gyldan-shared/include/gyldan/shared/native_store.h`):**
   - Extend `OperationKind` with `intern_batch`.
   - Extend `Operation` with:
     ```cpp
     std::unique_ptr<std::vector<std::vector<std::byte>>> intern_keys{};
     std::unique_ptr<std::vector<InternId>> intern_results{};
     ```
   - Reuse the existing `InternIds` writer-local cache (`intern_ids_`): cache hits resolve immediately without entering the batch; misses are deduplicated in authored order, passed as one `OperationKind::intern_batch`, and cached once resolved. On segment-capacity retry (`restore`), replay checks `result_ids == *operation.intern_results` identically to single `intern`.

#### Algorithms

##### A. Generalized Leaf-Batched Sorted Insert in `gyldan-bplus-tree`

Currently `prepare_sorted_prefix` ([`bplus_tree.h:825`](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L825)) requires `DirectByteKeys<B>`. Extend it into a shared helper `prepare_sorted_entries(Mutation &operation, TreeId owner, const Root &root, EntryRange entries)` (callable inside an existing caller-owned `Mutation`!) supporting:

1. **`AdoptedByteKeys<B>`** (used by `InternForward`, entries are `(KeyView probe, CanonicalKey ref, InternId value)` sorted lexicographically by `probe`):
   - Descend once to leaf via `path(operation, owner, root, first_probe, leaf)`.
   - Compute nearest right-sibling fence `upper`.
   - Insert consecutive ascending entries into `leaf.entries` using `ref` directly (already prepared by `Pool::prepare_unpooled`) until `leaf.entries.size() == limit`, `key >= upper`, or duplicate hit; then call `write(operation, leaf)` once.
2. **`FixedKeys<B, K>`** (used by `InternReverse`, entries are `(InternId key, Binding::Ref value)` sorted ascending by `InternId`):
   - Same leaf-filling loop, comparing fixed keys directly in memory (zero segment reads for key comparison!).
   - Because all freshly minted `InternId`s are strictly greater than every existing key in `InternReverse`, every iteration hits the rightmost leaf and fills up to `limit` (14+ entries) per single leaf write and split.

##### B. `UnitStorage::Writer::intern_batch(std::span<const KeyView> keys)`

1. Validate `open()`.
2. First pass (authored order, deduplicating duplicates within `keys` via an in-memory map `std::unordered_map<std::string_view, std::size_t>`):
   - Probe `find_intern(key)` for each unique key.
   - If found: record `{*found, /*created=*/false}`.
   - If absent: verify `next_intern_` has room (`misses <= max - next_intern_`), assign `id = InternIdCodec::from_external(next_intern_ + miss_index)` in **exact authored order**, and record `{id, /*created=*/true}` in `misses`.
3. If `misses.empty()`, return immediately.
4. Open **one** `Binding::Mutation operation(writer_);`:
   - Prepare canonical byte blobs once per miss: `canonical[i] = Pool::prepare_unpooled(operation, misses[i].key)`.
   - Build `forward_entries` = `(misses[i].key, canonical[i], misses[i].id)` and sort lexicographically by `key`.
   - Call `InternForward::prepare_sorted_batch(operation, intern_forward_id, interns_, forward_entries)`.
   - Build `reverse_entries` = `(misses[i].id, canonical[i].reference(operation))` (already strictly sorted ascending by `InternId`!).
   - Call `InternReverse::prepare_sorted_batch(operation, intern_reverse_id, intern_values_, reverse_entries)`.
   - Commit the single `Mutation`: `std::move(operation).commit();`, install `interns_`, `intern_values_`, and `next_intern_ += misses.size()`.

##### C. `ModelLayout::try_create_batch`

1. Collect all unique concept UUIDs (typically 1) and all instance UUIDs into `pool_uuid(...)` keys and call `writer.intern_batch(...)` once (when supported via `requires`).
2. Pre-reserve `std::vector<typename Writer::FreshRow> rows;` with `creations.size() * 3` capacity (`Index::instance` + `Index::creation` + `Index::concept_creation`).
3. For each creation:
   - If `!id_result.created`: run `require_absent_instance_key(writer, id_result.id)` (preserving duplicate-creation refusal!).
   - If `id_result.created`: skip `writer.get()` — a brand-new `InternId` cannot have an existing `Index::instance` row.
   - Emit `Index::instance` row `(prefix(Index::instance, id), cell)` AND both creation index rows (`Index::creation`, `Index::concept_creation`) into `rows`.
4. Submit all $3N$ rows in one `writer.put_fresh(std::move(rows))` call, followed by `write_next_creation(writer, order)`.

#### Invariants & Verification

- **Exact `InternId` determinism:** Misses receive sequential `InternId`s in exact authored order, identical to sequential `intern()`.
- **Retry/replay safety:** Test capacity rollover mid-`intern_batch` (4 MiB segments) and injected replay `InternId` mismatch (must close writer without publication).
- **Duplicate/conflict checks:** Test batch containing a duplicate instance UUID (both pre-existing and duplicated within the same batch) and verify `ValueFault::conflicting_definition`.

---

### Workstream 4: Reduce Checked-Storage Overhead (Policy Option 4a vs. Cache Option 4b)

#### Problem Statement

Release builds compile with [`store::default_check = Checking::checked`](../gyldan-store/include/gyldan/store/default_check.h#L9). In [`r6/report.txt`](PerformanceWorkStatus-001/prof/r6/report.txt), `StoredRef::load` (25.8% incl.), `TableStore::bind_fixed` (14.6%), `SegmentFiles::view` (12.8%), `AddressIndex::containing` (12.4%), and `validate_lease` (9.4%) dominate CPU overhead. Switching to `Checking::unchecked` in [`r6u/report.txt`](PerformanceWorkStatus-001/prof/r6u/report.txt) directly cut commit samples from 1,409 → 1,119 (**−20.6%**).

Two mutually exclusive (or staged) options exist:

#### Option 4a: Ship Release Production Builds with `Checking::unchecked`

- **Nominated file:** [`gyldan-store/include/gyldan/store/default_check.h`](../gyldan-store/include/gyldan/store/default_check.h#L9) (plus CMake build option in `gyldan-store/CMakeLists.txt` and `gyldan-shared-py/CMakeLists.txt`).
- **Mechanism:** Select `Checking::unchecked` in Release builds (while keeping `Checking::checked` in Debug and dedicated checked CI/test profiles, using the existing `GYLDAN_TEST_UNCHECKED` mechanism inverted or parameterized via `GYLDAN_STORAGE_CHECKING=checked|unchecked`).
- **Safety boundary:** External/on-disk boundaries remain fully validated (catalog common headers, journal frame CRCs, segment seal certificates, root head checksums, and recovery admission). Only redundant per-pointer in-memory holder/envelope/self-ref checks inside trusted C++ data structures are compiled out.
- **Expected gain:** **~21% commit** (measured), **~1.5–2× cold reads**, zero runtime memory overhead.

#### Option 4b: Keep `Checking::checked` and Fix the Two Thrashing Caches

If `Checking::checked` must stay on in Release:

##### Nominated Files & Symbols

- [`gyldan-object-table/include/gyldan/object_table/detail/address_index.h:125-229`](../gyldan-object-table/include/gyldan/object_table/detail/address_index.h#L125-L229) — `AddressIndex::insert`, `AddressIndex::Cache`, `AddressIndex::containing`
- [`gyldan-object-table/include/gyldan/object_table/table_store.h:695-785`](../gyldan-object-table/include/gyldan/object_table/table_store.h#L695-L785) — `open_envelope`, `bind_fixed`, `validate_holder`
- [`gyldan-mapped/include/gyldan/mapped/segment_files.h:962-1002`](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L962-L1002) — `SegmentFiles::view`
- [`gyldan-generations/include/gyldan/generations/store.h`](../gyldan-generations/include/gyldan/generations/store.h) — `GenerationStore::transaction` / `published` segment-view cache

##### Data Structures & Algorithms

1. **Selective invalidation in `AddressIndex::Cache`:**
   - **Root cause:** `AddressIndex::insert(address, value)` increments `revision_`, and `containing(..., Cache &)` resets `cache.occupied_ = 0` whenever `cache.revision_ != revision`. Every allocation wipes the entire 64-entry cache.
   - **Data structure:** Add a bounded lock-free ring buffer (e.g., 32 entries) on `AddressIndex` recording recent mutation intervals `{std::uint64_t rev; std::uintptr_t first; std::uintptr_t last;}` where `[first, last]` is the exact range `[address, address + value->size - 1]` plus the predecessor entry's end if cleared.
   - **Algorithm:** On `containing(..., cache)`, if `revision != cache.revision_`:
     - If `(revision - cache.revision_) / 2 <= ring_capacity` (no ring wrap): scan only the `(revision - cache.revision_) / 2` new intervals; clear a cached bit in `cache.occupied_` only if the cached `entry.address` falls in `[first, last]` OR `entry.value == nullptr` (a negative lookup could now hit the newly inserted range) OR `entry.address >= first` and `entry.value->first < first` (a new allocation inserted between `entry.value->first` and `entry.address` changes `floor()`!). Update `cache.revision_ = revision`.
     - Otherwise (ring wrapped): fall back to full `cache.occupied_ = 0`.
   - **Exactness note:** Because bump allocations are strictly monotonic above all prior allocations in the active segment, existing published/earlier-allocated entries almost never have `entry.address >= first`, so **>95% of cache entries survive across allocations** while preserving 100% exact `floor()` semantics even under overlapping/reused addresses.
2. **Per-transaction / per-view `SegmentView` memo:**
   - **Data structure:** Small direct-mapped array on `GenerationStore::transaction` (and `published` view), e.g., `std::array<CachedSegment, 8>` keyed by `SegmentNumber`, storing `{SegmentNumber number; generations::SegmentView view; bool valid;}` (invalidated on `rewind` or segment seal/remap).
   - **Algorithm:** `segment_of(location)` checks the 8-entry memo before calling `Space::view(space, segment)` (eliminating 4+ atomic acquire loads + `SlotTable` pointer chase on every read). Under fault-injecting test spaces (`Space::view` throws), bypass or validate admission on first touch per segment per transaction.

---

### Workstream 5: Eliminate Redundant `PendingDelta` Copies in `Transaction::create`

#### Problem Statement

In [`gyldan-engine/include/gyldan/engine/transaction.h:628-661`](../gyldan-engine/include/gyldan/engine/transaction.h#L628-L661):

1. Every `create()` constructs a full throwaway `raw = delta` copying/inserting every initial slot into `PendingTrie`, then wraps it in `std::make_shared<const PendingDelta>(std::move(raw))` (line 638).
2. Inside the initial-properties loop (line 655), every single property allocates `std::make_shared<const PendingDelta>(delta)` and constructs a `View` to call `position_for_set(...)` — even though [`position_for_set` line 319](../gyldan-engine/include/gyldan/engine/transaction.h#L319-L324) immediately returns `std::nullopt` whenever `slot.key.is_none()`.

#### Nominated Files & Symbols

- [`gyldan-engine/include/gyldan/engine/transaction.h:616-684`](../gyldan-engine/include/gyldan/engine/transaction.h#L616-L684) — `Transaction::create(...)`
- [`gyldan-engine/include/gyldan/engine/schema.h:505-529`](../gyldan-engine/include/gyldan/engine/schema.h#L505-L529) — optional overload `validate_value_for_concept(view, concept_id, property, value)`

#### Algorithm

1. **Guard `position_for_set`:**
   ```cpp
   const auto position = slot.key.is_none()
       ? std::nullopt
       : position_for_set(with_pending(std::make_shared<const PendingDelta>(delta)), selected, slot);
   ```
   Eliminates $F$ `PendingDelta` copies + `shared_ptr` allocations per $F$-field scalar create.
2. **Avoid building `raw` for ordinary records:**
   - When `ordinary_record` (`concept_id != concept_id && concept_id != property_id`), none of the initial slots can alter schema metadata, and no property validation reads sibling initial slots of the newly created record (only self-reference target existence checks `concept_of(instance)`).
   - Therefore, validate each initial property against a lightweight `SchemaReader` backed by `delta_with_instance` (just `pending_->with_instance(instance, concept_id)`, or passing `concept_id` directly), skipping the `raw` trie construction completely for ordinary records. Keep `raw` only for `concept_id == builtins::concept_id || concept_id == builtins::property_id` (where `property_type` + `default` + `validator` cross-validate within the same `create`).

#### Invariants & Verification

- **Self-reference edge case:** Creating an ordinary record with a reference property pointing to *itself* (`instance`) still succeeds because `instance` is present in `delta_with_instance` (`concept_of(instance)` returns `concept_id`).
- **Tests:** Existing `gyldan-engine` transaction/schema suites + explicit self-referencing create test + concept/property create cross-validation tests.

---

### Workstream 6: Batch Python↔C++ Bridge Crossings (Bulk Creates & Warm Scans)

#### Problem Statement

1. **6a — Bulk typed creates:** In [`gyldan-python/src/gyldan/objects.py:460-507`](../gyldan-python/src/gyldan/objects.py#L460-L507) and [`gyldan-shared-py/native/core_provider.h:1299-1322`](../gyldan-shared-py/native/core_provider.h#L1299-L1322), each `handle.create("Book", ...)` crosses the CPython↔C++ bridge twice (`create_typed_instance` + `_sync_transaction`), marshals a Python list of 3-tuples, formats the created UUID to a Python string, acquires/releases the connection mutex, and builds a full generated-object wrapper.
2. **6b — Warm scans:** In [`FixedRowMetadataReuse-Verdict.md`](FixedRowMetadataReuse-Verdict.md), scanning 1,000 warm two-field rows takes **13.33 ms** vs. **0.24 ms** for LMDB (**56×**) while performing **zero** read-index storage fetches. Virtually 100% of the time is spent in per-row CPython cursor stepping, UUID text allocation (`compact->instance.text()`), wrapper instantiation, and per-attribute lookups.

#### Nominated Files & Symbols

- [`gyldan-shared-py/native/core_provider.h:928-964, 965-1050, 1299-1322`](../gyldan-shared-py/native/core_provider.h#L928-L964) — add `core_create_typed_instances` and `core_scan_scalar_chunk`
- [`gyldan-shared-py/src/gyldan_shared/core_provider.py:488-505, 551-562`](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L488-L505) — `_TypedCreatePlan.stage_many(...)` and chunked scan helper
- [`gyldan-python/src/gyldan/objects.py:425-525`](../gyldan-python/src/gyldan/objects.py#L425-L525) — `ObjectHandle.create_many(concept, rows, *, return_objects=True)` (or lazy wrapper list) and chunked `Query.values(...)` / `Query` scan acceleration

#### Data Structures & Algorithms

##### 6a. `create_many` Native Batch Operation

- **Python entry point:** `handle.create_many(concept, rows)` where `rows` is an iterable of mappings (or positional tuples matching schema field order).
- **Pre-encoding:** Validate and map property names **once** (resolving `facts = class_facts(cls)` and mapping column names to `(storage_name, property_type)` once outside the row loop, instead of per row).
- **Native op (`"create_typed_instances"`):**
  - Input: `(proof_capsule, expected_revision, column_names_tuple, rows_list_of_value_tuples)`.
  - Under a **single** connection mutex acquisition and single `handle.transaction_info()` check:
    - Validate `proof` once.
    - Loop over `rows`: build `std::vector<c::InitialProperty>` (reusing one pre-allocated vector across rows!), call `handle.create_instance(proof.concept_id, "", initial)`, and append the resulting `c::Uuid` to `std::vector<c::Uuid> created`.
    - Validate final `transaction_info()` once (`delta_rev == sum(1 + row_len)`), advance `proof.expected.logical_revision` once, and return `(created_uuid_strings_tuple, final_revision)` (or partial created list + error on mid-batch validation/staging failure so rollback registration remains exact).
- **Wrapper construction:** Register created IDs on the transaction; optionally support `return_objects=False` (returning UUIDs directly when callers don't need Python wrappers for bulk ingestion) or construct lightweight wrappers in a single pass with one `_sync_transaction()`.

##### 6b. Chunked Raw-Row Scan Cursor

- **Native op (`"cursor_next_chunk"` or generalized `read_committed_chunk`):**
  - Existing [`core_read_committed_page`](../gyldan-shared-py/native/core_provider.h#L971-L1050) already fetches `(Uuid, [field_values...])` in C++ without per-row bridge calls, but is capped at `limit <= 50` and re-runs `snapshot.find(...)` per page.
  - Attach a chunked fetch method directly to the existing native `CoreCursor` (`cursor_next_chunk(cursor, fields_tuple, chunk_size=256)`):
    - Under one connection mutex acquisition, advance the native `c::QueryCursor` up to `chunk_size` rows.
    - For each row, read the requested scalar `fields` directly from the pinned native view (hitting Engine's `ReadIndex` in C++ with zero Python crossings), and pack a Python list of tuples `[(uuid_str, val0, val1, ...), ...]`.
- **Python consumption:**
  - For read-only projections / `query(Book).values("title", "pages")`: yield the tuples directly (bypassing wrapper allocation completely).
  - For typed `ObjectHandle` fixed-view scans: pre-populate each row's verified fixed-view scalar cache from the chunk tuple so subsequent `row.title` / `row.pages` reads never cross back into C++.

#### Invariants & Verification

- **Atomicity / rollback on partial `create_many` failure:** If row $k$ fails validation or `StagingIOError`, preserve exact rollback/staging-failed state matching sequential `create()`.
- **Migration & alias safety:** Fall back to the ordinary path whenever migration vocabulary is present, callbacks are active, or non-scalar/reference properties are supplied (matching existing `CoreTypedCreateProof` admission rules).
- **Tests:** Interleaved mutations, rollback after `create_many`, mid-batch invalid value, mixed inherited concepts in chunked scans, and session-close invalidation.

---

## 4. Recommended Implementation & Qualification Sequence

| Phase | Workstreams | Status (`main`) | Why This Order | Qualification Gate |
| :--- | :--- | :--- | :--- | :--- |
| **Phase A** | **#1** (journal `add_batch`) + **#5** (`Transaction::create` guard) | **Done** (`2fc097d`, `b34c9cb`, lock `b319470`; **−6.82%** bulk paired) | ~50 lines total across 2 repos; zero API/format risk; immediate measurable staging drop | `gyldan-journal` + `gyldan-engine` unit tests (Debug/Release) + paired 1k-insert Windows Release benchmark |
| **Phase B** | **#3** (batched `Index::instance` + `intern_batch`) | **Done** (`06cf68f`, `c53b974`, `92c7a78`, lock `99c9fe8`; **−10.45%** bulk paired, commit **−27.7%**) | Largest remaining C++ commit win (~35–50% commit CPU) | `gyldan-bplus-tree`, `gyldan-engine`, `gyldan-shared` suites (4 MiB capacity-retry + mismatch tests) + paired benchmark |
| **Phase C** | **#2** (`Transaction` validation via `ReadIndex::DerivedSet` Option B + `try_concept_of`) | **Done** (`def109d`, lock `7d416ff`; **−18.85%** bulk paired, **−18.25%** separate paired) | Cleans up remaining C++ staging CPU and stays warm across separate commits (+74 net lines) | `gyldan-engine` + `gyldan-shared` + `gyldan-shared-py` suites + paired benchmark |
| **Phase D** | **#4a** (`Checking::unchecked` in Release) or **#4b** (surviving `AddressIndex` + view memo) | **#4a Done** (`302a533`, lock `d1b96cf`; **−11.10%** bulk, **−10.24%** separate); **#4b Optional** | Decide policy first so effort isn't duplicated between 4a and 4b | `gyldan-object-table`, `gyldan-generations`, `gyldan-mapped`, `gyldan-shared` fault-injection suites + `r6`-style profile |
| **Phase E** | **#6a** (`create_many`) + **#6b** (chunked scan cursor) | **Next** | Highest Python-level payoff once C++ engine floor is lowered (`297.41 → 183.33 ms`, `−38.4%`) | Full `gyldan-python` + `gyldan-shared-py` suites + paired LMDB benchmark (writes + warm scans) |

---

## 5. Newly Discovered Items & Tooling Issues (Added Post-Phase C)

Full measurements, phase-by-phase medians, and analysis are recorded in [`PerformanceWorkStatus-003-PhaseABC.md`](PerformanceWorkStatus-003-PhaseABC.md):

1. **Per-`create()` `KeyError` exception overhead *(Fixed in Phase C `def109d`)*:** `Transaction::create` previously threw and caught `core::KeyError` on every new-instance creation; replaced with `SchemaReader::try_concept_of`.
2. **Zero-copy `DerivedSet` entries *(Definitions fixed in Phase C; `ancestry_` open)*:** `DerivedSet::definitions_` now stores `std::shared_ptr<const std::vector<PropertyDefinition>>`. Applying the same `shared_ptr` wrapper to `DerivedSet::ancestry_` (~10 lines) will avoid copying ancestor vectors on `concept_is_a` during reference-property writes.
3. **Compiled `validator::Rule` caching *(Open)*:** Properties with JSON `validator` rules still parse `Rule::from_json` per write (`schema.h:312`); caching a pre-parsed `validator::Rule` alongside `PropertyDefinition` removes JSON/regex parsing on validated schemas.
4. **Separate-commit `begin` overhead (`361.74 ms` across 1,000 commits) *(Open)*:** With Phase C cutting separate-commit `stage` from `742.66 → 259.08 ms`, `begin` (`361.74 ms`) now exceeds `stage`; addressed by scanning the catalog once per open / reusing writer context state ([`STORAGE_EFFICIENCY_STUDY.md`](STORAGE_EFFICIENCY_STUDY.md)).
5. **`gyldan-shared-py` test-suite & build inner-loop bottlenecks *(Open tooling issue)*:**
   - `installed-shared-python` spends ~2 min force-reinstalling 14 wheels via `pip` (`shared_py_test_wheels.vcxproj`) even when only `_native.pyd` changed, plus ~3 min running `pytest` single-process. Decoupling wheel provisioning and running 4 parallel `pytest` workers (matching [`AGENTS.md`](../AGENTS.md)) will cut 5 min to ~30–40 s.
   - `gyldan-shared-py/native/module.cpp` compiles all template instantiations in a single translation unit (~15–20 s single-core); splitting TUs or adding a PCH will accelerate incremental builds.

### Measurement Protocol

For every phase, run paired alternating Windows x64 Release timings against the Alpha 11 baseline on the same fixtures used in [`FixedRowMetadataReuse-Verdict.md`](FixedRowMetadataReuse-Verdict.md) and [`BulkWriteOptimization-Plan.md`](BulkWriteOptimization-Plan.md):

1. **1,000 two-field inserts, 1 durable commit** (split into `staging` vs. `commit`, at both 4 MiB and 16 MiB segments, checking retry count = 0 at 16 MiB and exercising rollover at 4 MiB).
2. **128 two-field inserts, 1 durable commit each** (verifies no per-commit regression).
3. **1,000 warm shuffled point reads & 1,000 warm full-scan rows** (verifies zero additional read-index fetches and tracks the updated LMDB ratio).
4. **Cold-open + reopen verification** confirming identical records, order, history, and journal bytes.
