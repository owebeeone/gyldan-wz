# Migration preflight State review, second remediation

**Verdict — NO-GO for Phase 1 on `main` for alpha.** Both prior State findings closed. One new bounded P2 remains. Shared and Reference disagree on the selector reported for an escaping assignment to an existing target field outside the proposal’s declared outputs. Both providers block the proposal and preserve committed state.

This fresh peer-blind review covers read-only preparation and detached assessment. No public writer or later migration phase is eligible for acceptance at this gate.

## Settled tuple

Reviewed workspace `fd7065e697520d02eb79c141e08fd10ab6dc79c0`, managed lock blob `7cb63fa59dc5cf1595014dc553842995a03e30e4`. Compared with first correction `d7bde6b3563b5418884335d68ddc9e3e33fec8ab` and lock `a04f8182085ca5a6e1f54f6f56a50ea1050860f4`, and original Phase 1 candidate `e71f5d0f8f21898fc13f0cfacb76462b7742f205` and lock `6803814796c6f31dcb04d2fe078cbdd15da3bd40`. The accepted Phase 0 contract at `038f0e912296a95e67aa35cdda79d87ed8306e7a` is identical to the contract in the reviewed tree. GWZ showed a clean workspace on `main` at entry and exit. Scratch files were ignored. [Contract](MIGRATION_CONTRACT.md), [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md), [status](IMPLEMENTATION_STATUS.md), [second remediation](MIGRATION_PREFLIGHT-RemPlan-2.md), [prior State review](MIGRATION_PREFLIGHT-ReviewState-2.md).

| Member | Commit |
| --- | --- |
| `gyldan` | `572a862a408fecc6d9dc3f708e0c76089a5c5eef` |
| `gyldan-base` | `53c9dcec981e170aa08dbd3b53dd3b5beb290949` |
| `gyldan-bigint` | `24aa96ee1f7c7046dbdef35d377d179f554b3dc0` |
| `gyldan-bplus-tree` | `26985a9f43c3328cca7839af0489c274da923e63` |
| `gyldan-catalog` | `04816e6301950a99e658d45168c12d7d50e781e1` |
| `gyldan-core` | `518d138275678b871abd3fee15c4f2bfc3f91173` |
| `gyldan-core-py` | `eaa5984ee22d184bd600f6eed09e8b1a72aa8e16` |
| `gyldan-docs` | `d2600a35b092eb0a0453dcaa731738bdd30ed861` |
| `gyldan-engine` | `25948f0ce05cebb27673423fbdb0d54f7b3b0d08` |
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
| `gyldan-python` | `73ea9d22362f9b3e15628a505ead7be2d71c6003` |
| `gyldan-query` | `88161fc32c60a0a944f27cbdde1fef0d5344a919` |
| `gyldan-radix-map` | `20e5c2f3018ff41c6edf0ec8b463333126ffcdce` |
| `gyldan-shared` | `40ce48db4dcf23e6c058b2d4c2a8bf3b35f23d1f` |
| `gyldan-shared-py` | `daf2fb6b21b5c914efabf043aeb99eedad365903` |
| `gyldan-space-probe` | `e58448ba3a9be6b63ed7e794038c2dd8f7b43a7d` |
| `gyldan-store` | `45d14a610dafcb2480515f02e972f84be58a94b6` |
| `gyldan-test-py` | `edd8933ca95a97df5e7e4b9fb6a3bfd9fd6a823e` |
| `gyldan-testing` | `8269484e23f6838888372458a946cfa363d006d0` |
| `gyldan-validator` | `b4e743802bf00b95467a3dcaeafa888de242d85d` |

## Problem, necessity, and authorized scope

The operator requires preflight against committed, pinned views before the publishing writer opens. The contract permits reads and detached target editing inside callbacks and excludes reentrant Gyldan writes and recovery. The plan requires streamed reports to identify the affected definition, property and key when applicable. A healthy cold read and an exact refused-assignment selector are therefore acceptance requirements.

The observed writer and repair counterexample establishes the need for read-only committed inspection. Shared now uses that inspection to admit a reader for an ordinary callback read. Preparation uses a private snapshot through the same inspection and does not install an ordinary participant. A peer holding a writer did not prevent healthy cold callback admission, and the child’s journal and working-file bytes stayed identical throughout the callback. A late committed update remained visible through an ordinary peer while the earlier assessment retained its original Version. This demonstrates the supported route within the existing Shared and Engine boundaries. Core and the Python bridge carry assignment provenance through the existing runner call. Reference already has an assignment-error representation that can carry the remaining selector. The six members changed by the correction are authorized. The lower storage, query, validator and client repositories remain at their preceding revisions. No new prerequisite or earlier-alpha compatibility measure is required. [Contract](MIGRATION_CONTRACT.md), [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md), [Shared factory](../gyldan-shared/include/gyldan/shared/native_factory.h#L139), [Shared inspection](../gyldan-shared/include/gyldan/shared/native_open.h#L309).

The review applies the skill’s severities. P0 covers active corruption, data loss, credential exposure, or false composition. P1 covers a likely destructive or unrecoverable release blocker. P2 covers a concrete correctness, recovery, compatibility, parity, or diagnosability defect. P3 covers bounded robustness, coverage, maintainability, or documentation with a concrete consequence. The open issue is P2 because a reproduced provider difference removes applicable diagnostic data. Both providers refuse the operation, with no durable state damage.

## Prior finding closure

| Prior finding | Independent counterexample and controls | Disposition |
| --- | --- | --- |
| State R2 P2-1, healthy cold callback reads | Reran the original installed read-only callback reproduction. The previous `migration_scan_incomplete` failures were absent and ordinary access returned the same committed value. Extended the probe to all four combinations of read-only or writable peer and report or converter, with an independent child writer holding a pending value. Each callback saw the committed value and exact Version. Journal and working-file SHA-256 values matched before, during and after assessment. Later ordinary access worked in all cases and writable peers could transact normally. Native `shared.native_open` covered a missing working set during a cold callback and verified that no child entry was installed. | Closed. |
| State R2 P2-2, stale assignment attribution | Reran a caught `new.set("amount", -2)` followed by a fresh same-reason `NotAcceptable` with ordinary implicit exception context. Compared Reference with installed Shared for both validator policies and raw and stored runners. The fresh error had an empty property and no definition or key. The actual escaping failure retained `amount`, its definition and `QueryKey(None)`. A caught refusal left the original detached value visible and a later valid assignment passed. The committed value and Version stayed unchanged. The installed bridge suite also reran the original exception after a second caught rejection. | Closed for the original examples. The new finding concerns a different check in assignment admission. |

Earlier writer admission, cross-endpoint callback mutation, parked-callback close and pending-edit isolation were sampled through focused installed suites and the retained trusted-capture probe. A restored old working set with a newer durable journal tail was refused without byte changes. Ordinary writable admission then recovered the newer Version and value. Closing while the converter was parked released the pending descendant writer. The independent advance probe prepared child Version A, committed child Version B through another session, and then opened a cold peer inside the report callback. The callback saw B while the assessed child row retained A. Read-only reopen saw B and left file bytes unchanged. These checks qualify Phase 1 admission and pins on Windows.

## Open finding

### [R3 P2-1] Reference drops the selector for an escaping out-of-scope output assignment

**Invariant and location.** A report for a specific rejected target write must identify the applicable property, its definition and the typed key. Engine puts the output-allowlist check inside `Trial::assign`’s exception-provenance boundary. Reference `_Target._assignment` checks that allowlist before the `try` that constructs `_AssignmentError`, so `_Scan._invoke` receives only a general `NotAcceptable`. The same early exit omits the attempted name and key for an unknown property. [Engine target write](../gyldan-engine/include/gyldan/engine/migration.h#L874), [Engine report](../gyldan-engine/include/gyldan/engine/migration.h#L1284), [Reference target write](../gyldan-test-py/src/gyldan_testing/migrations.py#L636), [Reference report](../gyldan-test-py/src/gyldan_testing/migrations.py#L828).

**Reproduction and impact.** Define an existing `amount` scalar and an existing `alternate` scalar. Publish the fixture record with `amount=-5`. Prepare a proposal with `output_definitions` containing only `alternate`’s definition and use a raw runner that lets `new.set("amount", PropertyValue(2, PropertyType.NUMBER))` escape. The value satisfies the candidate validator. Under each retention policy, both providers produce one blocking `conversion_failed` row with reason `invalid_migration_result` and leave the committed record untouched. Shared provides `(property="amount", definition=<amount UUID>, key=QueryKey(None))`. Reference gives `(property="", definition=None, key=None)`. A caller trying to correct an output declaration cannot identify the actual field through the Reference report. `key=None` also loses the contract’s distinction between no applicable selector and a scalar assignment.

**Required correction and test.** Preserve assignment-specific context at the Reference output check and align applicable selector behavior across providers. Compare the complete row for a declared-out `set` to an existing scalar, and include a keyed or `remove` control through the same guard. Retain checks that a fresh independent `invalid_migration_result` has no selector, both policies block an actual forbidden write, and the detached candidate and committed record remain unchanged. Establish an equivalent policy for an attempted property name without a resolved definition.

**Classification:** Bounded report provenance at the existing Reference assignment boundary. No architectural change is required.

## Verification

Ran from `/e/projects/limbo/gyldan-wz` in Git Bash. The installed suite used the rebuilt `migration-preflight-corrected-env`. `cmp` confirmed that its Reference migration code, stored Python runner and Shared Python migration binding matched the reviewed source.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz forall -- git rev-parse HEAD
git rev-parse d7bde6b:gwz.conf/gwz.lock.yml e71f5d0:gwz.conf/gwz.lock.yml
git diff 038f0e9 HEAD -- dev-docs/MIGRATION_CONTRACT.md

suite_root=gyldan-shared-py/build/native
suite_env="$suite_root/migration-preflight-corrected-env"
suite_site="$suite_env/Lib/site-packages"
cmp gyldan-python/src/gyldan/migrations.py "$suite_site/gyldan/migrations.py"
cmp gyldan-test-py/src/gyldan_testing/migrations.py "$suite_site/gyldan_testing/migrations.py"
cmp gyldan-shared-py/src/gyldan_shared/_migration.py "$suite_site/gyldan_shared/_migration.py"
```

```bash
ctest_path="C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/ctest.exe"
"$ctest_path" --test-dir gyldan-shared/build/release-Windows -C Release \
  --output-on-failure -R "^shared[.]native_open$"
"$ctest_path" --test-dir gyldan-engine/build/release-Windows -C Release \
  --output-on-failure -R "^engine[.]migration$"
```

Native Shared and Engine each passed their selected target.

```bash
unset PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$suite_root/Debug/shared_py_fixture.exe")"
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"

"$suite_env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  --basetemp "$suite_root/preflight-state-r3-verify" \
  gyldan-shared-py/tests/test_migration_preflight_integration.py \
  gyldan-shared-py/tests/test_migration_bridge.py \
  gyldan-shared-py/tests/test_session_lifetime.py
"$suite_env/Scripts/python.exe" -m pytest -xq -p no:cacheprovider \
  --basetemp "$suite_root/preflight-state-r3-reopen" \
  gyldan-shared-py/tests/test_core_provider.py::test_persistent_reopen_fixed_history_and_rollback \
  gyldan-shared-py/tests/test_core_provider.py::test_property_validator_enforces_writes_and_persists_on_reopen

"$suite_env/Scripts/python.exe" "$suite_root/preflight-state-r2-healthy-child.py"
"$suite_env/Scripts/python.exe" "$suite_root/preflight-state-r2-trusted-capture.py"
"$suite_env/Scripts/python.exe" -u "$suite_root/preflight-state-r3-closure.py"
"$suite_env/Scripts/python.exe" -u "$suite_root/preflight-state-r3-pin-advance.py"
```

The installed focused suite passed 16 tests with 1 skip and the two reopen and rollback selections passed. The scratch probes closed both original State counterexamples and reproduced R3 P2-1 under both validator policies. Phase 1 remains blocked pending correction and independent closure of that finding.
