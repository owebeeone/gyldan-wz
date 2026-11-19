# Repository code review — round 3

19 November 2026. Reviewed the synchronized GyldanDB alpha workspace on
`main` at `52ec114`. The Windows and MacBook checkouts were clean at that
revision, with identical workspace pins for all 27 members. GitHub confirmed
the workspace commit and the seven newly integrated member commits.

## Build evidence

The incremental MSVC Debug builds on Dabeest failed for both Shared and the
Shared Python native extension. Both hit the same Shared header diagnostic
described below. Neither build reached the test stage. The other evidence in
this report comes from source inspection and targeted probes. No platform
matrix was run.

## Fixes and verification

The three initial fixes target alpha on `main`. The workspace pins record
Shared `4085847`, Engine `db6584d` and Python `2913988`.

| Finding | Local correction and evidence |
| --- | --- |
| R3-001 | A short mutex covers Shared reader-cache pointer access. Two targeted Shared tests passed with MSVC on Dabeest, and the MacBook passed a syntax-only check of the changed call sites. The Shared Python extension and fixture compiled, and four downstream smoke tests passed on Dabeest. |
| R3-002 | Engine validates effective writes against the final schema before publication when schema changes affect them. Seven targeted MSVC checks passed, including the regression for type changes, narrowed reference targets, writer reuse and replay. |
| R3-009 | Python tracks each successful staged edit so a retry or reversion sees the provider's actual pending state. All 26 focused tests passed. After updating the older fixtures to use valid schema identifiers, all 83 Python tests passed on Dabeest. |

The broader Shared Python smoke run was stopped at its time budget. The
four-test rerun used the final integrated changes.

## Findings

### R3-001 — P1 — Shared and Shared Python fail to compile on MSVC

[Shared reader atomics](../gyldan-shared/include/gyldan/shared/native_store.h#L116)
introduced in Shared `4ca4eda` use the free-function overloads for
`std::shared_ptr` atomic access. MSVC emits C4996 (STL4029) for those overloads,
and both native build configurations promote the warning to C2220. This blocks
the Shared tests and the Python native extension on the supported Windows
toolchain. The MacBook's Apple standard library also lacks the C++ atomic
shared-pointer specialization. The local correction uses a mutex for the
cached pointer and keeps mapping, I/O and reader destruction outside the lock.

**Evidence.** Reproduced on Dabeest with MSVC 19.44 in both Debug builds.

### R3-002 — P2 — Engine can accept a live commit that its journal replay refuses

[Commit preparation](../gyldan-engine/include/gyldan/engine/transaction.h#L337)
only revalidates effective writes against the final schema when the resulting
property has a validator. With a plain `number` property, an ordinary
transaction can write a number and then change the property's type to string
before commit. The initial write passes against the earlier schema. The
[type change](../gyldan-engine/include/gyldan/engine/schema.h#L517) allows it
when there is no default or validator. The [replay path](../gyldan-engine/include/gyldan/engine/database.h#L2545)
validates the resolved effects against the final schema and rejects the same
write. A live transaction that succeeds must replay successfully with its
recorded view. Exercise both a type change and a reference-target narrowing.

**Evidence.** Source trace. No live journal/replay probe was run.

### R3-003 — P2 — Shared refuses replaced storage without staling the session

An already open session's [write admission](../gyldan-shared/include/gyldan/shared/native_factory.h#L385)
can reach a fresh catalog inspection. When a different physical journal
claims the same identity as a previously admitted one,
[Shared refuses it](../gyldan-shared/include/gyldan/shared/native_factory.h#L154).
The [open-unit path](../gyldan-shared/include/gyldan/shared/native_open.h#L669)
propagates the refusal and leaves the exposed session healthy. Fresh reads
and writes can still enter it. SHR-66 requires a stale session once this
replacement is detected. This finding concerns Gyldan's handling of a
detected storage error.

**Evidence.** Source trace across admission, catalog inspection and session state.

### R3-004 — P2 — The Python test provider lets callers disable built-in name validation

[Test Python schema removal](../gyldan-test-py/src/gyldan_testing/storage.py#L242)
allows the validator on the built-in concept-name property to be removed.
Creating a concept named `class` then succeeds and can be committed.
[Engine explicitly protects this validator](../gyldan-engine/include/gyldan/engine/schema.h#L557).
This lets tests pass with a schema the native provider refuses.

**Evidence.** Reproduced with current Python sources. The creation was refused
before the rule removal and committed after it.

### R3-005 — P2 — Shared Python can keep part of a refused property redefinition

[The native definition handler](../gyldan-shared-py/native/core_provider.h#L714)
stages individual changes. It removes the old default before removing the old
validator. Engine allows a valid identifier default on the built-in name
property, then refuses to remove that property's mandatory validator. A caller
that catches this error and commits the transaction can lose the old default
despite the redefinition failing. Apply the redefinition atomically or
preflight it before staging changes.

**Evidence.** Source trace. Native reproduction was blocked by the Windows build.

### R3-006 — P2 — GCI can compile files omitted from its verified snapshot

[GCI's source cache](../gyldan-gci/src/gyldan_gci/worker.py#L103) copies incoming
files into the live source tree before replacing its ownership manifest. An
interruption between those steps leaves newly copied files outside the old
manifest. A later successful run removes only paths named in that old manifest,
so a CMake glob can pick up source files from the interrupted run. This
undercuts the guarantee that the result describes the reported snapshot.

**Evidence.** In a temporary cache, an injected failure at manifest replacement
left an added file behind after the next baseline snapshot staged successfully.

### R3-007 — P2 — A nested Store layout hook can corrupt allocation placement

[Plain Store](../gyldan-store/include/gyldan/store/plain_store.h#L667) calculates
the future allocation position before invoking a public layout hook. A hook
that allocates again in the same writer advances the frontier. The outer
allocation then publishes using its earlier position and can rewind the
frontier. The layout API leaves same-writer nesting unspecified. Reject it
explicitly or arrange preparation and publication so the reservation remains valid.

**Evidence.** A current-header WSL probe produced two allocation images beginning
at offset zero and a later image beginning inside the first allocation.

### R3-008 — P3 — Radix Map batch lookups can silently accept a closed writer

[Batch lookup and removal](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L306)
can answer from an empty root or a preparation mirror without checking the
writer's liveness. After the writer is abandoned an empty batch reports
`contains == false` and removal reports absence. RADIX-3 and the API
documentation require a closed-transaction error. The guard belongs before
these shortcuts.

**Evidence.** Reproduced for the empty batch using current headers under WSL.
The mirror path was traced in source.

### R3-009 — P2 — Python query flush can publish edits the caller reverted

[The object flush](../gyldan-python/src/gyldan/objects.py#L520) applies
pending changes to the provider one by one and updates its staged baseline
only after the entire batch succeeds. [Query evaluation](../gyldan-python/src/gyldan/query.py#L372)
can trigger that flush. A validator can reject a later object after an
earlier object has already been staged. If the caller catches the refusal
and resets both objects to their original values, a clean transaction exit
can still publish the earlier edit. The object cache and provider need to
agree after a partial flush fails.

**Evidence.** Reproduced against current Python sources with two generated
objects and an integer rule. After a refused query and a reset, the object
read 7 and the provider held 9. Commit published 9.

### R3-010 — P2 — Point reads can exhaust the native stack walking reference-target schemas

[Shared Python point metadata](../gyldan-shared-py/native/core_provider.h#L257)
invokes [recursive schema collection](../gyldan-shared-py/native/core_provider.h#L306).
The recursion follows reference-target links as well as inheritance.
An ordinary chain of distinct reference targets has no depth bound, so a
point read can exhaust the native stack even when the instance's own schema
is simple. Use a worklist for graph traversal, as
[Engine's query descriptor collector](../gyldan-engine/include/gyldan/engine/query.h#L138)
does.

**Evidence.** Source trace. No native stress test was run.

### R3-011 — P3 — Shared Python drops validator metadata at the descriptor boundary

[Native descriptors serialize the validator](../gyldan-shared-py/native/core_provider.h#L180),
but [the Python decoder](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L67)
drops it. The test provider includes the validator in the corresponding
descriptor. Point and query metadata consequently differ by provider.

**Evidence.** A Python probe decoded a descriptor containing a validator and
verified that the resulting property metadata omitted it.

### R3-012 — P3+ — Log macro argument failures can still be sent to a replacement route

[The logging macro](../gyldan-log/include/gyldan/log/macros.h#L22) evaluates its
event and field arguments before the original destination is captured by
`Channel::submit_described`. If an argument switches routes and throws, the
macro reports to a fresh route snapshot. The R2-003 fix covers description
callbacks inside submission. Capture of macro arguments remains affected.

**Evidence.** A current-header WSL probe reconnected the channel from a
throwing event expression. The original destination recorded zero failures
and the replacement recorded one.

### R3-013 — P3 — Core Python query equality collapses distinct keyed-entry tests

The [Python look type](../gyldan-core-py/src/gyldan_core/query.py#L30) stores
the caller's raw key. Python considers `True`, `1`, and `1.0` equal, although
both providers use separate key kinds. Conditions built from these three
looks compare equal and collapse if a caller deduplicates them. Conversely,
an equivalent raw and tagged integer key compare unequal. Canonicalize the
stored key at construction so equality follows query semantics.

**Evidence.** Reproduced against current Python sources.

### R3-014 — P3 — Docs sync can leave a partial vendor update that blocks retry

[The docs sync tool](../gyldan-docs/tools/sync_sources.py#L136) updates vendor
files while collecting the next manifest. If a later source checkout or read
fails, the previous manifest stays in place and the next sync's integrity
check refuses the partially updated vendor tree. Collect and validate the
complete input before publication and make interrupted writes recoverable.

**Evidence.** A simulated late source read failure left a partial update and
blocked retry in a temporary tree. The current vendor integrity and generated
reference checks both passed.

### R3-015 — P3 — New C++ changes miss the workspace formatter

The pinned clang-format 19.1.5 rejected nine of the twelve changed C++ files
checked across Base, Generations, B+ Tree and Radix Map. These include
[`crc32c.h`](../gyldan-base/include/gyldan/base/crc32c.h),
[`checkpoint_test.cpp`](../gyldan-generations/tests/checkpoint_test.cpp),
[`radix_binding.h`](../gyldan-bplus-tree/include/gyldan/bplus_tree/radix_binding.h)
and [`look_aside_map.h`](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h).
The [workspace standard](CPP_CODING_STANDARDS.md#12-consistent-formatting-and-vertical-whitespace)
defines the pinned checker. The lexical brace and conditional checks passed
across the nine storage-structure and seven native-layer repositories checked.

## Earlier findings and test gaps

- **R1-013** remains open. The Files fork teardown policy decision is tracked
  in [the fork study](FORK_POLICY_STUDY.md).
- The B+ Tree typed model tests cover the opt-in look-aside policy. The
  [stored-state prepare/install round trip](../gyldan-bplus-tree/tests/bplus_test.cpp#L405)
  still instantiates the default policy, so it does not cover that path under
  the new policy.
- This review sampled the fixes recorded in [the Round Two update](ROUND2-UPDATE.md).
  It did not rerun the earlier regressions across all platforms.
- Seven Validator Python conformance cases passed with an available native
  DLL. Its exact source revision was unverified, so this does not establish
  native conformance for the synchronized commit.

## Repository coverage

Each row describes the areas inspected at the pinned revision. A row without
a new finding means no additional defect was established in the areas sampled.

| Repository | Reviewed revision | Areas inspected and result |
| --- | --- | --- |
| Base | `657a9784d09d` | CRC-32C recurrence, byte order, split and tail handling, typed codecs. R3-015. |
| BigInt | `3b1ba7222e7c` | Stateful allocator equality checks and destination-owned copy temporaries. |
| B+ Tree | `a6513fdc5fca` | Opt-in directory binding, default policy, typed model and stored-state coverage. R3-015. |
| Catalog | `a11564beebe5` | Snapshot scans, lookup, and scan-end identity pruning. |
| Core | `73396f06d37c` | Bootstrap rule metadata, signed representation conversion, normalized key equality and ordering. |
| Core Python | `9ca695075b4d` | Key kinds, selector normalization, negation, validator construction. R3-013. |
| Docs | `be11af5bfea7` | New archive scope, vendored inputs, pinned manifest, reference generation and refresh recovery. R3-014. |
| Engine | `50dd670637ec` | Commit preparation, validation, replay, repeated close and schema guards. R3-002. |
| Files | `dba3d968046a` | Both native identity registries and fork-child observer lifecycle. R1-013 remains open. |
| GCI | `7c1028789fa6` | Test-preset validation, target ABI evidence and source-cache ownership. R3-006. |
| Generations | `95c3ea51b9d3` | Frozen candidate, pre-publication hook and checkpoint retry. R3-015. |
| Grow-list | `7959f31c5a20` | Store-local recursion guard and prepared-write callers. |
| Journal | `b441bb7322a9` | Recovery-boundary adjacency, committed-slot metadata and ambiguous suffix handling. |
| Key Encoding | `c47ececec62f` | Canonical numeric and text encodings, tuple comparison and bounds. |
| Log | `93abf12d6c56` | Scoped destinations, macro argument capture and shutdown contract. R3-012. |
| Mapped | `dba14d8c1f2e` | Lock ordering, sealing retry and durable generation reporting. |
| Memory | `d5316f0a7c3c` | Inherited-session guard and existing POSIX fork regression. |
| Object Table | `3dbd38a617ec` | Fixed encoding ownership, current-view resolution and remapped direct/prepared write tests. |
| Python | `a20384c5e1e7` | Collection ownership, object caches, query-triggered flush and transaction failure recovery. R3-009. |
| Query | `cdff25088122` | Traversal and planner ownership fixes, index candidate coverage and filtering. |
| Radix Map | `32fc4cad4287` | Look-aside state, historical roots, prepared batches and closed-writer handling. R3-008, R3-015. |
| Shared | `4ca4edaa637e` | Retained readers, pre-durable candidates, child discovery, replacement refusal and recovery. R3-001, R3-003. |
| Shared Python | `8a92288dda94` | Native extension build, point metadata, descriptor projection and property updates. R3-001, R3-005, R3-010, R3-011. |
| Store | `81b735f302bb` | Allocation placement across layout callbacks and error handling. R3-007. |
| Test Python | `af598753c508` | Inheritance keys, staged edits, merge and schema validation parity. R3-004. |
| Testing | `2c98b28de072` | Allocator counter lifetime, memory alignment and lexical do-while handling. |
| Validator | `0577b5941aea` | JSON grammar, numeric and regex parity, and CMake/Python packaging. |

The workspace root was checked for pin agreement and history integration.
The MacBook received the exact published root object through a verified bundle
because its unattended GitHub authentication was unavailable.
