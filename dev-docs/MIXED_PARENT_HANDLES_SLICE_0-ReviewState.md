# Mixed-parent handles Slice 0 — State-axis review

**Verdict: NO-GO.** P0 0 · P1 0 · P2 4 · P3 0. A detached-definition race can publish incompatible scalar schemas from a clean starting state. Three further findings concern new edits to historical conflicts, diagnostics for derived concepts, and error handling in the reference provider.

**Date:** 2026-12-05  
**Target:** `main`, GyldanDB alpha.  
**Object:** Ordinary direct schema publication on existing single-parent handles. Independent, peer-blind, read-only review.

## 0. Evidence base

| Repository | Baseline | Reviewed revision |
|---|---|---|
| Workspace | `5b97d7d` | `784f67a9450b10af3969e3cbc29ddd6b4fd3b36f` |
| Engine | `53901d6` | `92a16d6abf3021029085369cd34f9a51d1a2e989` |
| Core | `d1810ce` | `f5db1500cbf5231defa08ece45459b1ff20dd419` |
| Core Python | `81f1cf0` | `73098172c25866f7c014cdd2330eba875b1c0431` |
| Test Python | `1726579` | `7fff7b3f6cc8dfb9cea1e1c3d7efbe7d90bdbadb` |
| Shared Python | `682b102` | `885bf3ed7620310f8c5320e10dc085275d564ca0` |
| Docs | `f3f2ca1` | `09c2d94d3286b5f3aea31d47b85ff3905c90c0b0` |

`gwz --target '@all' forall -- git rev-parse HEAD` matched the tuple before and after inspection. `gwz status --porcelain` was empty at both endpoints. I read the workspace instructions, review prompt, controlling documents and committed member sources using `git show`, `git diff` and `git grep`. I traced the counterexamples against the source. No builds, test executions or file writes were performed.

## Problem, requirement provenance, and scope

The operator authorized coordinated implementation. `MIXED_PARENT_HANDLES_IMPLEMENTATION.md` lines 444–452 and 585 assign the ordinary guard to Slice 0 using the existing child registry. `MIXED_PARENT_HANDLES_DESIGN.md` lines 475–510, 532–556 and 912–935 require certification through publication, preservation of the previous committed state, and a diagnostic identifying both conflicting bindings. The observed failure was an unset overlay text field that subsequently read a numeric write from its ancestor. CORE-152 records that contract for single-parent chains.

Engine owns native publication. Test Python owns the reference provider's corresponding behavior. Core Python conformance, Shared Python exception translation and historical test fixtures, Core requirements, public documentation and the workspace lock fall within the coordinated change. The existing writer reservations and test fixtures supply routes for the corrections below. No finding depends on new journal records, secondary topology, child-birth admission, or a change to the migration policy default.

## 1. Findings

### P2-1. A scalar definition can be attached while an overlay changes its detached representation

**Location.** Engine `migration_publication.h` lines 478–508 and `database.h` lines 2577–2616. Test Python `_migration_publication.py` lines 584–618 and 689–701. Engine `model_view.h` lines 626–653 and Test Python `map_order.py` lines 290–293 show the map guard is inactive for the scalar example.

1. Root `A` has concept `X`, a record of `X`, and a valid, detached numeric scalar definition `D` named `sample`. Create `D` through an ordinary definition and remove its attachment. There are no migration heads. `C` overlays `A`.
2. In separate transactions, `A` attaches `D` to `X.sample`, and `C` sets `D.property_type` to string.
3. Let both publication probes finish before either writer installs its publication. `A` sees the proposed attachment inherited identically by `C`. There was no old parent binding. `C` sees a detached definition whose type edit changes no effective field. Both guards return without reserving the other unit.
4. Both transactions can commit. A fresh `C` inherits the attachment from `A` and takes the string type from its local `D`. An ordinary numeric write to `A` now reaches a receiver declaring string.

This violates the design's through-commit invariant for single-parent ordinary publication. Each writer is independently valid against its own Begin and probe. Neither validates the combination.

**Correction and closure.** Coordinate representation edits to existing detached definitions with publications that can attach those definitions. One localized option is to require the applicable live writer reservations for the detached representation edit and recapture under them. Preserve compatible fresh definitions and COW independence. Add a two-writer regression using a deterministic commit barrier and a scalar definition. Assert that at most one incompatible publication becomes durable and that a retry checks the newly visible binding. Run it against the native and reference paths.

### P2-2. A new incompatible binding pair can replace a historical conflict

**Location.** Engine `migration_publication.h` lines 482–507 and Test Python `_migration_publication.py` lines 599–617. Both use the old pair's compatibility as a gate on reporting the proposed pair.

Recover a pre-guard history in which `A` and overlay `C` independently declared numeric `X.sample` using `D1` and `D2`. Both fields are unset. Recovery legitimately preserves the old pair. Now use an ordinary edit on `A` to replace `D1` with a new **string** definition `D3`. The prospective pair is `D3/string` versus `D2/number`. Because `D1` and `D2` already had different identities, the refusal branch is skipped. Taking reservations and recapturing the same pins does not change that decision. A string written by `A` can now flow into `C`, a behavior the historical numeric pair did not permit.

The replay exemption in the design at lines 779–789 applies to restoration of recorded effects. `D3` is a fresh ordinary publication of a new competing binding under CORE-152.

**Correction and closure.** Compare the old and new bindings on each side. Allow an unchanged historical pair to survive an unrelated edit and allow repair to a compatible pair. Refuse introduction of a different incompatible pair. Seed the distinct numeric identities through the historical fixture, reopen, confirm an unrelated edit succeeds, then verify that the string replacement reports both bindings, consumes no committed change and leaves the retained capture readable.

### P2-3. Native graph construction discards the required derived-concept conflict detail

**Location.** Engine `migration_publication.h` lines 394–404, `query.h` in `Descriptors::finish`, and `schema.h` in `definition_refs_direct` and `detail::conflict`. Shared Python `native/module.cpp` lines 565–573 preserves details only when Engine supplies them.

Let `A` define `Base` and `Derived extends Base`, with no `sample`. On overlay `C`, define `Derived.sample` as text. On `A`, propose numeric `Base.sample`. This is valid in the publisher's own schema. The prospective `C` graph now reaches two definitions of `sample` while resolving `Derived`. Strict graph construction throws `Damage::inconsistent` before the path comparison. The catch replaces that exception with a bare `migration_conflict`. The receiver, path, derived concept, slot and both definitions are lost. This is the affected-derived-concept qualification at design lines 914–923.

**Correction and closure.** Preserve the competing references and receiver context when the candidate's inherited definitions collide, or perform the binding comparison before strict descriptor construction discards them. Add the sequence to cross-provider conformance. Assert the stable reason, `C -> A`, `Derived`, `sample`, both UUIDs and representations, and unchanged versions.

### P2-4. An inheritance cycle composed across live layers escapes as Python `RecursionError`

**Location.** Test Python `_migration_publication.py` lines 569–595 and 687–692 introduce `_nearest_definitions` into ordinary publication. `_migration_schema.py` lines 354–360 recurses into every parent without tracking the active path. The provider's existing `schema.py` lines 203–213 has an explicit cycle check.

Create unrelated `X` and `Y` on `A`. On overlay `C`, commit `X extends Y`. On `A`, propose `Y extends X`. Each edit is acyclic in its own publisher view. Only the prospective live receiver contains `X -> Y -> X`. `_check_ordinary_fallback` traverses that candidate before the existing topology or map validation can return a database error. `_nearest_definitions` exhausts Python's call stack, and the guard's `NotAcceptable`/`NotThere` handling cannot classify the exception. The transaction unwinds, but the caller receives an interpreter exception for a modeled schema conflict.

**Correction and closure.** Detect an active inheritance cycle while computing prospective bindings and return a classified schema refusal. Keep repeated acyclic ancestry legal. Add the composed-cycle sequence to reference-provider coverage, asserting a database exception, no published change, and readability of both old views. Include an acyclic diamond as a positive control.

## 2. Invariant analysis

- **Ordinary no-head refusal.** For the direct and transitive cases with a valid prospective descriptor, Engine compares binding identity and representation without consulting stored field values. The new Core Python `layer_cases.py` cases assert the absent change, old versions, missing incoming definition and retained field state. A COW link terminates the applicable live path.
- **Reservation lifetime and ordering.** Engine builds sorted, deduplicated participant IDs, excludes writers already held and uses nonwaiting acquisition. `Session::commit` retains `direct_authorities` across `logical.make_durable`, installation and release. Reference `_reserve` acquires writers nonblocking, rechecks the participant set and releases partial acquisitions in `finally`. P2-1 occurs before either implementation enters this protected path.
- **Same-value attachment.** For replacement of an existing inherited binding, `old_parent` changes relative to `new_parent`. This takes the receiver fence even if a child's pending move would keep the same visible attachment value. The corresponding conformance case checks a busy writer followed by a conflicting retry. That test exercises an already attached definition.
- **Begin and publication pins.** Engine `transaction.h` line 497 records the Begin version captured by `start`. Engine `database.h` lines 2354–2361 obtain a separate current live capture for structural comparison. Lines 2472–2499 recheck participant topology, versions and generations when a fence is required. Lines 1493–1509 retain the transaction's original ancestry for the publication. A generation change under a required recheck invalidates certification. Missing or contradictory participant evidence in the registry walk prevents a positive certificate.
- **Refusal and durability.** The direct guard runs at `database.h` line 1456, before logical preparation, storage application or the durable Commit. A guard exception uses the pre-change rollback and writer-release branch. Begin and staging may already have existed under the normal journal protocol. A refused change has no committed schema/data publication or authoritative Commit.
- **Replay and fixture separation.** Engine replay resolves `header.base` through `state_->historical` in `database.h` around lines 4597–4647. The new guard is on ordinary live publication. The historical authoring route lives in Shared Python's separately built `tests/native_fixture.cpp`, with the `publish-legacy-map` command gated by `is_fixture_directory`. Test Python's bypass is a scoped patch in `tests/test_reference_map_order.py`. These fixtures continue to exercise reads of legitimately recorded historical conflicts.

## 3. Risks and next action

The state evidence is a static trace of the frozen revisions. The qualification sources cover same-value moves and stale transaction ancestry, but do not force the detached-scalar interleaving. Remediate the four findings on the alpha target, then rerun the stated closure cases and obtain focused re-verdicts on the corrected tuple.