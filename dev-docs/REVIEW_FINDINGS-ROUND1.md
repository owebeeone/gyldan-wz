# Repository code review — round 1

Review date: 2026-11-17. Scope: all 23 member repositories in `gyldan-wz`.

This records the adversarial, approximately 20-minute review reported in the
conversation. One reviewer was assigned to each repository, in batches. The
review compared implemented behavior with repository requirements and the stated
rules in [CPP_CODING_STANDARDS.md](CPP_CODING_STANDARDS.md). Proposed coding rules
were not treated as mandatory, and explicitly deferred functionality was not
reported as an implementation defect.

The review identified **17 findings: 3 P1, 13 P2, and 1 P3**. These are static,
source-based findings, not runtime reproductions. R1-013 is specifically a
source-traced fork teardown risk. No implementation changes, builds, test matrix
runs, or GitHub Actions runs/checks were performed as part of this review.

The repositories were being edited concurrently. Source locations below describe
the tree inspected during the review and may move. This document preserves the
reported findings; it does not assert that subsequent changes have left each
finding open. Remediation requires a fresh source check and relevant regression
evidence. Two Engine findings fixed before the final recheck are excluded from
the numbered findings and noted separately below.

Severity: **P1** means high-priority correctness work; **P2** means an actionable
correctness, contract, resource, or integration defect; **P3** means a lower-priority
tooling defect. These priorities are not a formal acceptance verdict.

## Findings

### R1-001 — P1 — Engine journals child adoption in the wrong unit

- **Repository:** `gyldan-engine`.
- **Source:** [database.h](../gyldan-engine/include/gyldan/engine/database.h), line 502, `Session::child`.
- **Evidence:** Child creation opens the new child's storage writer and calls
  `journal.begin(id, attempt_id)` with the child's ID. It updates the parent's
  children list without publishing the adoption through the parent's unit.
- **Mismatch and impact:** **ENG-35** requires the new-child record in the
  parent's journal, as a change of the parent's unit. Recovering the parent from
  its journal cannot reconstruct this adoption, and parent writer exclusion does
  not govern that publication.
- **Suggested remediation:** Publish the adoption under parent writer authority
  and in the parent's journal. Add a parent-journal recovery regression that
  reconstructs its children without inventing a numbered parent change.

### R1-002 — P1 — Mapped accesses seal metadata under different mutexes

- **Repository:** `gyldan-mapped`.
- **Source:** [segment_files.h](../gyldan-mapped/include/gyldan/mapped/segment_files.h), write at line 920 and reads around lines 791–795.
- **Evidence:** The seal worker assigns `selected->seal` while holding
  `job_mutex`. `seal_segment()` reads the same non-atomic optional while holding
  the different `cold` mutex. The two authorities do not serialize those accesses.
- **Mismatch and impact:** Concurrent worker and writer seal requests can cause
  a C++ data race, conflicting with **MAP-5/MAP-26**.
- **Suggested remediation:** Use one synchronization protocol for the shared
  metadata. Add a concurrent sealing/request regression, with race detection
  where supported.

### R1-003 — P1 — Generations can throw after publication is visible

- **Repository:** `gyldan-generations`.
- **Source:** [store.h](../gyldan-generations/include/gyldan/generations/store.h), lines 103–106; snapshot capture in [generation.h](../gyldan-generations/include/gyldan/generations/generation.h).
- **Evidence:** `GenerationStore::publish` publishes the commit, then calls
  `latest()` to construct its return value. That capture invokes fallible
  provider readiness checks and `Space::view`.
- **Mismatch and impact:** A provider exception can report failure after the
  generation is visible and the commit is closed. **GEN-63** requires a failed
  publication to leave the commit open for retry or abandonment.
- **Suggested remediation:** Prepare the returned snapshot before visibility,
  leaving no fallible capture after publication. Inject a provider failure at
  this boundary and verify publication/outcome behavior.

### R1-004 — P2 — Shared's recovery fast path skips journal adjacency validation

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

### R1-006 — P2 — Python collection aliases bypass stale-state protection

- **Repository:** `gyldan-python`.
- **Source:** [objects.py](../gyldan-python/src/gyldan/objects.py), list return at line 377 and `KeyMap` construction at line 351.
- **Evidence:** Transactional collection reads expose the raw working list or
  an unguarded mutable `KeyMap`. Retain `values = obj.some_list`, let commit raise
  `OSError`, then call `values.append(...)`: the alias still mutates the retained
  working state and changes subsequent stale reads.
- **Mismatch and impact:** **PY-107** requires mutations through retained stale
  API objects to refuse by name.
- **Suggested remediation:** Return collection wrappers whose mutators check
  lifecycle state. Cover retained list and map aliases after commit I/O failure
  and unknown outcome.

### R1-007 — P2 — Generations' writer destructor skips provider abandonment

- **Repository:** `gyldan-generations`.
- **Source:** [writer.h](../gyldan-generations/include/gyldan/generations/writer.h), destructor at lines 187–189 versus explicit abandonment at lines 168–174.
- **Evidence:** The writer destructor directly changes an open commit's state
  to `abandoned`. It does not call `Space::abandon_publication`, unlike explicit
  abandonment. If the commit outlives the writer, its later destructor sees an
  already-abandoned state and also skips the callback.
- **Mismatch and impact:** After failed native protection preparation, the
  provider quarantine described in [API.md](../gyldan-generations/dev-docs/API.md)
  can be skipped permanently.
- **Suggested remediation:** Share the explicit provider-abandonment protocol
  with writer destruction. Test failed preparation followed by writer destruction
  while a commit survives.

### R1-008 — P2 — Mapped can report the wrong sealing generation

- **Repository:** `gyldan-mapped`.
- **Source:** [segment_files.h](../gyldan-mapped/include/gyldan/mapped/segment_files.h), validation at line 791 and returned metadata around lines 804–806.
- **Evidence:** Duplicate seal requests validate only `used_end`. A request for
  the same extent with a different generation succeeds and reports the requested
  generation, while the pending/durable seal retains the original generation.
- **Mismatch and impact:** **MAP-29** makes the original sealing generation
  authoritative restart metadata. Returned and persisted metadata can disagree.
- **Suggested remediation:** Reject a generation mismatch or return the original
  authoritative generation consistently. Test both pending and completed seals.

### R1-009 — P2 — B+ tree inspection accepts zero-child descendant branches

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

- **Repository:** `gyldan-files`.
- **Source:** [POSIX native.inc](../gyldan-files/platform/posix/native.inc), line 39; [Windows native_operations.cpp](../gyldan-files/platform/windows/native_operations.cpp), line 60.
- **Evidence:** Both process-global registries insert physical-file keys with
  weak identity values but never erase expired entries.
- **Impact:** Repeatedly opening distinct physical files retains map nodes and
  weak control blocks for the process lifetime, even after files are closed and
  removed.
- **Suggested remediation:** Add bounded pruning or lifetime-aware removal while
  retaining shared identity for live aliases. Test repeated distinct-file churn.

### R1-013 — P2 — Files observer mutexes create a fork-child teardown hazard

- **Repository:** `gyldan-files`; integration relevance to `gyldan-shared`.
- **Source:** [files.h](../gyldan-files/include/gyldan/files/files.h), mapping-state destructor at line 65, registration reset around line 39, and callback invocation around line 139; fork hooks in [POSIX native.inc](../gyldan-files/platform/posix/native.inc).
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

- **Repository:** `gyldan-core-py`.
- **Source:** [query.py](../gyldan-core-py/src/gyldan_core/query.py), line 43.
- **Evidence:** Validation checks `self.key is None` rather than the canonical
  key. `Look.entry(None)` refuses, but `Look.entry(QueryKey(None))` succeeds.
- **Mismatch and impact:** **PYC-44** prohibits a no-key selector as an entry.
- **Suggested remediation:** Validate the canonical key returned by `_key` and
  add a wrapped-`None` regression.

### R1-016 — P2 — Testing allocator accounting breaks across threads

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

- **Repository:** `gyldan-testing`.
- **Source:** [check_source_rules.py](../gyldan-testing/checks/check_source_rules.py), line 39.
- **Evidence:** Every `while (...);` preceded by `}` is exempted as a trailing
  `do` condition. Thus `if (x) {} while (y);` passes despite the unbraced loop.
- **Mismatch and impact:** The checker misses a violation of the mandatory
  braced-control-flow rule.
- **Suggested remediation:** Match the corresponding `do` construct rather than
  only the preceding token, with positive and negative checker fixtures.

## Repository coverage

“None confirmed” means no actionable defect was established within this static,
timeboxed pass. It is not a completeness or acceptance certification.

| Repository | Round 1 result |
| --- | --- |
| `gyldan-base` | None confirmed |
| `gyldan-bigint` | None confirmed |
| `gyldan-bplus-tree` | R1-009 |
| `gyldan-catalog` | None confirmed |
| `gyldan-core` | R1-011 |
| `gyldan-core-py` | R1-015 |
| `gyldan-engine` | R1-001 |
| `gyldan-files` | R1-012, R1-013; known acceptance limitation below |
| `gyldan-gci` | R1-014 |
| `gyldan-generations` | R1-003, R1-007 |
| `gyldan-grow-list` | R1-010 |
| `gyldan-journal` | None confirmed |
| `gyldan-key-encoding` | None confirmed |
| `gyldan-mapped` | R1-002, R1-008 |
| `gyldan-memory` | None confirmed; unfinished acceptance scope excluded |
| `gyldan-object-table` | None confirmed |
| `gyldan-python` | R1-006; unfinished native bindings/migrations excluded |
| `gyldan-query` | R1-005; explicitly deferred Core lowering excluded |
| `gyldan-radix-map` | None confirmed |
| `gyldan-shared` | R1-004; unfinished assembly excluded |
| `gyldan-store` | None confirmed |
| `gyldan-test-py` | None confirmed; policy alignment note below |
| `gyldan-testing` | R1-016, R1-017 |

## Style-check evidence and limits

The lexical checker reported passes across handwritten headers and tests in all
19 C++ repositories for braced control flow and conditional compilation. The
scan excluded generated, third-party, and vendor directories. Its scope was
`include/**/*.h`, `tests/**/*.h`, and `tests/**/*.cpp`; it did not cover every
native `.inc` or platform source file. R1-017 demonstrates a false negative, so
these passes are not proof of complete style compliance.

Semantic rules such as supplied types and collaborator substitution were
inspected separately; R1-011 is a concrete mismatch. Proposed coding rules were
not promoted to requirements. The intentionally compiled Files native adapters
and the intentionally constructed/destructed shared-pointer test binding were
not treated as violations of persistent header-only/node restrictions.

## Known acceptance limitation and policy alignment

These are separate from the 17 newly recorded findings:

1. **Windows durable recursive directory creation remains unsupported.**
   [gyldan-files VALIDATION.md](../gyldan-files/dev-docs/VALIDATION.md), around
   line 68, records that `DiskFolders::make` refuses with
   `IoError(sync_folder, operation_not_supported)`. Passing other Windows Files
   tests does not close **FILES-25/26** or the corresponding Shared durability
   requirement. This was already documented, not newly discovered here.

   **Resolution note — 18 November 2026:** A later Files change implements and
   qualifies fresh recursive creation and existing-path repair on local NTFS.
   ReFS and remote Windows filesystems remain unsupported; actual Windows 10
   is unverified because both tested hosts run Windows 11. See the
   [creation validation](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md)
   and [Files rationale](../gyldan-files/dev-docs/WINDOWS_DIRECTORY_DURABILITY.md).
   This note updates that limitation only; the original review date, findings
   and results above remain unchanged.

2. **Creation-order policy needs cross-repository alignment.**
   [gyldan-test-py DESIGN.md](../gyldan-test-py/dev-docs/DESIGN.md), around
   line 209, specifies ancestor-first instance listing, which its implementation
   follows. This differs from the earlier child-first decision in the
   conversation. Reconcile the intended policy across specifications before
   classifying either implementation as nonconforming.

## Findings excluded after concurrent fixes

Two initially identified Engine failure-handling problems were fixed in
concurrent edits before the final source recheck and are not counted above:

- Ordinary commit now catches `JournalError` from `make_durable`, preserves its
  result, and uses that evidence for outcome/stale-state handling.
- Lifecycle wrappers now catch `JournalError` and `CommitOutcomeUnknown` and
  transition the session to stale where required.

Those fixes were inspected in source, not validated by a new build or test run.
