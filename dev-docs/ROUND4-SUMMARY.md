# Round Four review summary

19 November 2026. Two independent reviewers sampled all 27 repositories at
workspace revision `97517aa64916550d59b2a0c5be45866f7cb9a9d6`. Both reported
**NO-GO** in that initial source review. All 12 findings have since been
addressed and passed focused verification. The fixes target **alpha on
`main`** and were published in workspace revision `02b9456`, which records
the member revisions in its lockfile. The initial review ran no tests or builds.

## Original findings in priority order

| Finding | Priority | Area | Impact and correction |
| --- | --- | --- | --- |
| R4-001 | **P1** | Engine | **Reopens R3-002.** A temporary schema edit can admit a write, then disappear from the effective changes when reverted. Commit skips final-schema validation while replay rejects the surviving write. Validate surviving writes against the final schema before any durable commit, including when schema edits were reverted. [Commit preparation](../gyldan-engine/include/gyldan/engine/transaction.h#L497) · [Replay validation](../gyldan-engine/include/gyldan/engine/database.h#L2599) |
| R4-002 | P2 | Shared | **Extends R3-003.** The original replaced-journal case is corrected. Confirmed loss of an admitted journal, and a dependency journal replacement during catch-up, can still leave the session and other writers active. Route these refusals through session retirement. [Missing-journal refusal](../gyldan-shared/include/gyldan/shared/discovery.h#L186) · [Replacement during catch-up](../gyldan-shared/include/gyldan/shared/native_open.h#L867) · [Retirement signal](../gyldan-engine/include/gyldan/engine/database.h#L759) |
| R4-003 | P2 | Shared Python | A failed attempt to attach a property definition under an inherited name can leave a new, unattached definition that a caller can commit. Validate creation and attachment as one operation. [Creation and attachment](../gyldan-shared-py/native/core_provider.h#L804) · [Engine conflict check](../gyldan-engine/include/gyldan/engine/schema.h#L334) |
| R4-004 | P2 | GCI | On a case-insensitive worker, distinct source paths can alias during extraction. GCI verifies the incoming streams, but the staged file can hold only one version and the worker can still report a successful refresh. Detect unrepresentable path collisions before updating the cache. [Archive extraction and verification](../gyldan-gci/src/gyldan_gci/worker.py#L147) · [Cache synchronization](../gyldan-gci/src/gyldan_gci/worker.py#L192) |
| R4-005 | P2 | GCI | A failed named test environment can leave a package installed in the normal snapshot prefix. Install only after every selected environment passes for that preset. [Test and installation sequence](../gyldan-gci/src/gyldan_gci/worker.py#L500) |
| R4-006 | P2 | Engine build | The standard value-limits test target omits Validator. The prior Dabeest run passed this check with a temporary dependency override. Link the target through Engine's declared dependency contract. [Test target](../gyldan-engine/tests/composition/CMakeLists.txt#L58) · [Engine dependencies](../gyldan-engine/CMakeLists.txt#L48) |
| R4-007 | P2 | Log | If evaluating a macro argument rebinds the logger, the call can send the new category and description to the old destination. Pin the category, description and callback owner together with the destination. [Pinned call](../gyldan-log/include/gyldan/log/channel.h#L59) · [Composed context](../gyldan-log/include/gyldan/log/context.h#L20) |
| R4-008 | P2 | Shared Python | A valid built-in name definition update that explicitly preserves its mandatory rule succeeds in Test Python but fails in Shared Python. Preserve the unchanged canonical rule while applying the update. [Native edit plan](../gyldan-shared-py/native/core_provider.h#L231) · [Engine rule protection](../gyldan-engine/include/gyldan/engine/schema.h#L529) |
| R4-009 | P2 | GCI | The configured build mount can pass validation while an actual cache or scratch path resides on a different nested mount. Check the mount for the effective destinations. Both reviewers found this independently. [Mount checks](../gyldan-gci/src/gyldan_gci/worker.py#L422) |
| R4-010 | P3 | Radix Map and Store | A batch can install multiple prepared writes to the same field, which Store's token contract forbids. The current binding tolerates the sequence. Coalesce writes or define and verify ordered token installation. [Radix preparation](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L231) · [Store contract](../gyldan-store/dev-docs/API.md#L288) |
| R4-011 | P3 | Radix Map | The opt-in look-aside batch exposes a prepared root after the writer closes. Apply the writer-liveness check to root inspection. [Look-aside inspection](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L309) |
| R4-012 | P3 | Shared Python docs | The test timeout is described as covering wheel builds, but it applies only to CTest. Document the build and test time limits separately. [CMake timeout](../gyldan-shared-py/CMakeLists.txt#L27) · [README](../gyldan-shared-py/README.md#L146) |

## Round Three disposition at the review baseline

- **R3-002 is reopened.** The original case with a net schema edit is corrected.
  The reverted-edit case still lets live commit and replay disagree.
- **R3-003 is source-resolved for the original counterexample.** The missing
  journal and dependency replacement paths remain open under R4-002.
- **R3-015 was not requalified.** The corrective diffs were reviewed and the
  pinned formatter was not rerun in Round Four.
- The reviewers traced the other 12 original counterexamples to their
  corrections in source. The detailed reports record each disposition.

## Remediation verification

| Findings | Focused evidence |
| --- | --- |
| R4-001, R4-003, R4-006 | Five Windows Engine checks and 51 Core tests passed. Standalone composition configured. The tests cover the reverted-schema commit refusal and replay of an atomic property definition and its first use. |
| R4-002 | Windows Shared native fault, discovery and source-rule checks passed. Fault coverage includes root and child journal loss, dependency replacement before inventory and at writable reopen, retained reads, and release of writer and open leases. |
| R4-003, R4-008, R4-012 | Shared Python passed 32 Windows provider cases. Five definition regressions also passed through Test Python, and all five passed again against the final native build on Dabeest. The CMake build and CTest timeout phases were inspected separately. |
| R4-004, R4-005, R4-009 | GCI passed 35 tests on Windows with two platform skips and all 37 on WSL. Coverage includes live-cache aliases, interrupted probe recovery, install gating and nested mount checks. The mixed lookup policies and nested mounts were simulated. |
| R4-007 | Log passed 37 Windows tests and 18 focused WSL ASan/UBSan checks. The tests exercise plain and composed Channel and Runtime loggers. |
| R4-010, R4-011 | Radix Map passed 53 focused Windows tests, including the opt-in look-aside checks. The comparison target compiled. |

The broader Shared native-open suite timed out at its 55-second cap before
the follow-up. Four long Shared Python stress cases were outside the focused
run. GCI's [WSL 1 probe limitation](../gyldan-gci/README.md#L144) can cause
a conservative refusal on NTFS. The separate Shared derived-repair fallback
can bypass the admission-loss handler during rebuild. Earlier Files fork
policy and B+ Tree coverage notes remain follow-ups.

## Review evidence

- Initial review [Code](ROUND4-ReviewCode.md) and [State](ROUND4-ReviewState.md)
- First patch [plan](ROUND4-RemPlan.md), [Code](ROUND4-ReviewCode-2.md) and [State](ROUND4-ReviewState-2.md)
- Follow-up [plan](ROUND4-RemPlan-2.md), [Log](ROUND4-ReviewCode-3.md) and [Shared and GCI](ROUND4-ReviewState-3.md)
- Final [GCI probe recovery re-review](ROUND4-ReviewState-4.md)

The lane owner added R4-004 from the archive and cache code. The independent
mount finding was merged once at P2 because it can invalidate filesystem
qualification.
