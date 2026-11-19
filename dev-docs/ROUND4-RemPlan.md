# Round Four remediation plan

19 November 2026. Target **alpha on `main`**. The review baseline is workspace
revision `97517aa64916550d59b2a0c5be45866f7cb9a9d6`.
The [Round Four summary](ROUND4-SUMMARY.md) links the underlying reviews.

| Finding | Owner | Disposition and closure evidence |
| --- | --- | --- |
| R4-001 | Engine | Validate effective writes against the final schema if an admitted edit changed schema, even when the edit was reverted. Refuse the incompatible write before publication, then verify writer reuse and replay of the compatible case. |
| R4-002 | Shared | Retire the session when admission confirms that a journal it already uses is missing or that a dependency journal was physically replaced during catch-up. Preserve the refusal, retained reads and lock release. |
| R4-003 | Core, Engine and Shared Python | Validate creation and attachment as one Engine mutation using the generated definition ID. Catch the refusal, commit other work and confirm the orphan is absent. The Engine owner handles Core and Engine, and the Shared Python owner updates the caller. |
| R4-004 | GCI | Verify that all manifest paths can be represented distinctly before mutating the live source cache. Cover distinct source names that alias on the worker filesystem and preserve the prior tree on refusal. |
| R4-005 | GCI | Install after all selected environments pass for a preset. Verify that one failed environment prevents installation and all successful environments lead to one install. |
| R4-006 | Engine | Supply the same dependency contract to the value-limits target as to Engine callers. Build and run that target without an injected dependency. |
| R4-007 | Log | Retain the category, description, callback owner and destination for the admitted call. Exercise reassignment during successful event or field evaluation while leaving lazy and custom-logger behavior intact. |
| R4-008 | Shared Python | Permit a valid built-in definition revision that explicitly preserves the mandatory canonical rule. Compare native and reference behavior and verify that omission or replacement still refuses. |
| R4-009 | GCI | Check the effective cache and scratch mount, including an existing ancestor for new paths. Cover a valid mount and distinct nested mounts. |
| R4-010 | Radix Map | Keep preparation and installation within Store's field-token contract. Cover repeated updates to one bitmap word, head and fold fields, and refusal before publication. |
| R4-011 | Radix Map | Check writer liveness when inspecting the look-aside prepared root. Verify refusal for empty and populated preparations after the writer closes. |
| R4-012 | Shared Python | Describe the CTest timeout separately from wheel preparation. Verify the documentation against the configured target and test. |

The six owners work in the same checkout. Engine owns Core and Engine files, Shared
owns Shared files, and Shared Python owns its adapter and documentation.
Agree on any cross-repository edit before making it. Run focused regressions
in separate build directories, then check the combined diff and the
dependent native build. The code changes and review evidence remain local
pending a separate publication instruction.
