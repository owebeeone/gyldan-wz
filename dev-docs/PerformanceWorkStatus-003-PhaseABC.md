# Performance Work Status 003 — Phases A, B, and C Complete & Remaining Roadmap

**Date:** 2026-12-03
**Target branch:** `main`
**Release line and level:** GyldanDB alpha (per [`AGENTS.md`](../AGENTS.md))
**Precursor specification:** [`PerformanceOpportunities-Alpha11.md`](PerformanceOpportunities-Alpha11.md)
**Prior handoffs:** [`PerformanceWorkStatus-002-Handoff.md`](PerformanceWorkStatus-002-Handoff.md), [`StagingPhaseA-Plan.md`](StagingPhaseA-Plan.md)

---

## 1. Phase A–E Overview & Current Status

| Phase | Workstreams | Target Area | Status | Key Commits (`main`) | Measured Impact (Win x64 Release) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase D (4a)** | **#4a** Default Release builds to `Checking::unchecked` (+ Windows warning/test fixes) | Storage commit & cold/separate reads | **Complete & pushed** | `gyldan-store` `302a533`, root `d1b96cf`, `3e07a0e` | Bulk 1k: **−11.10%** (`297.41 → 264.38 ms`, commit `−20.6%`); Separate 1k: **−10.24%** |
| **Phase A** | **#1** Journal `add_batch` $O(k)$ append + **#5** Skip redundant `PendingDelta` copies in `Transaction::create` | C++ staging | **Complete & pushed** | `gyldan-journal` `2fc097d`, `gyldan-engine` `b34c9cb`, root `b319470` | Bulk 1k: **−6.82%** paired (`stage` `141.32 → 124.09 ms`) |
| **Phase B** | **#3** Generalized `prepare_sorted_batch` (`AdoptedByteKeys` & `FixedKeys`), `intern_batch`, batched `Index::instance` | C++ commit | **Complete & pushed** | `gyldan-bplus-tree` `06cf68f`, `gyldan-engine` `c53b974`, `gyldan-shared` `92c7a78`, root `99c9fe8` | Bulk 1k: **−10.45%** paired (`commit` `125.19 → 90.53 ms`, `−27.7%` commit) |
| **Phase C** | **#2 (Option B)** Reuse `ReadIndex::DerivedSet` shared `PropertyDefinition`s + `SchemaReader::try_concept_of` + zero-copy `initial` span | C++ staging (bulk & separate) | **Complete & pushed** | `gyldan-engine` `def109d`, root `7d416ff` | Bulk 1k: **−18.85%** paired (`stage` `125.00 → 86.19 ms`, `−31.0%`); Separate 1k: **−18.25%** paired (`stage` `742.66 → 259.08 ms`, `−65.1%`) |
| **Phase D (4b)** | **#4b** Selective `AddressIndex::Cache` invalidation + per-tx `SegmentView` memo | Checked/Debug builds & unindexed reads | **Optional / Deferred** | — | `#4a` already captured the Release checking win; `#4b` `SegmentView` memo remains useful for cold reads and Debug speed |
| **Phase E** | **#6a** Python↔C++ batched `create_many` + **#6b** Chunked raw-row scan cursor (`cursor_next_chunk`) | Python staging & warm scans | **Not started (Next)** | — | Est. **−25–40%** off remaining `86 ms` bulk stage; **3–5×** faster warm 1k-row scans (`13.3 ms → ~2.5–4.5 ms`) |

---

## 2. Measured Benchmark Progression (Alpha 11 → Phase C)

All measurements were collected via `durable_write_comparison.py` on Windows x64 Release (CPython 3.13.5, `py-lmdb` 3.0.0 with `sync=True, metasync=True, writemap=False`), verifying all 1,000 committed records, UUIDs, and history on reopen.

### 2.1 Bulk Workload: 1,000 Two-Field Inserts in 1 Durable Commit (16 MiB Segments)

| Stage | `begin` | `stage` | `commit` | `total` | Paired Step Saving | Cumulative vs. Alpha 11 Checked |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Alpha 11 Checked (`cf64f3d`) | 0.25 ms | 141.45 ms | 154.76 ms | 297.41 ms | — | — |
| + Release `Checking::unchecked` (#4a) | 0.23 ms | 141.32 ms | 122.83 ms | 264.38 ms | −11.10% (3p) | −11.1% (1.12×) |
| + Phase A (#1 + #5) | 0.24 ms | 124.09 ms | 125.19 ms | 247.61 ms | −6.82% (6p) | −16.7% (1.20×) |
| + Phase B (#3 `intern_batch` + `Index::instance`) | 0.24 ms | 121.34 ms | 90.53 ms | 212.52 ms | −10.45% (6p) | −28.5% (1.40×) |
| **+ Phase C (#2 Option B `ReadIndex::DerivedSet`)** | **0.26 ms** | **86.19 ms** | **94.38 ms** | **183.33 ms** | **−18.85% (6p)** | **−38.4% (1.62×)** |

### 2.2 Separate-Commit Workload: 1,000 Inserts in 1,000 Durable Commits (4 MiB Segments, Phase B vs. Phase C)

| Target (6 Interleaved Pairs) | `begin` | `stage` | `commit` | `total` | Paired Gyldan Saving |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Phase B (baseline) | 366.23 ms | 742.66 ms | 1,484.65 ms | 2,589.04 ms | — |
| **Phase C (Option B)** | **361.74 ms** | **259.08 ms (−65.1%)** | **1,484.50 ms** | **2,110.36 ms** | **−18.25%** |
| LMDB (`sync=True, metasync=True`) | 1.95 ms | 3.37 ms | 467.09 ms | 473.19 ms | (4.46× LMDB) |

---

## 3. Summary of Completed Implementations (Phases D-4a, A, B, C)

1. **Release-Unchecked Default & Windows Hygiene (`gyldan-store`, `gyldan-shared`, `gyldan-engine`):**
   - Non-Debug CMake builds place `gyldan-store/cmake/unchecked` ahead of `include/` on `gyldan::store` interface include paths (`GYLDAN_TEST_CHECKED=ON` opts back into checked Release). Debug builds remain `Checking::checked`.
   - Fixed pre-existing Windows test and `/W4 /WX` issues: `native_replay_test.cpp` (`Refusal::journal_decode_limit`), `seal_executor_test.cpp` (`C4459` shadow warning), and `gyldan-engine/include/gyldan/engine/storage.h` (`C4702` unreachable code in Debug).
2. **Phase A — Journal & PendingDelta Staging (`gyldan-journal`, `gyldan-engine`):**
   - Eliminated $O(N^2)$ `Pending candidate = state;` cloning in `journal::detail::WriterState::add_batch` via an $O(k)$ fast path and non-owning `std::span<const base::ByteView>` flush encoding.
   - Skipped throwaway `raw` `PendingDelta` construction for ordinary non-schema records in `Transaction::create` and guarded `position_for_set` behind `!slot.key.is_none()`.
3. **Phase B — Batched UUID Interning & `Index::instance` Commit (`gyldan-bplus-tree`, `gyldan-engine`, `gyldan-shared`):**
   - Generalized leaf-batched `prepare_sorted_batch` in `BPlusTree` for `AdoptedByteKeys` and `FixedKeys`.
   - Added `UnitStorage::Writer::intern_batch` (deterministic authored-order `InternId` assignment in a single `Binding::Mutation`) and replayable `OperationKind::intern_batch` in `NativeUnitStorage::Writer`.
   - Folded `Index::instance` rows into the single $3N$ `writer.put_fresh` batch in `ModelLayout::try_create_batch`, skipping redundant `writer.get()` probes on freshly minted `InternId`s.
4. **Phase C — Option B `ReadIndex::DerivedSet` Schema Validation (`gyldan-engine` `+108 / −34` lines):**
   - Changed `DerivedSet::definitions_` in `read_index_derived.h` to `ByConcept<std::shared_ptr<const std::vector<core::PropertyDefinition>>>` so cached concept definition lists are shared without copying vectors/strings per lookup.
   - Updated `schema::validate_value` and `schema::property_definition` (`schema.h`) to read from `definitions_shared` when `read_index::derived_of(view)` is available, falling back to direct per-property resolution if any sibling definition is damaged or missing `property_type`.
   - Connected `Transaction::SchemaReader` (`transaction.h`) to `base_.derived_set()` while `!schema_dirty_ && !staged_schema_`, invalidating `schema_dirty_` in `accept()` whenever a concept or property definition is created or modified.
   - Added `SchemaReader::try_concept_of` to remove the per-`create()` `core::KeyError` throw/catch, and replaced the unconditional `std::vector<InitialProperty>` copy in `Transaction::create` with a zero-copy `std::span` when `name.empty()`.
   - Because `ReadIndex::DerivedSet` lives on the database's `ReadIndex` across data-only commits, Option B accelerated **both** bulk inserts (`−31.0%` stage) and separate single-row transactions (`−65.1%` stage)—an advantage a transaction-local `ValidationCache` (Option A) would not have achieved.

---

## 4. Newly Discovered Issues, Findings, and Optimization Opportunities

### 4.1 Code & Runtime Findings Discovered During Implementation

1. **Per-`create()` C++ exception overhead on Windows x64 *(Resolved in Phase C)*:**
   - `Transaction::create` previously probed duplicate instance existence via `try { current.concept_of(instance); throw ...; } catch (const core::KeyError &) {}`, throwing and catching 1,000 Win64 SEH exceptions per 1,000 creates. Replaced by `SchemaReader::try_concept_of`.
   - **Follow-up audit:** Check other non-error probe paths (`set_store`, `attach_migration_batch`, `validate_value` reference target check) for any remaining routine `KeyError` probes; currently those only throw on invalid user input, not on normal writes.
2. **By-value copies in `DerivedSet::fact` *(Partially resolved in Phase C; remaining tables open)*:**
   - `DerivedSet::fact` returns `found->second` by value under a mutex. Phase C switched `DerivedSet::definitions_` to `std::shared_ptr<const std::vector<PropertyDefinition>>`, eliminating vector/string copies on `validate_value` and `property_definition`.
   - **Remaining opportunity:** `DerivedSet::ancestry_` (`std::vector<Uuid>`) and `DerivedSet::definition_refs_` (`std::vector<std::pair<std::string, Uuid>>`) still copy by value on `concept_is_a` (called on every typed reference-property write!). Wrapping `ancestry_` in `std::shared_ptr<const std::vector<Uuid>>` (~10 lines) will eliminate vector allocations during reference-heavy bulk creates.
3. **Uncompiled JSON `validator::Rule` on validated properties *(Open)*:**
   - Option B eliminates all 9 schema slot reads per property write, but if a property definition carries a JSON `validator` string, `detail::validate_definition_value` (`schema.h:312`) still parses and type-checks the JSON rule (`prepare_validator`) on every single write.
   - **Fix:** Store an optional pre-parsed `std::shared_ptr<const validator::Rule>` alongside `PropertyDefinition` (or in a parallel `DerivedSet` entry) so validated properties evaluate the compiled rule directly without reparsing JSON/regexes.
4. **Remaining `86.19 ms` bulk staging breakdown *(Guides Phase E)*:**
   - With schema slot reads and journal buffer cloning eliminated, the remaining `~86 ms` for 1,000 two-field Python creates (`~86 µs/row`) is dominated by:
     - **Python↔C++ bridge & wrapper overhead (~35–50 ms):** 2,000 native crossings (`create_typed_instance` + `_sync_transaction`), connection mutex lock/unlocks, UUID formatting, and Python object wrapper allocation → **directly targeted by Phase E (#6a `create_many`)**.
     - **Per-create `committed_concept(instance)` storage lookup + `PendingTrie` persistence (~25–35 ms):** Each new random UUID checks `Layout::instance(layer.storage, instance)` (one B+ lookup in committed storage to prove the UUID wasn't already committed) plus persistent `PendingTrie` path copies in `concepts_`, `originals_`, `last_`, and `pending_`. When creating fresh UUIDv4s generated inside `create_typed_instances` (rather than user-supplied UUIDs), or when `base_` has an empty/small instance index, batching or fast-pathing fresh-UUID creation in C++ can cut this further.
5. **Remaining `361.74 ms` `begin` phase on 1,000 separate transactions *(Open)*:**
   - Phase C cut separate-commit `stage` from `742.66 ms → 259.08 ms`, leaving `begin` (`361.74 ms`, ~0.36 ms/tx) larger than `stage`! As documented in [`STORAGE_EFFICIENCY_STUDY.md`](STORAGE_EFFICIENCY_STUDY.md), `begin` repeatedly scans the catalog directory (`N+3` times per begin) and rebuilds fresh writer context state. Caching catalog state across commits when this process holds the writer lease (or scanning once per open) directly targets that `362 ms`.

### 4.2 Build, Test, and Qualification Tooling Bottlenecks Discovered

1. **`gyldan-shared-py` `installed-shared-python` takes ~5 minutes per run *(High-priority developer velocity fix)*:**
   - **Root cause 1 (~120 s):** `shared_py_test_wheels.vcxproj` rebuilds and `pip install --force-reinstall`s all 14 wheels (`pytest`, `pygments`, `lark`, `gyldan-*`, etc.) into `build/bpw/python-checks/Release/environment` on every CMake build—even when only `_native.pyd` changed. Interrupted/concurrent pip runs on Windows also leave locked `~ytest` leftover directories in `site-packages`.
   - **Root cause 2 (~183 s):** CTest invokes `pytest` in a single Python process sequentially across all tests.
   - **Recommended fix:** Separate one-time dependency environment provisioning from fast `_native.pyd` / `gyldan-shared-py` wheel sync, add a targeted test selector helper for inner-loop C++/Python checks, and run full qualification across 4 parallel `pytest` worker processes with separate fixture directories (matching the Raspberry Pi qualification workflow in [`AGENTS.md`](../AGENTS.md), which ran the entire suite in **35 s**).
2. **Single-TU compile time in `gyldan-shared-py/native/module.cpp` (~15–20 s single-core):**
   - `cmake --build --parallel` builds targets concurrently, but `module.cpp` instantiates the entire engine/shared template stack in one translation unit on a single core. Splitting `module.cpp` into 2–4 TUs or enabling a precompiled header (PCH) for STL + `gyldan-engine`/`gyldan-shared` headers will cut incremental `_native.pyd` rebuilds significantly.
3. **Debug `engine.database` runtime (~787 s under checked Debug):**
   - Full Debug CTest of `gyldan-engine` spends ~13 minutes inside `engine.database` due to `Checking::checked` pointer/holder validation across deep radix/B+ operations. Keeping targeted Debug CTest (`-R "engine\.(transaction|schema|read_index)|SourceRules"`, ~3 s) for inner-loop verification and reserving full `engine.database` Debug for pre-release/CI avoids 13-minute stalls.

---

## 5. Recommended Next Steps

1. **Speed up the `gyldan-shared-py` test & benchmark inner loop** (decouple `shared_py_test_wheels` full pip reinstall from `_native.pyd` updates and add 4-process parallel `pytest` execution).
2. **Execute Phase E (`PerformanceOpportunities-Alpha11.md` Workstreams #6a & #6b):**
   - **#6a (`create_many`):** Native `core_create_typed_instances` + `ObjectHandle.create_many` to cut the remaining `86 ms` bulk staging phase.
   - **#6b (`cursor_next_chunk`):** Chunked native scan cursor to bring warm 1,000-row Python scans down from `13.3 ms` to `~2.5–4.5 ms`.
3. **Quick Engine follow-ups (~20–30 lines total):**
   - Share `DerivedSet::ancestry_` via `std::shared_ptr<const std::vector<Uuid>>` for zero-copy `concept_is_a` on reference properties.
   - Cache pre-parsed `validator::Rule` for properties with JSON validators.
4. **Evaluate non-format writer-startup optimizations from [`STORAGE_EFFICIENCY_STUDY.md`](STORAGE_EFFICIENCY_STUDY.md)** (catalog scan once per open + resumed `AllocationIndex` scan) to cut the `362 ms` separate-commit `begin` overhead.
