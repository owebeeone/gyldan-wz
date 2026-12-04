# Slice 0 corrective range — independent Code closure review

**Verdict: GO for the P2-7 corrective range.** No new P0–P2 findings. This accepts the provenance correction only; it does not close the explicitly deferred first-attachment race.

**Date:** 5 December 2026.  
**Target:** `main`, GyldanDB alpha; release slot unassigned, no backport assessed.

## Reviewed object

| Repository | Baseline | Reviewed revision |
| --- | --- | --- |
| Workspace | `4e9f344` | `63de369ef38a564fcfbea3197e948c4375d32466` |
| Engine | `4e192bd` | `2563c0eda56d1dc17cf630d69571b37da0eaecb2` |
| Test Python | `6738e80` | `f4836d48e7981518722e19208d38904d29fb7433` |

I verified these HEADs at entry and exit. `gwz status --porcelain` returned no entries. All three corrective diffs passed `git diff --check`. I made no writes and ran no builds or tests.

This is a fresh replacement closure review. I read `AGENTS_GWZ.md`, `AGENTS.md`, the review-loop skill and prompt template, the controlling design, and both remediation plans. `dev-docs/CurrentProgramCheckpoint.md` does not exist in this workspace.

## Problem, requirement provenance, and scope

The accepted design’s “Structural live binding compatibility” section requires correct receiver and ancestor binding evidence across transitive live routes, including derived concepts. P2-7 concerns an untouched descendant overlay sorting before the overlay that declares the local text field: the intermediate overlay’s prospective derived schema contains both competing definitions and cannot reliably identify the contributing ancestor.

The correction remains within the existing native and reference publication checks. It changes no public API, journal format, migration policy or topology support. The localized ambiguity check directly addresses the demonstrated diagnostic failure; no additional infrastructure is necessary.

## Prior-finding closure

| Finding | Verification | Disposition |
| --- | --- | --- |
| Code P2-7 | Retraced the two-overlay derived-concept counterexample on the corrected native and reference code; inspected both native UUID-order assertions and binding-role assertions. | Corrective implementation verified. GO. |
| Code/State P3-1 | Declaration traversal remains unchanged. The shared-base inheritance control remains in `layer_cases.py:111`. | Nonblocking tracking remains appropriate. |
| First-attachment race | Explicit operator deferral recorded in `DETACHED_DEFINITION_ATTACHMENT_RACE.md`; correction does not purport to address it. | Remains open and outside this verdict. |

## Corrective-range analysis

Native `migration_publication.h:518–526` skips an intermediate ancestor only when the ordinary live-fallback pass finds incompatible definitions of the same field in that ancestor’s prospective descriptor. The accumulated path survives the skip. The comparison therefore reaches the root’s numeric contributor while retaining the descendant receiver’s text definition. The final `invalid_candidate_schema` refusal remains intact.

The regression at `migration_test.cpp:344–407` explicitly runs both UUID orders and verifies that the intended descendant/overlay ordering was achieved. It checks:

- The exact route immediately followed by the derived concept and property.
- Local text UUID as **Receiver definition**.
- Incoming numeric UUID as **ancestor definition**.
- Unchanged root, declaring-overlay and descendant versions after refusal.

The reference change at `_migration_publication.py:570–638` follows the same reasoning: identify ambiguous parent names, retain the route, continue toward the contributing ancestor, and refuse an invalid candidate even if no contextual comparison produces the error.

## Guard and COW preservation

The native addition is conditional on `check_live_fallback`; protected-tail behavior is unchanged. Unambiguous bindings retain the existing compatibility and unchanged-pair checks. The native COW break at lines 500–503 and reference live-ancestor cutoff at lines 588–591 are unchanged. Compatible duplicate declarations remain compatible under the existing predicates.

The owner reports `engine.migration` passing with both UUID orders, plus 39 focused Reference cases and older durable-fixture reruns. Those runtime results were supplied to this reviewer; I did not independently execute them.

No actual landing was performed.