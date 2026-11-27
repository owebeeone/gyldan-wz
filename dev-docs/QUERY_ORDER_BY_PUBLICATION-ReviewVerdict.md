# Order By publication review verdict

28 November 2026. Target `main` for GyldanDB alpha.

**Accepted at workspace `875a3f57e0009aecbd90988f8f7d4099ad1dfea0`
after [Code](QUERY_ORDER_BY_PUBLICATION-ReviewCode-2.md) and
[State](QUERY_ORDER_BY_PUBLICATION-ReviewState-2.md) reported GO.**
This accepts publication of ordinary Order By and its reviewed documents.
The exact 31 member revisions are pinned by `gwz.conf/gwz.lock.yml` at
that workspace commit. The review evidence commit adds these reports and
this verdict while retaining the reviewed member pins.

| Round | Workspace candidate | Code | State | Disposition |
| --- | --- | --- | --- | --- |
| 1 | `0970d7a1f32585874c55a6b5d60f3087e32404cd` | [NO-GO](QUERY_ORDER_BY_PUBLICATION-ReviewCode.md) | [GO](QUERY_ORDER_BY_PUBLICATION-ReviewState.md) | [One Core Python correction](QUERY_ORDER_BY_PUBLICATION-RemPlan.md) |
| 2 | `875a3f57e0009aecbd90988f8f7d4099ad1dfea0` | [GO](QUERY_ORDER_BY_PUBLICATION-ReviewCode-2.md) | [GO](QUERY_ORDER_BY_PUBLICATION-ReviewState-2.md) | P2-1 closed. No open P0, P1 or P2. |

The first review reproduced different behavior in Reference and Native
Shared for a malformed direction, and silent acceptance of an invalid
missing-value placement in both. The common Core Python boundary now
constructs and validates base `SortTerm` values before provider execution.
The Code reviewer reran both original counterexamples on both providers.
State independently observed refusal before any conversion, receipt or
cursor delivery, with and without an open caller transaction. The two
corrected product files are in Core Python
`b5604195a65b1463c0f4c8cede1d729628aefd9a`.

Both reviewers independently found stale source-line links in the proposal.
That and the other P3 items on documentation, patch export and regression
coverage remain open and nonblocking. Exact qualifications and test
environment settings for the original cursor are in its
[implementation verdict](QUERY_ORDER_BY_CURSOR-ReviewVerdict.md).

## Post-correction verification

The commands ran from the workspace root. `source_python` and
`shared_python` refer to the Windows test interpreters and environment in
the implementation verdict. The Release Shared extension and fixture
were retained, and the test environment installed the rebuilt Core Python
wheel.

| Command | Result |
| --- | --- |
| `shared_python -m pip wheel --no-deps --wheel-dir .gwz/order-by-publication-remediation-wheels ./gyldan-core-py` | Built Core Python wheel |
| `shared_python -m pip install --force-reinstall --no-deps .gwz/order-by-publication-remediation-wheels/gyldan_core_py-0.1.0-py3-none-any.whl` | Installed rebuilt wheel |
| `source_python -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-test-py/tests/test_query_conformance.py gyldan-python/tests/test_probe_queries.py` | 30 passed |
| `shared_python -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-shared-py/tests/test_core_provider.py gyldan-shared-py/tests/test_migration_live_binding.py` | 90 passed |

Publication advances the eight changed member branches first. The root
branch advances after all 31 remote pins match the reviewed lock.
Keyset pagination, bounded serving and live paging retain their checkpoints
in the [implementation plan](QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md).
