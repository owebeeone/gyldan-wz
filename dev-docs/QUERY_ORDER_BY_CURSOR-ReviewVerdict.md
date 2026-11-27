# Ordinary Order By implementation review verdict

28 November 2026. Target `main` for GyldanDB alpha.

**Accepted at `39d165969c70068e96aa7b1a0750fedb8eb9a1e4` after both the
[Code and Python Surface review](QUERY_ORDER_BY_CURSOR-ReviewCode-2.md) and
the [State review](QUERY_ORDER_BY_CURSOR-ReviewState-2.md) reported GO.**
This accepts ordinary `order_by` queries through the Reference and Native
Shared providers, their typed Core request, and the Python object API.
It covers G2 and the ordinary ordering portion of G1 in the
[implementation plan](QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md).

The sealed Git commit records all 13 baseline revisions in `TUPLE.json`
and all 22 changed product files and their SHA-256 digests in `FILES.json`.
The base workspace pin is `4463458fdcd4d9d2b3427098b349dd8e4a2a7225`.
The verified bundle is
`.gwz/review-snapshots/order-by-implementation-39d165969c70068e96aa7b1a0750fedb8eb9a1e4.bundle`.
For snapshot reconstruction use the product files from the manifest,
including the new Core header. The auxiliary patches do not carry that header.

| Round | Sealed candidate | Code and Python Surface | State | P0–P2 | P3 |
| --- | --- | --- | --- | ---: | ---: |
| 1 | `5326d2f176e8c15519007a954795dd22939df943` | [GO](QUERY_ORDER_BY_CURSOR-ReviewCode.md) | [GO](QUERY_ORDER_BY_CURSOR-ReviewState.md) | 0 | 4 |
| 2 | `39d165969c70068e96aa7b1a0750fedb8eb9a1e4` | [GO](QUERY_ORDER_BY_CURSOR-ReviewCode-2.md) | [GO](QUERY_ORDER_BY_CURSOR-ReviewState-2.md) | 0 | 4 carried forward |

A standalone Core build after the first review exposed an unqualified
`QueryOrder` in `StubHandle::find` and an outdated `StubHandle::create_handle`
override dating to the per-handle tree layout change. Round two corrected
both signatures, then rebuilt the standalone target and passed its tests.
The runtime files match round one byte for byte, so the installed-wheel,
Engine and Python results apply to both candidates.

The reviewers independently verified comparator behavior beyond the common
fixture, including large integers, signed zero, Unicode text, missing values,
and deterministic ties. The State reviewer independently demonstrated a late
conversion failure after a successful staged conversion in both providers.
Neither provider exposed a partial ordered result. The caller could roll back
the staged conversion, and the failed cursor refused reuse.

The P3 findings record the auxiliary patch omission and remaining gaps in
automated regression coverage for comparator boundaries, incompatible empty
derived concepts, and a key failure after an earlier candidate succeeded.
The reports retain the witnesses and proposed coverage.

## Windows Release verification

Commands below run from the workspace root. `shared_python` is
`gyldan-shared-py/build/bpw/python-checks/Release/environment/Scripts/python.exe`.
`source_python` is
`gyldan-shared-py/build/native/python-checks/environment/Scripts/python.exe`.

| Command | Result |
| --- | --- |
| `cmake -S gyldan-core -B gyldan-core/build/order-by-Windows -G 'Visual Studio 17 2022' -A x64 -DGYLDAN_CORE_BUILD_TESTS=ON -DGYLDAN_TESTING_FETCH_GOOGLETEST=ON -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=E:/projects/limbo/gyldan-wz/gyldan-core/build/r1-011-Windows/_deps/googletest-src` | Configured with cached GoogleTest |
| `cmake --build gyldan-core/build/order-by-Windows --config Release --target core_tests core_manifest_dump --parallel 3` | Built with the round-two test stub |
| `ctest --test-dir gyldan-core/build/order-by-Windows -C Release --output-on-failure -E '(Consumer\|Artifacts)'` | 59 passed |
| `cmake --build gyldan-engine/build/release-Windows --config Release --target gyldan_engine_query_test --parallel 3` | Built |
| `ctest --test-dir gyldan-engine/build/release-Windows -C Release --output-on-failure -R '^engine\.query$'` | 1 passed |
| `cmake -S gyldan-shared-py -B gyldan-shared-py/build/bpw -DGYLDAN_SHARED_PY_BUILD_TESTS=ON` | Configured |
| `cmake --build gyldan-shared-py/build/bpw --config Release --target shared_py_test_wheels shared_py_fixture --parallel 2` | Built and installed Release wheels and built test fixture |
| `shared_python -m pytest -q --import-mode=prepend -p no:cacheprovider --junitxml=.gwz/order-by-installed-pytest.xml gyldan-shared-py/tests` | 187 passed, 8 skipped |
| `source_python -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-test-py/tests/test_query_conformance.py gyldan-python/tests/test_probe_queries.py` | 28 passed |
| `source_python -m pytest -q --import-mode=prepend -p no:cacheprovider --junitxml=.gwz/order-by-gyldan-python-pytest.xml gyldan-python/tests` | 141 passed |
| `source_python -m pytest -q --import-mode=prepend -p no:cacheprovider --junitxml=.gwz/order-by-gyldan-test-py-validated-pytest.xml gyldan-test-py/tests` | 292 passed, 1 skipped without `fork` on Windows |

The installed invocation used `GYLDAN_SHARED_PY_FIXTURE` set to
`gyldan-shared-py/build/bpw/Release/shared_py_fixture.exe`, `PYTHONPATH` set
to `gyldan-test-py/src` for the Reference-backed migration test helpers,
`ASTICHI_LOWER_ENGINE=python`, and `PYTHONDONTWRITEBYTECODE=1`. The
registered `installed-shared-python` CTest failed at collection because its
importlib mode did not resolve sibling migration-test modules and the test
environment lacked `gyldan_testing`. The direct invocation ran the same
Shared test directory against the installed production wheels.

The source invocations used `PYTHONPATH` entries for `gyldan-core-py/src`,
`gyldan-test-py/src`, `gyldan-validator/python`, `gyldan-python/src`, and
`.gwz/review-snapshots/lens-docs-venv/Lib/site-packages`, in that order.
The full Reference run also set `GYLDAN_VALIDATOR_NATIVE` to the installed
validator wheel's `gyldan_validator/_native/gyldan_validator.dll` after the
source-only run found the DLL missing for the regex validator test.

On a warmed native fixture with 300 records, nine alternating calls each
measured a median first-result time of 0.131 ms for ordinary `first()` and
0.249 ms for `order_by(...desc()).first()`. Samples are in
`.gwz/order-by-first-result.json`. The ordered cursor evaluates the full
candidate set and ranks matches before returning a row. The measurement is
for this fixture and is separate from live load qualification.

## Remaining plan checkpoints

The rest of G1 covers seek and page conformance. G3–G5 cover exact keyset
pages, execution budgets and optional ordered access, and live paging under
load. Raspberry Pi Release qualification on external XFS applies at native
live activation.
