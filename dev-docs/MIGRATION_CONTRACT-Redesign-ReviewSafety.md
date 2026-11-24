# Migration contract redesign — Safety-axis review

**Review object** — Phase 0 migration contract, controlling implementation plan, redesign record and status at root `baf427c8cc61bbf3b325e2c42c6578e4b0bff8af`.  
**Historical comparison** — Root `e94990210558b8980c65015fe6c33d4ed7ddb216` and its filed reviews.  
**Target** — `main` for alpha.  
**Date** — 25 November 2026.  
**Axis** — Independent, adversarial, read-only review of transaction ownership, durable state, captured reads and recovery.

**Verdict — NO-GO.** Two P2 findings block the freeze. The original overlay durability and COW recovery counterexamples close under the operator’s redesign. The remaining corrections fit the authorized Engine and Shared design.

## Prior-finding closure table

| ID | Disposition | Original counterexample retraced on the revised contract | Status |
| --- | --- | --- | --- |
| Safety P1-1 | Separate captured cursor evaluation from live attachment | Capture a cursor, convert through a live alias, edit the converted value to `17`, and resume the cursor whose baseline is `5`. Lines 799–811 require the captured baseline, preserve the accepted edit and receipt, and refuse a stale conflicting attachment. | Closed in contract. G5 pending. |
| Safety P1-2 | Permit transient conversion from closed and retained captures | A closed overlay with a local `125`, or an endpoint retaining unread pending state after an unknown commit outcome, can convert from its retained capture without acquiring a writer or deciding the outcome. Lines 766–774 preserve the refusal for an open, genuinely read-only endpoint. | Closed in contract. G7 pending. |
| Safety P2-1 | Check pending old-epoch inputs at admission and final preparation | Change assessed `125` to pending `61` before staging. Lines 929–938 reject the changed old input and preserve unrelated writes. Successful post-stage target writes remain in the target epoch. | Closed in contract. G6 pending. |
| Safety P2-2 and Consistency P2-10 | Guard the first facade and provider mutation points | A callback tries to begin or commit on another endpoint, assign into a warmed scalar buffer, and edit a warmed collection. Lines 737–756 require refusal before any of those mutations, including before deferred flush. Detached target edits remain available. | Closed in contract. G2 pending. |
| Safety P2-3 | Invalidate lens reuse on effective schema and transition changes | A lazy transition preserves a property's storage binding while changing the value a lens uses. Lines 831–838 invalidate the selection in the publishing view and inheriting overlays while preserving an unchanged COW capture. | Closed in contract. G5 pending. |
| Safety P2-4 | Preserve COW creation ancestry under local migration | A child keeps the captured `"original"` title and its own duration override while applying a local proposal. Lines 970–979 bind its data and migration authority to birth ancestry plus local state. A fixed pre-transition child view retains its graph and values. | Closed under the replacement rule. G8 pending. |
| Safety P2-5 | Bind staging to opaque runtime, endpoint and active attempt | Copy a database directory, preserving logical IDs and Version pairs, or replace the caller’s transaction at the same base. Lines 698–705 and 865–875 require the original runtime, endpoint and exact attempt before authority acquisition or mutation. | Closed in contract. Direct provider coverage pending. |
| Safety P1-3 | Commit accepted converter outputs as ordinary overlay-local writes | With the parent still lazy, let the overlay compute `5`, commit, change the host input to `6`, then reopen. Lines 877–897 require the committed local `5` with no rerun or parent write. A later parent assignment or tombstone is shadowed. Compatible untouched fields still inherit. This also holds for an assignment equal to the inherited value. | Closed in contract. G7 pending. |
| Safety P2-6 | Remove post-birth parent authority from local COW publication | Create grandchild C under P before P2. Publish C’s local migration and rebuild with P as a dependency-only input. Lines 970–977 require C’s birth prefix and its own journal. P2 is unnecessary, so damage outside the required prefix cannot prevent validation of C’s local transition. | Closed in contract. G8 pending. |
| Consistency P2-9 | Commit exact schema edges separately and execute the record path in one candidate | Publish local A→B→C→D independently. Every intermediate graph has a real committed child Version. Lines 899–917 let an A record use each detached validated result as the next input. Failure at D attaches none of the record batch. | Original coordinate issue closed. P2-7 below concerns the distinct final slot projection. |
| Consistency P2-7 and P3-3 | Specify digest preimages and the normalized proposal name | An independent canonical JSON/SHA-256 probe reproduced the missing-slot, full-key-set, deduplicated read-set, both scan and final assessment goldens at lines 339–346. Contract lines 671–676 specify default `migration`. The split and validator examples supply `split_duration` and `tighten_estimate`. | Closed for the prior digest and name counterexamples. Provider qualification pending. |

## Changed-range analysis

The range changes the contract, implementation plan and status, adds the operator-authorized redesign record, and files the two historical second-round reports. Member revisions are unchanged. The redesign replaces synthesized inheritance with owned converter outputs, removes COW adoption coordinates, describes separately published exact edges and detached record composition, defines canonical digest bytes, and extends callback guard coverage to facade buffers and assessment sinks.

P2-7 is newly exposed by composing an exact path across removal and rebinding. Its correction is a bounded candidate projection rule within the planned attachment path. P2-8 concerns the replay scope of publisher-stored descendant evidence already present in the preceding draft. Neither requires reopening the operator’s overlay or COW decisions.

## 0. Evidence base

I read the workspace instructions and review-loop skill, including the canonical reviewer template. The workspace had no `dev-docs/CurrentProgramCheckpoint.md`, `dev-docs/AgentProcessRules.md` or `dev-docs/GwzProcessOptimization.md`. I read the committed documents with `git show HEAD:<path>`, compared the historical and current roots with `git diff`, and inspected numbered member source and requirements. A read-only `python -B` standard-library probe independently hashed the prescribed nested fixture, supplying the second read twice and out of order. It reproduced all six specified digests. No build, provider test or file change occurred.

At entry and exit, `git rev-parse HEAD`, `git status --short --branch`, `gwz status` and `gwz forall -- git rev-parse HEAD` reported the same clean workspace on `main`, three root commits ahead of `origin/main`, with this exact tuple.

| Repository | Revision |
| --- | --- |
| Workspace | `baf427c8cc61bbf3b325e2c42c6578e4b0bff8af` |
| `gyldan-base` | `53c9dcec981e170aa08dbd3b53dd3b5beb290949` |
| `gyldan-bigint` | `24aa96ee1f7c7046dbdef35d377d179f554b3dc0` |
| `gyldan-key-encoding` | `cd646cc2c128a7c7579f9d84aa8ecf483dc9b851` |
| `gyldan-store` | `45d14a610dafcb2480515f02e972f84be58a94b6` |
| `gyldan-generations` | `22d76c95ecee5357534fccdf6fe5b88d6508061e` |
| `gyldan-bplus-tree` | `26985a9f43c3328cca7839af0489c274da923e63` |
| `gyldan-grow-list` | `f9895f7a8b693210ac92549d468fac4e49bbb50c` |
| `gyldan-object-table` | `f4e8dfb73dbe624a2651cdbc036bbd765751e9c2` |
| `gyldan-files` | `f0a23423e9cb8da38e69aa5cd336bbc2fc626a74` |
| `gyldan-catalog` | `04816e6301950a99e658d45168c12d7d50e781e1` |
| `gyldan-journal` | `a448acb4ef589ab84107519b6c6dd6729bf4f934` |
| `gyldan-mapped` | `fd40089a8021dfe70cb1ae769702441c6da37a6b` |
| `gyldan-core` | `0d134391ac8f62cebfa414265cf1f09c63831c2e` |
| `gyldan-engine` | `848acfb7922505f194eddffc9ed56b5a354e2db1` |
| `gyldan-memory` | `494eef36e6817aaf2e094ccb2b64d3b7cb2654e0` |
| `gyldan-shared` | `6a54f4e454c1e0b3c655d4093420aea85a85ea8e` |
| `gyldan-core-py` | `1d21acef1d4d5713197ffbfd575958b35e799e3a` |
| `gyldan-test-py` | `06661aa44af913e5b0596c88d04aa60ac47ed324` |
| `gyldan-python` | `fff5637ae41d1a43f64ffd57c247e41bfbc0fb83` |
| `gyldan-radix-map` | `20e5c2f3018ff41c6edf0ec8b463333126ffcdce` |
| `gyldan-testing` | `8269484e23f6838888372458a946cfa363d006d0` |
| `gyldan-gci` | `191cb26824c76b5cfebdeb2c218812e76da09836` |
| `gyldan-query` | `88161fc32c60a0a944f27cbdde1fef0d5344a919` |
| `gyldan-log` | `2029b923b3643fc619d207011a98edf04e2bdb0d` |
| `gyldan-shared-py` | `2bbba89b6c8b73c5f2d10012fdc3e4598e1c0f85` |
| `gyldan-docs` | `d2600a35b092eb0a0453dcaa731738bdd30ed861` |
| `gyldan-validator` | `b4e743802bf00b95467a3dcaeafa888de242d85d` |
| `gyldan` | `572a862a408fecc6d9dc3f708e0c76089a5c5eef` |
| `gyldan-json` | `003b4391254767ec352d0121bd9c9c8c33a7907a` |
| `gyldan-fsmon` | `6a292d090b134afc08fdc767ea392f471f740c18` |
| `gyldan-space-probe` | `e58448ba3a9be6b63ed7e794038c2dd8f7b43a7d` |

## Problem, requirement provenance, and scope

The operator authorized application schema evolution within an existing concept. The required outcomes are stable record and concept IDs, preserved history, stored Python source and class tied to exact definitions, detached preflight before a writer, and publication of the schema and Migration record in the caller’s explicit transaction. Live conversion belongs to that transaction. The redesign retains ordinary overlay ownership, COW birth ancestry, separate exact schema publications, and independently validated direct-parent merge hops. These are operator decisions. The vocabulary encoding, digest composition, and admission implementation are proposals reviewed against those decisions. [Approved implementation boundary and requirements](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:9>), [Redesign record](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT-Redesign.md:3>).

The authorized implementation members are Core, Engine, Core Py, Python, Test Py, Memory, Shared, Shared Py, and user documentation in `gyldan`. Validator, Query, Journal, Catalog, Files, mapped storage, Generations, Store, other lower libraries, and applications remain reference-only. Engine’s existing captured readers and per-unit journal effects, Shared’s unit writer and causal replay boundary, and the existing Python buffering and host seams support the intended work. A candidate projection check can use existing slot effects or refuse during preflight. Publisher replay can validate self-contained metadata and defer descendant-specific checks until that view is used. The evidence establishes no need for a lower-library change, bundled schema publication, multi-handle commit, post-birth COW authority, or an earlier-alpha compatibility path. [Member boundary](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:84>), [Engine transaction effects](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:520>), [Shared authority](<E:/projects/limbo/gyldan-wz/gyldan-shared/include/gyldan/shared/authority.h:250>), [Shared replay boundary](<E:/projects/limbo/gyldan-wz/gyldan-shared/dev-docs/API.md:365>).

## 1. Findings

### [P2-7] A detached chain can revive an excluded historical value through a reused slot name

**Location and invariant.** The contract excludes removed or rebound fields from copying, preserves raw slots on definition removal, and retains only the final owned patch and receipt. It explicitly checks old raw slots for the direct compatible-tail route. The explicit assessed transition route needs the equivalent guarantee that the staged and recovered effective record agrees with the validated detached target. Engine’s raw reads and key enumeration resolve by record, name and key. Removing a definition leaves raw data readable under CORE-96. [Copy and removal](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:624>), [Final patch](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:899>), [Direct tail proof](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:948>), [Engine slot resolution](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/model_view.h:248>), [CORE-96](<E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:584>).

**Counterexample and impact.** Give A an integer slot `x = 7`. Publish A→B removing its definition without requesting a raw removal. Publish B→C through explicit assessment, introducing a different `x` definition with a valid integer default of `3`, and let the transition leave it unassigned. The detached chain correctly excludes A’s `x` and C sees absence and its own default semantics. A receipt-only patch leaves the raw `7` in place. A current read after attachment or replay can then see `7` under C’s definition. Both integers pass a type check, so ordinary final value validation can miss this resurrection. Keyed entries can reappear by the same mechanism.

**Correction and closure.** Require preflight and the final candidate compiler to establish that every target binding’s effective value and key set after attachment equal the detached result at the same capture. For this trace, use an authorized ordinary slot effect or an explicit, deterministic preflight refusal if the result cannot be represented. Preserve newer legitimate target writes, the historical A view and ordinary inheritance of compatible untouched fields. Test independently committed A→B→C edges with scalar and keyed name reuse, through detached access, direct read, query/lens, commit, reopen and journal replay. On success, verify that the newly bound fields never acquire the excluded values. On refusal, verify no schema or receipt stages.

### [P2-8] Publisher-only replay has an undefined dependency on descendant scan snapshots

**Location and invariant.** The publisher stores per-handle binding and snapshot records containing exact descendant source Versions. The general replay clause requires reconstruction of source Versions and metadata coherence. Shared’s parent-only replay intentionally reads the requested owner and actual causal dependencies. A Child record establishes birth authority and does not by itself require the child journal. Engine’s ordinary transaction dependency extraction reads the owner’s base ancestry. The contract needs to state which persisted Versions are prerequisites for recovering the owner and which are historical assessment evidence checked when the corresponding view is used. [Stored bindings](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:146>), [Publication and replay](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:940>), [Engine dependency extraction](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:2416>), [Shared parent-only rebuild](<E:/projects/limbo/gyldan-wz/gyldan-shared/dev-docs/API.md:365>).

**Counterexample and impact.** Root R assesses an overlay O with an input override committed at O1, then publishes the schema, Migration and O binding on R. Rebuild only R from its valid journal while O’s journal is unavailable. R’s Begin Version and O’s birth record provide no O1 data. Following the broad source-reconstruction clause literally requires O1 and rejects R’s otherwise valid recovery. Skipping verification of O1 everywhere loses the exact source guarantee when later converting through O. A receiver-only replay of a committed merge can face the same distinction if its metadata carries source-side child coordinates.

**Correction and closure.** Define owner replay validation of descendant assessment evidence from the published facts, including syntax, graph digests, identity and internal references. Require exact relevant source history when a selected view or fresh conversion actually relies on it. Specify the same distinction for persisted resolved merge results and child provenance. Qualify parent-only reconstruction with an unavailable or damaged omitted descendant after an assessed publication, then a selected-descendant reconstruction that refuses missing required history. Verify that an available child journal yields the exact source binding and that replay never invokes Python for committed results.

## 2. Invariant analysis

- **Overlay ownership.** Engine currently drops an effective write when its value equals the captured effective original. The new contract explicitly requires ownership-preserving treatment of equal inherited assignments and surviving tombstones. The planned attachment path must carry this through final commit decisions as well as pending visibility. Existing ordinary commit effects can represent the writes. [Existing no-op logic](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/transaction.h:539>), [Overlay ownership and G7](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:884>).
- **COW ancestry and ordered execution.** Engine already chooses `creation_base` for a COW capture. Separate local publications provide real schema coordinates while the detached result chain preserves child input values. The selected child can replay through its ordinary causal ancestry. [Engine capture](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:126>), [Local COW contract](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:970>).
- **Reentrancy and retained state.** Warm scalar and collection edits can first change Python state above the native API. The revised guard reaches those points and preserves previously accepted work. Closed and retained capture reads use a transient route consistent with the stale-but-readable failure guarantee. [Python scalar buffer](<E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:423>), [Python collection buffer](<E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/collections.py:65>), [CORE-143](<E:/projects/limbo/gyldan-wz/gyldan-core/dev-docs/REQUIREMENTS.md:165>).
- **Per-hop merge.** An old duration can convert into the direct receiver’s split fields when the exact path and both mapped writes are authorized. The next hop independently assesses its older receiving parent and refuses before writing if no approved path or selected upgrade applies. Existing merge expansion can include extra owned fields when creating an owner. The migration contract’s selection check and atomic refusal address that risk without making an ordinary merge refactor a prerequisite. [Per-hop decisions](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:732>), [Existing merge expansion](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/merge.h:273>).

## 3. Risks and next action

Resolve P2-7 and P2-8 in one committed correction and obtain focused re-verdicts before freezing Phase 0 on `main` for alpha. Provider conformance, real Python callback behavior, cross-process admission, and fault-injected rollback and recovery remain implementation evidence. Keep the authorized sequence of detached preflight, live conversion, guarded publication, the focused Extra High rollback/replay pass, bulk conversion, then COW local-migration and merge qualification.
