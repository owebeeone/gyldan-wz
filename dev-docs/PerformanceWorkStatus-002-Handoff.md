# Performance Work Status 002 — Handoff

**Date:** 2026-12-03
**Target branch:** `main`
**Release line and level:** GyldanDB alpha (per [`AGENTS.md`](../AGENTS.md))
**Baseline workspace:** `cf64f3d` (Alpha 11)

---

## 1. Completed Work (Uncommitted)

### 1.1 Unchecked Storage by Default in Release Builds (`gyldan-store`)

Release (non-Debug) builds previously compiled with `store::default_check = Checking::checked`, including `gyldan-shared-py` Release wheels (`GYLDAN_TEST_UNCHECKED` was test-only and `OFF` by default).

Changed `gyldan-store` so **non-Debug configurations default to `Checking::unchecked`** via CMake interface include-directory order (preserving zero `#ifdef`s in headers for `SourceRules` compliance), while **Debug builds remain `Checking::checked`** and `GYLDAN_TEST_CHECKED=ON` allows opting back into checked Release tests:

- [`gyldan-store/CMakeLists.txt`](../gyldan-store/CMakeLists.txt) — puts `cmake/unchecked` ahead of `include/` on `gyldan::store` interface include directories for `$<$<NOT:$<CONFIG:Debug>>:...>` (both build and install interfaces).
- [`gyldan-store/include/gyldan/store/default_check.h`](../gyldan-store/include/gyldan/store/default_check.h) — updated comments (still pure `Checking::checked`, zero preprocessor conditionals).
- [`gyldan-store/cmake/GyldanStoreChecking.cmake`](../gyldan-store/cmake/GyldanStoreChecking.cmake) — added `GYLDAN_TEST_CHECKED` option alongside `GYLDAN_TEST_UNCHECKED`.
- [`gyldan-store/README.md`](../gyldan-store/README.md) — documented the new Release-unchecked / Debug-checked default.

**Verification run:**
- `gyldan-store` CTest: **62/62 passed** in both **Release** and **Debug** (including `SourceRules`, `Consumer.subdirectory`, and `Consumer.package`).
- `gyldan-shared-py` Release `_native.pyd` compiled cleanly under MSVC 19.44 (`/W4 /WX`).
- **Remaining verification before committing `gyldan-store`:** Run `gyldan-generations`, `gyldan-object-table`, `gyldan-engine`, `gyldan-shared`, and installed `gyldan-shared-py` Release/Debug suites to confirm no test implicitly assumed `default_check == Checking::checked` in Release.
- **Note on build speed:** `cmake --build --parallel` builds independent CMake targets in parallel across cores, but `gyldan-shared-py/native/module.cpp` is one large template-heavy translation unit compiled on a single core (~15–20 s). Adding `/MP` helps multi-TU targets, while speeding up `_native.pyd` rebuilds requires splitting `module.cpp` or adding a precompiled header.

---

## 2. Measured 3-Way Benchmark: Checked vs. Unchecked vs. LMDB

Run via `C:/Users/gianni/scratch/writer-startup-main-qualification/durable_write_comparison.py` (`--pairs 3 --workload both`, alternating all 3 arms per pair, Windows x64 Release, CPython 3.13.5, py-lmdb 3.0.0 with `sync=True, metasync=True, writemap=False`).

- **Checked baseline binary:** `C:/Users/gianni/scratch/main-uuid-intern-qualification/package/gyldan_shared/_native.pyd` (`sha256: 1dc0c449d05a5287e0df699ca15249eebb4f45a449379c1e5bcc7fe76e292c33`)
- **Unchecked candidate binary:** built from current `main` with updated `gyldan-store` (`sha256: e94859b2467c499c3c26f83abe6d7baa908e0034954866a0a23cf71a74b680bd`)
- **Raw JSONL log:** `C:/Users/gianni/.gemini/antigravity/brain/fc23108d-dca4-42d5-bed6-49980540e52c/scratch/unchecked-vs-lmdb.jsonl`

### 2.1 Overall Comparison (Medians across 3 Interleaved Pairs)

| Workload | Gyldan Checked | Gyldan Unchecked | LMDB | Unchecked / LMDB | Paired Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| **1,000 inserts in 1 durable commit (16 MiB)** | 297.41 ms | **264.38 ms** | 2.46 ms | **107.3×** (was 120.7×) | **11.10%** *(9.5–12.1%)* |
| **1,000 inserts in 1,000 durable commits (4 MiB)** | 5,715.43 ms | **5,236.08 ms** | 1,655.82 ms | **3.16×** (was 3.45×) | **10.24%** *(6.9–11.1%)* |

### 2.2 Phase Breakdown (Medians)

| Workload & Phase | Gyldan Checked | Gyldan Unchecked | Delta | LMDB |
| --- | ---: | ---: | ---: | ---: |
| **Bulk 1k (1 commit) — `begin`** | 0.25 ms | 0.23 ms | −5.7% | 0.003 ms |
| **Bulk 1k (1 commit) — `stage`** | 141.45 ms | 141.32 ms | −0.1% | 0.29 ms |
| **Bulk 1k (1 commit) — `commit`** | 154.76 ms | **122.83 ms** | **−20.6%** | 2.17 ms |
| **Bulk 1k (1 commit) — `total`** | 297.41 ms | **264.38 ms** | **−11.1%** | 2.46 ms |
| **Separate 1k (1k commits) — `begin`** | 371.53 ms | 370.80 ms | −0.2% | 2.69 ms |
| **Separate 1k (1k commits) — `stage`** | 1,118.17 ms | **714.54 ms** | **−36.1%** | 4.20 ms |
| **Separate 1k (1k commits) — `commit`** | 4,223.45 ms | 4,136.37 ms | −2.1% | 1,648.34 ms |
| **Separate 1k (1k commits) — `total`** | 5,715.43 ms | **5,236.08 ms** | **−8.4% median / −10.2% paired** | 1,655.82 ms |

**Key takeaway:** Switching Release to `Checking::unchecked` delivered the exact **−20.6% commit drop** predicted by `r6`/`r6u` on bulk inserts (154.8 → 122.8 ms) and a **−36.1% staging drop** on separate commits (1,118 → 715 ms, where each new transaction previously re-read committed schema/state through checked pointers). Every trial verified all 1,000 committed records, IDs, and history after reopen.

---

## 3. Documents Created in `dev-docs/` (Uncommitted)

1. [`PerformanceOpportunities-Alpha11.md`](PerformanceOpportunities-Alpha11.md) — Full precursor design specification for all 6 remaining non-format-breaking optimization workstreams (nominated files, exact data structures, algorithms, invariants, and estimated gains).
2. [`StagingPhaseA-Plan.md`](StagingPhaseA-Plan.md) — Ready-to-execute step-by-step implementation plan for Phase A:
   - **#1:** Eliminate $O(N^2)$ `Pending candidate = state;` deep-copy in `gyldan-journal` (`format.h`, `writer.h`).
   - **#5:** Skip redundant `PendingDelta` / `shared_ptr` allocations in `gyldan-engine` `Transaction::create` (`transaction.h`).
3. This handoff document: [`PerformanceWorkStatus-002-Handoff.md`](PerformanceWorkStatus-002-Handoff.md).

---

## 4. Recommended Next Actions for the Next Session

1. **Finish qualifying & commit the `gyldan-store` unchecked-Release change:**
   - Run CTest (Debug & Release) on `gyldan-generations`, `gyldan-object-table`, `gyldan-engine`, `gyldan-shared`, and pytest on rebuilt `gyldan-shared-py`.
   - Rebuild `gyldan-shared-py/build/bpw` Release after confirming CMake generator-expression include order picked up `cmake/unchecked` (note: the benchmarked `_native.pyd` above was compiled cleanly with `Checking::unchecked`; re-run `cmake --build` once after the `CMakeLists.txt` refactor to verify identical unchecked codegen through the generator-expression path).
   - Commit via `gwz add --target gyldan-store ...` and `gwz commit --target gyldan-store` (only when user approves; never push without approval).
2. **Execute Phase A ([`StagingPhaseA-Plan.md`](StagingPhaseA-Plan.md)):**
   - Fix journal `add_batch` $O(N^2)$ copy (#1) and `Transaction::create` `PendingDelta` guard (#5) — targets the **141 ms staging phase** that is now larger than the **123 ms commit phase** on 1k bulk inserts!
3. **Execute Phase B (Workstream #3 in [`PerformanceOpportunities-Alpha11.md`](PerformanceOpportunities-Alpha11.md)):**
   - Batch fresh `Index::instance` rows and UUID `intern_batch` (generalizing `prepare_sorted_prefix` for `AdoptedByteKeys` and `FixedKeys`) — expected **−35–50%** off the remaining 123 ms commit phase.
4. **Execute Phase C (#2 schema validation cache) & Phase E (#6a `create_many` / #6b chunked warm scans).**
