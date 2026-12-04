## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected draft | Status |
| --- | --- | --- | --- |
| Safety P2-1 on `04d438e` | Reject incompatible future live fallback even when a receiver’s schema is unchanged and its slots are empty or masked. | Re-traced the original sequence. `A` and `P` are siblings. `P` owns `C`, which follows `A` through a secondary overlay. `C` has its own optional string `sample` and an empty slot. The amended scan finds `C` through its recorded link. The structural comparison detects `A`’s proposed numeric `sample` as an incompatible future fallback and refuses publication before `A` can write `7`. This applies to the no-head ordinary edit, an explicit migration under either policy, and a schema-changing merge. The final check stays in force through publication. Draft lines 341–357, 379–404, 420–480, and 818–840. | Closed for the original sequence by static review. Child creation with already-existing conflicting bindings is a separate case below. |

## Changed-range analysis

`04d438e23adbec10ee93793c2eb245028e29fdc0..2a109f70e0e6aae841e87756022b90ed865f7cc4` changes one Markdown file. It separates structural binding checks from record validation, extends structural coverage to unchanged live receivers, and adds a read-only recovery audit alongside ordinary recorded-effect replay. The changed range preserves the earlier capture, history, migration-on-read, merge, and owner-only navigation decisions.

**New architectural root cause.** A child’s first publication can introduce live fallback between previously independent bindings without a schema edit. Scanning more descendants during schema publication cannot cover a child that does not exist when those bindings are published.

# Native handles with mixed parent links — Safety-axis review

**Review object** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `2a109f70e0e6aae841e87756022b90ed865f7cc4`, blob `1f6d761a6151217f1935a002c5e3f0b9ba43d748`. Draft stage. Prospective target `main`, GyldanDB alpha, release slot unassigned.  
**Date** 4 December 2026.  
**Axis** Safety. Independent, adversarial, read-only review of admission, visibility, and recovery.

**Verdict: NO-GO.** One P2 remains. The draft leaves initial child creation able to publish a new incompatible live fallback between already-committed parents.

## 0. Evidence base

I read the workspace guidance, review-loop skill, generated Safety prompt, complete committed draft, assigned prior Safety report, and pinned contract and implementation excerpts. The prior report’s SHA-256 matched `2233BC5C067E87751189A1142EA79972D4B6498E3EE79A5D1BEDFB1DBBF97ED2`. At entry and exit, the assigned root commit, draft blob, and all member commits resolved exactly. `git show --name-status` identified the draft as the checkpoint’s only changed file. `git diff --check` passed. The case analysis is static. I inspected existing regression source and ran no builds or tests.

| Repository | Immutable revision |
| --- | --- |
| gyldan-wz | `2a109f70e0e6aae841e87756022b90ed865f7cc4` |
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

Principal evidence came from `MIGRATION_CONTRACT.md:968–1025`, Core `REQUIREMENTS.md:272–280,601–610,681–705`, and Engine `migration.h:71–77,505–545`, `migration_publication.h:427–455`, `database.h:2538–2585,3233–3278,3700–3777,4130–4163`, `model_view.h:406–438`, and `tests/migration_test.cpp:299–369`. The concurrency and replay trace used Shared `authority.h:250–284`, `native_replay_plan.h:310–362`, Shared `REQUIREMENTS.md:285–298,540–565`, and `JOURNAL_FORMAT_UPGRADE_DESIGN.md:5–19,52–57`.

## Problem, requirement provenance, and scope

The operator requested ordered mixed native parent links and refusal at the publication that introduces an incompatible live binding, including when the slot is empty. The prior failure was a schema publication that introduced a numeric fallback into an existing receiver with an unchanged string binding. The exhaustive committed-definition scan and structural comparison now cover that path without using the public child registry or a dependency index.

Initial child creation is already in scope and has one authoritative owner publication. Checking that prospective child under the existing creation coordination is a local means of enforcing the same invariant. It requires neither an independent verifier nor a catalog-wide scan for each birth. This review covers the draft and its qualification. The pinned member code is evidence for the predicate, existing lifecycle boundary, and current single-parent behavior.

## 1. Findings

### [P2-1] Child creation can introduce an incompatible live fallback between committed parents

**Location and invariant.** Draft lines 454–468 specify structural admission for direct schema commits, explicit migrations, and schema-changing merges. Lines 391–401 coordinate creation with a concurrent schema publication. The ordinary child path at lines 658–669 requires eligibility and coherent capture before the owner publishes, but specifies no structural comparison of the prospective child. Creation can itself make ordinary future parent writes eligible under an incompatible receiver binding. The owner’s creation admission is responsible for refusing that state before it becomes durable. Core treats child creation as a distinct lifecycle publication, and the current Engine records it in the owner’s journal. See Core `REQUIREMENTS.md:272–280,702–705` and Engine `database.h:3723–3777`.

**State sequence and impact.**

1. `R` contains concept `Instrument` and a shared record `i`, with no `sample` binding. Create independent sibling overlays `P` and `A` of `R`.
2. In separate commits, `P` defines optional text `sample` with UUID `p`, and `A` defines optional numeric `sample` with UUID `a`. Both slots are empty. Each commit is structurally valid in its own receiver set. Neither sibling inherits the other.
3. Create `C` over first-link owner `P` and secondary parent `A`, both live. No schema proposal is running. A coherent capture contains both committed bindings. With first-branch precedence for the independent definitions, `C`’s visible binding is `P`’s text definition. The draft permits the birth to publish after checking link eligibility and pins.
4. `A` writes numeric `sample = 7` on `i`. This satisfies `A`’s schema. A fresh `C` capture reaches that sole eligible data write while its winning definition remains text. A read-time schema refusal would still leave the incompatible child durably adopted. Transaction pinning protects previous captures and does not prevent this fresh-capture failure.

This is a static trace of the proposed mixed-parent scope. The existing single-parent structural test establishes the predicate and the empty-slot case. It cannot reproduce a mixed-parent birth. See Engine `migration.h:71–77,505–539` and `tests/migration_test.cpp:299–341`.

**Required correction and regression.** At creation admission, apply the same structural comparison to the prospective receiver and bindings reachable through its proposed live links. Use the coherent capture and keep the existing admission coordination in force until the owner decides publication. Refuse incompatible or incomplete evidence before the owner’s committed creation record, leaving the child invisible. Qualify the sequence above with both parent schemas committed before creation and no concurrent edit. Verify no committed birth or owner listing, and include same-type independent UUIDs as a negative case and a compatible shared definition as a positive control. Ordinary replay of an existing committed birth retains the recorded-evidence boundary.

## 2. Invariant analysis

- **Existing receivers and publication races.** The rule now reaches an unchanged transitive receiver through a secondary overlay, including a receiver whose owner sits behind a frozen route. A COW edge stops that route and leaves an alternate live route eligible. Separate definition identities remain incompatible for the same effective slot even when their numeric types match. The committed-definition scan includes owner-adopted births and treats unavailable required evidence as incomplete. Before final recheck, a relevant birth or commit changes the bound evidence. After the recheck, birth and writer coordination prevent those changes from slipping past the publisher’s durable commit. Draft lines 341–404, 422–468, and 820–840.
- **Replay and diagnostic audit.** Ordinary replay applies committed effects from their recorded dependencies and requires exact captured revisions, provenance, and topology. An unrelated newer receiver does not force a fresh approval check. Older admitted history can be reconstructed as logged. The opt-in audit identifies the scope and captured views it can inspect, can report missing receiver evidence from a scoped rebuild, and leaves replayed state intact. The separation agrees with the current distinction between assessment evidence and causal replay dependencies. Draft lines 681–725 and 841–849, Core `REQUIREMENTS.md:693–701`, and `MIGRATION_CONTRACT.md:1012–1025`.
- **Carry-forward notes.** The affected-contract inventory remains a nonblocking implementation-planning item. The draft identifies the main Core and Python clauses and embedded durable consumers at lines 93–101 and 649–669. Direct native effective-history qualification remains nonblocking at this draft stage. The shared-root fixture specifies masked writes, source deduplication, receiver-bound snapshots, and stable traversal, and the merge fixture explicitly requires direct native history before and after replay. Draft lines 757–780 and 851–859.

## 3. Risks and next action

Capture encoding and the audit command or API remain deferred. Preserve this report with the reviewed checkpoint and return P2-1 to the operator under the one-round stop rule.
