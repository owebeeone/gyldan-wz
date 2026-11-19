# Round Four — Code-axis review

**19 November 2026 · Independent Code axis · NO-GO**

The reviewed object is root `97517aa64916550d59b2a0c5be45866f7cb9a9d6` and all 27 exact member commits in that revision’s [workspace lock](../gwz.conf/gwz.lock.yml). The comparison is the lock at Round Three root `52ec1146fba2997b7837fd2e3b87aafc69374f71`. At the start and end, the root and all 27 member HEADs matched the pinned tuple. The member tracked files read from disk matched their pins. The uncommitted root `AGENTS.md` supplied instructions and was outside the review object. I read the committed Round Three summary.

Engine can publish a transaction that journal replay refuses when a temporary schema edit is reverted before commit. Four P2 findings also remain open. This is a source-only verdict. No tests, builds, formatters, probes, or network operations were run.

## Prior finding closure

| Finding | Status | Source retrace |
| --- | --- | --- |
| R3-001 | Source-resolved | Shared uses a mutex and ordinary `shared_ptr` access for reader capture, retirement and identity comparison. Reader construction occurs outside the lock and retained owners keep retired readers alive. Shared Py links through Shared. Current platform builds were not exercised. [Native reader cache](../gyldan-shared/include/gyldan/shared/native_store.h#L102) |
| R3-002 | Reopened | A final type or reference-target change now triggers final-schema checks. A reverted schema edit is dropped from the effective effects before the check decides whether to run. See P1-1. [Preparation](../gyldan-engine/include/gyldan/engine/transaction.h#L498) |
| R3-004 | Source-resolved | Test Python checks all three mandatory bindings, both built-in definition types and the canonical name rule before installing a candidate. The inherited or copied reference to the same name rule remains protected. See P2-2 for a separate parity case that preserves the rule. [Candidate topology](../gyldan-test-py/src/gyldan_testing/schema.py#L207), [assignment and removal](../gyldan-test-py/src/gyldan_testing/storage.py#L224) |
| R3-005 | Source-resolved | The active-writer preview evaluates each step against its preceding edits, including the proposed removal where applicable. Refusal to remove the mandatory validator occurs before the first default removal. Fixed, transactionless and rollback-only handles leave admission to Engine. The staging loop retains Engine’s journal I/O handling. [Preview and staging](../gyldan-shared-py/native/core_provider.h#L231), [Engine mutation admission](../gyldan-engine/include/gyldan/engine/database.h#L1180) |
| R3-008 | Source-resolved | Plain `RadixMap::Batch` checks terminal batch status and writer liveness before empty-root or mirror shortcuts. `remove` checks before the exception handler that records preparation failure. See P3-1 for the opt-in map. [Batch guard](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L192), [lookup and removal](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L329) |
| R3-009 | Source-resolved | A query still flushes before requesting the backend view. Each successful assignment or removal updates that slot’s staged baseline immediately. A later refusal and caller reversion therefore use the state already accepted by the provider. [Query iteration](../gyldan-python/src/gyldan/query.py#L372), [staged baseline](../gyldan-python/src/gyldan/objects.py#L556) |
| R3-010 | Source-resolved | Shared Py’s point schema collector visits unique concept IDs via a worklist. Reverse pushes preserve the original parent-first depth-first order. Engine’s ancestry helper also uses an explicit stack. [Point schema collector](../gyldan-shared-py/native/core_provider.h#L387), [Engine ancestry](../gyldan-engine/include/gyldan/engine/schema.h#L98) |
| R3-011 | Source-resolved | Native descriptor projection supplies the validator. The common Python decoder now includes it in descriptor metadata as a string `PropertyValue`. [Native projection](../gyldan-shared-py/native/core_provider.h#L180), [Python decoder](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L64) |
| R3-012 | Source-resolved | The macro retains its selected destination before evaluating event or fields. The catch uses that same target after `connect()` replaces or disconnects the route, including through composed contexts. See P2-1 for replacement of the logger binding itself. [Macro](../gyldan-log/include/gyldan/log/macros.h#L20), [channel](../gyldan-log/include/gyldan/log/channel.h#L95), [context](../gyldan-log/include/gyldan/log/context.h#L20) |
| R3-013 | Source-resolved | Entry looks store a `QueryKey`. Equality and hashing use distinct Boolean, integer and float tags, normalize signed float zero, and give equivalent raw and `QueryKey` inputs the same identity. Native and Test Python consumers both accept the wrapper. [Look](../gyldan-core-py/src/gyldan_core/query.py#L30), [key encoding](../gyldan-core-py/src/gyldan_core/values.py#L63), [native consumer](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L131), [test consumer](../gyldan-test-py/src/gyldan_testing/queries.py#L94) |
| R3-015 | Unverified | The Base, B+ Tree, Generations and Radix Map diffs contain the corrective formatting edits. Conformance of the resulting sources to the pinned clang-format 19.1.5 checker remains unverified. [Workspace standard](CPP_CODING_STANDARDS.md#12-consistent-formatting-and-vertical-whitespace) |

## Changed-range analysis

Fourteen member pins changed. Base, B+ Tree and Generations have formatting-only changes in the files examined. Core Python normalizes keyed query selectors, Python tracks accepted flush operations, and Test Python protects the mandatory built-in name rule and its schema bindings. Engine changes commit preparation and storage admission, Shared changes reader retention and replacement signaling, and Shared Python adds definition preview, iterative metadata collection, validator projection and build-time wheel preparation.

Log adds call-level destination retention before macro arguments. Radix Map adds preparation and inspection guards to the plain map. Store guards same-writer allocation preparation before it captures placement and rechecks writer liveness after the layout call. GCI records incoming source ownership before moving files and adds build-mount and fixture-environment handling. Docs stages and verifies a whole bundle before publication and can restore the previous vendor tree after interruption.

The critical boundary is between operations accepted during a transaction and the final effects written to storage and replayed. The effective set can omit an operation that earlier changed the conditions for accepting another operation. Commit must account for that dependency even when the earlier operation leaves no final slot delta.

## Evidence base and repository coverage

I used the pinned implementation, source diffs, API and requirement documents, source-defined help and defaults, and the committed [Round Three findings](ROUND3.md) and [summary](ROUND3-SUMMARY.md). Prior verification in those records is historical evidence. I sampled the Shared Python CLI’s `main` handle default, read-only `--at` and `define` promise, Core Python’s definition contract, Log’s runtime and integration usage, Radix Map and Store transaction boundaries, GCI’s selection and qualification defaults, and Docs’ explicit refresh and verification commands.

| Repository | Pinned prefix | Source sampled |
| --- | --- | --- |
| Base | `a789934c6d3d` | CRC-32C slicing-table recurrence and formatting diff. |
| BigInt | `3b1ba7222e7c` | `detail/value.h` destination-allocator copy and checked swap. |
| B+ Tree | `118d29e873cc` | `radix_binding.h` directory policy and default, plus the opt-in typed test world. |
| Catalog | `a11564beebe5` | `catalog.h` scan, lookup, missing and physical-identity change results. |
| Core | `73396f06d37c` | Built-in definition IDs, identifier rule, tagged key equality and package dependencies. |
| Core Python | `4dac9126e400` | `Look`, `QueryKey`, `PropertyKey`, PYC-21 and the property-rule conversion boundary. |
| Docs | `72921348ff51` | `sync_sources.py` staging, lock, manifest publication, recovery, and build and generator consumers. |
| Engine | `b8b4f6545eea` | Schema slot validation, pending overlay, effective effects, commit/replay entry points and value-limits target linking. |
| Files | `dba3d968046a` | Native physical identity facade and documented fork and ownership boundaries. |
| GCI | `5a2a311506ac` | CLI selection and result transport, worker cache ownership and build/fixture routing, example configuration. |
| Generations | `869c3bd5ae96` | Checkpoint regression’s candidate hook and visibility/retry assertions. |
| Grow-list | `7959f31c5a20` | Locator-bearing radix binding and prepared list publication fields. |
| Journal | `b441bb7322a9` | Checkpoint references, trusted prefix and reader suffix scan interfaces. |
| Key Encoding | `c47ececec62f` | Boolean and integer writer tags and corresponding reader decoding. |
| Log | `1358b2223f86` | Macro guards, ADL call target, Channel and ContextLogger ownership, route-replacement tests and integration contract. |
| Mapped | `dba14d8c1f2e` | Segment seal publication and protection-failure result. |
| Memory | `d5316f0a7c3c` | Process-token check and MEM-14 inherited-storage contract. |
| Object Table | `3dbd38a617ec` | Table envelope access and current-view resolution through the map root. |
| Python | `2913988df6a6` | Query flush, operation ordering, per-slot staged baseline and transaction exit. |
| Query | `cdff25088122` | Planner condition ownership, index choice and captured-reader evaluation of entry looks. |
| Radix Map | `d85d9ac8a02e` | Plain and look-aside batch guards, prepared mirrors, terminal state, and published API. |
| Shared | `189dbb138789` | Cached reader access, stable publication check, factory admission and replacement exception crossing. |
| Shared Python | `e0cd49c090ef` | Native schema edits, Python descriptors, CLI surface, CMake targets, wheel preparation and test entry point. |
| Store | `80d1cb119a41` | Allocation reentrancy guard, candidate installation, writer-open check and public layout-hook contract. |
| Test Python | `520b2d2a3249` | Candidate installation, definition/binding validation, rule protection and keyed look evaluation. |
| Testing | `2c98b28de072` | Header compile and installed-package consumer check definitions. |
| Validator | `0577b5941aea` | Exported `Rule` declarations, compiled implementations, and static and shared CMake targets. |

## Problem, necessity and authorized scope

The authorized work was a parallel adversarial review of the synchronized checkpoint, without tests or remediation. The release target is **alpha on `main`**, with no alpha compatibility modes or backports in scope. The governing invariants come from the member requirements and APIs, the operator’s scope and the workspace C++ standards. The Round Three records identify the problem and intended corrections.

The final-schema and native-definition changes address demonstrated correctness failures at their existing entry points. The code still allows an accepted commit that fails replay and two inconsistent results from the public definition API. The GCI build/fixture split and Shared Python wheel-preparation split support qualification on separate filesystems. The four-process Pi benchmark required separate setup beyond the standard GCI run. The older Files fork decision and optional B+ Tree prepare/install coverage remain disclosed follow-ups.

## Findings

### P1-1 — Reverted schema edits can leave an accepted commit that journal replay refuses

**Invariant.** ENG-20, ENG-23 and ENG-57 require an accepted commit and its journal replay to apply the same effective effects under the final schema. [Engine requirements](../gyldan-engine/dev-docs/REQUIREMENTS.md#L95), [final-schema contract](../gyldan-engine/dev-docs/REQUIREMENTS.md#L344)

Start with a plain `number` property and a visible instance. In one transaction change the property definition to `string`, stage a string value on the instance, then restore the definition to `number`. The per-call checks accept those operations against their pending views. Changing the definition back checks the definition’s current default and validator, which this property has neither of. Preparation drops the restored definition slot as a no-op. It then calls `validate_pending_schema` with only the effective writes, so that check sees no schema edit and returns. Commit applies the incompatible string slot and makes the journal durable. Replay constructs the effective plan over the committed base and unconditionally validates its writes against the resulting number definition. It refuses the commit as inconsistent. An accepted publication can therefore fail regeneration from its journal. [Staging](../gyldan-engine/include/gyldan/engine/transaction.h#L390), [type edit](../gyldan-engine/include/gyldan/engine/schema.h#L505), [trigger](../gyldan-engine/include/gyldan/engine/transaction.h#L337), [effect selection](../gyldan-engine/include/gyldan/engine/transaction.h#L498), [live commit](../gyldan-engine/include/gyldan/engine/database.h#L1028), [replay](../gyldan-engine/include/gyldan/engine/database.h#L2587), [replay validation](../gyldan-engine/include/gyldan/engine/merge.h#L189)

**Scoped correction and regression.** Account for admitted schema-changing operations even when their effects are dropped, or use one effective-plan validation boundary for live commit and replay. Exercise a temporary type change followed by an incompatible surviving write and restoration of the original type. Assert refusal before either publication, then commit a corrected write through a fresh attempt and replay it. Include a compatible surviving write after the same type reversion.

### P2-1 — Logging can send the replacement category and context to the original destination

**Invariant.** The logger selected by the first macro argument supplies the destination, enablement category and bound identity for that statement. [Logging standard](CPP_CODING_STANDARDS.md#11-structured-logging-is-lazy-but-always-type-checked), [integration contract](../gyldan-log/dev-docs/GYLDAN_INTEGRATION.md#L26)

The macro pins the destination and checks category A before evaluating the event and fields. `Channel::PinnedCall` retains that destination but borrows the original `Channel` object for its category and description. If a successfully evaluated event or field reassigns the live Channel variable to another public channel binding, submission reads the replacement category B and description and sends them to the original destination. The destination checked A, and the record can now carry the identity of a different database or handle. The composed `ContextLogger` target similarly borrows its owner's and description's subobjects while evaluating arguments. The added reconnect regression changes only the destination inside the same shared route and does not cover reassignment of the binding. [Macro](../gyldan-log/include/gyldan/log/macros.h#L20), [borrowed channel state](../gyldan-log/include/gyldan/log/channel.h#L59), [borrowed context](../gyldan-log/include/gyldan/log/context.h#L15), [regression](../gyldan-log/tests/log_test.cpp#L145)

**Scoped correction and regression.** Retain a stable category and description binding with the destination, including the owner needed for a composed callback, before payload evaluation. Keep capture lazy and leave callbacks outside the route mutex. Exercise a successful event or field that reassigns a channel and a composed logger, then check the admitted category, submitted identity, selected destination and next statement’s replacement route.

### P2-2 — Shared Python refuses a built-in definition revision that preserves its mandatory rule

**Invariant.** A valid revision of an existing definition retains its ID and is visible through every binding. Engine keeps the built-in identifier rule in place and allows assignment of the identical canonical rule. [PYC-21](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L126), [Engine rule checks](../gyldan-engine/include/gyldan/engine/schema.h#L529)

A caller can pass the original identifier `Rule` explicitly and revise the name definition’s default to a valid identifier. Test Python stages the final candidate and accepts it because the rule, definition types and bindings remain intact. Shared Python always plans removal of an existing rule before installing the supplied one. Its preview refuses that intermediate removal even though the desired revision preserves the mandatory rule. The restriction predates the current preview and remains observable in the revised seam. [Test Python candidate](../gyldan-test-py/src/gyldan_testing/model.py#L136), [protected bindings](../gyldan-test-py/src/gyldan_testing/schema.py#L207), [native edit plan](../gyldan-shared-py/native/core_provider.h#L231), [Engine removal guard](../gyldan-engine/include/gyldan/engine/schema.h#L545)

**Scoped correction and regression.** Preserve the old rule while applying a revision that explicitly supplies the same normalized rule and remains valid with it. Retain the existing refusal for omission or a different rule. Run the same provider-neutral case for both providers, checking the returned identity, updated default and continued rejection of an invalid identifier.

### P2-3 — A refused new property attachment leaves a committable orphan in Shared Python

**Invariant.** `define_property` creates and attaches one definition. An inherited name conflict should leave the schema and visible property instances as they were before the refused call. [PYC-21 and PYC-24](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L126)

Start with a child that inherits `item` and has no own `item` definition. Calling `define_property` on the child creates a new property instance before attempting the attachment. Engine detects that the inherited and proposed own bindings have the same name and different identities. It refuses only the attachment. The caller can catch the refusal and commit the unattached definition, which remains a visible property instance and a recorded creation. Test Python validates creation and binding together and installs neither after the conflict. This path predates the current change to existing-definition preview. [Shared Python creation and attachment](../gyldan-shared-py/native/core_provider.h#L804), [Engine definition conflict](../gyldan-engine/include/gyldan/engine/schema.h#L334), [attachment validation](../gyldan-engine/include/gyldan/engine/schema.h#L483), [Test Python candidate](../gyldan-test-py/src/gyldan_testing/model.py#L142), [Test Python conflict](../gyldan-test-py/src/gyldan_testing/schema.py#L193)

**Scoped correction and regression.** Validate the new instance and attachment as one Engine operation before staging either, or use a prospective preview covering both. Catch an inherited binding conflict and commit the surrounding transaction. Check that the refused call adds no property instance or history entry, and that a valid definition can still be attached in that transaction.

### P2-4 — The Engine value-limits test bypasses the Validator dependency

**Invariant.** The normal Engine test build supplies the same include and link dependencies as the Engine API it instantiates.

`engine_value_limits_test` includes `database.h`, bootstraps a database and uses native transactions. Its target manually adds the Engine include path and links a subset of Engine dependencies. Core and that subset provide no Validator contract. Schema instantiation reaches compiled `validator::Rule` methods, and `gyldan::engine` is the target that supplies `gyldan::validator`. This is pre-existing in the composition target. Earlier Windows validation required a temporary Validator link. The current review confirmed the dependency mismatch in source. [Test target](../gyldan-engine/tests/composition/CMakeLists.txt#L58), [test entry point](../gyldan-engine/tests/composition/value_limits_test.cpp#L126), [Engine target](../gyldan-engine/CMakeLists.txt#L48), [compiled rule implementation](../gyldan-validator/src/validator.cpp#L744)

**Scoped correction and regression.** Link the test to `gyldan::engine` and use its include contract. Build and run `Engine.value-limits` from a clean standard test configuration without injected targets or include paths.

### P3-1 — Look-aside batch root inspection accepts a closed writer

The opt-in directory provides a prepared batch interface, but `LookAsideMap::Batch::prepared_root()` checks its private phase and returns the root without checking the writer. A batch constructed against an open writer can answer after that writer is abandoned. Plain radix now refuses the same inspection. This is bounded to the opt-in interface and distinct from its prepare/install coverage gap. Move the liveness check into the look-aside inspection guard and check an untouched batch and a populated preparation after closing the writer. [Look-aside interface](../gyldan-radix-map/dev-docs/LOOK_ASIDE_EXPERIMENT.md#L17), [look-aside inspection](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L309), [plain guard](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L192)

### P3-2 — GCI verifies the configured mountpoint but can build on a different mounted filesystem

`build_mount` verifies the configured mountpoint’s device and uses resolved path containment for the cache and scratch directories. A separately mounted filesystem below that path can contain the actual cache or scratch directory while passing the checks. Build and wheel preparation then consume storage on the nested volume. Verify the effective mount of the actual directories, including the nearest existing parent before creating a missing directory. Exercise a configuration whose cache sits on a nested mount. [Build-mount contract](../gyldan-gci/README.md#L113), [worker check](../gyldan-gci/src/gyldan_gci/worker.py#L422)

### P3-3 — Shared Python’s timeout guidance still includes a build-time step

Wheel preparation moved to the build target. `GYLDAN_SHARED_PY_TEST_TIMEOUT` is applied through CTest only, while the help and README still say it budgets the installed-wheel build. A slow wheel build can hit its enclosing build or GCI deadline even after the operator increases this setting. Update the option description and documentation to name the CTest phase and its separate build-time budget. Check that the documented setting follows the target and command receiving it. [CMake target and timeout](../gyldan-shared-py/CMakeLists.txt#L27), [README guidance](../gyldan-shared-py/README.md#L146)

## Invariant analysis

- Durable model commits must be replayable against the same starting publication. Dropping a schema operation from the replay body cannot remove its relevance to validation of surviving writes.
- A public schema operation needs a coherent visible result across providers. Existing-definition preview protects the reproduced refusal path, while the mandatory-rule-preserving revision and new attachment still expose mismatched behavior.
- Route, category, owner and description must describe one log call. A destination held by `shared_ptr` protects destination lifetime. The associated binding needs the same stability across argument evaluation.
- Store now claims layout preparation before calculating placement, refuses same-writer nesting and checks the writer before installing the block. Plain radix guards mirror access with transaction liveness. Its optional directory policy still exposes a root-inspection gap.
- GCI checks payload hashes before source publication and claims incoming file paths before replacement. Docs verifies a staged bundle and retains the previous vendor tree through manifest publication. These source traces support retry after the earlier interrupted refreshes. Neither was exercised in Round Four.

## Risks and next action

The Engine replay mismatch blocks this alpha checkpoint on `main` because recovery can reject a publication the normal commit path accepted. The open P2 findings also require resolution before source approval. Re-review should retrace the same counterexamples in the corrected tuple. Runtime qualification, platform builds and formatter conformance remain unverified for this source-only round.
