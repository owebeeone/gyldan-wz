# Round Five — Code-axis review

**Review object** — Workspace `02b9456ef9be08f5bdf66345316077b4c5baae35` and all 27 member revisions in its committed [`gwz.lock.yml`](E:/projects/limbo/gyldan-wz/gwz.conf/gwz.lock.yml).

**Date** — 19 November 2026. Approximately four minutes of source inspection.

**Axis** — Independent, adversarial, read-only Code review covering public entry points, provider parity, and build contracts. Target **GyldanDB alpha on `main`**.

**Verdict: NO-GO** — Two P2 provider-parity defects. The seven assigned Round Four counterexamples are source-resolved at the locked revisions.

## Prior-finding closure table

| ID | Disposition claimed | Original counterexample retraced | Status |
| --- | --- | --- | --- |
| R4-001 | Validate effective writes after an admitted schema edit, including a reverted edit. | `number → string → number` drops the restored metadata from the effective effects, but the schema-change flag is set before the effect check. The surviving string is refused before publication, through the same final-schema slot checks used by replay. Test Python diverges under P2-1. [Preparation](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:526) · [Commit](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1028) · [Replay](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:2611) | Source-resolved in Engine |
| R4-003 | Admit new property definition and attachment together. | Inherited-name and descendant conflicts fail against the prospective schema before the journal batch. Success admits the creation, initial values, and binding together. [Python dispatch](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:808) · [Engine candidate](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:420) · [Regression](E:/projects/limbo/gyldan-wz/gyldan-engine/tests/database_test.cpp:410) | Source-resolved |
| R4-006 | Link the value-limits target through Engine. | Both standard and standalone composition load `gyldan::engine`, whose interface links `gyldan::validator`. Testing obtains GoogleTest through its own package or source dependency path. [Composition](E:/projects/limbo/gyldan-wz/gyldan-engine/tests/composition/CMakeLists.txt:3) · [Target](E:/projects/limbo/gyldan-wz/gyldan-engine/tests/composition/CMakeLists.txt:55) · [Engine exports](E:/projects/limbo/gyldan-wz/gyldan-engine/CMakeLists.txt:38) | Source-resolved |
| R4-007 | Preserve the selected Channel and Runtime binding during macro argument evaluation. | Channel pins the route, category, and description. Runtime copies the logger, and `ContextLogger` retains the bound description and its owner with either target. Plain and composed Runtime regressions cover event and field reassignment. [Channel](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/channel.h:59) · [Runtime](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/runtime.h:194) · [Context](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/context.h:33) · [Regression](E:/projects/limbo/gyldan-wz/gyldan-log/tests/log_test.cpp:729) | Source-resolved |
| R4-008 | Preserve the mandatory rule on compatible built-in definition revisions. | Canonical Python input bypasses removal of the mandatory rule. Equivalent noncanonical stored JSON can be reassigned in place. Omission and replacement still reach the Engine guard. Test Python accepts a candidate with the mandatory rule intact. [Normalization](E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/_property_validator.py:39) · [Native plan](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:231) · [Reference validation](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/schema.py:207) | Source-resolved |
| R4-011 | Check writer liveness when inspecting a prepared look-aside root. | An empty or populated preparation calls `tx_->number()` before exposing the root. Failed and committed batches still refuse at the batch-phase check. [Inspection](E:/projects/limbo/gyldan-wz/gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h:306) · [Regression](E:/projects/limbo/gyldan-wz/gyldan-radix-map/tests/look_aside_test.cpp:215) | Source-resolved |
| R4-012 | Document the wheel build and CTest limit separately. | Wheel preparation runs through an `ALL` build target. The option applies to the registered CTest check, as the README now says. [CMake](E:/projects/limbo/gyldan-wz/gyldan-shared-py/CMakeLists.txt:27) · [README](E:/projects/limbo/gyldan-wz/gyldan-shared-py/README.md:147) | Source-resolved |

## Changed-range analysis

Since Round Four’s initial review, the Engine commit adds final-schema validation for reverted edits and prospective creation and attachment. Core exposes the compound operation, Core Python documents the binding, Shared Python uses the operation and preserves the mandatory rule during revisions, Log pins both built-in logger types, and Radix Map checks the look-aside writer. The new findings concern two separate provider obligations. Neither reopens the original Engine or new-definition attachment counterexample.

## 0. Evidence base

`gwz status` reported a clean workspace on `main` at entry and exit. `git rev-parse HEAD` and each member’s `rev-parse HEAD` agreed with the committed root and all 27 lock entries both times. I used `git show`, `git diff`, `rg`, and direct source reads. I ran no builds, tests, formatters, or network operations. Round Four’s focused test results are historical evidence. [Round Four summary](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-SUMMARY.md) · [Prior Code review](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-ReviewCode.md) · [Log follow-up](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-ReviewCode-3.md)

| Assigned repository | Evidence sampled |
| --- | --- |
| Base | Fixed-width byte-codec bounds before reads and growth before writes. [Byte codec](E:/projects/limbo/gyldan-wz/gyldan-base/include/gyldan/base/byte_codec.h:31) |
| BigInt | Destination-allocator copy and swap checks, signed conversion, and exact comparison with doubles. [Value](E:/projects/limbo/gyldan-wz/gyldan-bigint/include/gyldan/bigint/detail/value.h:26) · [Comparison](E:/projects/limbo/gyldan-wz/gyldan-bigint/include/gyldan/bigint/detail/binary_float.h:76) |
| Core | Handle and provider forwarding for compound creation and the operation’s contract. [Handle](E:/projects/limbo/gyldan-wz/gyldan-core/include/gyldan/core/handle.h:224) · [CORE-91](E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:593) |
| Core Python | Definition lifecycle, tagged key equality, and validator normalization. [Definitions](E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/REQUIREMENTS.md:124) · [Tagged keys](E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/values.py:63) |
| Docs | Pinned source snapshot, explicit refresh, validation and recovery paths. [Inventory](E:/projects/limbo/gyldan-wz/gyldan-docs/docs/reference/sources.md) · [Refresh](E:/projects/limbo/gyldan-wz/gyldan-docs/tools/sync_sources.py:188) |
| Engine | Pending mutation admission, schema checking, commit/replay, composition dependency links. [Transaction](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:328) · [Replay validation](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/merge.h:150) |
| Key Encoding | Writer append guarantee, canonical scan/decode, range endpoints. [Writer](E:/projects/limbo/gyldan-wz/gyldan-key-encoding/include/gyldan/key_encoding/writer.h:96) · [Bounds](E:/projects/limbo/gyldan-wz/gyldan-key-encoding/include/gyldan/key_encoding/bounds.h:30) |
| Log | Macro call target, Runtime and Channel ownership, callback delivery, and shutdown contract. [Macros](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/macros.h:20) · [Runtime](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/runtime.h:282) |
| Memory | Open-time process guard, POSIX fork regression and replay entry point. [Assembly](E:/projects/limbo/gyldan-wz/gyldan-memory/include/gyldan/memory/memory.h:48) · [Fork regression](E:/projects/limbo/gyldan-wz/gyldan-memory/tests/posix_process_test.cpp:113) |
| Python | Generated object creation, flush ordering and staged baseline recovery, binding to provider. [Creation](E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:149) · [Flush and exit](E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:531) |
| Query | Owned traversal plans, specification lifetime, documented index borrowing, and filtered execution. [Planner](E:/projects/limbo/gyldan-wz/gyldan-query/include/gyldan/query/query_planner.h:26) · [Executor](E:/projects/limbo/gyldan-wz/gyldan-query/include/gyldan/query/executor.h:130) · [Lifetime contract](E:/projects/limbo/gyldan-wz/gyldan-query/dev-docs/CORE_INTEGRATION_API.md:110) |
| Shared Python | Public definition calls, native dispatch and preview, wheel build and CTest separation. [Public calls](E:/projects/limbo/gyldan-wz/gyldan-shared-py/src/gyldan_shared/core_provider.py:509) · [Native dispatch](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:799) |
| Test Python | Definition candidate, topology and assignment checks, commit publication. [Definition](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/model.py:117) · [Commit](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/storage.py:470) |
| Testing | GoogleTest discovery, installed test support, source-rule tokens, allocating-thread accounting. [CMake](E:/projects/limbo/gyldan-wz/gyldan-testing/CMakeLists.txt:21) · [Allocation](E:/projects/limbo/gyldan-wz/gyldan-testing/include/gyldan/testing/allocation.h:104) |
| Validator | Exact integer/real comparisons, JSON parser limits and exported dependency target. [Comparison](E:/projects/limbo/gyldan-wz/gyldan-validator/src/validator.cpp:247) · [Parser](E:/projects/limbo/gyldan-wz/gyldan-validator/src/validator.cpp:744) · [Target](E:/projects/limbo/gyldan-wz/gyldan-validator/CMakeLists.txt:74) |

## Problem, requirement provenance, and scope

The operator requested a parallel adversarial review across the locked workspace, verification of Round Four fixes, and priority-ordered findings without tests. I used the workspace C++ standards and member requirements to check normal supported routes. Fixes are proposed for alpha on `main`. Neither finding needs a new storage format, a compatibility path, a new dependency, or a change in the public API. This assignment authorized review only. [Workspace rules](E:/projects/limbo/gyldan-wz/AGENTS_GWZ.md) · [C++ standards](E:/projects/limbo/gyldan-wz/dev-docs/CPP_CODING_STANDARDS.md)

## Surface check

I read the Core provider and foundation documents and the Core Python object-layer API before tracing implementation. The first-use path follows the existing transaction lifecycle. Start a transaction, create the definition and its binding, inspect the effective definitions, then commit or roll back. Core supplies the attachment name separately from its metadata. Python exposes `define_property` for creation and revision and `use_property` for existing definitions. P2-2 is a failure at this second public entry point. [Core provider guide](E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/PROVIDER_API.md:38) · [Python object layer](E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/OBJECT_LAYER_API.md:45) · [Python definitions](E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/REQUIREMENTS.md:124)

## 1. Findings

### [P2-1] Test Python commits a surviving value that the final schema refuses

Start with a committed `number` property and an instance. In one transaction, use `define_property` to revise the property to `string`, write a string to the instance, then revise the same property back to `number`. Native Engine refuses the commit before publication under ENG-57. Test Python checks the write against the temporary schema, then drops the reverted definition changes at commit and only checks topology and metadata. It installs the surviving string. The reference provider can therefore pass a transaction that the native provider refuses. This is a new parity defect adjacent to the resolved R4-001 Engine counterexample. [ENG-57](E:/projects/limbo/gyldan-wz/gyldan-engine/dev-docs/REQUIREMENTS.md:344) · [Test Python parity](E:/projects/limbo/gyldan-wz/gyldan-test-py/dev-docs/REQUIREMENTS.md:76) · [Assignment](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/storage.py:224) · [Publication](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/storage.py:470)

Validate surviving effective writes against the final pending view when the transaction touched relevant schema, including edits that return to the starting value. Limit the validation to effective writes. The shared regression should require both providers to refuse the string, preserve committed state, and allow a fresh attempt with a number.

### [P2-2] Shared Python attaches a definition with no `required` field

Create a detached `property` through the public builder with a name and a `property_type`, omitting `required`. Call `owner.use_property(id)`. Native dispatch reads the name and directly writes the attachment. Engine defaults the absent metadata to optional, so the attachment can commit. PYC-22 expressly requires a not-acceptable refusal when `required` is absent. Test Python checks the raw definition and refuses it. This is separate from R4-003, which fixed creation of a new definition through `define_property`. [PYC-22](E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/REQUIREMENTS.md:137) · [Native attachment](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:830) · [Engine default](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/schema.h:167) · [Reference definition check](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/schema.py:109)

Check definition kind and the required raw metadata at the Shared Python attachment boundary before staging the binding. Use the same builder and attach sequence in both providers, catch the refusal, commit surrounding valid work, and confirm the refused binding is absent.

## 2. Invariant analysis

- Engine’s final-schema check now runs even when the schema-writing record becomes ineffective. The newly found provider divergence is in Test Python’s separate publication implementation.
- Atomic new-definition attachment rejects candidate conflicts before staging records. Existing-definition attachment requires its own PYC-22 metadata check.
- The Log route and composed owner survive payload evaluation in both implementations. The custom logger reference fallback remains available through the existing target dispatch.
- Query’s returned choice retains its specification across planner mutation. The source documents that callers own the lifetime of the borrowed index. [Query lifetime contract](E:/projects/limbo/gyldan-wz/gyldan-query/dev-docs/CORE_INTEGRATION_API.md:110)

## 3. Risks and next action

Resolve P2-1 and P2-2 before Code-axis approval and retrace both public sequences on the corrected tuple. Round Five provides source evidence only. Platform build and runtime qualification, formatter conformance, and the State-axis cases are outside this report’s verification.
