# Migration preflight State re-review

**Verdict: NO-GO for Phase 1 on `main` for alpha.** The original writer-admission, recovery, and detached-write counterexamples passed. Two bounded P2 findings remain. Shared refuses a supported cold read from a callback even on a read-only endpoint, and it can attribute an independent converter failure to an earlier rejected assignment. Neither finding requires changing the migration ownership model or a lower storage dependency.

This was a fresh, peer-blind re-review of workspace commit `d7bde6b3563b5418884335d68ddc9e3e33fec8ab` against the original Phase 1 candidate at `e71f5d0f8f21898fc13f0cfacb76462b7742f205`. The workspace was clean on `main` at entry and exit. Only ignored scratch probes were written. No earlier-alpha compatibility work is proposed.

## Settled tuple

The managed lock blob is `a04f8182085ca5a6e1f54f6f56a50ea1050860f4`. The original lock blob is `6803814796c6f31dcb04d2fe078cbdd15da3bd40`. Core, Engine, Shared, Test Py, Python, and Shared Py changed between the two tuples. The full member tuple at the reviewed revision is:

| Member | Commit |
| --- | --- |
| `gyldan` | `572a862a408fecc6d9dc3f708e0c76089a5c5eef` |
| `gyldan-base` | `53c9dcec981e170aa08dbd3b53dd3b5beb290949` |
| `gyldan-bigint` | `24aa96ee1f7c7046dbdef35d377d179f554b3dc0` |
| `gyldan-bplus-tree` | `26985a9f43c3328cca7839af0489c274da923e63` |
| `gyldan-catalog` | `04816e6301950a99e658d45168c12d7d50e781e1` |
| `gyldan-core` | `d6174c8b72f41a5bc0e03ed3a025c268d88dfdda` |
| `gyldan-core-py` | `eaa5984ee22d184bd600f6eed09e8b1a72aa8e16` |
| `gyldan-docs` | `d2600a35b092eb0a0453dcaa731738bdd30ed861` |
| `gyldan-engine` | `c41a8adf5c723bfdbe0b88d82787e62084778d8f` |
| `gyldan-files` | `f0a23423e9cb8da38e69aa5cd336bbc2fc626a74` |
| `gyldan-fsmon` | `6a292d090b134afc08fdc767ea392f471f740c18` |
| `gyldan-gci` | `191cb26824c76b5cfebdeb2c218812e76da09836` |
| `gyldan-generations` | `22d76c95ecee5357534fccdf6fe5b88d6508061e` |
| `gyldan-grow-list` | `f9895f7a8b693210ac92549d468fac4e49bbb50c` |
| `gyldan-journal` | `a448acb4ef589ab84107519b6c6dd6729bf4f934` |
| `gyldan-json` | `003b4391254767ec352d0121bd9c9c8c33a7907a` |
| `gyldan-key-encoding` | `cd646cc2c128a7c7579f9d84aa8ecf483dc9b851` |
| `gyldan-log` | `2029b923b3643fc619d207011a98edf04e2bdb0d` |
| `gyldan-mapped` | `fd40089a8021dfe70cb1ae769702441c6da37a6b` |
| `gyldan-memory` | `13085fcf308dfc1a213bddfdc36d5f7582015865` |
| `gyldan-object-table` | `f4e8dfb73dbe624a2651cdbc036bbd765751e9c2` |
| `gyldan-python` | `d409c43c8b293ab329315087b9c66ab8713ad43e` |
| `gyldan-query` | `88161fc32c60a0a944f27cbdde1fef0d5344a919` |
| `gyldan-radix-map` | `20e5c2f3018ff41c6edf0ec8b463333126ffcdce` |
| `gyldan-shared` | `98cb2c6fcfa5928f965d2438a8963e032f84abca` |
| `gyldan-shared-py` | `413d296d82b44a1b52d7946281e993cfffc6b445` |
| `gyldan-space-probe` | `e58448ba3a9be6b63ed7e794038c2dd8f7b43a7d` |
| `gyldan-store` | `45d14a610dafcb2480515f02e972f84be58a94b6` |
| `gyldan-test-py` | `33180d4c0bad29a5623f1aedb221cb1d6709d347` |
| `gyldan-testing` | `8269484e23f6838888372458a946cfa363d006d0` |
| `gyldan-validator` | `b4e743802bf00b95467a3dcaeafa888de242d85d` |

## Problem, necessity, and authorized scope

The operator requires preparation and detached checking against committed, pinned views before the publishing writer opens. The contract requires valid reads and detached target edits during callbacks while blocking Gyldan mutation and writer admission. The Phase 1 plan also requires streamed findings to identify the affected property and key when applicable. These requirements govern the two findings below. [Accepted migration contract](MIGRATION_CONTRACT.md), [Implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md), [Remediation plan](MIGRATION_PREFLIGHT-RemPlan.md).

The changed members are within the authorized implementation surface. The original recovery counterexample demonstrated why preparation needs a dedicated read-only admission route. The corrected Engine and Shared route proves the mapped checkpoint and journal tail without installing an ordinary participant or acquiring writer authority. I independently restored a prior child working set under a newer durable journal and confirmed that preflight refused it without file changes. Ordinary writable admission then recovered the exact newer Version and value. The existing read-only Shared path also supplies a concrete supported route for reading healthy cold descendants. Both findings can be addressed within the authorized upper components. No lower storage, query, validator, or application changes are required for this gate.

## Prior finding closure

| Original State finding | Independent closure check | Disposition |
| --- | --- | --- |
| **P1-1** Unseen Shared descendant can acquire writer authority or recover during preparation | Reran `shared.native_open` and the installed missing-working-set case. Healthy cold preparation succeeded while unit writer authority was held elsewhere. The missing working set and my unrepresented durable-tail variant refused without changing journal or working bytes. Ordinary open recovered the child afterward. | Original writing and recovery counterexample closed. Callback-read availability remains open as R2 P2-1. |
| **P1-2** Python-originating callback scope misses Shared provider writes | Reran `test_shared_mutations_refuse_reference_reports_and_authoring_callbacks`. A Reference report and a custom resolver attempted Shared begin, set, commit, rollback, writable open, and direct dispatch. The legitimate pending value alone committed afterward. | Closed. |
| **P1-3** Reference cancellation truth testing escapes the scope | Reran `test_report_truthiness_guards_an_independent_active_writer`. `__bool__` could neither set nor commit the peer. The assessment counted the one delivered row and returned incomplete, and the legitimate edit committed afterward. | Closed. |
| **P2-1** Shared warm builder accepts edits during a callback | Reran installed Shared scalar, keyed, equal-keyed, and build attempts under Reference and Shared callbacks. The completed builder kept its pre-callback values. | Closed. |
| **P2-2** Close leaves a pending writer occupied while a report waits | Reran `test_close_abandons_a_writer_while_a_report_is_parked`. Independently parked a detached converter with no explicit report sink. Once close returned, an independent session acquired the descendant writer and saw the committed value. Releasing the callback ended the assessment with `closed_handle`. | Closed. |
| **P2-3** Direct provider preparation and checking accept the publishing writer | Reran Engine and Reference overlay cases with parent advance. Prepare and check refused the active publisher with `transaction_open`. A fixed view and the earlier idle preparation kept the original parent Version. | Closed for entry admission and pinning. |
| **P2-4** Invalid detached native writes become visible before final validation | Reran the native assignment tests under both policies and Reference validation cases. Rejecting an invalid write preserved the prior detached value, and a later valid write could succeed. My same-reason variant exposed a separate reporting defect. | Original state counterexample closed. R2 P2-2 remains open. |
| **P2-5** The real providers emit different compatible-copy read evidence | Reran Engine `actual_evidence_for_scalar_and_keyed_copy` and the matched Reference fixture. Their actual rows and canonical digests agreed for copied scalar and keyed data, a rebound binding, retained validation evidence, and the retained COW view. | Closed for the inherited counterexample. |

## Open findings

### [R2 P2-1] Shared refuses a healthy cold descendant read during a callback

**Invariant and location.** Supported reads remain available inside a migration callback, subject to the writer and repair boundary. `NativeFactory::ensure` rejects every unseen unit in a callback before selecting any admission path. Engine `Handle::children()` calls ordinary `ensure_unlocked`, which reaches that rejection. The branch also rejects endpoints explicitly opened read-only, despite their ordinary child admission bypassing writer authority and recovery. The native regression currently expects the blanket cold-child refusal. [Shared factory](../gyldan-shared/include/gyldan/shared/native_factory.h#L134), [Engine child enumeration](../gyldan-engine/include/gyldan/engine/database.h#L1656), [Shared read-only admission](../gyldan-shared/include/gyldan/shared/native_open.h#L885), [Native regression](../gyldan-shared/tests/native_open_test.cpp#L527).

**Reproduction and impact.** Commit a root record and a healthy overlay with a local value. Open a new Shared read-only session and acquire only its root. In a separate session, prepare a root assessment that successfully pins the overlay. In each report callback, call the read-only root’s public `iterator()` and try to read the overlay record. The installed provider returned `migration_scan_incomplete` on both rows. Calling the same read-only iterator outside the callback then returned the committed overlay value. Subsequent guarded reads also succeeded. Callback behavior therefore depends on prior admission of a healthy child, even though the read-only caller needs no recovery or writer. A callback that needs that record can fail on an otherwise healthy database.

**Required correction and test.** Permit the supported read-only admission path for healthy cold callback reads. For any callback path that would ordinarily take writer authority or repair storage, route through trusted nonrepairing committed admission or refuse when a captured read cannot be served. Test an explicitly read-only cold reader from both a report and a converter, verify the committed overlay value with no writer or file changes, and retain the missing-working-set refusal and ordinary recovery controls.

**Classification:** Bounded admission routing. The existing read-only catalog path and the new committed capture route supply the needed operations.

### [R2 P2-2] Shared can report a rejected assignment as the cause of a later independent failure

**Invariant and location.** A streamed finding must associate the property, definition and key with the actual failure. Engine saves the last rejected assignment and later matches it to the escaping exception by `ValueFault` enum alone. The Shared bridge maps Python exceptions carrying `validator_failed` to that same enum, including independently raised exceptions. The Reference provider associates assignment metadata with its specific assignment exception. [Engine assignment capture](../gyldan-engine/include/gyldan/engine/migration.h#L878), [Engine report attribution](../gyldan-engine/include/gyldan/engine/migration.h#L1255), [Shared exception translation](../gyldan-shared-py/native/migration_bridge.h#L408), [Reference exception handling](../gyldan-test-py/src/gyldan_testing/migrations.py#L820).

**Reproduction and impact.** Give a record `amount=-5` and propose a nonnegative validator. The converter tries `new.set("amount", -2)`, catches the rejected assignment, and confirms that `new.get("amount")` is still `-5`. It then independently raises a fresh `NotAcceptable("validator_failed", "independent converter validation")`. Both providers returned one blocking row. Reference returned an empty property and no definition or key. Installed Shared attached the earlier `amount` definition and scalar key to that row. The native report thus points the caller at an assignment the converter already handled. The existing independent-error test uses a different reason and misses the collision.

**Required correction and test.** Carry assignment-specific exception provenance through the native runner boundary and use it when attaching slot metadata. Compare the full row against Reference for a fresh independent same-reason failure, for the actual propagated assignment exception, and for a caught rejection followed by a valid assignment. Preserve immediate assignment refusal and completion counts under both validator policies.

**Classification:** Bounded diagnostic provenance. No storage, transaction, or capture architecture change is required.

## Verification commands and results

Commands ran from `/e/projects/limbo/gyldan-wz` in Git Bash. Native and installed Python binaries were the existing Phase 1 remediation builds. The qualification here was Windows only.

```bash
gwz status
git rev-parse HEAD
gwz forall -- git rev-parse HEAD
git rev-parse HEAD:gwz.conf/gwz.lock.yml
git rev-parse e71f5d0f8f21898fc13f0cfacb76462b7742f205:gwz.conf/gwz.lock.yml
git show e71f5d0f8f21898fc13f0cfacb76462b7742f205:gwz.conf/gwz.lock.yml
```

```bash
ctest_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe"
gyldan-core/build/r1-011-Windows/tests/Debug/core_tests.exe
"$ctest_path" --test-dir gyldan-core/build/r1-011-Windows -C Debug \
  --output-on-failure -R "^(MigrationEncoding|MigrationCallbacks)[.]|SourceRules"
"$ctest_path" --test-dir gyldan-engine/build/release-Windows -C Release \
  --output-on-failure -R "^engine[.](migration|database|replay|transaction|model_view)$|^Engine[.]SourceRules$|^Consumer[.]package$"
"$ctest_path" --test-dir gyldan-memory/build/release-Windows -C Release \
  --output-on-failure -R "^memory[.]database$|Memory[.]SourceRules"
"$ctest_path" --test-dir gyldan-shared/build/release-Windows -C Release \
  --output-on-failure -R "^shared[.]native_open$|^SourceRules$"
```

Core passed 54 tests and its focused CTest selection passed 4. Engine passed 7, Memory passed 2, and Shared native passed 2.

```bash
export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe \
  -m pytest -xq -p no:cacheprovider \
  gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-core-py/tests/test_migration_identity.py \
  gyldan-python/tests/test_migration_runner.py

unset PYTHONPATH
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw gyldan-shared-py/build/native/Debug/shared_py_fixture.exe)"
suite_env=gyldan-shared-py/build/native/migration-preflight-env
"$suite_env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  --basetemp gyldan-shared-py/build/native/preflight-state-r2-verify \
  gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_persistent_reopen_fixed_history_and_rollback \
  gyldan-shared-py/tests/test_core_provider.py::test_property_validator_enforces_writes_and_persists_on_reopen
```

The focused Python suite passed 36 tests. Installed Shared passed 13 tests with 1 skip.

```bash
"$suite_env/Scripts/python.exe" \
  gyldan-shared-py/build/native/preflight-state-r2-healthy-child.py
"$suite_env/Scripts/python.exe" \
  gyldan-shared-py/build/native/preflight-state-r2-trusted-capture.py
"$suite_env/Scripts/python.exe" \
  gyldan-shared-py/build/native/preflight-state-r2-assignment.py
```

The first and third probes reproduced the open findings. The trusted-capture probe passed unrepresented journal-tail refusal, working-file stability, ordinary recovery, busy-descendant isolation, and close while a converter was parked.

Phase 1 acceptance remains blocked on the two bounded findings. Live conversion, guarded schema and Migration publication, bulk conversion, and COW merge qualification remain subsequent gates.
