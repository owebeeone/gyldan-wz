# Migration preflight — Code-axis remediation review

**Verdict — NO-GO for Phase 1 on `main` for alpha.** The original mutation, idle-publisher, per-assignment validation and copied-input counterexamples now pass. Four bounded defects remain in executable dependency attestation, canonical reference evidence, failure attribution and runtime diagnostics.

## Review object and scope

I reviewed the committed workspace at `d7bde6b3563b5418884335d68ddc9e3e33fec8ab` against the initial Phase 1 tuple at `e71f5d0f8f21898fc13f0cfacb76462b7742f205`. The accepted contract and plan are byte-identical to `038f0e912296a95e67aa35cdda79d87ed8306e7a`. I inherited the seven original Code findings and reran their counterexamples independently. I used the existing Windows GWZ checkout and kept the review read-only. [Contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md), [Plan](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:817), [Original Code review](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_PREFLIGHT-ReviewCode.md), [Remediation plan](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_PREFLIGHT-RemPlan.md)

The operator requires committed effective-view assessment before the selected publisher opens a writer. That requires detached converter execution, equivalent evidence across providers, and mutation refusal before public buffers or transactions change. The Shared nonrepairing admission route is necessary because the existing ordinary path can recover an unopened participant’s working files. The installed recovery test exercised both routes. The authorization covers the upper migration stack and its qualification. The remediation changes six upper members and uses the existing lower storage, journal, query and validation interfaces. Each finding below has a correction at an existing upper-layer boundary. Phase 2 and later remain behind their planned gates. The target applies the alpha release policy. [Status](/E:/projects/limbo/gyldan-wz/dev-docs/IMPLEMENTATION_STATUS.md:167), [Shared admission](/E:/projects/limbo/gyldan-wz/gyldan-shared/include/gyldan/shared/native_open.h:467)

### Settled tuple

`gwz status`, `git rev-parse HEAD` and `gwz forall -- git rev-parse HEAD` matched the clean `main` tuple at entry and exit. The member revisions below match the root’s managed lock. [Managed lock](/E:/projects/limbo/gyldan-wz/gwz.conf/gwz.lock.yml)

| Member | Revision |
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

### Original Code findings

| Prior finding | Independent rerun and disposition |
| --- | --- |
| P2-1 — Shared buffer and cross-provider mutation | **Closed.** Installed Shared refused warm scalar and keyed builder mutations, including equal-value edits, plus begin, set, commit and rollback on a second endpoint from a Reference callback and resolver. The outside commit preserved the legitimate edit and builder contents. The facade buffer test and native scope control also passed. [Shared regression](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_bridge.py:151), [Facade regression](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/test_migration_runner.py:277) |
| P2-2 — Reference report truth conversion | **Closed.** The returned object’s `__bool__` attempted operations on a separate active endpoint. The guard refused both set and commit, cancellation counted one row, and the writer’s legitimate edit persisted when committed outside the callback. [Reference regression](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:423) |
| P2-3 — Preflight on an active publisher | **Closed.** Facade and provider tests refused prepare and check with an active publisher. Both direct providers exercised a publishing overlay across an independent parent commit. They preserved the original idle pin when assessment resumed. Independent fixed and read-only controls passed. [Engine regression](/E:/projects/limbo/gyldan-wz/gyldan-engine/tests/migration_test.cpp:449), [Reference regressions](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:358), [Facade regression](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/test_migration_runner.py:437) |
| P2-4 — Canonical evidence for copying and retained COW | **Original cases closed.** The two separately executed aligned fixtures matched actual read-set and assessment hashes for default-only addition, compatible scalar and keyed copies, rebound keys, retained-invalid values and a retained COW participant. Reference asserted both scan hashes, and the native assessment hash covered both scans. The distinct reference-traversal defect is R2 P2-2 below. [Engine fixture](/E:/projects/limbo/gyldan-wz/gyldan-engine/tests/migration_test.cpp:583), [Reference fixture](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:134) |
| P2-5 — Invalid temporary assignment | **Original cases closed.** Both providers rejected the initial invalid write before the following instruction. After a caught refusal they exposed the original detached value, accepted a valid replacement, and left the live value intact. The native regression passed both policies and the retained-invalid control passed. A fresh same-fault error still loses provenance, as R2 P2-3 shows. [Engine regression](/E:/projects/limbo/gyldan-wz/gyldan-engine/tests/migration_test.cpp:504), [Reference regression](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:449) |
| P2-6 — Cached module certified under replacement file digest | **Original direct-module case closed.** The built-in resolver refused a previously loaded, unverified module after replacement. The verified unchanged source and stale-bytecode controls passed, as did replacement during verification/execution. R2 P2-1 shows a separate import form that still executes uncertified code. [Runner regressions](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/test_migration_runner.py:356) |
| P2-7 — Copied target bypasses declared input dependencies | **Closed.** In direct installed Shared and Reference probes, copied scalar reads and full copied key-set reads both refused `migration_dependency_missing`. After explicit target assignments, both allowed the newly owned scalar and keyed values, and the live record stayed unchanged. [Reference regression](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:489), [Native input check](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:790) |

## Blocking findings

### R2 P2-1 — Built-in runner certifies an unverified package child

**Bounded attestation defect.** The manifest must identify the additional artifacts used by a converter. The verified finder applies only to declared full module names. For `from package import child`, the verified import names the declared package, but CPython can load the child through its ordinary path. `_verify_imported()` checks the child only if the child already appears in the verified dict. [Runtime contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:693), [Import verification](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:162), [Finder](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:316)

I declared only a temporary package with an empty `__init__.py`. A real `PythonMigrationRunner` converter did `from package import child` and assigned `child.VALUE` to `new.minutes`. I ran once with `child.py` containing `VALUE = 7`, cleared both cached modules to model a fresh load and ran with `VALUE = 88`. Both runs succeeded and emitted byte-identical manifests. The converted values differed. An assessment can therefore certify a runtime identity that omits an executable dependency reached through normal import syntax.

Require an attested fully qualified child before allowing that package import to resolve, or refuse the form when the built-in resolver cannot establish the child’s provenance. A regression should cover the undeclared child, a declared unchanged child, and a declared child replaced on disk or supplied through a stale package attribute. A regular attribute imported from the verified package should still work.

### R2 P2-2 — Reference navigation produces different canonical observations

**Bounded evidence defect.** `old.reference(uuid)` adds referenced record existence in both providers. Reference immediately records the referenced schema. Engine records that schema later when the returned reader’s schema or property definitions are requested. The frozen evidence contract requires byte-identical canonical digests for equivalent assessment operations. [Native reference reader](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1137), [Reference navigation](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:612), [Canonical evidence](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:271)

In each installed provider I used one prepared trial for a converter on `ReviewItem`, with a visible record of unrelated concept `ReviewOther`. I checked the same preparation twice, holding the provider’s IDs, graph, manifest and prepared step constant. The first run called `old.reference(other_uuid)` and discarded the reader. The second also accessed `reader.schema.digest`. Both runs were eligible. Shared’s read-set digest changed. Reference’s was identical on both runs. Comparing the change within each provider isolates the extra evidence without assuming random UUIDs align across installations.

Align when schema evidence is recorded for reference traversal, including the equivalent target reader path. Add matched-identity provider fixtures for reference acquisition alone and acquisition followed by schema access. Assert the exact read rows and the resulting read-set, scan and assessment digests.

### R2 P2-3 — Native failure attribution follows a matching reason from a caught exception

**Bounded exception-provenance defect.** The report must identify the failing record, property and key when an assignment error escapes. `Trial::assign()` keeps the last refusal, and `assess_record()` treats any later error with the same enum reason as that refusal. Reference ties the context to the specific escaped `_AssignmentError` or its cause. [Native assignment](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:880), [Native report mapping](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1243), [Reference report mapping](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:820)

I ran a raw converter on both installed providers. The converter assigned `-1` to `quantity` under `value >= 0`, caught the `validator_failed` exception and raised a fresh `NotAcceptable("validator_failed", "independent subsequent validation error") from None`. Both refused assessment. Shared falsely attributed the fresh error to `quantity` with scalar key `QueryKey(None)`. Reference reported the same named failure without a property or key. Uncaught initial refusal and caught refusal followed by a valid write behaved correctly on both.

Carry assignment context on the escaped error through the native bridge, using its identity or typed cause. Add the fresh same-reason exception to the existing test matrix alongside uncaught assignment, caught-then-corrected assignment, and caught assignment followed by a different failure reason.

### R2 P2-4 — Native runtime check misclassifies changed dependency evidence

**Bounded named-refusal defect.** The runtime contract distinguishes a changed interpreter/runner identity from changed dependency attestation. Engine compares manifest text and maps every difference to `migration_runtime_mismatch`. Reference compares the runner, implementation, Python version and cache tag before choosing the reason. The native precheck also prevents the built-in Python runner from applying its own classification in `invoke()`. [Engine precheck](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1209), [Reference precheck](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:775), [Python identity check](/E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:440), [Named error contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:1058)

I prepared a scripted proposal, changed only the custom runner’s `environment_digest`, then checked the same preparation. Both installed providers returned an unreadable, ineligible row. Shared reported `migration_runtime_mismatch` and Reference reported `migration_dependency_changed`. This sends operators to different remedies for the same refused environment.

Use the canonical manifest identity fields for native reason selection, with a consistent refusal for a malformed supplied manifest. Test an unchanged manifest, an environment-only or module-only change, and an interpreter identity change through both providers. Assert the row reason, completeness and refusal to invoke the converter.

## Verification commands

I ran these commands from the workspace root in Git Bash with existing build and installed environments. The focused Python run passed **36 tests**. The installed Shared suite passed **13 tests with one platform skip**, including the actual field split, default-only addition, overlay validation under both policies, unopened-overlay recovery refusal, callback lifetime, fixed history, reopen and rollback. Engine Release passed **7/7**, including replay and the installed-package consumer. Shared Release passed **2/2**, Memory Release **2/2**, and Core Debug **4/4**. I also compared the installed Python migration modules used in the ad hoc probes with their current source files using `cmp`. [Recorded build and fixture setup](/E:/projects/limbo/gyldan-wz/dev-docs/IMPLEMENTATION_STATUS.md:83)

```bash
gwz status
git rev-parse HEAD
gwz forall -- git rev-parse HEAD
git diff --exit-code 038f0e9 HEAD -- dev-docs/MIGRATION_CONTRACT.md dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md
git diff e71f5d0f HEAD -- gwz.conf/gwz.lock.yml

export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)" \
  gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider \
  gyldan-test-py/tests/test_migration_preflight.py \
  gyldan-core-py/tests/test_migration_identity.py \
  gyldan-python/tests/test_migration_runner.py

suite_root=gyldan-shared-py/build/native
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py \
  gyldan-shared-py/tests/test_history_binding.py \
  gyldan-shared-py/tests/test_core_provider.py::test_persistent_reopen_fixed_history_and_rollback \
  gyldan-shared-py/tests/test_core_provider.py::test_property_validator_enforces_writes_and_persists_on_reopen

cmake_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure \
  -R "^engine[.](migration|database|replay|transaction|model_view)$|^Engine[.]SourceRules$|^Consumer[.]package$"
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-shared/build/release-Windows -C Release --output-on-failure \
  -R "^shared[.]native_open$|^SourceRules$"
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-memory/build/release-Windows -C Release --output-on-failure \
  -R "^memory[.]database$|Memory[.]SourceRules"
"${cmake_path%/*}/ctest.exe" --test-dir gyldan-core/build/r1-011-Windows -C Debug --output-on-failure \
  -R "^(MigrationEncoding|MigrationCallbacks)[.]|SourceRules"
```

The additional reproductions ran as inline scripts with `"$suite_root/migration-preflight-env/Scripts/python.exe" -` and the same environment. The package test used the existing Python runner test pair helper and a temporary package under the ignored native build directory. The provider probes used `MemoryCatalog` and the installed Shared `Catalog` seeded by the existing native fixture. They compared rows and hashes on the same prepared object for each variation. I made no tracked changes and performed no rebuild. [Python helper](/E:/projects/limbo/gyldan-wz/gyldan-python/tests/test_migration_runner.py), [Shared fixture](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/conftest.py:62)

Phase 1 remains at its acceptance gate. The four required corrections are localized to existing preflight code in Python, Test Py, Engine and the Shared Python error bridge.
