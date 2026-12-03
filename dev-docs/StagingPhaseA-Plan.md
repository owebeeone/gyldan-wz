# Phase A Staging Optimization — Implementation Plan

**Status:** READY FOR IMPLEMENTATION / PLAN REVIEW
**Target branch:** `main`
**Release line and level:** GyldanDB alpha (per [`AGENTS.md`](../AGENTS.md))
**Precursor spec:** [`PerformanceOpportunities-Alpha11.md`](PerformanceOpportunities-Alpha11.md) (Workstreams #1 and #5)
**Date:** 2026-12-03

---

## 1. Objective & Scope

Eliminate two zero-format-risk staging bottlenecks on `main` (baseline workspace `cf64f3d`, Alpha 11):

1. **Journal `WriterState::add_batch` $O(N^2)$ buffer cloning** (`gyldan-journal` `0246714`) — removes ~320,000 redundant heap alloc/free pairs and ~30–40 MB of copies per 1,000 two-field typed inserts (~10–23% of staging time).
2. **`Transaction::create` redundant `PendingDelta` copies and `shared_ptr` allocations** (`gyldan-engine` `92ee053`) — skips throwaway `raw` trie population for ordinary non-schema records and guards `position_for_set` behind `!slot.key.is_none()` (~5–10% of staging time).

**Combined expected payoff:** ~15–30% reduction in staging time (~7–16% off total 1,000-row single-commit elapsed time), with zero changes to journal wire format, derived segment format, public C++/Python APIs, error kinds, or durability semantics.

### Out of Scope for Phase A

- Batched `Index::instance` and UUID `intern_batch` (Phase B / Workstream #3).
- Transaction-scoped schema validation cache (Phase C / Workstream #2).
- Checked-storage policy / `AddressIndex` cache work (Phase D / Workstream #4).
- Python↔C++ bridge batching (Phase E / Workstream #6).

---

## 2. Exact Execution Steps

### Step 0: Establish Clean Baseline & Pre-Change Measurement

Before editing any source file:

1. Verify workspace cleanliness:
   ```sh
   gwz status
   ```
   Confirm `gyldan-journal` is at `0246714` and `gyldan-engine` is at `92ee053` (or note current `HEAD` if advanced).
2. Record baseline Windows x64 Release timings on the existing 1,000-row two-field durable insert fixture (split into `staging` and `commit`) and the 128 single-row durable commit fixture (matching [`BulkWriteOptimization-Plan.md`](BulkWriteOptimization-Plan.md) / [`FixedRowMetadataReuse-Verdict.md`](FixedRowMetadataReuse-Verdict.md)), keeping a baseline `_native.cp313-win_amd64.pyd` copy for paired alternating runs in Step 4.

---

### Step 1: Fix $O(N^2)$ Buffer Cloning in `gyldan-journal`

#### 1.1 Nominated Files

- [`gyldan-journal/include/gyldan/journal/format.h`](../gyldan-journal/include/gyldan/journal/format.h#L105-L128)
- [`gyldan-journal/include/gyldan/journal/writer.h`](../gyldan-journal/include/gyldan/journal/writer.h#L222-L292)
- [`gyldan-journal/tests/journal_test.cpp`](../gyldan-journal/tests/journal_test.cpp)

#### 1.2 Edit `gyldan-journal/include/gyldan/journal/format.h`

Add a non-owning span overload of `encode_records` right alongside the existing `const std::vector<base::Bytes> &` overload (or factor both through a single private helper):

```cpp
inline base::Bytes encode_records(TransactionId id, ChunkIndex index,
                                  std::span<const base::ByteView> records) {
    using namespace detail;
    std::size_t size = chunk_header + 4;
    for (const auto record : records) {
        if (size > payload_limit - 4 || record.size() > payload_limit - size - 4) {
            throw TooLarge(Oversize::record);
        }
        size += 4 + record.size();
    }
    if (records.size() > (payload_limit - chunk_header - 4) / 4) {
        throw TooLarge(Oversize::record);
    }
    auto bytes = chunk_prefix(id, index, ChunkKind::records, size);
    put(bytes, 24, 4, records.size());
    std::size_t at = 28;
    for (const auto record : records) {
        put(bytes, at, 4, record.size());
        at += 4;
        std::copy(record.begin(), record.end(), bytes.begin() + static_cast<std::ptrdiff_t>(at));
        at += record.size();
    }
    return bytes;
}
```

Keep the existing `encode_records(TransactionId, ChunkIndex, const std::vector<base::Bytes> &)` overload intact (or have it share the exact body via a small template) so `flush()` and `commit()` remain untouched.

#### 1.3 Edit `gyldan-journal/include/gyldan/journal/writer.h` (`WriterState::add_batch`)

Replace `Pending candidate = state;` (line 235) and the per-record copy loop with a two-path algorithm that **never** clones `state.buffer`:

1. **Validate all incoming records up front (unchanged semantics):**
   ```cpp
   std::size_t added = 0;
   bool overflow = false;
   for (const auto record : records) {
       if (record.size() > payload_limit - 32) {
           throw TooLarge(Oversize::record);
       }
       const auto framed = 4 + record.size();
       if (framed > payload_limit - added) {
           overflow = true;
       } else {
           added += framed;
       }
   }
   ```
2. **Fast path — no flush triggered across the entire batch:**
   Condition: `!overflow && added <= payload_limit - state.buffered && (state.buffered - 28) + added < raw(options.buffer)`:
   ```cpp
   std::vector<base::Bytes> incoming;
   incoming.reserve(records.size());
   for (const auto record : records) {
       incoming.emplace_back(record.begin(), record.end());
   }
   state.buffer.reserve(state.buffer.size() + incoming.size());
   // No-throw commit point: both buffers are allocated and reserved.
   for (auto &owned : incoming) {
       state.buffer.push_back(std::move(owned));
   }
   state.buffered += added;
   return;
   ```
   - **Strong exception guarantee:** If `incoming` allocation or `state.buffer.reserve` throws `std::bad_alloc`, `state.buffer` and `state.buffered` are completely untouched and `health` stays `WriterHealth::healthy`.
   - **Complexity:** $O(\text{records.size()})$, zero copies of existing `state.buffer` elements.
3. **Flush path — at least one flush occurs (once per ~64 KiB):**
   - Keep local scalar copies:
     ```cpp
     auto index = state.index;
     auto count = state.count;
     auto buffered = state.buffered;
     auto first = state.first;
     auto first_frame = state.first_frame;
     auto frame = next_frame;
     std::optional<base::ByteOffset> append_at;
     auto frame_bytes = base::ByteCount::bytes(0);
     std::vector<base::Bytes> frames;
     ```
   - Build a non-owning view vector `std::vector<base::ByteView> chunk_views;` seeded from `state.buffer`:
     ```cpp
     chunk_views.reserve(state.buffer.size() + records.size());
     for (const auto &existing : state.buffer) {
         chunk_views.push_back(existing);
     }
     ```
   - Define `prepare_flush` identically to today's lines 240–268, except calling `encode_records(id, ChunkIndex::of(index), std::span<const base::ByteView>(chunk_views))` and clearing `chunk_views` (and setting `buffered = 28`). Preserve the exact `file.length()` try/catch order so `file.length()` failure still transitions `health = WriterHealth::stopped`, while `encode_frame`/`encode_records` errors leave `health == WriterHealth::healthy`.
   - Loop over `records`:
     ```cpp
     for (const auto record : records) {
         if (buffered > payload_limit - 4 - record.size()) {
             prepare_flush();
         }
         chunk_views.push_back(record);
         buffered += 4 + record.size();
         if (buffered - 28 >= raw(options.buffer)) {
             prepare_flush();
         }
     }
     ```
   - Materialize **only** the post-flush remainder into `std::vector<base::Bytes> tail;` **before** issuing any `file.append`:
     ```cpp
     std::vector<base::Bytes> tail;
     tail.reserve(chunk_views.size());
     for (const auto view : chunk_views) {
         tail.emplace_back(view.begin(), view.end());
     }
     ```
     *(Because at least one flush happened, every view in `chunk_views` points into `records` and represents strictly fewer than `options.buffer` bytes; zero pre-flush `state.buffer` bytes are ever copied into `tail`.)*
   - Emit frames to disk:
     ```cpp
     try {
         for (const auto &encoded : frames) {
             file.append(encoded);
         }
     } catch (...) {
         health = WriterHealth::stopped;
         throw;
     }
     ```
   - No-throw install:
     ```cpp
     state.index = index;
     state.count = count;
     state.buffer = std::move(tail);
     state.buffered = buffered;
     state.first = first;
     state.first_frame = first_frame;
     next_frame = frame;
     ```

#### 1.4 Unit Tests to Add in `gyldan-journal/tests/journal_test.cpp`

1. **Multi-chunk batch equivalence:** Stage 1,000+ small records via 3-record `add_batch` calls across multiple 64 KiB buffer flushes (and with a tiny `WriterOptions{.buffer = ByteCount::bytes(128)}`), commit, and verify exact decoded records and chunk indices on replay.
2. **Exact boundary cases:** Batch hitting `state.buffered - 28 == raw(options.buffer)` exactly; batch hitting `payload_limit` mid-batch; batch containing an oversize record at index > 0 after prior accepted records (verify `TooLarge` leaves prior buffered records intact and writer healthy).
3. **Fault injection:**
   - Failing `file.length()` on flush path sets `WriterHealth::stopped`.
   - Failing `file.append()` on second frame of a multi-frame batch sets `WriterHealth::stopped` and leaves prior committed checkpoint intact on recovery.
   - Verify no dangling views when `tail` retains post-flush records whose caller `base::ByteView` backing storage is overwritten immediately after `add_batch` returns.

#### 1.5 Build & Verify `gyldan-journal`

Configure and run `gyldan-journal` tests in **both Debug and Release** (MSVC x64):

```bat
cmake -S gyldan-journal -B gyldan-journal/build/phaseA -G "Visual Studio 17 2022" -A x64 -DGYLDAN_DEPENDENCY_ROOT=E:/projects/limbo/gyldan-wz
cmake --build gyldan-journal/build/phaseA --config Debug
ctest --test-dir gyldan-journal/build/phaseA -C Debug --output-on-failure
cmake --build gyldan-journal/build/phaseA --config Release
ctest --test-dir gyldan-journal/build/phaseA -C Release --output-on-failure
```

---

### Step 2: Eliminate Redundant `PendingDelta` Copies in `gyldan-engine`

#### 2.1 Nominated Files

- [`gyldan-engine/include/gyldan/engine/transaction.h`](../gyldan-engine/include/gyldan/engine/transaction.h#L616-L684)
- [`gyldan-engine/tests/transaction_test.cpp`](../gyldan-engine/tests/transaction_test.cpp)

#### 2.2 Edit `gyldan-engine/include/gyldan/engine/transaction.h` (`Transaction::create`)

Inspect lines 628–665:

```cpp
        auto delta = pending_->with_instance(instance, concept_id);
        std::vector<core::InitialProperty> values;
        if (!name.empty()) {
            values.push_back({"name", core::Key::none(), core::Value::string(std::string(name))});
        }
        values.insert(values.end(), initial.begin(), initial.end());
        const bool ordinary_record = concept_id != core::builtins::concept_id &&
                                     concept_id != core::builtins::property_id;
```

Make two surgical changes:

1. **Skip building `raw` for ordinary records (`ordinary_record == true`):**
   - For `ordinary_record == false` (`concept` or `property` creation, including `create_property_definition` where `owner` is set), keep the exact existing `raw` loop so schema cross-validation (`property_type` + `default` + `validator`, `extends`/`properties`) sees all initial slots simultaneously.
   - For `ordinary_record == true`, construct `selected` directly from `std::make_shared<const PendingDelta>(delta)` (which contains `instance -> concept_id` so self-references pass `concept_of(instance)`!). No initial-slot trie insertions into `raw` are performed.
   ```cpp
        std::shared_ptr<const PendingDelta> validation_delta;
        if (ordinary_record) {
            validation_delta = std::make_shared<const PendingDelta>(delta);
        } else {
            auto raw = delta;
            for (const auto &value : values) {
                raw = raw.with_slot({instance, value.property, value.key}, value.value);
            }
            validation_delta = std::make_shared<const PendingDelta>(std::move(raw));
        }
        const SchemaReader selected(*this, std::move(validation_delta));
   ```
   *(Also note: avoid copying `initial` into `values` when `name.empty()` if clean, or reserve `values.reserve(initial.size() + !name.empty())`.)*

2. **Guard `position_for_set` behind `!slot.key.is_none()`:**
   At line 655, replace:
   ```cpp
            const auto position = position_for_set(with_pending(std::make_shared<const PendingDelta>(delta)),
                                                   selected, slot);
   ```
   with:
   ```cpp
            const auto position = slot.key.is_none()
                ? std::nullopt
                : position_for_set(with_pending(std::make_shared<const PendingDelta>(delta)),
                                   selected, slot);
   ```
   - `position_for_set` (lines 319–324) already unconditionally returns `std::nullopt` when `slot.key.is_none()` and `move == false`.
   - Eliminates $F$ `PendingDelta` copies, $F$ `std::make_shared` heap allocations, and $F$ `View` constructions per $F$-field scalar `create()`.

#### 2.3 Unit Tests to Add in `gyldan-engine/tests/transaction_test.cpp`

1. **Ordinary self-referencing create:** Create an ordinary concept instance with a reference property pointing to its own `instance` UUID (verifies `validation_delta` resolves `concept_of(instance)` without `raw`).
2. **Ordinary keyed-property create:** Create an ordinary concept instance with both scalar and map/list initial properties in the same `create()` call (verifies `position_for_set` still assigns valid `KeyedPlacement` tokens for keyed entries and `nullopt` for scalar entries).
3. **Schema cross-validation preservation:** Confirm creating a `property` definition with incompatible `property_type` + `default` or invalid `validator` still fails identically (`ordinary_record == false` retains `raw`).
4. **Duplicate initial scalar property in one `create()`:** Confirm second assignment to the same scalar property in `initial` still clears `initial_scalar` (`first_assignment == false`) and commits the final value identically.

#### 2.4 Build & Verify `gyldan-engine` and `gyldan-shared`

Build and run CTest in **Debug and Release** for `gyldan-engine`, `gyldan-memory`, and `gyldan-shared` (mirroring [`PerformanceWorkStatus-001/bpw/suites.bat`](PerformanceWorkStatus-001/bpw/suites.bat)):

```bat
cmake -S gyldan-engine -B gyldan-engine/build/phaseA -G "Visual Studio 17 2022" -A x64 -DGYLDAN_DEPENDENCY_ROOT=E:/projects/limbo/gyldan-wz
cmake --build gyldan-engine/build/phaseA --config Debug
ctest --test-dir gyldan-engine/build/phaseA -C Debug --output-on-failure
cmake --build gyldan-engine/build/phaseA --config Release
ctest --test-dir gyldan-engine/build/phaseA -C Release --output-on-failure
```

Repeat the same Debug + Release CTest run for `gyldan-shared` (which consumes both `gyldan-journal` and `gyldan-engine`).

---

### Step 3: Rebuild Native Python Extension & Run Full Python Suites

1. Build `gyldan-shared-py` Release (and Debug) native extension against the updated `gyldan-journal` and `gyldan-engine` headers.
2. Run the full `gyldan-python` typed suite and `gyldan-shared-py` pytest suite (confirming zero regressions against Alpha 11 counts).
3. Run a cross-check opening a Phase A-written catalog with the baseline Alpha 11 binary (and vice versa) to confirm **zero wire-format or segment-format drift** (journal bytes identical).

---

### Step 4: Paired Alternating Performance Measurement

Run paired alternating Windows x64 Release benchmarks (`base` vs. `phaseA`, at least 7–9 alternating pairs, idle host):

1. **1,000 two-field typed inserts in 1 durable commit** (16 MiB segments, 0 retries; plus 4 MiB rollover check):
   - Report median `staging` ms, `commit` ms, and `total` ms for both arms and paired percentage deltas.
   - Expected result: `staging` down **~15–30%** (~25–50 ms saved), `commit` flat within noise, `total` down **~7–16%**.
2. **128 two-field typed inserts, 1 durable commit each:**
   - Verify zero regression.
3. **1,000 warm shuffled point reads & 1,000 warm full-scan rows:**
   - Verify zero regression and zero extra read-index fetches.
4. **Wide-schema / large-batch check (optional sanity check):**
   - 5,000 inserts in 1 commit (verifies linear staging scaling across ~20+ 64 KiB journal chunks).

---

### Step 5: Code Review, State Review, & GWZ Commit Sequence

Follow workspace commit and review discipline ([`AGENTS_GWZ.md`](../AGENTS_GWZ.md), [`AGENTS.md`](../AGENTS.md)):

1. Run independent Code & State verification against the exact diffs (`gyldan-journal` and `gyldan-engine`), confirming:
   - LF line endings preserved;
   - no untouched/unrelated files modified (especially never touch `dev-docs/CHANGE_NOTIFICATIONS_PROPOSAL.md`, `dev-docs/ROUND7.md`, `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, or `gwz.conf/*`);
   - strong exception safety in `add_batch` and exact `WriterHealth` transitions.
2. When ready to commit (only with user approval), stage and commit through `gwz` from the workspace root:
   ```sh
   gwz add --target gyldan-journal gyldan-journal/include/gyldan/journal/format.h gyldan-journal/include/gyldan/journal/writer.h gyldan-journal/tests/journal_test.cpp
   gwz commit --target gyldan-journal -m "Avoid cloning buffered records on journal add_batch"

   gwz add --target gyldan-engine gyldan-engine/include/gyldan/engine/transaction.h gyldan-engine/tests/transaction_test.cpp
   gwz commit --target gyldan-engine -m "Skip redundant PendingDelta copies during ordinary record creation"
   ```
   *(Do not push unless explicitly authorized.)*

---

## 3. Acceptance Checklist

- [ ] `gyldan-journal` unit tests pass (Debug & Release), including multi-chunk batch, boundary, oversize, and fault-injection tests.
- [ ] `gyldan-engine` and `gyldan-shared` unit tests pass (Debug & Release), including self-reference and mixed scalar/keyed create tests.
- [ ] `gyldan-python` and `gyldan-shared-py` suites pass on installed Release extension.
- [ ] Journal byte-compatibility verified against Alpha 11 baseline.
- [ ] Paired alternating Windows x64 Release benchmark confirms staging speedup with no commit/read regression.
- [ ] Diffs reviewed and ready for `gwz` commit targeting `main` (GyldanDB alpha).
