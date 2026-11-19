# Round Four remediation — Code-axis review

**Review object:** Local Round Four remediation for **alpha on `main`**, 19 November 2026. Workspace HEAD `97517aa64916550d59b2a0c5be45866f7cb9a9d6`. Combined review digest `641a199cb244295ba6fb0be2c93c91f641075154a219301aeabef984cd1e6d87` matched at entry and exit. The controlling plan was [ROUND4-RemPlan.md](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-RemPlan.md), SHA-256 `d2395057fd024990c6e9e1159ab144a86c9c598c73165d29364537fa01dcf182`.

**Axis:** Independent, adversarial, read-only Code review. The State review ran separately. Findings below come from the source and prior filed evidence.

**Verdict: NO-GO.** One P2 remains open. R4-007 fixes the original Channel path, while the public Runtime logger path still uses the replacement binding for an already admitted call.

## Prior-finding closure table

| ID | Disposition claimed | Original counterexample retraced on this patch | Status |
| --- | --- | --- | --- |
| R4-001 | Validate effective writes after an admitted schema edit, including a reverted edit. | Type `number → string → number` leaves the type record ineffective but sets `schema_edited` before the effect check. The surviving string write is refused by the final-schema check before publication. The preparation-error path rolls back and releases the writer. A corrected numeric write can pass the same schema checks used for replay. [Preparation](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:526), [commit and refusal](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1028), [replay validation](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:2609) | Source-resolved |
| R4-003 | Admit definition creation and attachment as one Engine mutation. | An inherited name conflict is detected against the prospective binding. A conflict introduced in an existing descendant is detected by validation of the candidate schema. Both occur before the operation batch reaches the journal. The original transaction remains usable, and a successful call records creation, initial properties and attachment with consecutive operation numbers. [Native caller](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:826), [candidate and admission](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:420), [regression](E:/projects/limbo/gyldan-wz/gyldan-engine/tests/database_test.cpp:409) | Source-resolved |
| R4-006 | Use Engine's exported target for the value-limits test. | The composition target links `gyldan::engine`. The standalone project also loads Engine's dependency graph, which supplies Validator transitively. [Composition target](E:/projects/limbo/gyldan-wz/gyldan-engine/tests/composition/CMakeLists.txt:56), [Engine dependency contract](E:/projects/limbo/gyldan-wz/gyldan-engine/CMakeLists.txt:38) | Source-resolved |
| R4-007 | Pin destination, category, description and owner before event or field evaluation. | A Channel target now owns its original category and description, and Channel-backed composition retains the original callback and owner. The Runtime-backed composition published in the Log README still passes the mutable logger by reference. See P2-1. [Channel pin](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/channel.h:59), [context pin](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/context.h:33), [README example](E:/projects/limbo/gyldan-wz/gyldan-log/README.md:49) | Open |
| R4-008 | Keep the mandatory built-in rule during a revision that supplies the same canonical rule. | The public Python path normalizes the supplied rule. A canonical rule bypasses removal of the existing mandatory rule. Equivalent stored JSON with noncanonical formatting can be reassigned in place. Omission or replacement still enters the guarded removal path. Test Python validates the prospective revision while keeping the protected rule and bindings. [Python normalization](E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/_property_validator.py:39), [native edit plan](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:231), [reference enforcement](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/schema.py:207) | Source-resolved |
| R4-011 | Require writer liveness during look-aside prepared-root inspection. | Empty and populated batches reach `tx_->number()` before returning the root. Failed and committed batches still receive their batch-phase error first. [Inspection](E:/projects/limbo/gyldan-wz/gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h:306), [regression](E:/projects/limbo/gyldan-wz/gyldan-radix-map/tests/look_aside_test.cpp:215) | Source-resolved |
| R4-012 | Describe the CTest and wheel-preparation budgets separately. | `GYLDAN_SHARED_PY_TEST_TIMEOUT` feeds the registered CTest `TIMEOUT`. Wheel preparation runs under the custom build target. The option help and README now describe those two phases. [CMake](E:/projects/limbo/gyldan-wz/gyldan-shared-py/CMakeLists.txt:28), [README](E:/projects/limbo/gyldan-wz/gyldan-shared-py/README.md:147) | Source-resolved |

R4-009 was assigned to the State reviewer. Source resolution records the retrace on this checkout. Focused gate execution is separate evidence.

## Changed-range analysis

Core adds the compound operation to its facade and provider seam, and Core Python updates the documented binding. Engine implements the operation using its existing candidate and batch admission logic and checks effective writes when a schema edit was admitted. Shared Python uses the compound operation for new definitions and preserves the mandatory rule during a compatible revision. Log changes the retained Channel and context targets. Radix Map coalesces prepared writes and adds the look-aside writer guard. Shared and GCI carry the changes assigned to the State axis.

P2-1 is an incomplete closure in the Log call graph. The Runtime fallback predates this patch and remains reachable through the documented public API. A bounded change to Runtime Logger can address it through the existing target-selection mechanism.

## 0. Evidence base

The digest command at entry and exit reported the following member baselines. I inspected the local diffs against those baselines with `git diff HEAD`, and used `rg` and `Get-Content` to trace callers and contracts.

| Member | Baseline HEAD |
| --- | --- |
| Core | `73396f06d37c9fa54e6e324b668c6bff9233424c` |
| Core Python | `4dac9126e40007d0e811c71a10fb6bfbad95d2cd` |
| Engine | `b8b4f6545eea72344106e8bc6ded955f5522d47f` |
| Shared | `189dbb138789ce29dd919e6f807a49f2df8fb4e9` |
| Shared Python | `e0cd49c090efb70e8efb583098fc9d39ac0825bc` |
| GCI | `5a2a311506ace0262a1efbdd76836c8f1e9272d8` |
| Log | `1358b2223f864e882d1f1a788119f138932c10a4` |
| Radix Map | `d85d9ac8a02e1e6d9f12b6974e2721a78a5903ff` |

The prior Code report supplied the original counterexamples. The Engine source trace spans staging, the journal adapter boundary, publication and prospective replay validation. The Log trace follows macro target selection into Channel, ContextLogger and Runtime Logger. The timeout and build-dependency traces follow the CMake targets. [Prior Code report](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-ReviewCode.md), [Round Four summary](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-SUMMARY.md)

## Problem, requirement provenance, and scope

The operator authorized local remediation of all twelve Round Four findings in this checkout. The release target is GyldanDB alpha on `main`. The Core, Engine and Shared Python changes address one public operation whose original two mutating calls could leave a visible orphan after an attachment refusal. An adapter-only check of the owner's entries could catch a simple duplicate, but could neither validate every descendant against the generated definition ID nor admit the two changes through one journal batch. Reusing Engine's prospective schema and existing batch admission provides that boundary without changing the record grammar. The Core provider signature and Core Python binding documentation follow directly from the existing public handle boundary. The Engine value-limits target similarly reuses a dependency already needed by the code it instantiates. [Workspace rules](E:/projects/limbo/gyldan-wz/AGENTS_GWZ.md), [PYC-21](E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/REQUIREMENTS.md:126), [Core provider contract](E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:593)

The reviewed changes fall within the assigned remediation components. The existing root `AGENTS.md` and Round Three summary edits were outside this review object. Acceptance and publication require separate authority.

## Surface check

I read the public Core provider and foundation documentation and the Core Python object-layer documentation ahead of the implementation trace. The C++ `create_property_definition(owner, name, initial)` call belongs with `create_instance` and existing definition inspection. The caller supplies the name separately from the metadata. The Python `define_property` signature stays the same and keeps its own-definition revision behavior. A source walkthrough reaches `start_transaction`, creation, inspection, then either `commit` or `rollback` through the established handle lifecycle. Instance deletion is explicitly outside Core's existing API. The change adds no CLI or command-line defaults. [Provider overview](E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/PROVIDER_API.md:38), [C++ handle](E:/projects/limbo/gyldan-wz/gyldan-core/include/gyldan/core/handle.h:220), [Python contract](E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/REQUIREMENTS.md:126), [Core deletion decision](E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:1130)

## 1. Findings

### [P2-1] Runtime-backed loggers still submit through a replacement binding

The Log binding selected by the first macro argument must supply the runtime, category and identity throughout the admitted statement. The README's normal `with_context(runtime.logger("files"), owner)` path still violates that rule. `ContextLogger` only offers the pinned target when its inner logger provides `pin_log_route`. Runtime's `Logger` has no such overload, so `call_target` returns the original mutable `ContextLogger` by reference. That object reads its `binding_` when `submit` runs, after event and field evaluation. Plain Runtime Logger also follows the reference fallback. [Logging standard](E:/projects/limbo/gyldan-wz/dev-docs/CPP_CODING_STANDARDS.md:311), [README example](E:/projects/limbo/gyldan-wz/gyldan-log/README.md:49), [target fallback](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/detail/call_target.h:11), [context selection and submission](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/context.h:33), [Runtime Logger](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/runtime.h:184)

Construct same-type bound loggers for two synchronous runtimes with separate reporters. Give the first `files` and owner A, and the second `mapped` and owner B. Let the first admit `GYLDAN_LOG_ERROR`, then assign the second logger to its variable inside a successful event or field expression. The first statement is delivered to the second reporter with `mapped` and owner B. The current regression exercises Channel-backed composition and therefore bypasses this fallback. [Macro sequencing](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/macros.h:20), [Channel-backed regression](E:/projects/limbo/gyldan-wz/gyldan-log/tests/log_test.cpp:225)

Give built-in Runtime Logger an allocation-free pinned call target that retains its existing shared state and category by value. That target also enables ContextLogger to retain the context through its existing pin hook. Preserve the fallback for custom logger-like types. Add a regression for the documented Runtime-backed composition and exercise plain Runtime Logger through the same entry point. The initial record must reach reporter A with the original category and context, and the next record must use the replacement.

## 2. Invariant analysis

- For the R4-001 sequence, live preparation and replay both validate effective writes against the final schema. The restored schema slot still matters to admission even when it disappears from the effective commit.
- For R4-003, both conflict paths fail during local candidate construction. `accept` prepares records, last-operation keys and operation capacity before `journal_.add_batch`. It installs pending state and operations only after that call succeeds. Journal staging errors still cross the existing Engine mutation handler. [Engine admission](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:294), [mutation handler](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1191), [native journal batch](E:/projects/limbo/gyldan-wz/gyldan-journal/include/gyldan/journal/writer.h:205)
- The Channel pin holds its route, category and description through payload evaluation without invoking callbacks under the route mutex. Runtime-backed calls still fail the same invariant through a separate reachable branch.
- Radix Map retains one prepared token for each bitmap word, link, entry and look-aside head field. The writer-liveness check precedes the root return. [Plain radix preparation](E:/projects/limbo/gyldan-wz/gyldan-radix-map/include/gyldan/radix_map/radix_map.h:181), [look-aside fields](E:/projects/limbo/gyldan-wz/gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h:174)

## 3. Risks and next action

Resolve P2-1 and retrace both public Log paths on the resulting snapshot. This was a source-only review. Builds and tests were outside its execution scope. The new R4-008 regression uses Shared's native fixture, so this report's reference-provider comparison rests on the Test Python candidate implementation. [Shared fixture](E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/conftest.py:94), [Test Python candidate](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/model.py:133)
