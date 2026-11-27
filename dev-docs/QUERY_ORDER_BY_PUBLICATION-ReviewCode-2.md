# GyldanDB alpha Order By publication — Code re-verdict

**Review object:** Ordinary Order By publication remediation on `main` for GyldanDB alpha at workspace `875a3f57e0009aecbd90988f8f7d4099ad1dfea0`. Baseline `0970d7a1f32585874c55a6b5d60f3087e32404cd`.
**Date:** 28 November 2026, Australia/Sydney.
**Axis:** Independent, read-only Code re-verdict.

**Verdict: GO.** P2-1 is closed. Five P3 findings carry forward. No new blocking findings.

## Changed range and scope

The remediated workspace commit is a direct child of the reviewed baseline. Its only member pin change is Core Py `1d17aa854b30cbdf69137f86bf0eb414f2b2e87a` to its direct child `b5604195a65b1463c0f4c8cede1d729628aefd9a`. The other 30 members match the prior tuple. The root also records the round-one reports, remediation plan and generated lock-integrity marker.

I read `dev-docs/QUERY_ORDER_BY_PUBLICATION-RemPlan.md` and inspected both changed Core Py paths with `git -C gyldan-core-py diff 1d17aa8 b560419 -- src/gyldan_core/query.py src/gyldan_core/conformance/query_cases.py`. The only runtime change is at `src/gyldan_core/query.py:46–49`. The common boundary constructs exact base `SortTerm` values before either provider consumes the request. This executes the base constructor's validation and fixes the bypass without altering valid order terms or empty-order behavior. The new common cases at `src/gyldan_core/conformance/query_cases.py:73–86` cover both original malformed inputs. The patch stays within the authorized Core Py request boundary and tests. The provider bridge, Engine and persisted formats are unchanged.

## Prior findings

| Finding | Disposition | Re-verdict evidence |
| --- | --- | --- |
| Publication P2-1 — malformed terms bypassed the constructor | Closed | Original malformed direction and missing-placement requests now raise the same named refusal from `find` before returning a cursor in both providers. The new common tests passed. |
| Publication P3-1 — stale Core Py provider requirements | Open, nonblocking | The requirements document remains outside the two-path remediation. |
| Publication P3-2 — stale proposal source anchors | Open, nonblocking | The proposal remains unchanged. |
| Prior cursor P3-1 — auxiliary patch omitted the new Core header | Open, nonblocking | The header remains in the product commit and original seal manifest. The replay limit is documented. |
| Prior cursor P3-2 — common comparator fixture gaps | Open, nonblocking | The common fixture adds request refusal coverage. The prior comparator gaps remain. |
| Prior cursor P3-3 — no incompatible empty-derived witness | Open, nonblocking | The two new inputs are malformed requests on a valid base schema. The derived-only coverage gap remains. |

## Independent checks

- At entry and exit, `gwz status` reported `On branch main`. A Python stdin check used `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD` and `git status --porcelain=v1` for all 32 repositories. All pins and branches matched and every porcelain result was empty. `git -C gyldan-core-py diff --check 1d17aa8 b560419` passed.
- I used the installed Release interpreter at `gyldan-shared-py/build/bpw/python-checks/Release/environment/Scripts/python.exe` with `PYTHONDONTWRITEBYTECODE=1`, `ASTICHI_LOWER_ENGINE=python`, `PYTHONPATH=gyldan-test-py/src` and `GYLDAN_SHARED_PY_FIXTURE` pointing to the Windows Release fixture. A stdin probe verified both installed Core Py files against the committed blobs after line-ending normalization. In a two-row numeric-rank fixture, Reference and Native Shared both refused `CustomTerm("rank", 1)` and `CustomTerm("rank", False, "middle")` with `NotAcceptable("invalid_query_order")` at the `find` call. A valid base term and a valid subclass term both ranked rows 2 then 1. Explicit `order=()` matched omitted order and returned rows 1 then 2.
- With that same installed environment, `python -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-shared-py/tests/test_core_provider.py gyldan-shared-py/tests/test_migration_live_binding.py -k 'ordered or order_by'` passed 4 tests, with 86 deselected.
- With the source `PYTHONPATH` from the cursor verdict and `PYTHONDONTWRITEBYTECODE=1`, `gyldan-shared-py/build/native/python-checks/environment/Scripts/python.exe -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-test-py/tests/test_query_conformance.py gyldan-python/tests/test_probe_queries.py` passed all 30 tests.

The remediated tuple satisfies the Code closure for ordinary Order By on `main` for GyldanDB alpha.
