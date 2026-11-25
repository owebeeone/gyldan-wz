# Migration preflight — State-axis review

**Review object** — Phase 1 detached schema preparation and assessment on `main` for alpha at workspace commit `e71f5d0f8f21898fc13f0cfacb76462b7742f205`.

**Date** — 25 November 2026.

**Axis** — State. Independent, adversarial, read-only review of mutation admission, captured state, and teardown. This report relies on no evidence from the parallel Code review.

**Verdict: NO-GO.** Three P1 findings and five P2 findings block Phase 1 acceptance.

## 0. Evidence base

`gwz status`, `git rev-parse HEAD`, and `gwz forall -- git rev-parse HEAD` confirmed the same clean `main` workspace at the beginning and end of review. Changed members were reviewed over `HEAD~..HEAD`.

| Member | Reviewed HEAD |
| --- | --- |
| `gyldan-core` | `6a99f81e69e755aa1e0178dbfc4e1cbda96310ba` |
| `gyldan-engine` | `c7223ea96b4ec2c18ecde4ea2b1e4fff6f94c3e9` |
| `gyldan-memory` | `13085fcf308dfc1a213bddfdc36d5f7582015865` |
| `gyldan-core-py` | `eaa5984ee22d184bd600f6eed09e8b1a72aa8e16` |
| `gyldan-test-py` | `9b4bedc85fc0878b47ebb177a289b2f35fddc6ac` |
| `gyldan-python` | `3faca159f14ea720fd6d595ccaedbc00291a4025` |
| `gyldan-shared-py` | `a7b2c4e8d1b20b8333db7d0c41d2ffd54842b2f8` |

The unchanged native Shared member was traced at `6a54f4e454c1e0b3c655d4093420aea85a85ea8e`. The remaining members matched the settled workspace tuple. I read the workspace instructions, review-loop skill and prompt template, implementation plan, current status, and accepted contract at `038f0e912296a95e67aa35cdda79d87ed8306e7a`, especially §§1–2, 3.3, 5–6, 7.2 and G2.

I ran the focused Python and installed Shared test commands recorded under Phase 1 in `dev-docs/IMPLEMENTATION_STATUS.md`, from Git Bash with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`.

- `gyldan-test-py/tests/test_migration_preflight.py`, `gyldan-core-py/tests/test_migration_identity.py`, and `gyldan-python/tests/test_migration_runner.py` passed 24 tests.
- `gyldan-shared-py/tests/test_migration_preflight_integration.py`, `test_migration_bridge.py`, `test_session_lifetime.py`, `test_history_binding.py`, and the two listed `test_core_provider.py` reopen cases passed 10 tests with 1 skip.
- I ran an additional in-memory Python probe using the installed preflight environment. It reproduced the reference report cancellation commit, the Shared builder buffer edit, and the reference overlay transaction-base disagreement. The Shared recovery, concurrent close, native assignment and canonical evidence counterexamples below are source traces.

## Problem, requirement provenance, and scope

Phase 1 must let an application evaluate a proposed schema and converter against committed, pinned views before opening the publishing writer. This is the user's gate order and the accepted contract's read-only guarantee. It applies to actual reachable operations and side effects, including admission of previously unopened descendants and reentry through supported APIs. Later schema publication cannot compensate for preflight that has already changed state.

Core, Engine, Memory, Shared, Core Py, Test Py, Python and Shared Py are authorized implementation components. The changed members fit that boundary. Engine's existing JSON package use validates the manifest without changing that reference dependency. For admission, Shared already distinguishes read-only catalog inspection from writable recovery and provides a published-view route. A scoped nonrepairing admission path or refusal can be implemented within the authorized components. I found no need to change Journal, Catalog, Files, mapped storage, Generations, Store, Validator, Query, or application clients to address the findings.

Live conversion and its rollback, stored migration chains, guarded publication, bulk conversion, and COW merge remain later gates.

## 1. Findings

### [P1-1] Preparing an unseen Shared descendant can take writer authority and recover its files

`gyldan-engine/include/gyldan/engine/database.h:1259–1304` calls `ensure_unlocked` for every discovered child while building the migration capture. At `:356–371`, an unregistered child calls `factory.open(id)`. `gyldan-shared/include/gyldan/shared/native_factory.h:132–143,650–655` follows the ordinary admission callback, which calls `open_unit` in `native_open.h:236–244`. On a read-write session, `native_open.h:799–846` takes unit authority even for ordinary first admission. It calls `rebuild` or `resume` when the working set needs recovery. The rebuild path explicitly prepares and syncs journals and mutates derived state at `:1580–1612`. Assessment on a read-only endpoint in the existing integration test does not exercise this path.

Create and commit an overlay, close the creating session, arrange for its derived working set to require rebuild while preserving the journal, and reopen the database read-write. Open only the root and prepare a root proposal. The root's committed child registry can drive the child down the recovery path during preparation. In the healthy unseen-child control, the same route attempts a unit writer lease before pinning. Both violate G2 before any trial Python runs. Ordinary callback reads that reach this admission path also cannot rely on the Engine writer guard to prevent Shared recovery.

Use a nonrepairing committed capture route for preflight and its callback reads. Where the required trusted committed state is unavailable, refuse with explicit incomplete or unreadable evidence. Preserve normal writable recovery outside that route. Qualify with a fresh-session overlay and an unopened overlay requiring recovery. Assert no unit writer admission, journal changes or derived file changes during preflight. Verify independent ordinary writable recovery still works.

### [P1-2] A Python-only callback scope does not guard Shared Core Py writes

`gyldan-core-py/src/gyldan_core/migrations.py:219–247` records callback state in Python. The reference provider enters that scope in `gyldan-test-py/src/gyldan_testing/migrations.py:749–793,974–992`, and high-level proposal authoring enters it for a custom runner manifest at `gyldan-python/src/gyldan/migrations.py:638–652`. `gyldan-shared-py/src/gyldan_shared/core_provider.py:182–186,263–275,650–669` dispatches Shared writes and lifecycle operations without consulting that scope. `gyldan-shared-py/native/core_provider.h:621–648` checks only the separate C++ thread-local scope in `gyldan-core/include/gyldan/core/migration.h:269–293`.

Open an independent real Shared endpoint and start its transaction before running a reference assessment. In its converter, call Shared Core Py `set_property` and `commit` on the other endpoint. The Python scope is active and the native scope was never entered. Both ordinary native operations can succeed against the existing writer. The same gap is reachable during proposal normalization through a user-supplied runtime manifest callback. This breaks the scope's cross-endpoint mutation invariant and can publish unrelated database changes.

Bridge the Python callback guard at the Shared mutation entry points, preserving the native scope for native-originating callbacks. Run a reference assessment and a custom authoring manifest against a separately opened Shared endpoint with a legitimate pending edit. Attempt begin, set, commit and rollback. Require `migration_transaction_control`, then commit outside the callback and verify only the legitimate edit persists.

### [P1-3] Reference report cancellation can commit through an unguarded truth test

`gyldan-test-py/src/gyldan_testing/migrations.py:974–995` calls the sink under `migration_callback()`, exits the scope, and then evaluates `if not keep_going`. Python truth testing can execute user code. Shared performs its equivalent truth test inside `gyldan-shared-py/src/gyldan_shared/_migration.py:124–136`.

In the in-memory probe, I opened and staged a legitimate edit on a second endpoint, then returned a decision object from the report sink. Its `__bool__` verified the guard was inactive, changed the pending value and committed the transaction, then returned `False`. The assessment returned incomplete and ineligible, and the committed Version and value both changed.

Keep truth conversion inside the callback scope, or enforce a boolean return without calling application-defined truth conversion. In the regression, have the report decision attempt set and commit on a second active endpoint. Require refusal before any change, verify cancellation counts the delivered row once, and verify the legitimate pending edit can still commit after the check.

### [P2-1] Shared `NativeBuilder` accepts reassignment of a warm pending buffer

`gyldan-shared-py/src/gyldan_shared/core_provider.py:672–703` keeps pending assignments in `_values`. `set_keyed_property` updates that map before any guarded native operation. `build()` reaches the native guard only when it attempts to create the instance, too late if application code still holds the builder and builds after the callback. The reference builder checks first at `gyldan-test-py/src/gyldan_testing/model.py:256–263`.

I ran an actual reference assessment whose converter called the installed Shared `NativeBuilder.set_property` on a builder preloaded with `title="prior"`. A stub database lifecycle check isolated the pure-Python buffer. The assessment was eligible and the builder contained `"edited from migration"` afterward. With an ordinary live Shared builder, its later `build()` sends that updated buffer to `create_instance`.

Guard the Shared builder at the first setter, including the scalar entry point's delegated call. Exercise a real warm Shared builder during an installed Shared assessment, attempt scalar and keyed reassignment including the equal-value case, then build and commit it outside the callback. Verify only the prior buffer entries are present.

### [P2-2] Native session close can return before it releases an unrelated pending writer

`gyldan-shared-py/native/migration_bridge.h:286–298` retains the entire `Storage` while a migration operation executes without `Connection::mutex`. `gyldan-shared-py/native/module.cpp:605–621,994–1005` moves the connection's shared storage pointer to a local and returns from close after clearing public payloads. The previous implementation owned `Storage` exclusively and destroyed it before returning. The Engine storage provider destructor calls `close_session()` at `gyldan-engine/include/gyldan/engine/database.h:2472–2474`, which releases pending writers and records abandonment at `:730–742,860–887`. A `Storage` retained by assessment delays this destructor even after the public session reports closed.

Leave an overlay writer pending on a Shared session and begin root assessment on the same session. Pause the assessment inside a report callback. Close the session from another thread and try the overlay writer from an independent session before letting the callback return. Close can return successfully while the independent client still finds the abandoned writer occupied. A callback synchronizing with that client can wait indefinitely. No same-thread reentrant close is needed.

Retain the immutable assessment inputs across the callback without deferring the storage provider's normal abandonment. A successful close must release pending writers before returning, with no connection mutex held across Python callbacks or runner finalizers. Use the synchronized sequence above to verify immediate writer availability, no committed pending edit, consistent closed status, and safe unwind of the parked assessment.

### [P2-3] Core provider preflight accepts a publishing writer and pins different Versions across providers

The facade refuses an open transaction in `gyldan-python/src/gyldan/migrations.py:725–730`. Engine's direct prepare instead takes the transaction base at `gyldan-engine/include/gyldan/engine/database.h:1259–1265`. Reference `_pin` only chooses an existing transaction base if the session is stale and otherwise recaptures the current unit at `gyldan-test-py/src/gyldan_testing/migrations.py:215–224`. Neither direct provider entry establishes the same idle publishing precondition as the facade.

I opened a reference overlay transaction at parent change 2, committed a parent-only edit at change 3 and prepared through the overlay's public Core Py handle. The overlay still reported parent change 2 as its transaction base, while the proposed overlay pin included parent change 3. Engine takes the old base in the equivalent case. The resulting assessments describe different source values for the same operation. The user's approved workflow requires prepare and check before opening the publishing writer.

Enforce the idle live publishing boundary consistently across provider entry points while preserving detached assessment of fixed snapshots and independent endpoints. Qualify the parent-advance sequence across both providers, confirm the same active-publisher refusal, and confirm an idle preparation retains the exact pre-advance Version when checked after an ordinary intervening commit.

### [P2-4] Native detached assignments defer validator rejection until an invalid write can disappear

`gyldan-engine/include/gyldan/engine/migration.h:864–872` checks binding, key and payload length, then inserts a detached assignment. Its validator sees only the final per-slot value at `:926–969`. The reference target validates each assignment before insertion at `gyldan-test-py/src/gyldan_testing/migrations.py:609–637`. Contract §5 requires any target assignment to validate, including an assignment equal to an invalid retained value.

Under a tightened nonnegative validator, use a converter that assigns `-2`, reads it back through its target proxy, and then overwrites it with `2`. Engine/Shared can expose the invalid assignment to the converter and accept the final candidate. Reference refuses the first assignment. The final stored candidate would be valid, but the provider-dependent intermediate behavior can change other derived outputs and the assessment outcome.

Validate each native assignment before admitting it to the detached target and preserve final whole-target validation. Qualify assign-invalid-then-overwrite and catch-an-invalid-assignment cases under both policies in native and reference providers. Verify the failed assignment never becomes a target read result.

### [P2-5] Actual read evidence differs before canonical encoding

Engine's trial records one source schema and existence observation at `gyldan-engine/include/gyldan/engine/migration.h:1118–1121`. Compatible slots are read lazily on the target side at `:793–819,926–952`. Reference records both source and target existence at `gyldan-test-py/src/gyldan_testing/migrations.py:675–687` and explicitly adds source key and slot evidence for each compatible copy at `:734–746`. The canonical encoder preserves differences in `side` and `kind`. Sorting and deduplication cannot reconcile a row that only one provider emits.

Use identical handles, Versions, migration-step UUID and schema/value data with a default-only proposal on a record whose existing scalar is copied. Choose a scalar value with no reference so native target validation does not add unrelated existence evidence. The reference still emits a target existence row and source copy rows absent from the native trial. G2 requires byte-identical provider digests, and the later publication token binds this read set.

Define and apply the same observation rules to the actual trial operations. Qualify complete phase-1 assessments with matched coordinates and step UUID, comparing canonical rows as well as their digests for a copied scalar and a keyed collection. The existing synthetic encoder golden test is an additional control.

## 2. Invariant analysis

On the qualified ordinary path, native and reference trials use detached readers and target patches. The focused suites passed the read-only Shared field split, default-only proposal, retained and strict overlay validator checks, escaped proxy refusal, and cancellation/error propagation. I traced native callback execution after release of the connection and Engine capture mutexes. The established Python bridge successfully reenters clean source reads and blocks native-originating transactional writes in the existing tests. Later provider writes therefore do not invalidate the evidence that an already prepared idle capture pins its input, although the active-publisher entry points disagree as described above.

Prepared evidence is associated with the issuing runtime and exact endpoint in Engine and with the reference handle's prepared-object registry. The native bridge rejects a foreign connection capsule before assessment. Those identity checks held in the inspected cases.

The passing suites do not exercise a first-use Shared recovery branch, mixed-provider callback writes, a user-defined cancellation truth test, or a close that overlaps a parked assessment and a separate pending writer on the same storage session. These are independent from publishing or replaying migration records.

## 3. Risks and next action

Keep Phase 1 unaccepted on `main` for alpha and remediate the read-only boundary before opening the live conversion gate. Use the original counterexamples as focused closure tests alongside the existing installed-provider cases. The two filesystem and lifecycle sequences need fault and synchronization fixtures to verify the corrected native implementation.
