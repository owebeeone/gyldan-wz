# Phase 2 State re-review — NO-GO

Target branch **main**, release level **GyldanDB alpha**. The direct old-reference witness from State P2-3 passes on both providers. Three fresh failures remain. Both providers can inherit the wrong result when an ancestor's converter read an overlay-owned value through a target reference or an earlier detached producer. Shared also opens a writer for an unchanged effective key set.

## Settled candidate

| Revision | Workspace root | Lock blob |
| --- | --- | --- |
| Reviewed | `8944cd187a81615129abc779b6666be56f86dee8` | `2cb3455bb349eb138e0de909f3f161625946c25c` |
| Previous Phase 2 review | `ce5c7efd7183e25481dc2967e2b6aaf6c0dd5469` | `2a5d8866ff58f16e0d625c29cd7360f980de673f` |
| Accepted Phase 1 ledger | `5c0dde245d3844b0a6bc29c92c102d77bb83b063` | `aeeb01ebd42e6cfaa0d13d8096f01c26b222de9b` |

All 31 materialized member heads match the lock. GWZ reports clean `main`. The complete Phase 2 candidate changes the six members below. The latest remediation touches Engine, Shared Python, and Test Python.

| Member | Reviewed commit |
| --- | --- |
| Core | `70db1d9112ba946407091efee45b54d0d541de14` |
| Core Python | `ed7800d0dced0cc1051f81c10f5515515a17c506` |
| Engine | `e9662e116cfe47731e795547075e822ddc8de66f` |
| Python | `f6d17c16ea0f5a56cb58bc609d1ae23d4250938e` |
| Shared Python | `e89221e1d3e64a7cb1eeb2224e9b02358b2e9256` |
| Test Python | `45c6371035b3d7ad6c86c621d7c1029b78189534` |

I used the frozen stage `gyldan-shared-py/build/native/migration-live-remediation-3-settled`. The fixture SHA-256 is `f1988c56f7f31fd2e3ca8273200f85a2eadfb68838201c66a3a3aba5677aa60e`. The Shared native extension SHA-256 is `2ee2e547c0519efa8b45e61b32cf2d947cab0ea333f143ddcec646c5c8bbb45b`. Both staged Reference source files affecting evidence eligibility matched the member sources byte for byte. Test data and reports went under ignored `.gwz/liver4-state`. I did not access current peer findings.

## Problem, necessity and authorized scope

The user requires exact old and new definitions, effective overlay inputs, and ordinary overlay ownership inside the caller's transaction. An overlay can use an ancestor's applied epoch where the receiving layer has no local old-epoch state that affects the invocation. When its relevant local inputs differ, the overlay must be able to convert with its own inputs. Completed local writes and their receipt must recover together without Python. The plan also requires independently committed arbitrarily long chains, including a detached result supplied to its later step and normal provider visibility for untouched fields.

Ordinary database and keyed-store calls and the existing Shared fixture give executable probes for these requirements. The passed cases demonstrate rollback, ordinary local writes, read-only reopen and child working rebuild through the current journal. The superseded receipt bug and the newly demonstrated failures justify checking precise invocation dependencies. The probes give no evidence that a lower storage dependency, new transaction service, cross-handle commit, or durable intermediate application record is required.

The current member changes are within the authorized live-conversion implementation and qualification boundary. Lower storage, provider stores, Journal, Query, Validator, and application repositories are reference dependencies in this gate. The existing test fixture publishes exact stored edges on test databases. Guarded public publication, bulk conversion and COW local conversion and merge follow this gate. No compatibility with earlier alpha revisions applies. [Contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:780) · [Plan](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:812)

## Original closure matrix

I acted as the replacement State reviewer. The direct open witness was copied unchanged from the original review and rerun independently. The later findings below exercise different predicates.

| Finding | Closure evidence | Disposition |
| --- | --- | --- |
| State P2-3 | The original Shared and Reference witness independently produced child 70, rolled it back, committed root 2, then produced child 70 again. The tracked Shared case checked that rollback removed the keyed entry, retry allocated a fresh receipt, and the child committed its exact owner, record, path, and source digest while leaving the root Version and receipt intact. An unchanged child and an otherwise unchanged child with a target-epoch dependency edit both inherited 2 with no local record conversion or receipt. The committed child 70 and exact receipt survived clearing its runner, read-only reopen, and displacement and rebuild of the child's working files. The Reference controls cover unchanged state, target-epoch-only edits, late-born overlays, typed slots, key sets, schema and existence. | Original witness closed on both providers |
| State P0-2 | The earlier State report closed native late derived-record capture and durable reopen. The original Reference nested-birth cases passed on the new stage. The exact captured two-edge Shared overlap is recorded below. | Previously closed |
| State P2-2 | Reference receipt-store witness passed for ordinary keyed lookup of converted and created receipts across staging, commit, rollback and reopen. The new Shared P2-3 test also checked the keyed entry and receipt identity through recovery. | Previously closed, overlap passed |
| State P0-1 | The original Reference target-epoch edit witness passed. The Shared mutable-host control rolled back 20, committed 35 in the child, then recovered 35 and its receipt after the root wrote and removed 99. The child's untouched title inherited the parent update. | Previously closed, overlap passed |
| State P2-1 | The original Reference attestation witness passed with the same idle and caller-attempt checks. The latest cleanup leaves writer admission separate from the new evidence predicates. | Previously closed, Reference overlap passed |

The two-edge Shared overlap exercises one edge for a proven ancestor prefix followed by a local B-era edit, plus both edges for a fully old record. It checks exact paths, rollback, a fresh receipt on retry, the fixed B-era value, and forced child rebuild. The delayed Shared cursor checks reuse of an accepted proper prefix, an unchanged peer value, a single producer invocation, and removal of rolled-back receipts. The passing Reference selection includes captured prefix and intervening edit controls. [Shared overlap cases](/E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_live_binding.py:754) · [Reference controls](/E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_live_migration.py:445)

## Findings

### State P2-4 — A dependent receipt loses the earlier detached producer's causal input

**Reproduction.** Commit two independent schema edges, A→B and B→C. Two records share the affected concept. Before A→B, the child changes its peer record from 185 to 245 old seconds. The first edge computes minutes. The second edge for the primary record reads `old.reference(peer).get(minutes)` and combines those minutes with the primary record's remainder of 5. The child produces 245 and rolls back. The root produces and commits 185. The child then returns 185. Shared and Reference fail the final 245 assertion. The unchanged Reference child correctly inherits 185 and stays idle.

The Reference witness inspects both committed root receipts. The primary receipt records the peer minutes read under B→C and has no peer seconds observation. The peer receipt records its own seconds read under A→B. The primary receipt inherits despite the peer's A-epoch source differing locally. No local primary slots existed before cutover. [Shared witness](/E:/projects/limbo/gyldan-wz/.gwz/liver4-state/test_transitive_receipt_native.py:10) · [Reference witness and receipt inspection](/E:/projects/limbo/gyldan-wz/.gwz/liver4-state/test_transitive_receipt_reference.py:7)

**Root cause and invariant.** The live evaluator knows a peer was resolved at an earlier epoch. The conversion's dependency data is used in memory to form the attachment batch. The durable primary receipt contains the invoking B→C read and its opaque digest. Eligibility checks the physical peer minutes selector at the B→C cutover and never consults the A→B producer that supplied the value. The producing-step origin participates in the digest preimage, while the receipt row's exposed step identifies the invocation. A direct property check therefore cannot prove identity of a peer's detached input. A successful conversion's dependence on actual reads applies through a detached intermediate result. [Engine dependency projection](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_read.h:287) · [Receipt construction](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1645) · [Native eligibility](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_resolution.h:173) · [Reference eligibility](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_live.py:365) · [Contract](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:903)

**Required correction and regression.** Make the eligibility check follow the exact earlier producer and its relevant input closure for each observed projected dependency. Use committed or accepted exact producer evidence as applicable. Require the overlay with the pre-A edit to stage 245 after root commit, roll it back, then commit it and recover it without Python. Preserve unchanged inheritance and a control whose only dependency edit is in the target epoch. Cover an independently migrated dependency and an earlier prefix whose outputs are dropped in the dependency's terminal step.

**Classification.** Architectural gap in the causal evidence passed from detached evaluation to receipt eligibility. The existing per-unit journal and ordinary output writes remain suitable. This witness exposes a peer receipt that could be traversed with a proven exact association. It does not establish that a new storage format is necessary. For the general case, the current flat read row does not identify which earlier projection and producer supplied its hashed value. The design needs an exact producer association and a recovery rule, whether represented directly or derived from existing exact receipts and sources. A selector-only check cannot distinguish physical input from detachment.

### State P2-5 — The eligibility filter ignores an observed retained field on a target reference

**Reproduction.** Substitute `new.reference(dependency)` for `old.reference(dependency)` in the original State P2-3 witness. The dependency's title is compatible across the split, and its child override exists before cutover. The child's first run reads the overlay title and returns 70. Rollback discards that output. The root reads its title, commits 2, and the child now returns 2. Shared and Reference independently reproduce the wrong final value. The problem requires just one edge and a physically owned old slot. [Shared witness](/E:/projects/limbo/gyldan-wz/.gwz/liver4-state/test_target_receipt_native.py:11) · [Reference witness](/E:/projects/limbo/gyldan-wz/.gwz/liver4-state/test_target_receipt_reference.py:6)

**Root cause and invariant.** The Native filter skips every non-source row. Reference deletes target rows before typed comparison. A target reference can read a retained physical value that carries a receiver's pre-cutover old-epoch override. The target-side label identifies the read API, while the captured field is still old-layer material carried into the target. The contract includes target reference reads in the batch and makes assigned outputs depend on the invocation's whole read set. Dropping the row makes the authoritative old local override irrelevant to inheritance. [Native filter](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_resolution.h:173) · [Reference filter](/E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_metadata.py:575) · [Contract reference reads](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:613)

**Required correction and regression.** Check target observations of retained physical values when an exact receiving-layer cutover exposes a local old-epoch difference. Keep ordinary inheritance for unchanged observations and for a dependency edited only in the target epoch. Qualify local 70 and its receipt through rollback, commit and replay. **Classification** is a bounded observation-selection defect for the direct retained-field case, independent of the detached producer in State P2-4.

### State P2-6 — An absent-key tombstone prevents inheritance of the same key evidence

**Reproduction.** Give the root dependency map `labels` the single key `kept`. An overlay adds and then removes `temporary` in two ordinary commits before cutover. The converter only asks for the full `keys("labels")` set, which contains the same inherited `kept` key in both captures. Convert the primary in the root and commit. Reading it in the child unnecessarily invokes the converter and opens a local transaction. The expected ordinary inheritance requires zero child invocations or child writes. [Shared witness](/E:/projects/limbo/gyldan-wz/.gwz/liver4-state/test_key_receipt_native.py:10)

**Root cause and invariant.** Native uses `has_own_slots` to reject a `keys` observation. That check includes any local slot or tombstone. The canonical `keys` evidence includes only effective returned keys and their origins. Both captures return the same one inherited key. The absent temporary key has no entry in either read. A converter that reruns can change an accepted result or pin it to the child even though its observed inputs are unchanged. [Eligibility check](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration_resolution.h:195) · [Effective key evidence](/E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:911) · [Read preimage](/E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:306)

**Required correction and regression.** Compare the typed effective key and origin evidence at the exact cutover. Keep the case idle across reopen, and retain the existing control whose tombstone masks an actually observed inherited key. **Classification** is a bounded native observation predicate defect. The canonical observation and storage APIs already provide the necessary boundary.

## Exact commands and results

Commands ran from the Windows workspace root in Git Bash. The first native setup only set `TEMP` and `TMP`. Python preferred the inherited `TMPDIR`, while the fixture validated the C++ temporary directory. It refused those fixture paths before testing migration. The commands below align all three variables to the unique scratch directory. The final claims use the corrected setup. An initial transitive probe incorrectly used a split-only runner helper for the combine peer, and an initial key probe compared a tuple with a list. The versions cited above correct those probe errors and fail on the stated state assertions.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml HEAD^ HEAD^:gwz.conf/gwz.lock.yml
git diff HEAD^ HEAD -- gwz.conf/gwz.lock.yml
git diff 5c0dde245d3844b0a6bc29c92c102d77bb83b063..HEAD -- gwz.conf/gwz.lock.yml
git diff --check HEAD^ HEAD
for repo in gyldan-engine gyldan-test-py gyldan-shared-py; do
  git -C "$repo" diff --check HEAD^ HEAD
done

mkdir -p .gwz/liver4-state
git check-ignore .gwz/liver4-state
scratch=.gwz/liver4-state
gwz forall -- git rev-parse HEAD > "$scratch/member-heads.txt" 2>&1
awk '/^=== / {name=$2; next} /^[a-f0-9]+$/ {print name, $0}' "$scratch/member-heads.txt" | sort > "$scratch/member-heads.sorted"
awk '/^[[:space:]]+path: gyldan/ {name=$2; next} /^[[:space:]]+commit: / {if (name) print name, $2; name=""}' gwz.conf/gwz.lock.yml | sort > "$scratch/member-lock.sorted"
diff -u "$scratch/member-heads.sorted" "$scratch/member-lock.sorted"
cp .gwz/liver3-state/test_inherited_read_evidence{,_reference}.py "$scratch/"
cp .gwz/liver3-state/test_{host_replay,nested_birth_reference,reference_receipt_store,attest_reference,original_reference}.py "$scratch/"

export PYTHONDONTWRITEBYTECODE=1
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-live-remediation-3-settled"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
native_python="$suite_root/migration-preflight-env/Scripts/python.exe"
reference_python="$suite_root/round5-test-env/Scripts/python.exe"
live_tests=gyldan-shared-py/tests/test_migration_live_binding.py
export TMPDIR="$(cygpath -aw "$scratch")" TMP="$(cygpath -aw "$scratch")" TEMP="$(cygpath -aw "$scratch")"
sha256sum "$stage/shared_py_fixture.exe" $(find "$stage" -name '*.pyd')
cmp gyldan-test-py/src/gyldan_testing/_migration_live.py "$stage/gyldan_testing/_migration_live.py"
cmp gyldan-test-py/src/gyldan_testing/_migration_metadata.py "$stage/gyldan_testing/_migration_metadata.py"

export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-native-origin-retry" \
  "$scratch/test_inherited_read_evidence.py" "$scratch/test_host_replay.py" > "$scratch/native-ownership-retry.log" 2>&1
# 2 passed in 136.66s

export PYTHONPATH="$(cygpath -aw "$stage")"
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-native-closure-retry" \
  "$live_tests::test_native_ancestor_receipt_requires_unchanged_earlier_reference_input" \
  "$live_tests::test_native_nested_overlay_composes_a_two_edge_path_after_local_edit" \
  "$live_tests::test_native_delayed_cursor_reuses_accepted_intermediate_output" > "$scratch/native-closure-retry.log" 2>&1
# 3 passed in 380.48s

export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-shared-py/tests)"
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-native-transitive-retry" \
  "$scratch/test_transitive_receipt_native.py" > "$scratch/native-transitive-retry.log" 2>&1
# 1 failed in 112.55s (P2-4, child 185)
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-native-target" \
  "$scratch/test_target_receipt_native.py" > "$scratch/native-target.log" 2>&1
# 1 failed in 75.90s (P2-5, child 2)
"$native_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-native-keys-retry" \
  "$scratch/test_key_receipt_native.py" > "$scratch/native-keys-retry.log" 2>&1
# 1 failed in 41.09s (P2-6, child runner invoked)

export PYTHONPATH="$(cygpath -aw "$stage");$(cygpath -aw gyldan-test-py/tests)"
"$reference_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-reference" \
  "$scratch/test_inherited_read_evidence_reference.py" gyldan-test-py/tests/test_live_migration.py \
  gyldan-test-py/tests/test_migration_preflight.py gyldan-python/tests/test_live_migration_objects.py > "$scratch/reference.log" 2>&1
# 78 passed in 22.18s
"$reference_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-reference-prior" \
  "$scratch/test_nested_birth_reference.py" "$scratch/test_reference_receipt_store.py" \
  "$scratch/test_attest_reference.py" "$scratch/test_original_reference.py" > "$scratch/reference-prior.log" 2>&1
# 6 passed in 2.63s
"$reference_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-reference-transitive-proven" \
  "$scratch/test_transitive_receipt_reference.py" > "$scratch/reference-transitive-proven.log" 2>&1
# 1 failed in 0.73s (P2-4, child 185)
"$reference_python" -m pytest -q -p no:cacheprovider --tb=short --basetemp "$scratch/pytest-reference-target" \
  "$scratch/test_target_receipt_reference.py" > "$scratch/reference-target.log" 2>&1
# 1 failed in 0.61s (P2-5, child 2)

gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml HEAD^ HEAD^:gwz.conf/gwz.lock.yml
sha256sum "$stage/shared_py_fixture.exe" $(find "$stage" -name '*.pyd')
```
