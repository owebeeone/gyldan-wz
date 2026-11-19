# Round Three review summary

19 November 2026. The [Round Three review](ROUND3.md) recorded 15 findings.
All **15 fixes are published** for alpha on `main`. The first batch contained
three fixes. The second batch contained 12 and was published in workspace
revision `97517aa`.

## Second batch of published fixes, in priority order

| Finding | Priority | Area | Correction |
| --- | --- | --- | --- |
| R3-007 | P2 | Store | Refuse nested allocation during layout preparation on the same writer. Preserve allocation placement and allow independent writers. |
| R3-003 | P2 | Shared | Retire the session and release writer and open locks when Shared detects replaced storage. Preserve the last admitted views. |
| R3-005 | P2 | Shared Python | Preflight planned schema edits through Engine's rules before staging the first edit. Keep Engine's normal admission and staging I/O behavior. |
| R3-004 | P2 | Test Python | Protect the mandatory name validator and the built-in bindings that make it apply. |
| R3-010 | P2 | Shared Python | Traverse reference-target schemas with an iterative worklist. |
| R3-006 | P2 | GCI | Record ownership before copying snapshot files so retry can remove files left by an interrupted refresh. The existing cache-lock policy still applies. |
| R3-008 | P3 | Radix Map | Check writer liveness before answering from batch shortcuts and preserve terminal batch status. |
| R3-011 | P3 | Shared Python | Decode validator text into typed descriptor metadata. |
| R3-013 | P3 | Core Python | Normalize selectors to tagged keys so equality distinguishes boolean, integer and float coordinates. |
| R3-014 | P3 | Docs | Verify a staged bundle before publication. Retain the last verified tree and recover on the next refresh if publication was interrupted. |
| R3-015 | P3 | Several C++ repos | Apply the pinned formatter to the flagged changes in Base, Generations, B+ Tree and Radix Map. |
| R3-012 | P3+ | Log | Pin the route before macro argument evaluation so a throwing argument reports to the selected destination. |

## Local verification

- Dabeest passed all 60 Store checks, 52 selected Radix Map checks and all 34
  Log checks. WSL passed 32 selected Log checks with sanitizers.
- The replaced-journal regression and three focused Engine checks passed.
  The broader Engine database check exceeded its 30-second limit.
- The Shared Python native build and focused redefinition, point metadata,
  validator metadata and typed-key tests passed. The redefinition rerun
  reproduced and corrected the read-only admission error.
- The combined Core Python, Test Python and query tests passed 151 cases
  with one platform skip. All 83 Gyldan Python tests passed.
- GCI passed 32 tests in WSL and 31 with one skip on Windows. Docs passed
  all 15 tests on both and verified the bundled sources and reference pages.

## First three published fixes

| Finding | Disposition |
| --- | --- |
| R3-001 | Shared and Shared Python compile on MSVC again. Shared `4085847`. |
| R3-002 | Engine validates pending writes against the final schema before publication. Engine `db6584d`. |
| R3-009 | Python tracks successful staged edits across a refused query flush. The invalid test fixture names were also corrected and all 83 Python tests passed. Python `2913988`. |

The published [workspace lock](../gwz.conf/gwz.lock.yml) includes those fixes.

## Other follow-ups noted in the review

- **R1-013** is an earlier finding. Files fork teardown remains open pending
  a [supported-lifecycle decision](FORK_POLICY_STUDY.md).
- **B+ Tree test gap.** The stored-state prepare/install round trip still
  covers only the default directory policy. The opt-in look-aside policy
  needs its own round-trip coverage.
