# Round Four Log remediation — Code-axis re-review

**Verdict: GO.** R4-007 and its remaining Code finding P2-1 are closed for the reviewed Log delta. Target **GyldanDB alpha on `main`**.

**Review object:** Workspace HEAD `97517aa64916550d59b2a0c5be45866f7cb9a9d6`, Log baseline `1358b2223f864e882d1f1a788119f138932c10a4`, local Log diff SHA-256 `4c015d213a0710f56ea5e088be24cbd7875424d1666fc45cf92a1dd38be9c891`. The Log digest matched at entry and exit. This was a focused, read-only review on 19 November 2026. [Remediation plan](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-RemPlan.md:15), [prior Code finding](E:/projects/limbo/gyldan-wz/dev-docs/ROUND4-ReviewCode-2.md:58)

## Prior-finding closure

| ID | Disposition | Original counterexample retraced | Status |
| --- | --- | --- | --- |
| R4-007 / P2-1 | Retain the Runtime logger binding before payload evaluation. | A plain Runtime logger now returns a copy holding its original runtime and category. For `with_context`, that same hook makes the existing context pin available, retaining the original runtime, category, callback and owner. Rebinding during an event or field expression affects the next statement. [Runtime pin](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/runtime.h:194), [context pin](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/context.h:33), [macro sequencing](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/macros.h:20) | Closed |

## Evidence, scope, and invariant analysis

The remainder of R4-007 was reachable through the documented `with_context(runtime.logger(...), owner)` path. The follow-up reuses the existing call-target hook and copies two shared pointers. This keeps the fix within Log and preserves the lazy build and runtime guards. The hook's exact Runtime Logger tag leaves the reference fallback available for custom logger-like types. The existing noncopyable custom logger regression exercises that fallback. [README example](E:/projects/limbo/gyldan-wz/gyldan-log/README.md:49), [target selection](E:/projects/limbo/gyldan-wz/gyldan-log/include/gyldan/log/detail/call_target.h:11), [custom logger regression](E:/projects/limbo/gyldan-wz/gyldan-log/tests/log_test.cpp:271)

The new regression uses distinct synchronous reporters. It reassigns a plain logger during event evaluation and a bound logger during field evaluation, checks original routing and owner lifetime, verifies the replacement threshold on later calls, and checks the next emitted records for the replacement category and owner. I inspected the regression and did not execute tests. The implementer reported 37 Windows tests and 18 focused WSL ASan/UBSan tests passing. [Runtime regression](E:/projects/limbo/gyldan-wz/gyldan-log/tests/log_test.cpp:729)

The lane owner can merge this focused verdict with the other Round Four review evidence.
