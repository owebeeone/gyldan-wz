# Performance Work Status 001

Written 2026-11-23 so another agent can take over the commit-path performance work.
The harness and profiler scripts are copied next to this file in `PerformanceWorkStatus-001/`. The originals were in a session scratchpad that can be cleared.

## 1. Goal and workload

The goal is to make Gyldan's **commit** faster on the lens conformance fixture build. The workload is the lens fixture: concepts, properties and records created through the public `gyldan_shared` provider. It commits in batches of 20 into a fresh catalog. Timing splits each batch into:

- **ops**: the Python-side work inside the transaction;
- **commit**: `handle.commit()`.

Only **commit** is the target.

The standard configuration is a 4 MiB segment (`segment_size=4194304`) and batch 20. A 64 KiB segment is the secondary check. Debug is measured too, because the user cares about Debug times.

## 2. Results so far

Medians of alternating runs (`measure.sh`): Release n=5, Debug n=3.

| Step | Release 4 MiB | Release 64 KiB | Debug 4 MiB | Where |
|---|---|---|---|---|
| Starting point | 0.783 s | n/a | 21.8 s | |
| B+ tree node write fix (`image()` compares slot writes) | −31% | | | bplus-tree `19fd56c` |
| Leaf cache: radix-map `Finger` + B+ tree directory lookup | −40% | −31% | −45% | radix-map `20e5c2f`, bplus-tree `38ed62b`, root `f7c687a` |
| Per-read dedupe of stored-reference checks | 0.315 → 0.281 s (−11%) | 1.778 → 1.661 s (−7%) | 7.82 → 6.85 s (−12%) | **uncommitted**, §3.1 |
| **Cumulative** | **0.783 → 0.281 s (−64%)** | | **21.8 → 6.85 s (−69%)** | |
| `Commit::context()` by reference | being measured | | | **uncommitted**, §3.2 |

## 3. State of the code

### 3.1 Uncommitted: per-read dedupe (reviewed, unit tests pass)

This change has gone through adversarial review twice. The second verifier found no behaviour difference, only a narrower window for a race with a concurrent seal. The gyldan-generations, gyldan-object-table and gyldan-mapped unit tests pass in Debug and Release. The suites have not yet been confirmed for this change on its own; the run in §3.3 covers it together with §3.2.

The change reuses facts that a single stored-reference read used to re-derive:

- **`gyldan-generations/include/gyldan/generations/store.h`**
  - `segment_of(location)` gives a location's segment view.
  - `header_in(location, view)` and `own_in(data, location, view)` take that view, so it is fetched once.
  - `resolve()` returns `Resolved { metadata, segment }` (line ~327).
  - `object_address(location, resolved)` (line ~359): under checked policy it validates against the segment view that `resolve()` already fetched. `read`, `write`, `read_bytes` and `write_bytes` use it.
  - `locate_holder()` (line ~493) holds the checked body of `validate_holder()` and returns where it found the field.
  - `StoredFixedRef::load`, under checked policy, decodes through `decode_at(found, word)` and does not locate the holder a second time.
- **`gyldan-generations/include/gyldan/generations/segment_pointer.h`**
  - `PointerAccess::validate_in(pointer, view, size, alignment)` (line ~193).
  - `StoredSegmentPtr::home_view()` (line ~210).
  - `StoredSegmentPtr::decode_at()` (line ~247): for a same-segment target it reuses the holder's segment view.
  - `decode()` is unchanged.
- **`gyldan-object-table/include/gyldan/object_table/table_store.h`**
  - `Opened` carries the `Access *` that `open_envelope()` (line ~340) found.
  - `bind_fixed()` (line ~688) uses it and only falls back to a second `containing()` lookup when it is null.

The working copy of `segment_pointer.h` had been rewritten with CRLF line endings. It is back to LF, which the repo enforces with `* text=auto eol=lf`. Check `git diff` before committing.

### 3.2 Uncommitted: `Commit::context()` returns a const reference (in progress)

- **`gyldan-generations/include/gyldan/generations/writer.h:108`:** `context()` now returns `const std::shared_ptr<detail::CommitData<Space, Check>> &` instead of a copy. Before, each `write_bytes` made three `shared_ptr` copies and kept one, so this removes two atomic increment/decrement pairs per write. Refcounting was about 13% of commit self time.
- **`store.h` `create()` (line ~396) and `copy()` (line ~415):** `auto data = tx.commit_.context();` became `const auto &data = ...`.
- **Review result:** no bugs. All callers are in store.h. Nothing stores the reference, nothing moves from it, and overload resolution is unchanged.
- **One behaviour difference in `create()`:** the user initializer runs while `data` aliases `tx.commit_.data_`, and the alias is used afterwards for the lease. An initializer that moved or destroyed `tx` would leave the reference dangling. The old copy failed cleanly with `used_after_transaction`. No in-tree initializer does this.

  **Next action:** restore `auto data = tx.commit_.context();` (a copy) in `create()` only, so behaviour is exactly the status quo. That costs one refcount pair per create; `copy()` can keep the reference. It was not done yet because the build in §3.3 was reading these headers.

### 3.3 Background run at hand-over

One background job builds the extension, runs the unit tests, runs the suites, then times the result. It was started from the original scratchpad:

`C:\Users\gianni\AppData\Local\Temp\claude\dc74584c21ebbee2\9b9ef3f9-39d0-4ad4-9d6a-c5842a8cc669\scratchpad\bpw`

- **Baseline (`pkg/base-*`):** the dedupe build (§3.1).
- **Changed (`pkg/new-*`):** dedupe + the `context()` reference (§3.2), with the `create()` reference still in place.

Progress at hand-over:

| Stage | Status |
|---|---|
| Build | `BUILD_OK` |
| Unit tests | All pass: generations 123/123, mapped 94/94, object-table 79/79, Debug and Release |
| Suites | Running; gyldan-engine Release passed |
| Timing | Not started |

Where its output lands:

- the summary is printed at the end of the task output, `...\9b9ef3f9-...\tasks\bje5kd92f.output`;
- test logs are `suite-*-test.log` and `unit-*-test.log` in that bpw folder;
- raw timings are in `results.jsonl`, which `measure.sh` truncates at start; run `python summarize.py results.jsonl` on it.

If that scratchpad is gone, rebuild and re-measure with the copies here (§5).

### 3.4 Committed but not pushed

Push only with the user's explicit approval (§6).

| Member | Unpushed commits |
|---|---|
| root (`E:\projects\limbo\gyldan-wz`) | 4: `b1de0a5`, `86c6582`, `4aa1085`, `f7c687a`. The lock records **gyldan-space-probe**, which is local-only and belongs to the parent session's work. Resolve that with the user before pushing root. |
| gyldan-bplus-tree | 2: `19fd56c`, `38ed62b` |
| gyldan-radix-map | 1: `20e5c2f` |
| gyldan-generations | 1: `bf52021` (AllocationIndex scan resume, earlier study work) |
| gyldan-docs | `d2600a3`; `main` has no upstream configured, so check with `gwz` |
| gyldan-object-table | nothing unpushed (`b7a49e6` is upstream) |

## 4. Where the time goes now

Profile `r4m2`: current code before §3.2, Release with symbols, 4 MiB, batch 20, 12 builds. The full tree and tables are in `PerformanceWorkStatus-001/prof/r4m2/report.txt`, and the previous profile is in `prof/r4m/report.txt`. All figures are shares of commit samples.

**Engine level**
- `Mutation::set` 29.7%, interning 26%, `record_metadata` 21.5%.
- Each operation does about 280 B+ tree slot reads, so fewer operations per record shrinks everything below.

**Stored-reference reads**
- `StoredRef::load` (object-table `reference.h:173`): 45.8% inclusive.
- `read_leaf`: 34.1%.
- **Inside `bind_fixed`, 21.9%:**
  - `open_envelope` 12.4%, of which `AddressIndex::containing` is 6.6% and the target header read (`read_bytes`) 4.7%;
  - self-reference check (`encoded_self` → `StoredFixedRef::load`) 7.7%.
- **Outside `bind_fixed`:**
  - the field's own `StoredFixedRef::load` 6.2%: `locate_holder`/`allocation_at` about 4%, `home_view` about 2%;
  - `TableStore::validate_holder` (table_store.h:724) and its `containing()` 4.4%.
- **Infrastructure costs, self time:**
  - `SegmentView::metadata`, the inlined `SegmentFiles::view()`: 10.8%. It is a pointer chase from slot to segment to mapping, plus four acquire loads, and each read still fetches about four views.
  - atomic loads 8.9%, of which `AddressIndex::floor` is 4.3%: a trie walk with one acquire load per level.
  - The `AddressIndex` 64-entry cache is cleared on every revision bump. Every allocation bumps the revision, so during commit the cache almost never hits.

**Write side**
- `validate_lease` 10.9%.
- `shared_ptr` refcounting about 13%: `_Decref` 7.4%, copy-construct 5.5%. `Commit::context()` in `write_bytes` accounts for 3.6%; this is §3.2.
- Heap about 8.7%.

**Why the dedupe gave only 11%.** It could only remove work repeated *within* one read; the old profile put that at about 10%. The rest is checks that are new to each read but repeat *across* reads: each read re-proves the same facts about the same leaf, segments and objects as the read before. Removing that needs a cache that lives across reads.

## 5. How to build, test, measure and profile

All of this runs on Windows with VS 2022 BuildTools (`vcvars64.bat`), the "Visual Studio 17 2022" generator, and Python 3.13 at `C:/Users/gianni/AppData/Local/Programs/Python/Python313/python.exe`.

### Scripts in `PerformanceWorkStatus-001/bpw/`

| Script | What it does |
|---|---|
| `build.bat` | Configures once and builds the `_native` extension, Release and Debug, into `gyldan-shared-py\build\bpw\{Release,Debug}\_native.cp313-win_amd64.pyd`. Prints `BUILD_OK`. |
| `unit.bat` | Builds and runs ctest for gyldan-generations, gyldan-object-table and gyldan-mapped, in their `build\{release,debug}-Windows` trees. Prints `<member> <config> ok` lines and `UNIT_DONE`; logs go next to the script. |
| `suites.bat` | The same for gyldan-engine, gyldan-shared and gyldan-memory. Prints `SUITES_DONE`. |
| `tests.bat` | gyldan-bplus-tree `bplus_tests`, Debug and Release. |
| `radix.bat` | gyldan-radix-map `radix_tests`, Debug and Release. |
| `run_lens.py <pkg-dir> <label> <segment> <batch>` | One timed fixture build; prints one JSON line. |
| `measure.sh` | Alternates `pkg/base-*` and `pkg/new-*` so drift hits both equally: Release ×5 at 4 MiB and 64 KiB, Debug ×3 at 4 MiB. Writes `results.jsonl`; then run `python summarize.py results.jsonl`. |
| `lensfix/` | A copy of the lens fixture, taken from the lens lane, which is read-only to us. |

Before measuring, create two directories (and `bpw\dbs\` for temporary catalogs):

- `pkg/<variant>/gyldan_shared/`, where `<variant>` is base-rel, base-dbg, new-rel and new-dbg;
- `PerformanceWorkStatus-001/prof/pkg/gyldan_shared/`, holding the same Python package plus `_native.pdb`, for the profiler.

Each holds a copy of `gyldan-shared-py\src\gyldan_shared` plus the matching `_native.cp313-win_amd64.pyd`. To compare a change:

1. Put the baseline build's pyds in `base-*`.
2. Build the change and copy its pyds into `new-*`.
3. Run `measure.sh` with nothing else running.

### Profiler in `PerformanceWorkStatus-001/prof/`

The profiler is a custom sampler that suspends the thread, then walks the stack with `StackWalkEx`, following inline frames.

1. Build it with `build_sampler.bat`. Build an extension with symbols (`/Zi /DEBUG`) with `build_ext.bat`, into `gyldan-shared-py\build\bpw-prof`.
2. Copy that pyd and pdb into `prof/pkg/gyldan_shared/`.
3. Run `python prof_run.py <pkg-dir> <out-dir> 4194304 20 <repeats> <interval_ms>`. It expects `../bpw/lensfix` and `../bpw/dbs` next to `prof/`. r4m2 used 12 repeats.
4. Analyse:
   - `python analyze.py <out>/stacks.txt 2.5 60 > <out>/report.txt` gives the top-down tree plus inclusive and self tables;
   - `focus.py stacks.txt <frame> <min_pct> <depth>` gives the subtree under a frame;
   - `callers.py stacks.txt <leaf> <min_pct> <depth>` gives the callers of a leaf, bottom-up.

### Gotchas

- `cmd //c` from Git Bash needs absolute Windows paths. `%errorlevel%` expands at parse time, so use `call` and wrapper `.bat` files.
- The "`vswhere.exe` is not recognized" message from vcvars is harmless.
- MSVC hashes names over 4096 characters (`??@md5@`). The sampler records `file:line`, and `analyze.py` names those frames `#file::function`.
- Quirk: a frame labelled `push_back` under `bplus_tree.h:246` is really `image()`'s loop.
- The radix test configure needs `-DGYLDAN_TESTING_FETCH_GOOGLETEST=ON -DGYLDAN_RADIX_MAP_FETCH_GOOGLETEST=ON`. Its exe is under `build\bpw\tests\<Config>`.

## 6. Rules for this work

- **Never push without the user's explicit approval.** To push: `gwz push --identity "C:/Users/gianni/.ssh/id_rsa"`, with limited concurrency. GitHub SSH is flaky under fan-out, so retry failed network commands.
- **Commits go through gwz, from the workspace root:**
  - stage with `gwz add --target <member> <member>/path`;
  - commit with `gwz commit --target <member|@root> -m "..."`;
  - a member commit auto-stages the root's `gwz.conf/gwz.lock.yml` and `markers/conf-integrity.yml`;
  - end messages with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`;
  - commit only when the user asks.
- **Do not touch** the untracked root files `dev-docs/CHANGE_NOTIFICATIONS_PROPOSAL.md`, `dev-docs/ROUND7.md` and `dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`.
- **Other sessions' work:** the lens lane is read-only, and gyldan-space-probe belongs to the parent session.
- **Every change must keep exact status-quo semantics.** Each change so far got:
  - an adversarial review of behaviour, including fault-injecting spaces (a `Space::view` that throws);
  - green unit tests and suites, in Debug and Release;
  - an alternating base/new measurement.
- **The user dislikes wasted tokens.** Keep agent briefs strict to the question, and don't research what isn't needed.

## 7. Next steps, in order

1. **Finish §3.2.**
   - Restore the copy in `create()`.
   - Rebuild, then run `unit.bat`, `suites.bat` and `measure.sh`, with dedupe as the baseline.
   - Report the numbers. Expect about 5% off Release commit.
   - Then ask the user about committing §3.1 and §3.2, in gyldan-generations and gyldan-object-table. The user did not answer an earlier commit offer, so ask once.
2. **Make the `AddressIndex` cache survive allocations** (object-table `detail/address_index.h`, `containing()` / `floor()`).
   - Instead of clearing all 64 entries on every revision bump, invalidate only entries that the new allocation's range can change.
   - It must stay exact: a freed entry can sit inside the new range. Prove it, and test it adversarially, before relying on it.
   - Prize: up to most of the 11% spent in the two `containing()` walks.
3. **A per-transaction (per-view) memo of validated stored-reference targets and fixed segment facts.** This was the user's own suggestion.
   - Key it by stored word; cache each segment's view and mapping facts.
   - Invalidate on remove, abandon and remap.
   - It removes most of the roughly 25% the read checks still cost. Background is in `STORAGE_EFFICIENCY_STUDY.md` items 1.7 (stored-reference fast path) and 1.11 (structural read memo); prototypes are under `storage-efficiency-study/design/quant-*`.
4. **Fewer operations per record:** the intern cache (study 1.10) and an inline attempt UUID (study 1.2). These cut the roughly 280 slot reads per operation that multiply every cost above.
5. **Write side:** `validate_lease` (10.9%) and the heap (8.7%) are untouched. Profile them after steps 1–2.
