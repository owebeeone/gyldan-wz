# Mixed Parent Handles Slice 3 — State Review

**Verdict: NO-GO.** Open findings: **P0: 0 · P1: 0 · P2: 1 · P3: 1**.

Target: **`main`, GyldanDB alpha**, release slot unassigned. No backport target supplied.

## Reviewed object and integrity

Reviewed `E:/projects/limbo/gyldan-mixed-parent-verification`, independently and peer-blind. No peer report was consulted. Read-only inspection only: no builds, tests, writes, or landing operations.

| Repository | Baseline | Reviewed revision |
|---|---|---|
| Workspace | `bb5952dde4e9c923bc0e5c90fbf59d9d7ab03330` | `aed260f7fda46170a9b48dc10398e7d1e650afe2` |
| Catalog | `006c256a12771c791600989a469281354ffaaaf0` | `ab67190a647ac982dc4aa973a2f81451e2c06372` |
| Engine | `53901d62a03238bb02251edd756f87abb7d5b1b9` | `f2f60e7b2d541867492fb74302d739a1e4619de9` |
| Memory | `13085fcf308dfc1a213bddfdc36d5f7582015865` | `6c82b116c880b643f92472436249176a9ad2c72c` |

Start and end checks matched this tuple. Final `gwz status --json` reported `clean: true`, zero errors, and no dirty members or lock mismatches.

## Problem provenance and authorized scope

The controlling [implementation plan](E:/projects/limbo/gyldan-mixed-parent-verification/dev-docs/MIXED_PARENT_HANDLES_IMPLEMENTATION.md:583) assigns native captured graphs, causal winner semantics, history, replay, admission checks, and Catalog parent ordering to Slice 3. The concrete requirement is to replace chain-shaped ancestry and first-match inheritance while preserving exact captured occurrences.

Engine, Memory tests, and Catalog changes fit that scope. The all-COW composed concept-cycle check applies only to multiple-parent births, consistent with the operator’s explicit scope. The detached first-attachment race is explicitly deferred and does not affect this verdict.

## P2-1 — Repeated equal assignments lose the causal rewrite

**Location:** [transaction.h](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-engine/include/gyldan/engine/transaction.h:835), particularly lines 835–859.

`prepare()` considers only a slot’s last operation, but promotes an equal local assignment into `equal_writes` only when `first_assignment` is true. With two assignments to the same slot, the first fails the last-operation test and the last fails `first_assignment`. Consequently neither becomes the committed causal write.

**Violated invariant:** CORE-68 says the last assignment is the transaction’s write. The accepted implementation plan requires equal local rewrites to retain their actual writing change when another effect publishes. The reference provider implements that rule over final edits in [storage.py](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-test-py/src/gyldan_testing/storage.py:106), regardless of assignment count.

**Static counterexample**, extending Core’s existing `equal-value-rewrite` fixture:

1. `R` commits `x=1`.
2. `C` freezes `R`, then commits `x=2`.
3. `D` links first to overlay `R`, then to COW `C`.
4. `R` commits `set(x,1); set(x,1); set(z,5)`.

Expected: `D.x == 1`, as with the existing fixture’s single `set(x,1)`.

Actual code path: both `x` operations are dropped; only `z` publishes. The `x` cell retains its old `last_write`, so `C`’s write still causally supersedes it. [The resolver](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-engine/include/gyldan/engine/model_view.h:503) therefore returns `D.x == 2`. Journal replay preserves the incorrect dropped decisions.

**Impact:** Adding a redundant accepted assignment changes inherited read results and produces native/reference divergence.

**Required correction:** Determine equal-write promotion from the final slot assignment independently of whether earlier assignments exist. Preserve the existing rule that an entirely unchanged transaction consumes no publication number.

**Regression:** Extend the Core corpus and native Memory/replay coverage with repeated equal assignments and an intermediate different value restored to the original value. Verify point reads, keyed enumeration, query results, effective history, final replay decisions, and journal-only replay. This counterexample was statically traced; it was not executed under this review’s restrictions.

## P3-1 — Engine requirements retain the superseded state model

**Locations:** [REQUIREMENTS.md](E:/projects/limbo/gyldan-mixed-parent-verification/gyldan-engine/dev-docs/REQUIREMENTS.md:306), ENG-48 and ENG-131/132.

ENG-48 still requires scanning parents until the first entry. ENG-131/132 still describe one number per layer, a parent chain, and journal versions encoded as UUID/change pairs. These conflict with the new ENG-88, CORE-131/134/137, and implemented captured-graph semantics.

**Consequence:** The normative Engine specification gives contradictory instructions for implementing reads and replay.

**Correction and check:** Update those clauses together to describe captured occurrences, canonical graphs, and causal winner selection; review remaining chain-shaped claims for the same inconsistency. This is nonblocking documentation debt.

## Native state, replay, and pin checks

No additional State blocker established:

- Creation checks composed concept ancestry before `make_storage()`, journal recording, or owner adoption. The regression covers all four link-mode combinations, allocation counts, unchanged journals, and preserved creation ordinals.
- Owner adoption validates exact owner capture and ordinal progression; secondary parents do not gain listing authority.
- Capture construction memoizes live handles, preserves frozen subgraphs, and resolves occurrence-specific bounds.
- Winner selection discards dominated candidates as a set; history reconstructs receiver-bound prefixes and bounds selected-layer admissions.
- Replay dependencies include every child-link capture and merge source. Close replay explicitly retains the prior capture, preserving COW edges and repeated ancestor occurrences.
- Catalog comparisons preserve parent order while separately detecting duplicate membership.

Owner-reported suite totals were contextual evidence only, not independently rerun or certified here.

## Shared durability and publication fences — residual gate

Slice 3 does **not** establish file durability or cross-process admission correctness. Existing authority reservation primitives are present, but Shared still contains single-parent paths, including `native_replay_plan.h:209` and `native_open.h:1414`.

Slice 4 must independently qualify owner-journal authority, failures around child/owner publication, deferred initialization, retention of every required occurrence, and two-session birth/publication-fence interleavings. Heap ordering and Memory tests cannot discharge those obligations.

## Old-journal conversion — residual gate

The current Shared implementation recognizes records 1 and 2 as upgrade-required, but not records 3 (`unit_files.h:20`). Shared-py’s converter still declares `current = 3` and reports records 3 output.

These are planned Slice 5 work, not additional Slice 3 findings. Before landing the atomic set, require tested conversion from every shipped journal format, recognized-old refusal without modification, converted migration metadata/digests, preserved legacy-merge results, and recovery from converted journals alone.

**Acceptance requires closing P2-1 on a revised settled tuple. Slices 4–5 and release qualification remain separate gates.**