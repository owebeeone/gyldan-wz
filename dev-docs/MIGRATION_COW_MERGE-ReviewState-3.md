# Phase 5 COW chains and direct-parent migration merge — State-axis re-review 3

**Review object** — `main`, GyldanDB alpha, root `948bacc27029789b8211fe345ba3a99553ef05be`, lock Git blob `6a9a48ed80ecc78e8fa255430b3e8fe27c192144`, lock SHA-256 `ae279a00773afd57f2b50edf51943b8bce02326f2656e37539f698fd7a9318c5`.

**Baseline** — Root `a8f8f02e5c69d7fbc284b758c7aed59a602ffc35`. Engine `9d4714d5256da1babbcaec026d52058832bbc204` → `5fe303c84f01839328d90dc72ebe8705488189ae`, Reference `4bd83aba866065119750525632e5fe140dc93be8` → `5f904e3b7d36f3cafd2086dd579a796b813290b7`, Shared Py `7ab2054a33733b480c51088dbf107af254b9ca13` → `c7b475add2edd401d8fb3ccadbf563d7b017c0a3`. Core `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c`, Shared `3367e17b5da8ffb41e3706227a3860248f2d29e4`, Core Py `e74f51ef70544af82f2adde4466e82d8d30f7254` and Python `837818a18845235531629ef524023a61ace6fd69` retain the previous tuple.

**Date** — 2026-11-25, Australia/Sydney.

**Axis** — Independent, peer-blind State and Recovery. Inspection and tests were read-only apart from isolated test state and the ignored report archive.

**Verdict: GO** — State P2-5 closes on the second bounded remediation. No P0–P2 findings remain on this axis within the approved scope.

## Prior-finding closure table

| ID | Disposition | Independent closure | Status |
| --- | --- | --- | --- |
| State P2-5 | A selected admissible stored tombstone can supply a strict map with no effective keys. Require every remaining effective key and any applicable scalar. An invented key alone supplies no input. | I re-ran the original in-memory COW setup, with `parts["only"]=50`, a committed removal of that last key, and the exact receiving `total=sum(parts)` transition. Fresh catalogs passed named selection and merge-all. The invented key refused with no version change and no receiver attachment. The genuine deletion committed `total=0` and a converted receiving receipt in one parent change. The child kept its version. Reference reopen kept the same record, concept, output and receipt, with no new runner calls. Focused Reference and installed Shared witnesses cover additional incomplete-input and recovery cases below. | Closed |

The earlier State P2-1 through P2-4 closures remain in force. The earlier focused COW and migration merge cases, ordinary merge cases, and expanded Reference remediation file passed on this tuple.

## Changed-range analysis

Engine `migration_merge.h` makes empty keyed selections depend on a genuine source slot and selects the receiving subject from the prospective schema while resolving authority using the committed receiver. Reference `_migration_merge.py` recognizes an admissible keyed tombstone, retains mixed scalar coverage, resolves a prospective derived concept from its exact inherited committed head and refuses mapping when the old exact graph lacks that concept. New Shared Py changes are witnesses. The whole change fits the two remediation dispositions. Existing journal operation grammar, receipt fields, public entry points and source ownership remain in use. I found no new architectural root cause.

## 0. Evidence base

- At entry and exit, `gwz status`, `git status --porcelain=v1 --branch`, `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, `sha256sum gwz.conf/gwz.lock.yml` and `gwz forall -- git rev-parse HEAD` identified the same exact clean tuple. I applied `AGENTS.md`, `AGENTS_GWZ.md`, and the review-loop skill and canonical template. I used the Phase 5 plan and contract §7.3/G8, `MIGRATION_COW_MERGE-RemPlan-2.md`, and the previously filed State reports.
- I inspected the settled diff and results in Engine `migration_merge.h`, Reference `_migration_merge.py`, `test_reference_migration_merge_review.py` and Shared Py `test_migration_merge_integration.py`.

Commands ran in Git Bash from the workspace root.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_merge_review.py
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py -k "merge or cow_publishes_and_materializes"
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference.py gyldan-test-py/tests/test_layers.py gyldan-test-py/tests/test_conformance.py -k merge
```

Reference passed 26 remediation cases in 17.23 seconds, nine earlier COW and migration merge cases in 9.06 seconds, and eight ordinary merge cases in 0.31 seconds. With the same environment and `"$source_python" -`, I re-ran the exact setup from the prior State report twice, once per merge entry point. I changed the witness assertions to require the successful receiving outcome, no source advancement, atomic refusal of an invented key, and exact reopen.

```bash
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-cow-merge-r2-verified"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
export PYTHONPATH="$(cygpath -aw "$stage")"
cmp gyldan-test-py/src/gyldan_testing/_migration_merge.py "$stage/gyldan_testing/_migration_merge.py"
sha256sum "$stage/shared_py_fixture.exe" "$stage"/gyldan_shared/*.pyd
"$suite_root/migration-preflight-env/Scripts/python.exe" -m pytest -q --tb=short --showlocals -p no:cacheprovider gyldan-shared-py/tests/test_migration_merge_integration.py::test_merge_maps_last_key_tombstones_and_requires_the_remaining_map_entries
```

The source comparison matched. The fixture SHA-256 was `e529d9030b4fbab8953bbfd6acf46e74cf742353d68250d2661742ba132ab853`, and the extension SHA-256 was `4374965da3a7afd38d901767452755ee9b0756b460caf27dc64def13f1a51944`. The installed case passed 1/1 in 201.02 seconds. Read-only reopen recovered named and all-fields `total=0` as well as `total=7` for a formerly incomplete selection, with exact receipts and unchanged child versions. The map witness qualifies reopen. The earlier installed same-edge witness qualified forced root replay without a configured converter on the preceding tuple.

## Problem, requirement provenance, and scope

CORE-103 and the approved plan require a genuine selected removal to carry its mapped target meaning. In the originating repro the absent effective key set described an empty strict map. Its selected tombstone was the evidence that the declared field was in scope. The old Reference scalar-only fallback excluded that valid state, and Engine previously admitted an invented input name in the corresponding empty-key coverage check. The operator authorized correcting both selection semantics and prospective derived-class/record merge. The remedy is local to the existing planners and provider witnesses. It preserves exact receiving authority, detached source conversion, direct-parent publication, immutable COW ancestry and record-local scope. It needs neither a compatibility reader nor a new API, journal format, dependency or authority transfer.

## 2. Invariant analysis

- **Empty strict-map input is evidence-based.** Reference restricts tombstone recognition to the selected record and definition, authenticates origin and absence, and checks key shape. Engine separates selected applicable keys from effective keys and checks storage origin when a keyed intent would otherwise describe an empty input. The invented-key refusals leave the parent version and receipt absence intact. The same check cannot excuse an omitted key from a populated map. The Reference mixed-field test preserves the applicable scalar requirement.
- **Publication remains receiver-owned and atomic.** Both direct entry points kept the COW child's versions and tombstones. A refusal leaves the receiving state unchanged. Each accepted named, full or completed-input merge publishes one numbered parent change. Receipts describe the receiver's authority, and committed values and receipt identities remain readable after reopen without an evaluation.
- **Prospective schema keeps committed authority.** The correction reads inherited subjects through the prospective receiving concept graph, then resolves the path in the receiver's existing exact migration records. Already-current values from the newly admitted derived record use a receiving created receipt. An older record requiring an edge whose exact source graph lacks its class refuses for missing dependency. The Reference suite exercised the positive and atomic refusal paths. The broader durable merge machinery remains identical in this range.

## 3. Risks and next action

The State gate supports Phase 5 acceptance on this tuple subject to the independent Code verdict. The record-local contract covers the reviewed behavior. Other traversal modes and later release qualification remain outside this gate.
