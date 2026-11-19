# Round Five remediation — Code-axis re-review

**Verdict: GO** for R5-003, R5-004, and R5-006 on the scoped changes. Target **GyldanDB alpha on `main`**.

**Review object** — Local remediation based on workspace `d1d6c7f43e10b93c41493e4e3b38322c6114ea31`. Independent, read-only source review on 19 November 2026. The [Round Five findings](E:/projects/limbo/gyldan-wz/dev-docs/ROUND5.md) and [remediation plan](E:/projects/limbo/gyldan-wz/dev-docs/ROUND5-RemPlan.md) define the scope.

## Prior-finding closure table

| ID | Disposition claimed | Original counterexample retraced | Status |
| --- | --- | --- | --- |
| R5-003 | Check surviving writes against the final pending schema after an edit that could govern them. | Test Python now identifies the restored type slot from `tx.edits`, before considering only effective values for validation. The staged string fails against the restored numeric definition before the publication is built. The existing commit exception handler records noncommit and releases the writer. Both Python providers collect the shared regression for refusal, unchanged publication, and successful writer reuse with a numeric value. [Commit](E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/storage.py:457) · [Shared regression](E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/conformance/cases.py:123) | Source-resolved |
| R5-004 | Check the definition kind and required raw metadata before attaching an existing definition. | A detached property with a name and a type but no `required` now fails before the only attachment `set`. The provider checks name, type, and `required` without applying defaults. Unknown or wrong-kind definitions are refused. The native regressions cover each missing field, the wrong kind, admission errors, and a successful attachment and committed write after refusals in the same transaction. [PYC-22](E:/projects/limbo/gyldan-wz/gyldan-core-py/dev-docs/REQUIREMENTS.md:137) · [Native dispatch](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:834) · [Regressions](E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_core_provider.py:188) | Source-resolved |
| R5-006 | Correct the published status, inventory, and native entry points. | The summary identifies `02b9456`, which is an ancestor of local `origin/main`. The README lists all 27 locked members and points to the implemented Shared C++ and Python paths. The linked files exist. The focused-run limits and the Windows filesystem qualification boundary remain explicit. [Round Four summary](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-SUMMARY.md:3) · [Workspace overview](E:/projects/limbo/gyldan-wz/README.md:91) | Source-resolved |

## Evidence, scope, and invariant analysis

The workspace revision and all four scoped diff SHA-256 values matched at entry and exit. The combined hash changed because the separate Shared remediation was updated outside this review scope.

| Scoped diff | SHA-256 |
| --- | --- |
| Core Python | `53f22e7bc563fb803e0a7be72e8ac0281d741289dd2d8f69b0d9e70e02dde76f` |
| Test Python | `440b94cad257de7c2854d68d75594a6e399323916952512afc6a5c07df1c0320` |
| Shared Python | `289ce2dc65828a40eaad23d42e7bea07dd696366e87fc0b6a516b3b64cf3cb47` |
| Workspace documentation | `f18f6e0eb9f8d35499305c9cc21cbc7635af375122bbd1c7b169ecf32ba029bc` |

The Shared Python check and attachment run under the connection mutex. For an unwritable handle, the empty-name `remove` goes through Engine write admission first. Read-only, fixed, closed, stale, no-transaction, and latched rollback-only errors retain their Engine precedence. If admission succeeds, the empty property name is refused before instance lookup and record staging. Validating the raw metadata at the Python adapter keeps the Engine’s optional metadata behavior available to low-level callers. [Connection lock](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/model_bridge.h:127) · [Admission](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1165) · [Empty-name check](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:183)

No new findings in scope. The previously recorded Shared derived-repair, Files fork-policy, and opt-in B+ Tree coverage follow-ups are outside this re-review. I inspected the regression source and ran no tests, builds, or network operations. The lane owner can merge this source verdict with the separate qualification evidence.
