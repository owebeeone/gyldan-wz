# MIGRATION_CONTRACT redesign — Consistency re-verdict

**Review object:** `dev-docs/MIGRATION_CONTRACT.md` at `038f0e912296a95e67aa35cdda79d87ed8306e7a`  
**Baseline:** `c9891770c4eb2284e9520910bdb822a1530f062b`  
**Target:** `main` for alpha  
**Date:** 25 November 2026  
**Axis:** Consistency and public API Surface. Independent, focused, read-only re-review.

**Verdict: GO.** The structural fallback amendment closes the empty-slot and future-key counterexamples in the contract. The prior Consistency closures hold. Zero new findings. Executable qualification remains pending.

## Prior-finding closure table

| ID | Disposition claimed | Verified on the corrected revision | Status |
| --- | --- | --- | --- |
| Safety P2-9 | Compare prospective bindings along live overlay fallback paths and refuse a newly incompatible path. | A parent adds integer bindings where its overlay already has optional strings. An empty scalar may produce absence or the overlay's own default during the scan. An empty map may produce zero keys. In both cases a future parent write can reach the incompatible name under ordinary lookup. The new structural comparison identifies that path independently of occupied slots and refuses with `migration_conflict`. The same argument applies to a fresh key after every existing key has a tombstone. `MIGRATION_CONTRACT.md:943–956, 1079`. | Closed in contract |
| Consistency P2-11 | Match the effective target projection to the detached result and mask excluded occupied slots. | The D1→D2 rebound map still preserves `fresh` and masks `legacy` where the target patch is representable. A chain that drops and later reintroduces a name still checks the physical collision. Earlier fixed views retain the original data. The new comparison covers a distinct case where incompatible future inheritance would survive the occupied-slot check. `MIGRATION_CONTRACT.md:923–956, 1078–1079`. | Prior closure holds |
| Consistency P3-4 | Distinguish omitted runner from explicit `None` through the facade. | The amended revision retains `configure_runner(handle)` for the built-in runner and `configure_runner(handle, None)` to clear it. The later Python-dependent read has a named refusal, and existing captures retain their runner. `MIGRATION_CONTRACT.md:663–664, 683–697` and `MIGRATION_IMPLEMENTATION_PLAN.md:329–342`. | Prior closure holds |

## Changed-range analysis

The amendment adds a structural check alongside the existing projection check. It applies that check at detached preflight and under publication reservations, and covers compatible direct edits and schema-changing merges. The plan and gate table add the corresponding test case. The prior projection, replay boundary and runner lifecycle rules retain their reviewed meaning.

The check follows live overlay links and stops across a COW creation boundary. An overlay below a COW handle can still inherit that COW handle's own later writes. The COW's upstream parent remains pinned to the creation view. These two relationships agree with the existing version and slot resolution rules. `MIGRATION_CONTRACT.md:943–956, 1022–1031` and `gyldan-core/dev-docs/REQUIREMENTS.md:229–254`.

## 0. Evidence base

I read `AGENTS.md`, `AGENTS_GWZ.md`, the scoped Git diff, and `dev-docs/MIGRATION_CONTRACT-Redesign-RemPlan-2.md:3–13`. I traced the amended contract and plan from committed objects using `git show`, `nl` and `sed`. The lookup trace uses the existing Engine implementation at `gyldan-engine/include/gyldan/engine/model_view.h:248–294`, where slot resolution proceeds through layers by storage name and key.

`git rev-parse HEAD`, `gwz status` and `gwz forall -- git rev-parse HEAD` confirmed clean `main`, the exact reviewed root and all 31 prior member revisions at the start and end. The scoped `git diff --check` passed. Evidence for this gate consists of textual contract and source inspection.

## Problem, requirement provenance, and scope

The operator required ordinary overlay inheritance for untouched compatible fields and exact schema interpretation after publication. Existing named-slot lookup makes a future incompatible ancestor write possible even when preflight finds no stored values. The original projection mask handles occupied collisions. A structural binding check addresses empty scalars, defaults and unknown future keys using existing candidate definitions and reservation machinery. The correction keeps the approved writable repositories and replay boundaries, with the workspace's `main` alpha policy.

## 2. Invariant analysis

- A compatible overlay control continues ordinary inheritance for later scalar writes and fresh keys. The older fixed view keeps its captured definition and values.
- A direct definition edit checks the prospective overlay binding under the final proof and authority rules. A schema-changing merge applies the same check to the receiving parent's prospective schema and affected overlays. An incompatible hop refuses before publication. See `MIGRATION_CONTRACT.md:953–956, 1000–1010, 1033–1044`.
- Rechecking under the publication reservations covers a topology or binding change since detached assessment. The existing stale-cursor and owner-only replay checks retain their prior scope. See `MIGRATION_CONTRACT.md:939–941, 958–977, 989–998`.

## 3. Risks and next action

After both axes approve the exact revision, freeze Phase 0 and begin read-only preflight on `main` for alpha. Provider qualification still needs the occupied rebound and empty fallback cases, compatible inheritance after parent writes, the COW control, and direct-edit and merge refusal under the relevant reservations.
