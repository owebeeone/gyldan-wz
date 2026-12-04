## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| Safety P2-1 on `7943d61` | Discover and fence affected live receivers through committed definitions, independently of owner-only child navigation. | Re-traced the original `A`, `P`, `C` sequence. `P`’s committed adoption makes `C` discoverable. Its live secondary link to `A` changes `C`’s effective schema. The detached trial converts `duration_seconds = 3` and leaves `quality = -1`, which violates v2. The report identifies `C` and blocks publication. A COW-only receiver keeps v1. A birth or relevant write before the final recheck invalidates a stale approval. After the recheck, the required writer and admission coordination fences those changes through the publisher commit. Draft lines 341–413 and 713–728 cover the original counterexample. | Closed for the original counterexample. The distinct structural fallback case below remains open. |

## Changed-range analysis

`7943d61c1b42078323f03dd916c13484021521b6..04d438e23adbec10ee93793c2eb245028e29fdc0` changes the design document alone. It adds strict-default migration approval, committed-definition discovery, detached assessment, publication fencing, and a recovery workflow. It also uses both recorded merge captures as causal evidence while keeping receiver eligibility tied to the destination view. The two earlier worked examples, owner-only child navigation, and deferred Shared initialization remain.

The changed range introduces one **new architectural root cause** in approval coverage. It describes detecting changed receiver schemas and validating present records, but omits the existing structural check for future inherited writes into a receiver whose own binding stays unchanged. That check can use the same committed-definition scan.

# Native handles with mixed parent links — Safety-axis review

**Review object** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `04d438e23adbec10ee93793c2eb245028e29fdc0`, blob `5b480f2537bbe58e9761199ab4737b1d12a73ccf`. Draft stage. Prospective target `main`, GyldanDB alpha, release slot unassigned.  
**Date** 4 December 2026.  
**Axis** Safety. Independent, read-only review of migration, visibility and recovery.

**Verdict: NO-GO.** One P2 blocks. The approval rule permits a publication that creates an incompatible live fallback into an unchanged receiver binding.

## 0. Evidence base

I read the workspace guidance, review-loop skill, generated Safety prompt, complete committed draft, and assigned prior Safety report. The prior report’s SHA-256 matched `F9C5ABE62E3A10B4BA068D237BD3CB81D9E55EDAD08109321AA2DEF21AC1E9D0`. At entry and exit, the root commit and draft blob resolved as assigned and all pinned member commits resolved exactly. I read design and source evidence from SHA-qualified objects. The checkpoint changes one Markdown file and `git diff --check` passed. The counterexamples were traced statically. I inspected the existing regression source without running tests.

| Repository | Immutable revision |
| --- | --- |
| gyldan-wz | `04d438e23adbec10ee93793c2eb245028e29fdc0` |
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

Principal evidence was `dev-docs/MIGRATION_CONTRACT.md:884–904,969–1040`, Core `REQUIREMENTS.md:601–610`, Engine `database.h:2346–2494,3157–3185`, `migration.h:505–545,695–698`, `migration_publication.h:345–346,436–454`, and `tests/migration_test.cpp:299–369`. Recovery and ordering evidence included Engine `database.h:1439–1457,1538–1563,3982–4004,4162–4198`, Shared `authority.h:250–284`, `outcome.h:77–120,150–198`, `native_replay_plan.h:310–382`, and the workspace journal-upgrade design.

## Problem, requirement provenance, and scope

The operator requested ordered mixed native parent links with exact captures and durable replay. The latest authorization covers strict-default approval, committed-definition scans across secondary and transitive live links, detached assessment, and a publication boundary that excludes changes invalidating approval. The current engine’s owner-chain enumeration cannot find a receiver owned elsewhere. Scanning committed definitions for their actual links addresses that problem while preserving owner-only navigation.

The proposed expansion must preserve the existing safety rule for future inherited writes. The Engine preparation and publication guards enforce it using provider-supplied captured views. Applying that rule to the same forward-link scan requires neither a dependency index nor a new independent verifier. This review covers the design and review evidence. Member repositories are reference-only.

## 1. Findings

### [P2-1] An unchanged receiver binding can admit incompatible future writes

**Location and invariant.** Draft lines 341–369 make a change to effective schema the stated reason to include a receiver and describe checking present records. Lines 375–396 recheck that assessed scope. The migration contract also requires rejecting a newly incompatible live fallback when the receiver’s effective binding remains unchanged and its current slots are empty or masked. This applies to guarded migrations, compatible direct schema edits, and schema-changing merges. The existing Engine structural check reports a blocking `migration_conflict` without a record row. See `MIGRATION_CONTRACT.md:969–981`, `gyldan-engine/include/gyldan/engine/migration.h:505–540,695–698`, and `gyldan-engine/tests/migration_test.cpp:299–341`.

**State sequence and impact.** Create sibling handles `A` and `P` over a root containing the `Instrument` concept and one shared `Instrument` record. `P` owns `C`, which also follows `A` through a secondary overlay. In `C`, define optional `sample` as a string and leave the record’s slot empty. `A` has no `sample` definition yet. Now propose an optional numeric `sample` on `A`, leaving all slots empty. `C`’s local definition still wins, so its effective binding has the same string type before and after. The committed-definition scan can find the edge while the described schema-change and record checks find nothing to block. After publication, an ordinary `A` write of `sample = 7` is valid on `A` and can reach `C`’s empty slot through the live link, despite `C`’s string binding. Transaction pinning preserves captures taken earlier. The defect appears in a fresh capture. A read-time refusal would surface the problem after durable publication.

**Required correction and regression.** Include receivers when a proposal changes which future ancestor writes can reach a binding, even if the receiver’s own effective schema stays the same. Require the current structural compatibility proof over relevant live paths, and bind and revalidate that proof under the existing publication fence. Carry it through the compatible intermediate schema and schema-changing merge paths. Port the pinned empty scalar and keyed fallback fixture to the secondary-overlay graph above. Under either validator policy, require a blocking report identifying `C` and the affected binding with no offending record, and verify `A` remains unchanged. Exercise a transitive live path and an otherwise equivalent COW-only receiver.

## 2. Invariant analysis

- **Known child and fenced admission.** A prepared birth supplies no participant. The committed owner record proves adoption even when Shared has deferred child initialization. An unavailable required view makes assessment incomplete. For the original case, a competing birth through `A`’s live path must share `A`’s admission authority before its owner publishes. An ordinary write or merge into an already affected unit must contend on that unit’s writer authority. This covers the original race without changing public child enumeration.
- **Policy and recovery.** Current `retain_existing` permits an untouched stored validator failure, while a new assignment or failed required conversion still blocks. The proposed `require_repair` default changes approval intentionally. The playbook distinguishes pre-write rollback from uncertain durability. Shared’s outcome resolver can establish committed or trusted aborted evidence for the original attempt. A missing journal, missing attempt, or contradictory evidence cannot prove noncommit. Independent repair or backfill commits survive a later publisher or receiver rollback. See Engine `migration.h:1229–1276` and Shared `outcome.h:77–120,150–198`.
- **Merge and captures.** In the selected-merge example, `B@1` precedes `R@1` through the saved source capture and `R@2` through root-local order. That proof gives `R@2`’s `x = 3` precedence in the fresh receiver even though only `z` was copied from `B`. It leaves the earlier fixed capture at `x = 1`. The draft retains the two captures for live reads, history, and replay, and confines write eligibility to the receiver’s recorded graph and the logged merge effects. Shared-subview traversal preserves that graph without expanding each ancestry path.

## 3. Risks and next action

Exact capture encoding and the associated journal-upgrade qualification remain deferred. File this report for the reviewed commit and return the structural fallback blocker to the operator under the one-round stop rule.
