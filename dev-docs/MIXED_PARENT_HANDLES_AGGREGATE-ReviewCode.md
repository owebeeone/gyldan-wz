# Final aggregate Code source review

**Verdict: GO for the reviewed source.**  
**Open findings:** P0 0 · P1 0 · P2 0 · P3 0.  
**Target:** `main`, GyldanDB alpha; no backport assigned.

## Integrity

Verified this exact tuple at both endpoints in `E:/projects/limbo/gyldan-mixed-parent-verification`; `gwz status` reported clean with matching member locks:

| Repository | HEAD |
|---|---|
| Root | `471ed74e2f20c3251eb7afe7f98d06f7f23653ed` |
| Core | `be1e443aeb0976e9dc81189f69e7a68d4a15d7eb` |
| Engine | `2f4e0615bb8df87fcc9ffe49d80fb8506665fa9c` |
| Memory | `315c93a2c167ecdf143db279f8448a3131e6d21b` |
| Shared | `0c3e6da179520f40da69cb5ab7f116ef4810cefc` |
| Shared Py | `971b47c022e56bbd8777a0de5674968f1858d2c0` |
| Docs | `d6e81e6e05dc5771ea73f861533065dc973b03a9` |

Read-only inspection only: no builds, tests, writes, or landing. No current peer report consulted.

## Prior finding closure

**P3-1 closed.** [cli-reference.md:78](/E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-shared-py/docs/cli-reference.md:78) now describes `info.version` as a canonical captured-graph text token, shows `Version.from_text(info["version"])`, and distinguishes derived `.layers` coordinates. This resolves the original documented array-versus-token counterexample.

## Integration and compatibility

Compared tracked file bytes against the previously reviewed worktree because its checkpoint commits are absent from this checkout’s object stores. Shared and Docs are unchanged; Shared Py differs only by the documentation correction. Consequently, the earlier reviewed records-1/2/3→4 mappings, metadata conversion, diagnostics, audit scope, and converted-merge policy remain covered.

The additional Core graph projection uses path-selected local history for each distinct captured subview and deduplicates actual write coordinates. Its calls match Engine’s existing path overload. Engine’s final changes retain captured occurrence states in history and resolve transaction originals through the effective slot winner. I found no new integration blocker across these interfaces.

Records-4 activation remains coordinated with recognized-old refusal, conversion tooling, recovery, callers, and documentation.

## Authorized cycle boundary and deferral

At [database.h:4123](/E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-engine/include/gyldan/engine/database.h:4123), cycle admission runs only when `parents.size() > 1`. It checks the composed effective concept ancestry, including all-COW combinations, before `make_storage`, the child writer, and `journal.begin`. The Shared regression covers all four mode combinations and unchanged journals/adoption after refusal.

The first-attachment race remains explicitly open and operator-deferred in [DETACHED_DEFINITION_ATTACHMENT_RACE.md](/E:/projects/limbo/gyldan-mixed-parent-verification/dev-docs/DETACHED_DEFINITION_ATTACHMENT_RACE.md). No new safeguard was treated as a prerequisite.

This is a **source verdict**. Reported native/Python results and the running final Windows/Pi qualification are separate evidence; this review does not waive those aggregate gates.