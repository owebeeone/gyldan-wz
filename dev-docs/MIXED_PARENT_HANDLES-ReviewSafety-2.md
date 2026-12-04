## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| Prior P2-1 | One owner records adoption and allocates child order. | Re-traced creation of `X` on `[A, P]` with uncertain commit, followed by creation of `Y` on `[B, P]`. Only `A` can list `X` and only `B` can list `Y`. `P` has no ordinal that the attempts can reuse. A known `X` requires adoption proof from `A` and the recorded dependency on `P`; an uncommitted `X` stays invisible. Draft lines 404–417 and 430–462 separate owner recovery from child storage initialization. | Superseded by operator scope |
| Prior P2-2 | Traverse equivalent captured subviews once and share per-source streams. | Re-counted the 30-pair diamond at unchanged heads. The receiver and root bring the total to 62 subviews, and the edge count is `2 + 29 × 4 + 2 = 120`. The equivalent-subview rule also preserves different ancestry at the same local publication. Draft lines 105–135 and 487–504 address the original path expansion. | Closed |
| Prior P2-3 | Reconstruct receiver-bound effective history with per-occurrence limits. | Re-traced the original frozen/live root case. Under the revised winner rule, a newer eligible write to `y` by the same source `R` supersedes `R`’s earlier tombstone. With the revised fixture’s eligible `C@3` tombstone and COW branch first, `R@5`’s write to `y` is hidden while its new `z` produces one receiver-bound entry retaining `D.title`. `C@4` is outside the frozen cut and both paths share the `R@2` event identity. Draft lines 338–383 and 508–529 specify the progression the original draft lacked. | Closed |

## Changed-range analysis

`999949cb0f0d19d8414e60c78f2ccf61ac8f9dce..7943d61c1b42078323f03dd916c13484021521b6` modifies the design document alone. The revision adds causal inherited-write resolution, bounded graph and event traversal, occurrence-aware effective history, the query class-metadata split, owner-only child navigation with deferred Shared initialization, and the two worked examples.

The owner-only navigation and migration sections introduce one **new architectural root cause**. The draft extends which handles a schema publication can affect through live links, but leaves the existing safety-critical migration participant enumeration coupled to the narrower owner tree. This is independent of the prior secondary-ordinal recovery defect.

# Native handles with mixed parent links — Safety-axis review

**Review object:** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `7943d61c1b42078323f03dd916c13484021521b6`, blob `3d0ff8d930bce22d4fe221ea36787c38a456ad69`. Draft-stage review. Prospective target `main`, GyldanDB alpha, release slot unassigned.  
**Baseline:** The exact root and reference revisions below. Source evidence is revision-qualified.  
**Date:** 4 December 2026.  
**Axis:** Safety. Independent, adversarial, read-only review of visibility, recovery and migration. This report uses evidence collected independently of the other current-round axis.

**Verdict: NO-GO** — One P2 blocks. A schema publisher can approve a transition with an affected secondary-overlay receiver omitted from assessment and publication recheck.

## 0. Evidence base

I read the root instructions, the review-loop skill and generated Safety prompt, the complete committed draft, and the explicitly assigned original Safety report. Its SHA-256 matched `392B9F3D8E1341ED37697AFA6B9C1AA300D432258D9CBF5E4A706E3E138B38B7`. At entry and exit, the root object resolved as a commit, its draft resolved to the named blob, and every member’s pinned commit and current `HEAD` matched. The checkpoint changes one Markdown file. `git diff --check` passed for the reviewed range. The review traced state sequences statically.

| Repository | Revision |
| --- | --- |
| gyldan-wz | `7943d61c1b42078323f03dd916c13484021521b6` |
| gyldan | `0bd5385e1ddb3c7c78eb1f7ce23fc3eb467587ad` |
| gyldan-core | `f2305478717f8b80f56d044b4c008fffe1cda5cc` |
| gyldan-engine | `53901d62a03238bb02251edd756f87abb7d5b1b9` |
| gyldan-core-py | `8cdaf7d8b91072db6669c52f324e1dd74172fbaf` |
| gyldan-python | `777b2dc065629bf35355bea0a6c5d92370eb2221` |
| gyldan-test-py | `45e2b1489fe632aa4da58b79869718f162b0166a` |
| gyldan-shared | `29ecf672eed00660b03a4e6dfc80a367a3cb1741` |
| gyldan-shared-py | `8987b8896de26cddc2164c44b89704229290ad5d` |
| gyldan-catalog | `006c256a12771c791600989a469281354ffaaaf0` |
| gyldan-journal | `6ba51a0a1eaadd9a6978ad4d959d2fbbf85dcde8` |
| gyldan-mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |
| gyldan-store | `955a6540818ab89589de968464f86e2ce41c99b6` |
| gyldan-query | `2acc9a6e1a669c3f8dd064178b1037b021b65cc2` |
| gyldan-docs | `38cba30e4c4fe1537c2864efc2fa307e8cd31376` |

- For visibility and history, I checked CORE-130–138, CORE-146 and CORE-148, the Core history API, Python’s ordered-parent and per-layer history contract, and the Engine Memory plan’s M5. I traced Engine `transaction.h:494–498`, `model_view.h:406–489` and `database_history.h:189–214,269–304`.
- For recovery, I checked CORE-13 and CORE-141–143, SHR-65–69, CAT-21 and CAT-26, Engine `database.h:3700–3795` and `replay.h:127–153`, Shared `native_replay_plan.h:310–382,456–481` and `native_open.h:1620–1628,1825–1859`, and the workspace journal-upgrade design.
- For migration, I checked CORE-150–151, the public migrations guide lines 123–200 and 259–292, and Engine `database.h:1710–1760,1979–2069,2346–2494`, `migration_publication.h:238–279`, `migration_resolution.h:72–92,275–315` and `query.h:319–357`. The current single-parent regression `tests/database_test.cpp:338–409` establishes that a parent publication can be blocked by an affected overlay’s local state.

## Problem, requirement provenance, and scope

The operator requested mixed native parent links with immutable captured provenance, pinned transactions, effective history and durable replay. Native creation currently has one direct parent. The proposed ordered graph addresses that limit while representing unequal cuts of a shared ancestor. The operator authorized owner-only navigation and a record-local migration example that preserves existing migration guarantees. CORE-150 and the current guarded-publication implementation make assessment coverage and stale-token revalidation part of those guarantees.

The blocker concerns Engine migration admission and its provider’s capture of affected receivers. A design correction can use authoritative owner-issued adoption records and the stored forward links. Public secondary-parent opening and child listings stay owner-only. Exact API and encoding choices remain deferred. The design and review documents are the only authorized deliverables. Member code and the separate alpha release are reference-only for this review.

## 1. Findings

### [P2-1] Owner navigation can omit an affected receiver from migration approval

**Location and invariant.** Draft lines 24–32, 253–282, 399–412 and 531–546. The migration publisher must assess every affected live receiving view and revalidate those pins before publication. Engine `database.h:2381–2414` builds descendant participants by reading the publisher’s child registry and continuing through overlay children. Its recheck rebuilds that set at `:2469–2494`; `migration_publication.h:259–279` records bindings for the resulting participants. Writer selection over a set of already identified participants cannot establish the set’s completeness.

**State sequence and impact.** Create sibling handles `A` and `P` under a root. Create `C` with owner `P` first and a live secondary link to `A`. `P` has no `Reading` definition. `C` follows `A`’s version 1 definition and adds a record with a valid version 1 value that fails the strict version 2 conversion. `A`’s own records pass. The owner-only registry walk from `A` cannot see `C`. Running the same incomplete walk during recheck cannot detect the omission. The draft therefore permits a complete, eligible assessment and durable publication on `A` without the blocking receiver scan or receiving binding. `C` then follows the new definition and fails when it reads or queries the previously readable record. The read refusal catches the mismatch after publication. The existing single-parent gate catches a blocking overlay condition before publication.

**Required correction and closure.** Define how migration admission establishes and rechecks the complete affected set across live paths, including receivers owned elsewhere, and how it refuses when that coverage cannot be established. Durable owner adoptions plus forward-link inspection are one feasible source of evidence. Preserve the owner-only public listing and the established COW cutoffs. Qualify the sequence above, requiring the blocking report to identify `C` and leave `A` unchanged. In a second-session variant, create or change the affected receiver after assessment and require revalidation to reject the stale approval. Include an otherwise equivalent COW-only receiver to check that its frozen definition stays intact.

## 2. Invariant analysis

- **Adoption and replay.** Owner adoption supplies a durable proof before the child is exposed. Restoring that proof can precede initialization of the child’s Shared segments. For known-child replay, a newer source prefix can satisfy scheduling while each branch still resolves its exact recorded checkpoint. Missing versions or mismatched topology require refusal before dependent state is exposed.
- **Temporal order and projection.** In the worked graph, `R@10` precedes `B@8` and `R@20`. `A@3` follows both from its Begin capture. `C`’s first `B` branch orders the independent `B@8` before `R@20`. The graph admits the latter only through `A`. The resulting receiver shows `label = 'A'` and `rate = 20`, while either projection of the frozen `B` subview shows `label = 'B'` and `rate = 10`. The compact stream shares the `R@10` admission and retains the separate root bounds.
- **Migration on read.** Given an applicable exact approval and the captured target, the worked example’s conversion has a viable receiver-local write boundary. Native migration materialization attaches to `read.owner`, the query reader materializes before evaluating predicates, and the class descriptor view retains its existing selection rules. Read-only admission, rollback, committed receipts, and converter-free replay follow the existing contract. The example’s owner-live link leaves the secondary-live publication case untested.
- **Upgrade.** The design preserves exact historical parents and bases and requires a tested conversion route for each shipped journal format when encoding changes. Normal recovery remains responsible for rebuilding derived storage.

## 3. Risks and next action

Exact capture encodings and validation of embedded evidence remain future design decisions. The findings above concern the current draft only. File this report for the reviewed checkpoint and return the migration-publication blocker to the operator under the one-round stop rule.
