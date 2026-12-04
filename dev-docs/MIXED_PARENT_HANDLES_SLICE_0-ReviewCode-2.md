# MIXED_PARENT_HANDLES_SLICE_0 — Code-axis re-verdict 2

**Verdict — NO-GO on the corrected range.** The five original in-scope counterexamples are corrected in the source. One new P2 blocks acceptance. On a transitive overlay, native conflict reporting can reverse the binding identities and identify the wrong ancestor. One new P3 concerns reference-provider memory use. Code/State P2-1 remains **OPEN, DEFERRED** by operator direction and does not contribute to this verdict.

**Target and date.** `main`, GyldanDB alpha, release slot unassigned. 5 December 2026. New findings by severity: P0 0, P1 0, P2 1, P3 1.

## Prior-finding closure table

| Code finding | Disposition | Original counterexample on the corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Document the detached-definition race | The first scalar attachment and concurrent effective change to the detached definition can still pass separate probes. `dev-docs/DETACHED_DEFINITION_ATTACHMENT_RACE.md` records the interleaving, typed-read consequence and two-writer closure test. | **OPEN, DEFERRED** |
| P2-2 | Use the effective slot delta | Native `transaction.h` lines 788–814 and 850 share the publication predicate with preparation. Reference `map_order.py` line 650 supplies both certification and commit. An ordinary equal scalar assignment drops, with or without a real data write. Effective same-value map placement and explicit ownership changes survive the predicate. Core Python `layer_cases.py` lines 71–88 and 258 exercise both sides. | Original sequence corrected. Focused checks reported passing. |
| P2-3 | Exempt an unchanged historical pair | Native `migration_publication.h` lines 516–525 and reference `_migration_publication.py` lines 599–617 compare each proposed binding to its own predecessor. The unrelated edit passes, replacing numeric `D1` with string `D3` against local numeric `D2` refuses, and rebinding to `D2` repairs the pair. Core Python `layer_cases.py` lines 35–66 supplies the assertions. Shared Python `test_core_provider.py` line 320 exercises reconstructed history. | Original sequence corrected by static retrace. Native replay result pending at review cutoff. |
| P2-4 | Retain evidence for a derived-concept collision | For the original direct overlay, native `migration_publication.h` lines 415–436 retains the local `Derived.sample` text and incoming `Base.sample` numeric definitions. Lines 516–531 report the two bindings against the root. Core Python `layer_cases.py` line 90 checks the reason, roles, path and unchanged versions. | Original direct sequence corrected. New transitive case below. |
| P2-5 | Give a demonstrated structural conflict precedence | Native `database.h` lines 2577–2590 now checks live bindings before the protected tail. Reference `_migration_publication.py` lines 714–723 does the same on recheck. The headed replacement returns `migration_conflict` with both bindings. A required-tail-only addition still returns `SchemaChanged`. Core Python `layer_cases.py` line 136 exercises both. | Original sequence corrected. Focused checks reported passing. |
| P2-6 | Detect a back-edge on the active inheritance path | Reference `_migration_schema.py` lines 354–369 detects `X → Y → X`. `_migration_publication.py` translates it to `migration_conflict`. The conformance case at `layer_cases.py` line 111 first commits a legal diamond, then refuses the composed cycle and reads both earlier schemas. | Original sequence corrected. Focused checks reported passing. |

## Evidence and changed range

I verified these revisions at entry and exit with `gwz --target '@all' forall -- git rev-parse HEAD`. `gwz status --porcelain` was empty both times.

| Repository | Prior review | Corrected revision |
| --- | --- | --- |
| Workspace | `784f67a` | `4e9f344d0205f154d51835b20dfd477951b78f91` |
| Engine | `92a16d6` | `4e192bd20ce12fc32db58c94189ddb92b22973a9` |
| Core Python | `7309817` | `d9dc4d18b1d484fd2bcccbc6248d73df8c6d6efc` |
| Test Python | `7fff7b3` | `6738e8088e7b1a69bf2488e24dcf409efc849a5d` |
| Shared Python | `885bf3e` | `5970c71bd1ef843d9f4d967d7e170404de1ccb8b` |
| Core | Unchanged | `f5db1500cbf5231defa08ece45459b1ff20dd419` |
| Docs | Unchanged | `09c2d94d3286b5f3aea31d47b85ff3905c90c0b0` |

I inspected the diffs, ordinary commit callers, both effective-edit predicates, schema ancestry traversal, binding lookup, pin order, fixture seams and regression assertions. I made no writes and ran no tests or builds. The lane owner reported **39/39 focused reference checks passed**, the native extension rebuilt with the existing local MSVC `/wd4702` workaround, and **8/8 native checks passed so far**. The native replayed-legacy and map replay results and the corrected full reference result were outstanding at that update.

The operator authorized the five corrections under the accepted single-parent Slice 0 design and explicitly deferred the first-attachment race. CORE-152 and the design’s structural compatibility section require accurate binding identities and a live path. The changes reuse existing transaction, schema and fixture mechanisms. The targeted legacy fixture substitutions let existing map tests continue to exercise pre-guard states. No additional format, dependency or topology work is necessary for the outstanding diagnostic correction.

## New findings

### P2-7 — Native diagnostics can reverse the conflict across two identical overlay views

**Location.** Engine `database.h` lines 2443–2445 sorts pins by handle UUID. `migration_publication.h` lines 370–379 flattens competing declarations for an ambiguous prospective concept. Lines 516–531 compare every receiver candidate with the first same-named ancestor candidate chosen by `migration.h` lines 63–68.

**Reproduction.** Extend the corrected P2-4 test with a third handle. Root `A` owns `Base` and `Derived extends Base`. Its overlay `C` defines text `Derived.sample`. Create an untouched overlay `E` of `C` whose UUID sorts before `C`’s UUID. Native system UUIDs are v4, so this is a valid pin ordering. Now attempt to add numeric `Base.sample` at `A`.

Both `C` and `E` have the identical prospective list of competing declarations for `Derived`: local text from `C`, then inherited numeric from `A`. Native visits `E` first. Its numeric candidate compares unequal to the first candidate on `C`, text. The code throws with path `E → C`, **receiver numeric, ancestor text**. `E` introduced no override. The live fallback that causes the refusal is the numeric definition at `A` behind the text definition at `C`. The reported path omits `A` and assigns the incoming definition to the receiver. The original test with only `A` and `C` cannot encounter this order.

**Impact and closure.** Publication still refuses. The public error directs the caller to the wrong side of the conflict, contrary to CORE-152 and design lines 540–544. Resolve the nearest genuine conflict before using an ambiguous ancestor as evidence, or preserve declaration provenance during comparison. Run the three-handle case with both UUID orders. The diagnostic must identify the receiver’s text binding, `A`’s numeric binding and a live path reaching `A`. All three versions must remain unchanged. This is a localized diagnostic defect in the new fallback collector.

### P3-1 — Reference candidate collection retains one descriptor per inheritance path

**Location.** Test Python `_migration_schema.py` lines 354–360 and `_migration_publication.py` lines 585 and 599.

In a legal concept diamond, `_definition_candidates` yields the shared base’s declaration once for each path. A chain of *n* diamonds yields the same declaration `2ⁿ` times. The corrected guard retains all copies in a tuple and sorts them again for each live ancestor. The previous nearest-definition lookup retained a single result per name. The new behavior can make an ordinary schema check allocate substantial memory for a small set of distinct declarations.

Visit each completed concept once per projected concept traversal, retaining the active path for cycle detection and preserving distinct declaring concepts. A chained-diamond regression can count visits or returned declarations and verify that a genuine conflicting declaration remains visible. This finding is nonblocking.

## Next action

Remediate P2-7 and verify both UUID orders on the native path. Record the remaining corrected-tuple gate results separately. Keep the detached-definition race open under the operator’s documented deferral.