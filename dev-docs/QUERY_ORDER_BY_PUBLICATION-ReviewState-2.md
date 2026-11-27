# GyldanDB alpha main Order By publication — State-axis re-verdict

**Review object:** `gyldan-wz` on `main` at `875a3f57e0009aecbd90988f8f7d4099ad1dfea0`, a direct child of round-one candidate `0970d7a1f32585874c55a6b5d60f3087e32404cd`. The only new member tip is `gyldan-core-py` at `b5604195a65b1463c0f4c8cede1d729628aefd9a`, a direct child of `1d17aa854b30cbdf69137f86bf0eb414f2b2e87a`.  
**Date:** 28 November 2026, Australia/Sydney.  
**Axis:** Transaction attachment, failure atomicity and publication state. Independent, read-only.  
**Verdict: GO** — zero open P0, P1 or P2 findings on the State axis. Two State P3 findings carry forward.

## Evidence and changed-range analysis

At entry and exit, `gwz status` and a read-only verifier checked clean `main` worktrees and exact `HEAD` values for the root and all 31 members. I compared the two committed lockfiles, checked the two changed commits' direct parentage, and recalculated the SHA-256 of the new committed lock as `d7c5708d267421a9a036e6497c462c5525b6636bed5c652f1f2fd9bf1c5128a6`, matching the integrity marker. The only changed lock entry is Core Py and the source configuration digest is unchanged. `git diff --check` passed for the root configuration and Core Py changes.

Root adds the two filed round-one reports and `QUERY_ORDER_BY_PUBLICATION-RemPlan.md` alongside the lock and marker changes. The changed Core Py files are `src/gyldan_core/query.py` and `src/gyldan_core/conformance/query_cases.py`. The remediation implements validation at the existing shared request boundary. It adds no provider calls, dependencies, write paths or persisted changes. The two remediated commits extend the already reviewed fast-forward histories. No remote operation was performed.

## Validation before state change

At `gyldan-core-py/src/gyldan_core/query.py:32–49`, `_query_order` reconstructs each input as a base `SortTerm` using its property name, direction and missing placement. The base constructor validates those values and returns the immutable term that both caller paths consume. Subclass construction can no longer bypass the base checks for the values used by the query. The full tuple is validated before it is returned to either provider.

Native Shared calls `_query_order` before it encodes the terms and before `_core("find", ...)` at `gyldan-shared-py/src/gyldan_shared/core_provider.py:365–370`. Reference calls it at `gyldan-test-py/src/gyldan_testing/queries.py:258–264` before opening its read capture, checking schema definitions or returning a cursor. Consequently the two malformed requests in the remediation cannot reach the Engine query reader or the Reference migration cursor. Neither can stage a conversion or touch the caller's attempt.

I independently checked the two round-one malformed subclass terms and an empty property name as the second term after a valid first term. Both providers rejected each request directly from `find` with the expected diagnostic. The probes used records requiring migration and exercised both idle and already open caller attempts. No callback ran, no receipt appeared, no idle writer opened, and the open caller's transaction information stayed equal. Then a valid order staged the first conversion before a second callback failed. In both providers the first read raised without yielding a row, retry refused the spent cursor, rollback removed the staged receipt, and a retained pre-publication view kept its old values and order. Replacing the original attempt still caused migration attachment to refuse. Native Shared also preserved the successfully committed ranks and live-reference updates, and a read-only reopen returned those ranks without a migration runner.

## Prior findings

| Finding | Disposition |
| --- | --- |
| Code P2-1. Malformed terms bypass constructor validation | The remediation and no-attachment invariant passed independent State verification for both providers. The Code originator supplies its own closure verdict. |
| State P3-1. Checked-in key failure occurs before the first complete key | Open, nonblocking. The later-failure rollback witness passed again. The patch adds malformed-request tests. The later-failure scenario still needs a checked-in case. |
| State P3-2. Proposal source links have stale line anchors | Open, nonblocking. The proposal did not change in this range. |
| Other round-one Code P3 findings | The remediation retains them for the merged verdict. No State disposition changes them. |

## Commands and results

The commands used the round-one source and installed environments, with `PYTHONDONTWRITEBYTECODE=1`. I independently compared the installed Core Py `query.py` and `conformance/query_cases.py` to the blobs in `b5604195a65b1463c0f4c8cede1d729628aefd9a`. Both matched after line-ending normalization.

| Command from the workspace root | Result |
| --- | --- |
| `gyldan-shared-py/build/native/python-checks/environment/Scripts/python.exe -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-test-py/tests/test_query_conformance.py gyldan-python/tests/test_probe_queries.py` | 30 passed |
| `gyldan-shared-py/build/bpw/python-checks/Release/environment/Scripts/python.exe -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-shared-py/tests/test_core_provider.py::TestNativeQuery gyldan-shared-py/tests/test_migration_live_binding.py::test_ordered_query_materializes_all_keys_in_callers_transaction` | 6 passed |
| Each interpreter above invoked with `-` for the malformed-request, late-failure and successful-commit probes | Both passed. Native Shared also passed read-only reopen. |

The next action under this State verdict is to merge the review verdicts for the exact tuple. If the merged verdict is GO, the lane owner can verify the member refs before advancing the root.
