# Repository code review — round 2

Review date: **18 November 2026 (Australia/Sydney)**. Reviewed the **25 active
member repositories present at the start**, including the new `gyldan-log` and
`gyldan-shared-py`. A 26th member, `gyldan-docs`, appeared during final validation;
its in-progress state is noted separately below. The source review began around
02:32 AEDT; the document was assembled afterward. This is an informational
adversarial code review, not a
release acceptance verdict or an implementation/remediation change.

## Results and method

- **13 Round 1 findings remain unresolved** and are repeated in full below
  under their original IDs.
- **4 prior findings are source-remedied**; their dispositions and evidence
  are recorded explicitly. This does not imply fresh cross-platform certification.
- **20 new findings** are numbered `R2-001` onward.
- **33 open findings at the Round 2 checkpoint:** 1 P1, 29 P2 and 3 P3.
  P1 denotes high-priority correctness work, P2 an actionable correctness or
  contract defect, and P3 a bounded tooling, standards or coverage gap.

One fresh, repo-specific reviewer inspected each member in bounded parallel
batches. The root reviewer reconciled every prior finding, checked cross-repo
contracts, inspected the new findings' code and ran small isolated probes.
The standing [C++ coding standards](CPP_CODING_STANDARDS.md), including newly
stated rule 11 for logging, were considered; proposed rules 7–10 were not
promoted to requirements. Explicitly deferred scope was not counted as a bug.

The workspace and all 25 initial members were clean at review start. Their
exact source tuple below was unchanged at the end of the source passes. Root
revision: `17d359fd0fa83fdaaaae45fe7b438551d52c115b`. Findings refer to those committed member bytes;
line numbers may move afterward. No source was edited, no build/matrix/GCI job
was run, and no GitHub Actions run was started or inspected. This review added
only this report. Concurrent creation of the documentation member changed
workspace metadata outside this review. [Round 1](REVIEW_FINDINGS-ROUND1.md)
remains unchanged.

## Round 1 reconciliation

| Prior ID | Priority | Round 2 disposition |
| --- | --- | --- |
| R1-001 | P1 | Source-remedied; see evidence below |
| R1-002 | P1 | Still present; repeated below |
| R1-003 | P1 | Source-remedied; see evidence below |
| R1-004 | P2 | Still present; repeated below |
| R1-005 | P2 | Still present; repeated below |
| R1-006 | P2 | Source-remedied; see evidence below |
| R1-007 | P2 | Source-remedied; see evidence below |
| R1-008 | P2 | Still present; repeated below |
| R1-009 | P2 | Still present; repeated below |
| R1-010 | P2 | Still present; repeated below |
| R1-011 | P2 | Still present; repeated below |
| R1-012 | P2 | Still present; repeated below |
| R1-013 | P2 | Still present; repeated below |
| R1-014 | P2 | Still present; repeated below |
| R1-015 | P2 | Still present; repeated below |
| R1-016 | P2 | Still present; repeated below |
| R1-017 | P3 | Still present; repeated below |

### Source-remedied findings

- **R1-001:** Source-remedied: Engine acquires the parent writer and journals/publishes adoption in the parent unit (`database.h:926,937,944–953`); replay follows the parent publication path (`1254–1265,1304–1318`). Source inspection only.
- **R1-003:** Source-remedied: `store.h:109–113` returns `publication_result()` from a snapshot prepared before visibility (`writer.h:159`). Regression `Provider.PublicationReturnsPreparedViewWithoutPostHookAdmission` is present at `generation_test.cpp:221–242`; inspected, not executed.
- **R1-006:** Source-remedied: `objects.py:387–398` returns guarded `ListView`/`MapView`; `collections.py:10–14,63–67` checks writability. Reviewer executed two existing guarded-view regression functions plus a rollback/retry guard probe against current sources. This is not full PY-107 or matrix certification.
- **R1-007:** Source-remedied: `writer.h:217–225` invokes the provider abandonment hook before changing life state. Regression `Checkpoint.WriterDestructionDiscardsPendingOriginsEvenWhenCommitOutlivesIt` is present at `checkpoint_test.cpp:185–205`; inspected, not executed.

The two Engine failure-handling defects excluded from the final Round 1 list
also remain addressed in source: thrown JournalError durability evidence is
preserved, and lifecycle wrappers handle journal/unknown-outcome staleness. New
R2-001 concerns an earlier preparation phase outside that cleanup boundary.

## Unresolved findings carried from Round 1

### R1-002 — P1 — Mapped accesses seal metadata under different mutexes

- **Round 2 recheck:** Still present: reader uses `cold` at segment_files.h:1117–1121, while seal completion writes at 1278 under `job_mutex` acquired at 1217.
- **Repository:** `gyldan-mapped`.
- **Source:** [segment_files.h](../gyldan-mapped/include/gyldan/mapped/segment_files.h), write at line 1278 and reads around lines 1117–1121.
- **Evidence:** The seal worker assigns `selected->seal` while holding
  `job_mutex`. `seal_segment()` reads the same non-atomic optional while holding
  the different `cold` mutex. The two authorities do not serialize those accesses.
- **Mismatch and impact:** Concurrent worker and writer seal requests can cause
  a C++ data race, conflicting with **MAP-5/MAP-26**.
- **Suggested remediation:** Use one synchronization protocol for the shared
  metadata. Add a concurrent sealing/request regression, with race detection
  where supported.

### R1-004 — P2 — Shared's recovery fast path skips journal adjacency validation

- **Round 2 recheck:** Still present in generic recovery and the native fast path. `working_set_mapped.h:149–151` checks preceding boundary and latest identity, while `native_open.h:548–553` returns without proving adjacency. Stored-generation/anchor comparisons do not supply that journal proof.
- **Repository:** `gyldan-shared`.
- **Source:** [recovery.h](../gyldan-shared/include/gyldan/shared/recovery.h), lines 112–115.
- **Evidence:** After verifying the preceding boundary, `catch_up` returns
  `as_found` if the journal's latest transaction equals `represented.own`. It
  never checks the transaction immediately after the saved boundary on that path.
- **Counterexample:** The journal contains `P, X, Y`; the anchor says
  `before=end(P), previous=P, own=Y`. Both fast-path checks pass although `X`
  intervenes.
- **Mismatch and impact:** **SHR-82** requires the state's own transaction
  immediately after the recorded mark. The inconsistent anchor must be refused
  without modifying the working copy.
- **Suggested remediation:** Validate that adjacency before returning
  `as_found`; retain the counterexample as a regression.

### R1-005 — P2 — Query traversal retains a dangling reference to temporary plans

- **Round 2 recheck:** Still present at traversal.h:57,165; no rvalue-rejection overload or documented borrowing lifetime was found.
- **Repository:** `gyldan-query`.
- **Source:** [traversal.h](../gyldan-query/include/gyldan/query/traversal.h), constructor at line 57 and reference member at line 165.
- **Evidence:** `Traversal` accepts `const Plan&` and retains it. A normal
  expression such as `Traversal traversal(plan(condition, spec));` destroys the
  returned plan at the semicolon.
- **Mismatch and impact:** Subsequent `start()` or `next()` accesses destroyed
  plan storage, undermining **QRY-23** for a valid planner-produced plan. No
  borrowing lifetime restriction was documented in the reviewed API.
- **Suggested remediation:** Own/move the plan, or reject rvalue construction
  explicitly and document the required lifetime.

### R1-008 — P2 — Mapped can report the wrong sealing generation

- **Round 2 recheck:** Still present at segment_files.h:1117–1119,1130–1132. Pending and durable duplicate requests remain unchecked for generation mismatch.
- **Repository:** `gyldan-mapped`.
- **Source:** [segment_files.h](../gyldan-mapped/include/gyldan/mapped/segment_files.h), validation at line 1117 and returned metadata around lines 1130–1132.
- **Evidence:** Duplicate seal requests validate only `used_end`. A request for
  the same extent with a different generation succeeds and reports the requested
  generation, while the pending/durable seal retains the original generation.
- **Mismatch and impact:** **MAP-29** makes the original sealing generation
  authoritative restart metadata. Returned and persisted metadata can disagree.
- **Suggested remediation:** Reject a generation mismatch or return the original
  authoritative generation consistently. Test both pending and completed seals.

### R1-009 — P2 — B+ tree inspection accepts zero-child descendant branches

- **Round 2 recheck:** Still present at bplus_tree.h:380–383. Root validation does not validate zero occupancy of a descendant branch.
- **Repository:** `gyldan-bplus-tree`.
- **Source:** [bplus_tree.h](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h), `for_each_node` around line 382.
- **Evidence:** With a valid multi-level root and a descendant branch corrupted
  to occupancy zero, traversal performs zero child iterations and returns
  successfully.
- **Mismatch and impact:** **BPT-51** explicitly requires rejecting reachable
  zero-child branches.
- **Suggested remediation:** Validate branch occupancy before traversal and add
  a descendant-branch corruption regression.

### R1-010 — P2 — Grow-list's reentrancy guard confuses independent stores

- **Round 2 recheck:** Still present at grow_list.h:125–134,308. Root review also rechecked the ID-only ObjectTable CopiedRef equality; independent tables can issue the same local ID. Current API explicitly limits the callback refusal to the same list.
- **Repository:** `gyldan-grow-list`.
- **Source:** [grow_list.h](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h), line 133; ID-only copied-reference equality in [reference.h](../gyldan-object-table/include/gyldan/object_table/reference.h), line 21.
- **Evidence:** `ReadGuard` identifies a list only by reference equality. Two
  independent object-table stores can issue the same object ID. A callback
  traversing a list in store A can therefore get `reentrant_append` when appending
  a distinct list in store B.
- **Mismatch and impact:** **GROW-32** requires independent lists; the API's
  restriction applies to reentrancy on the same list.
- **Suggested remediation:** Include the owner/domain in the guard identity and
  test equal IDs from separate stores.

### R1-011 — P2 — Core key normalization bypasses the supplied integer type

- **Round 2 recheck:** Still present at key.h:26,28,32. Alternate integer normalization remains hard-wired to the default type.
- **Repository:** `gyldan-core`.
- **Source:** [key.h](../gyldan-core/include/gyldan/core/key.h), lines 26, 28, and 32.
- **Evidence:** `BasicKey<Traits>` uses `Traits::integer_type` in its payload but
  index construction and small-bigint normalization construct the default
  `IntegerValue` through `NumericCodec::integer`.
- **Mismatch and impact:** Substituting another strong integer type causes those
  paths to fail variant construction. This conflicts with the traits contract
  in [FOUNDATION_API.md](../gyldan-core/dev-docs/FOUNDATION_API.md) and stated
  coding rules **3/5**.
- **Suggested remediation:** Normalize through the supplied traits/codec and
  compile the affected constructors with an alternate strong integer type.

### R1-012 — P2 — Files retains expired physical-identity registry entries

- **Round 2 recheck:** Still present in POSIX native.inc:40–44 and Windows native_operations.cpp:60–64. No expired-entry erasure/pruning was found.
- **Repository:** `gyldan-files`.
- **Source:** [POSIX native.inc](../gyldan-files/platform/posix/native.inc), line 40; [Windows native_operations.cpp](../gyldan-files/platform/windows/native_operations.cpp), line 60.
- **Evidence:** Both process-global registries insert physical-file keys with
  weak identity values but never erase expired entries.
- **Impact:** Repeatedly opening distinct physical files retains map nodes and
  weak control blocks for the process lifetime, even after files are closed and
  removed.
- **Suggested remediation:** Add bounded pruning or lifetime-aware removal while
  retaining shared identity for live aliases. Test repeated distinct-file churn.

### R1-013 — P2 — Files observer mutexes create a fork-child teardown hazard

- **Round 2 recheck:** Still present at files.h:40–41,66–67,155–157. POSIX atfork hooks at native.inc:58–74 do not coordinate observer state. This remains a source-traced risk, not a reproduced fork failure.
- **Repository:** `gyldan-files`; integration relevance to `gyldan-shared`.
- **Source:** [files.h](../gyldan-files/include/gyldan/files/files.h), mapping-state destructor at line 66, registration reset around line 39, and callback invocation around line 155; fork hooks in [POSIX native.inc](../gyldan-files/platform/posix/native.inc).
- **Evidence:** Destruction locks the observer mutex, and callbacks run while
  holding that mutex. If another thread holds it at `fork`, the child inherits a
  locked mutex whose owning thread no longer exists. Existing fork hooks
  coordinate identity/native-lock state, not observer mutexes.
- **Impact:** Releasing inherited mappings or registrations in the child can
  deadlock, obstructing the teardown expected by **SHR-95**.
- **Evidence limit:** This is a source-traced risk, not a dynamically reproduced
  failure. Callback self-unregistration, which is already documented as forbidden,
  is not the finding.
- **Suggested remediation:** Define a fork-safe observer teardown protocol and
  exercise fork while a different thread is inside an observer callback.

### R1-014 — P2 — GCI reports a successful test run with no presets

- **Round 2 recheck:** Still present: cli.py target resolution/validation accepts an empty presets list; worker.py:224 skips all preset work and line 264 reports passed.
- **Repository:** `gyldan-gci`.
- **Source:** [worker.py](../gyldan-gci/src/gyldan_gci/worker.py), loop at line 224 and success assignment at line 264; configuration handling in [cli.py](../gyldan-gci/src/gyldan_gci/cli.py).
- **Evidence:** `presets: []` survives configuration loading and target
  resolution. The worker skips configure, compiler/architecture checks, build,
  CTest, and install, then reports `passed`.
- **Mismatch and impact:** A successful C++ test run must be distinguished from
  an environment probe; this permits a false-green result without testing.
- **Suggested remediation:** Require a nonempty list of valid presets for test
  actions and cover this configuration through the CLI.

### R1-015 — P2 — Core-Py accepts a tagged no-key entry selector

- **Round 2 recheck:** Reproduced with current source using python -B: tagged no-key is accepted and raw None raises NotAcceptable('invalid_look').
- **Repository:** `gyldan-core-py`.
- **Source:** [query.py](../gyldan-core-py/src/gyldan_core/query.py), line 43.
- **Evidence:** Validation checks `self.key is None` rather than the canonical
  key. `Look.entry(None)` refuses, but `Look.entry(QueryKey(None))` succeeds.
- **Mismatch and impact:** **PYC-44** prohibits a no-key selector as an entry.
- **Suggested remediation:** Validate the canonical key returned by `_key` and
  add a wrapped-`None` regression.

### R1-016 — P2 — Testing allocator accounting breaks across threads

- **Round 2 recheck:** Still present at allocation.h:74,79, with thread-local accounting at 25–27 and always-equal allocator at 59. Source inspection only.
- **Repository:** `gyldan-testing`.
- **Source:** [allocation.h](../gyldan-testing/include/gyldan/testing/allocation.h), line 79.
- **Evidence:** Allocation credits the allocating thread's control, but
  deallocation debits the current thread's control. Allocate a controlled vector
  on thread A, move it to B, and destroy it there: A retains phantom live bytes
  and B's unsigned live-byte counter underflows.
- **Impact:** Live-byte accounting becomes incorrect for valid cross-thread
  deallocation. The allocator declares all instances equal and permits container
  move/swap propagation.
- **Suggested remediation:** Track the accounting owner or define and enforce an
  appropriate accounting domain. Test cross-thread ownership transfer.

### R1-017 — P3 — Source checker misidentifies unrelated loops as do terminators

- **Round 2 recheck:** Reproduced using the current checker and an isolated temporary header: `if (x) {} while (y);` returned exit 0 and a successful check message. Priority remains P3, consistent with Round 1.
- **Repository:** `gyldan-testing`.
- **Source:** [check_source_rules.py](../gyldan-testing/checks/check_source_rules.py), line 39.
- **Evidence:** Every `while (...);` preceded by `}` is exempted as a trailing
  `do` condition. Thus `if (x) {} while (y);` passes despite the unbraced loop.
- **Mismatch and impact:** The checker misses a violation of the mandatory
  braced-control-flow rule.
- **Suggested remediation:** Match the corresponding `do` construct rather than
  only the preceding token, with positive and negative checker fixtures.

## New findings

### R2-001 — P2 — Commit preparation failures leave the transaction open

- **Repository:** `gyldan-engine`.
- **Source:** [database.h](../gyldan-engine/include/gyldan/engine/database.h):569–577; cleanup begins at 579.
- **Trigger/evidence:** `logical.prepare`, publication allocation, vector population, publication reservation and failure-view preparation run before the cleanup try. Inject allocation failure in this phase: the call throws while its endpoint retains an open transaction and writer, permitting another commit of the same attempt UUID.
- **Contract and impact:** ENG-34 requires a failed build to end the transaction as rollback and a retry to use a fresh UUID. Preparation demonstrably allocates at transaction.h:343–370.
- **Correction and regression:** Cover the complete preparation/build phase with rollback/outcome/writer cleanup. Inject preparation allocation failure and assert no durability call, unchanged publication, ended transaction, released writer, known noncommit and a new UUID on retry.

### R2-002 — P2 — Closing an already closed handle throws

- **Repository:** `gyldan-engine`.
- **Source:** [database.h](../gyldan-engine/include/gyldan/engine/database.h):727,659,637.
- **Trigger/evidence:** `close()` enters `lifecycle()`, which calls `writable()` and rejects the unit's closed mark. Thus the second close throws `closed_handle` instead of succeeding without effects.
- **Contract and impact:** ENG-84 and DESIGN.md:548 explicitly make closing an already closed handle a no-op.
- **Correction and regression:** Give close an admission path preserving session/fixed/transaction checks while returning for already-closed units. Test repeated close through aliases and after reopening, with no extra UUID, journal record or publication.

### R2-003 — P2 — Capture failure is lost or attributed to a replacement logging route

- **Repository:** `gyldan-log`.
- **Source:** [channel.h](../gyldan-log/include/gyldan/log/channel.h):87–94.
- **Trigger/evidence:** `submit_described` retains destination A, but invokes descriptions and field capture outside the try protecting A. A supported description callback can disconnect the channel and then throw. The macro catches it through `capture_failed()`, which snapshots the now-empty route and loses the failure. Reconnecting B instead misattributes it to B.
- **Contract and impact:** DESIGN.md:152–154 and GYLDAN_INTEGRATION.md:100 require observable capture/description failure evidence; stated coding rule 11 requires observable loss/failure. Existing log_test.cpp:42–60 explicitly exercises route re-entry from a description.
- **Correction and regression:** Catch builder/description/field-capture failures while retaining the selected destination and report to it. Test disconnect-and-throw and reconnect-to-B-and-throw, with exactly one failure on A and no partial submission.

### R2-004 — P2 — Embedded NUL truncates stored concept and property names on reads

- **Repository:** `gyldan-shared-py`.
- **Source:** [model_bridge.h](../gyldan-shared-py/native/model_bridge.h):214,217.
- **Trigger/evidence:** Input conversion is length-aware and Engine accepts embedded NUL, but output uses Py_BuildValue `s` with c_str(). A concept `Na\u0000me` and property `va\u0000lue` return as `Na` and `va`; distinct names sharing the prefix can collapse into one Python dictionary key.
- **Contract and impact:** Requirement 11's schema/data scripting surface and DESIGN's faithful Python/JSON/native conversion. This is a confirmed source defect. A reviewer also observed truncation in an available installed native binding; its binary was not rebuilt or independently tied to the recorded source SHA in this review.
- **Correction and regression:** Use the length-aware model_text helper and Python object tuple assembly. Add installed-wheel round trips for NUL names and two properties with the same prefix before NUL.

### R2-005 — P2 — Protection failure leaves an explicit seal request permanently unqueued

- **Repository:** `gyldan-mapped`.
- **Source:** [segment_files.h](../gyldan-mapped/include/gyldan/mapped/segment_files.h):1121–1128.
- **Trigger/evidence:** `pending` is assigned before fallible `mapping->make_read_only()`, with job queuing afterward. On a reopened published segment without a durable seal, a protection exception leaves pending present but job none. Retry skips initialization because pending exists and returns sealed metadata; the worker never selects the request.
- **Contract and impact:** MAP-21/MAP-26/MAP-29 require completion of the published sealing request and correct durable seal metadata.
- **Correction and regression:** Install pending state only after successful protection, or retain and resume a retryable phase. Fail protection once, retry, then require successful seal_next completion and reopened authoritative metadata.

### R2-006 — P2 — Reference collections retain objects bound to another handle

- **Repository:** `gyldan-python`.
- **Source:** [objects.py](../gyldan-python/src/gyldan/objects.py):423–435.
- **Trigger/evidence:** Whole-list/map assignment copies object entries unchanged; only the scalar reference branch normalizes them through the owning handle. Current-source probe: a child Frank reads 'CHILD', root Frank reads 'Frank'; assigning `[child_frank]` to a root object's editors yields that same child object and reads 'CHILD'. In-place collection writes need the same scrutiny.
- **Contract and impact:** PY-76 requires reference targets, including list/map entries, to be seen through the owner's handle.
- **Correction and regression:** Normalize reference entries on assignment and in-place writes, or resolve them on reads. Test list/map replacement and append/key assignment with differing parent/child values.

### R2-007 — P2 — Adding an index invalidates a returned choice's specification pointer

- **Repository:** `gyldan-query`.
- **Source:** [query_planner.h](../gyldan-query/include/gyldan/query/query_planner.h):34,49.
- **Trigger/evidence:** `choose` returns `Choice.spec` pointing inside the candidates vector. Retain a valid choice, add enough indexes to reallocate that vector, then inspect `choice->spec->fields()`: the pointer dangles although the selected external index remains alive. The returned Plan is owned, but its sibling specification pointer is not.
- **Contract and impact:** Lifetime hazard on the QRY-25 selection API; no invalidation contract or mutation restriction was found. The existing run helper does not itself dereference spec, so the demonstrated hazard is inspection/use of this public choice member.
- **Correction and regression:** Return an owned specification, retain candidates at stable addresses, or explicitly constrain/invalidate choices. Regress retained choice inspection after forced reallocation.

### R2-008 — P3 — Provider change-number representation is not substitutable

- **Repository:** `gyldan-core`.
- **Source:** [handle.h](../gyldan-core/include/gyldan/core/handle.h):49,57 and corresponding BasicHandle methods.
- **Trigger/evidence:** Model value/coordinate types are supplied by traits, but commit, at and other number-bearing operations use the global ChangeNumber. A binding using BasicChangeNumber<std::uint8_t> cannot implement those operations with its narrow semantic type. The default provider remains usable.
- **Contract and impact:** Stated coding rules 3/5 require semantic-type substitution and configurable number representations so exhaustion can be tested cheaply. This is recorded as a testability/standards gap, not an observed default-database failure.
- **Correction and regression:** Thread a traits change-number type through provider/facade and compatible coordinates/outcomes, or document an authorized exception. Exercise exhaustion using a narrow provider binding.

### R2-009 — P2 — Negation skips operand validation and can return an integer

- **Repository:** `gyldan-core-py`.
- **Source:** [query.py](../gyldan-core-py/src/gyldan_core/query.py):208–209.
- **Trigger/evidence:** The named Condition.negation factory simply returns `~part`. Current-source probes show negation(1) and negation(True) returning integer -2; a string raises an ordinary TypeError. No Condition construction occurs for those inputs.
- **Contract and impact:** PYC-44's shared query construction/validation contract and the implementation's construction-time malformed-shape refusal.
- **Correction and regression:** Construct the NOT node through its validated constructor. Test integers, booleans and strings, requiring named NotAcceptable refusal rather than unrelated results/errors.

### R2-010 — P2 — Target architecture verification can accept the host architecture

- **Repository:** `gyldan-gci`.
- **Source:** [worker.py](../gyldan-gci/src/gyldan_gci/worker.py):150–158,241–249.
- **Trigger/evidence:** When GNU supplies no architecture ID/platform, metadata falls back to CMAKE_SYSTEM_PROCESSOR. On a multilib x86_64 Linux host configured with -m32, a 32-bit ABI build can retain system processor x86_64 and pass an expected x86_64 target check.
- **Contract and impact:** GCI's requirement to verify actual target architecture separately from host architecture. This is a source-supported scenario, not an executed multilib build.
- **Correction and regression:** Use compiled ABI/target evidence, including pointer width/architecture checks, and reject indeterminate targets. Regress a multilib -m32 build against an x86_64 expectation.

### R2-011 — P2 — Returned inspection paths borrow a temporary context

- **Repository:** `gyldan-bplus-tree`.
- **Source:** [bplus_tree.h](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h):357,388–394.
- **Trigger/evidence:** `auto path = Tree::path_to(writer.tree(owner), root, probe);` accepts the temporary context. Each NodeView stores its address; after the semicolon, path.front().count() dereferences a destroyed context. begin/lower_bound already reject equivalent temporary contexts.
- **Contract and impact:** BPT-17's context lifetime and temporary-rejection contract.
- **Correction and regression:** Reject rvalue contexts for retained paths, or give the returned views suitable ownership. Add a compile-negative temporary-context regression and retain positive lvalue-context coverage.

### R2-012 — P2 — CV-qualified numeric types bypass boolean and character exclusions

- **Repository:** `gyldan-base`.
- **Source:** [integer.h](../gyldan-base/include/gyldan/base/detail/integer.h):12–17.
- **Trigger/evidence:** std::integral accepts cv-qualified types, but same_as exclusions check only unqualified bool/character types. Thus NumericInteger<const bool> and NumericInteger<const char> pass. Explicit `write<WireU8, const bool>(bytes, ByteOffset::zero(), true)` can bypass the boolean exclusion; ordinary by-value deduction usually strips the qualification.
- **Contract and impact:** BASE-43 requires refusing bool and character inputs at the numeric codec boundary.
- **Correction and regression:** Normalize cv qualifications before exclusions. Add static rejection checks for const/volatile bool and character types through NumericInteger, Lossless and explicit codec instantiation.

### R2-013 — P2 — Accepted stateful allocator bindings violate assignment preconditions

- **Repository:** `gyldan-bigint`.
- **Source:** [value.h](../gyldan-bigint/include/gyldan/bigint/detail/value.h):44–63; [traits.h](../gyldan-bigint/include/gyldan/bigint/detail/traits.h):27–31.
- **Trigger/evidence:** StorageTraits permits unequal stateful allocators that do not propagate on swap. Copy assignment creates a copy then unconditionally swaps vector buffers, violating vector's allocator-equality precondition. Move assignment for the same accepted binding can allocate/throw inside unconditional noexcept. Current always-equal production/failing bindings are unaffected.
- **Contract and impact:** Stated rule 5's collaborator substitution contract and the accepted allocator binding's standard preconditions.
- **Correction and regression:** Constrain allocators to appropriate equality/propagation guarantees or implement allocator-aware assignment and exception specifications. Test unequal stateful allocators, copy assignment, and a failing move allocation.

### R2-014 — P2 — Fallible layout hooks run after allocation placement is committed

- **Repository:** `gyldan-store`.
- **Source:** [plain_store.h](../gyldan-store/include/gyldan/store/plain_store.h):394–400,442–455,471–477.
- **Trigger/evidence:** Allocation bookkeeping commits before supported fallible ObjectLayout construct/clone hooks. If clone throws bad_alloc during fixed copy, catch only finishes initialization bookkeeping and rethrows; cursor/identity/directory placement remains consumed. Creation and first-write cloning share the ordering.
- **Contract and impact:** STORE-29 requires a refused allocation to leave placement unchanged, and API.md:332 places hooks in fallible preparation before registration/version installation. Allocation failure should use the named no_room refusal.
- **Correction and regression:** Prepare layout before committing placement/identity and translate allocation failures consistently with SharedStore. Inject one hook failure in each path; verify named refusal, preserved source and retry at the control store's placement.

### R2-015 — P2 — Fixed references cache an encoded-field address beyond its guaranteed lifetime

- **Repository:** `gyldan-object-table`.
- **Source:** [table_store.h](../gyldan-object-table/include/gyldan/object_table/table_store.h):532 and [reference.h](../gyldan-object-table/include/gyldan/object_table/reference.h):81.
- **Trigger/evidence:** A fixed runtime reference retains raw encoded_ from its originating view. Later validation dereferences it before reopening the location; stored-field installation also clones from it. A conforming AllocationStore may remap objects after that view ends, leaving the logical location valid but the cached pointer stale.
- **Contract and impact:** TABLE-1 permits any conforming AllocationStore; STORE-15 guarantees read addresses only for their stated view lifetime. This is a generic-provider lifetime defect, not a reproduced failure of the current stable-address production binding.
- **Correction and regression:** Resolve the encoded-self envelope through the destination transaction and use its admitted field for validation/cloning. Test a provider that changes object addresses between views, then assigns a retained fixed reference.

### R2-016 — P3 — Whole-session fork checks cannot substitute a process token through the facade

- **Repository:** `gyldan-memory`.
- **Source:** [memory.h](../gyldan-memory/include/gyldan/memory/memory.h):52; [services_test.cpp](../gyldan-memory/tests/services_test.cpp):53.
- **Trigger/evidence:** Database::open always constructs ProcessViewGuard<> with the system probe. The FakeProcess test exercises only CapturedProcess directly; it cannot change a token through an actual Memory storage/handle/open-transaction lifecycle on a system without fork.
- **Contract and impact:** MEM-14's validation section requires the same inherited-session/destruction behavior using a stand-in where fork is unavailable; stated rule 5 calls for substitutable collaborators. This is a coverage/testability gap, not a demonstrated failure of native process detection.
- **Correction and regression:** Offer a process-guard/probe assembly seam with unchanged defaults. Change a token on real sessions and retained results, then destroy an active transaction while asserting no journal/source callbacks.

### R2-017 — P2 — A valid member renamed logs disappears from inventory

- **Disposition:** Closed as intended behavior. [CAT-57](../gyldan-catalog/dev-docs/REQUIREMENTS.md#names)
  reserves `logs` exclusively for diagnostic logging and excludes it from
  inventory before header inspection, regardless of entry type. The original
  finding below is retained as a record of the review.

- **Repository:** `gyldan-catalog`.
- **Source:** [names.h](../gyldan-catalog/include/gyldan/catalog/names.h):128 and [catalog.h](../gyldan-catalog/include/gyldan/catalog/catalog.h):126.
- **Trigger/evidence:** Every entry named logs is classified as operational and skipped before reading its header. Renaming a valid segment to logs leaves its common header/file UUID intact but removes it from membership instead of reporting name_mismatch.
- **Contract and impact:** CAT-35/39/51/56 identify members from headers and preserve naming diagnostics. The actual diagnostic directory may be operational; an ordinary file is not proved to be that directory by its name alone.
- **Correction and regression:** Distinguish the diagnostic directory using entry type/provider evidence. Test a valid root journal and a member file named logs, requiring both identities in inventory and the member's name mismatch.

### R2-018 — P2 — Removal assumes all semantic value codecs provide null()

- **Repository:** `gyldan-radix-map`.
- **Source:** [radix_map.h](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h):337,367–369; [reference.h](../gyldan-store/include/gyldan/store/reference.h):265–269.
- **Trigger/evidence:** remove calls zero_value; when held and runtime types differ it requires Value::null(). Store's HeldValue concept requires held/read types, not null(), and Radix API.md:24–26 explicitly admits custom semantic codecs holding inline data. Such an otherwise supported codec without null can set/find but fails to instantiate removal.
- **Contract and impact:** Radix's advertised semantic HeldValue codec support and Store's actual concept. Root inspection confirmed the condition left open by the repo reviewer; no compiler probe was available.
- **Correction and regression:** Clear through an explicit codec/empty-slot contract without assuming runtime references. Add a semantic inline codec with no null factory and cover set/find/remove.

### R2-019 — P2 — Reference-provider listing order disagrees with current native policy

- **Repository:** `gyldan-test-py`.
- **Source:** [state.py](../gyldan-test-py/src/gyldan_testing/state.py):136–147,188; [DESIGN.md](../gyldan-test-py/dev-docs/DESIGN.md):209.
- **Trigger/evidence:** The reference provider traverses ancestors before local creations. A current-source probe with one parent item and one child-local item lists [parent, child]; current Engine ENG-44 requires [child, parent], then nearest ancestors. Test-Py's own design currently codifies the conflicting order.
- **Contract and impact:** TPY-19 requires native agreement. This promotes Round 1's policy-alignment note to a concrete documented/provider parity mismatch; ENG-44 now supplies the explicit controlling native rule.
- **Correction and regression:** Align reference implementation and design with the agreed local-first rule. Regress parent/child/grandchild ordering, pending creations and post-merge deduplication.

### R2-020 — P2 — Invalid inheritance entry keys are accepted and committed

- **Repository:** `gyldan-test-py`.
- **Source:** [schema.py](../gyldan-test-py/src/gyldan_testing/schema.py):54.
- **Trigger/evidence:** Parent extraction discards the extends entry key. A current-source probe sets Child.extends['wrong-key'] to Parent's reference; concept_is_a becomes true and commit succeeds. Numeric/boolean keys need equivalent refusal checks.
- **Contract and impact:** CORE-81 requires the key to equal the referenced parent's UUID text; TPY-14 requires those topology checks and matching refusals.
- **Correction and regression:** Validate key equality before accepting the candidate. Test wrong string/integer/boolean keys and assert refusal preserves transaction revision and topology.

## Repository coverage and reviewed revisions

“None additional” means no further concrete defect was established in the
bounded pass. It is not a completeness, build or platform acceptance claim.

| Repository | Reviewed HEAD | Findings/disposition |
| --- | --- | --- |
| `gyldan-base` | `bd12d35cea59c3b86b67cde13e740fa346e6cf02` | R2-012 |
| `gyldan-bigint` | `457cfb91f478bafc752de5c2983fbd026f5c7164` | R2-013 |
| `gyldan-bplus-tree` | `f73aa5cc821242d17f8a1a545abf062c98c5ce25` | R1-009, R2-011 |
| `gyldan-catalog` | `3605ca9d299f643852c4c4d55df6a3d3e5c80e3b` | R2-017 |
| `gyldan-core` | `9b5cca6048c65308d6b634437c5eec931bf5de07` | R1-011, R2-008 |
| `gyldan-core-py` | `06276f31f580d49fb4b6b7615a1f2b745caafc7d` | R1-015, R2-009 |
| `gyldan-engine` | `5a3731af92186f3bbd0c3860aa57e118f71866e2` | R1-001 (source-remedied), R2-001, R2-002 |
| `gyldan-files` | `468f27067023921fd6598538355acec081118505` | R1-012, R1-013 |
| `gyldan-gci` | `a994d5d8400a59d175a3f0e0951c093949e06d88` | R1-014, R2-010 |
| `gyldan-generations` | `9bea5e4c9dfd814995d63004e0a076f6920806c4` | R1-003 (source-remedied), R1-007 (source-remedied) |
| `gyldan-grow-list` | `f91dc4d11560904c39796ba2257f8f88c9cd9585` | R1-010 |
| `gyldan-journal` | `0c6ab2390effbc57cec51f282d864e6581b5a900` | None confirmed |
| `gyldan-key-encoding` | `481c0e0b476b750ebfe2d14b95f6f68a0a4edb22` | None confirmed |
| `gyldan-log` | `a165d7f12d2ef4d052a1f438b78e7ec79514ac18` | R2-003 |
| `gyldan-mapped` | `513f1e7fbb2ce9432571dc15b1b3ca7f80d24293` | R1-002, R1-008, R2-005 |
| `gyldan-memory` | `392b71885e3191185ff659a7427c2c5ffc58a472` | R2-016 |
| `gyldan-object-table` | `d254be6f572be3b60a48fe539c85e1385a14e579` | R2-015 |
| `gyldan-python` | `5fb9aa47b7e62d9e8bc88ad55d2c38ab4415e296` | R1-006 (source-remedied), R2-006 |
| `gyldan-query` | `a2c095e19a67364dc489c9af6f0380a69ea5e617` | R1-005, R2-007 |
| `gyldan-radix-map` | `54a4fd2c1ebf2daa3d915f7f12641b74d84c5db1` | R2-018 |
| `gyldan-shared` | `13f2f4415bed089fb49765bb9c80490dad3705d3` | R1-004 |
| `gyldan-shared-py` | `21265f215dc85935001524e41fa79b1bc69fc6b3` | R2-004 |
| `gyldan-store` | `cc7a9d06ba284de27148745a6ff050dee1fd902b` | R2-014 |
| `gyldan-test-py` | `5181e286ea60ddec534a67541315923c5304ec1f` | R2-019, R2-020 |
| `gyldan-testing` | `5e3f3ad7b133db968ceb0c5a52401e21f7ace643` | R1-016, R1-017 |

The late `gyldan-docs` member has no reviewed commit. Its supplementary pass
inspected the visible `installation.md`, `python.md` and `cli.md` getting-started
pages and `tools/sync_sources.py`; sampled native package/API/CLI claims agreed
with Shared-Py. No concrete incorrect claim was found. Missing bootstrap content
was not classified as a defect.

## Executed evidence and review limits

- **Current-source Python probes:** tagged no-key acceptance (R1-015);
  negation returning integers (R2-009); parent-before-child reference listing
  (R2-019); foreign-handle collection references (R2-006); and an invalid
  inheritance key accepted through commit (R2-020).
- **Source-checker fixture:** the current checker accepted an unrelated
  unbraced `while` after a block (R1-017), exit 0. The header lived in an
  isolated temporary directory and was removed afterward.
- **Python guarded-view checks:** the Python reviewer directly executed
  `test_caught_query_flush_rolls_back_all_objects_and_retained_collection_views`
  and `test_collection_views_refuse_reads_after_explicit_storage_close`,
  plus a retained-list rollback/retry guard probe, against current sources.
  These support R1-006's source-remedied disposition; they do not constitute
  the complete pytest suite or all stale-session cases.
- **Native name conversion:** a reviewer observed R2-004's truncation with an
  available installed native binding and temporary database. The source defect
  is independently visible in the current conversion code; the installed
  binary's exact correspondence to this tuple was not established.
- **Attempted focused pytest invocation:** the root Python 3.13 interpreter
  lacked `pytest` (`No module named pytest`), so that invocation did not run
  the two requested cases. No dependency installation was performed. This does
  not negate the separate direct regression-function/probe evidence above.
- **C++ findings:** inspected statically. No C++ compiler was available on the
  reviewers' ordinary PATH; no new C++ build, ASan/TSan run or native fault
  experiment was performed. Suggested regressions are future work unless
  explicitly described as executed here.
- **Concurrency/fork evidence:** R1-002 and R1-013 are source-derived state
  sequences, not race-detector or fork reproductions. Provider-substitution
  findings explicitly identify their affected binding; they do not establish
  failure of unaffected default bindings.

### Lexical standards scan

The root reran the shared checker in memory with an expanded source inventory:
handwritten `.h`, `.hpp`, `.cpp` and `.inc` files under `include`, `tests`,
`platform` and `native`. Generated/third-party/vendor/build/dependency
directories were excluded. No checker source was edited.

Twenty C++-bearing repositories reported passes. `gyldan-log` produced a
**false positive** for its valid macro `do { ... } while (false)`: the checker
does not model backslash-newline splicing before inspecting the preceding
token. Direct source inspection confirmed the braces. `gyldan-python/native`
contained no C++ sources to scan. Thus 21 repositories had C++ source coverage;
the Python-only portions were inspected separately.

The scan checks braces and preprocessor conditionals, not all semantic style
requirements, and R1-017 remains a demonstrated false negative. A pass is not
a compliance proof. Logging macros were checked against stated rule 11 rather
than treated as forbidden conditional compilation. Intentional native compiled
adapters, generated foundations, and heap-only shared-pointer construction/
destruction were not confused with persistent-node restrictions.

## Existing limitations and scope boundaries

- **Late documentation member:** `gyldan-docs` was absent from the starting
  inventory and appeared during final validation with no HEAD commit and an
  in-progress working tree. It is not part of the 25-repository settled source
  tuple or the C++ scan. Its bootstrap is supplementary, non-settled scope;
  no missing in-progress content is counted as a defect. The active-member
  count at final validation is 26. Workspace metadata changes associated with
  its creation were not made, staged, or committed by this review.
- **Windows durable recursive directory creation remains unsupported.**
  [Files VALIDATION.md](../gyldan-files/dev-docs/VALIDATION.md):117–123 still
  records the FILES-25/26 limitation. The Windows sync-folder route returns
  `post_name_file_required`; BasicFolders::make refuses it. Other passing
  Windows validation does not establish this guarantee. This is an existing
  documented limitation, separate from the numbered new findings.

  **Resolution note — 18 November 2026:** A later Files change implements and
  qualifies fresh recursive creation and existing-path repair on local NTFS.
  ReFS and remote Windows filesystems remain unsupported; actual Windows 10
  is unverified because both tested hosts run Windows 11. See the
  [creation validation](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
  and [Files rationale](../gyldan-files/dev-docs/WINDOWS_DIRECTORY_DURABILITY.md).
  This note updates that limitation only; the original review date, findings,
  source tuple and results remain unchanged.

- **Creation-order policy is no longer merely a conversational ambiguity.**
  Current ENG-44 explicitly selects local committed creations first. R2-019
  records the reference provider's contradictory implementation/design, rather
  than repeating the old note without disposition.
- Deferred native full-Core-Py/query conformance, migrations, reclamation and
  other explicitly planned features were not reported merely for being absent.
  Memory was not required to prove Shared's physical durability.
- No source remediation, staging, commit, push, workspace structural change,
  external communication, network activity or Actions inspection was performed.
  Requirements discrepancies do not authorize implementation changes.

