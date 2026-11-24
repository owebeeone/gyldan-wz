# MIGRATION_CONTRACT redesign — Consistency and public API review

**Review object:** `dev-docs/MIGRATION_CONTRACT.md` and its controlling documents at `baf427c8cc61bbf3b325e2c42c6578e4b0bff8af`  
**Baseline:** `e94990210558b8980c65015fe6c33d4ed7ddb216`  
**Target:** `main` for alpha  
**Date:** 25 November 2026  
**Axis:** Independent, adversarial, read-only Consistency review with the public API Surface mandate.

**Verdict: NO-GO.** One P2 blocks the interface freeze. One P3 concerns the runner lifecycle. I pre-commit to GO on a revision that resolves P2-11 as specified.

## Prior-finding closure table

The statuses below apply to the contract. Provider and recovery behavior still requires implementation evidence.

| ID | Disposition claimed | Original counterexample retraced | Status |
| --- | --- | --- | --- |
| P2-7 | Define canonical nested preimages for read, read set, scan and assessment digests. | `MIGRATION_CONTRACT.md:270–346` fixes the array labels, payloads, counts, ordering, deduplication and absent values. An independent in-memory encoder reproduced all six nested fixture digests, including the duplicated and reordered input row. A separate encoding reproduced the escaping fixture byte for byte. | Closed in contract |
| P2-9 | Publish exact COW transitions individually and compose detached record conversions. | At `MIGRATION_CONTRACT.md:899–917, 968–979`, A→B commits B on the child. The subsequent B→C publication has a real committed child B coordinate. A previously unmaterialized A record starts with the child's local override and passes its validated detached B result to C. A failure at C leaves the candidate unattached. The original missing intermediate `Version` never arises. | Closed in contract |
| P2-10 | Place the callback guard at the first facade and provider mutation points. | The original warm scalar write reaches `working[name]` in `gyldan-python/src/gyldan/objects.py:423–460`. Warm collection writes go through `gyldan-python/src/gyldan/collections.py:10–34, 69–88`. `MIGRATION_CONTRACT.md:737–756` requires refusal before these buffers change, including on another active endpoint. G2 requires completing that transaction and finding only its prior legitimate edits. | Closed in contract |
| P3-3 | Give the proposal a name and state its default. | `MIGRATION_CONTRACT.md:671–679` defaults to the identifier `migration`. The split and validator examples now supply `split_duration` and `tighten_estimate` at `MIGRATION_IMPLEMENTATION_PLAN.md:384–394, 459–467`. Both examples have a normalized and persistable name. | Closed in contract |

## Changed-range analysis

The design, implementation plan, status and new redesign record agree on independent COW proposals, transaction-owned overlay writes and separately published schema edges. `MIGRATION_CONTRACT-Redesign.md:13–27` maps the specific supersessions. The prior review files remain evidence for the revisions they reviewed.

The previously accepted parent-value case still works under the new overlay rule. If the parent has already committed a conversion and a subsequent target assignment in that commit, a child with no local old-epoch state inherits the current parent value. If the child has itself converted under an earlier capture and committed a local field, its write owns the slot. The redesign expressly resolves that distinction at `MIGRATION_CONTRACT.md:877–897`.

P2-11 concerns the correspondence between the detached candidate and the named slots materialized for the final target. It has a bounded correction within the existing Engine patch path and does not require changing COW authority, overlay ownership, or journal format.

## 0. Evidence base

I read the proposed signatures and authoring examples first. I then read `AGENTS.md`, `AGENTS_GWZ.md`, the review-loop instructions, and the committed contract, plan, redesign record, status and prior Consistency report. The workspace has no `CurrentProgramCheckpoint.md`, `AgentProcessRules.md` or `GwzProcessOptimization.md` in the reviewed tree. Inspection used `git show`, `git diff`, `git ls-tree`, `rg` and line-numbered source reads in Git Bash. A side-effect-free `PYTHONDONTWRITEBYTECODE=1 python -` probe used Python's standard JSON encoder with compact separators and sorted keys and independently hashed the prescribed preimages. All seven golden digests agreed. Migration implementation tests remain pending.

`git rev-parse HEAD`, `gwz status` and `gwz forall -- git rev-parse HEAD` returned the same root and 31-member tuple at the beginning and end. The workspace reported clean `main`. The implementation member revisions were:

| Repository | Verified HEAD |
| --- | --- |
| `gyldan-core` | `0d134391ac8f62cebfa414265cf1f09c63831c2e` |
| `gyldan-engine` | `848acfb7922505f194eddffc9ed56b5a354e2db1` |
| `gyldan-core-py` | `1d21acef1d4d5713197ffbfd575958b35e799e3a` |
| `gyldan-python` | `fff5637ae41d1a43f64ffd57c247e41bfbc0fb83` |
| `gyldan-test-py` | `06661aa44af913e5b0596c88d04aa60ac47ed324` |
| `gyldan-memory` | `494eef36e6817aaf2e094ccb2b64d3b7cb2654e0` |
| `gyldan-shared` | `6a54f4e454c1e0b3c655d4093420aea85a85ea8e` |
| `gyldan-shared-py` | `2bbba89b6c8b73c5f2d10012fdc3e4598e1c0f85` |
| `gyldan` | `572a862a408fecc6d9dc3f708e0c76089a5c5eef` |

## Problem, requirement provenance, and scope

The operator authorized same-concept schema evolution on `main` for alpha with stable record IDs and concept IDs, committed history, and stored Python source tied to exact definitions. Preflight runs without a writer. Guarded publication uses the explicitly supplied caller transaction. Live conversion updates held references and follows transaction ownership. The redesign directive establishes ordinary overlay visibility and ownership, COW birth ancestry and independent local proposals, and per-parent merge validation or atomic refusal. The gate order is read-only preflight, live conversion, guarded publication, focused rollback and replay qualification, bulk conversion, and COW local migration and merge.

The present Engine expressly defers migration-aware reconciliation in `gyldan-engine/dev-docs/REQUIREMENTS.md:1152`. The facade currently keys wrapped instances by ID and class signature in `gyldan-python/src/gyldan/objects.py:106–114`. A shared migration-aware reader and same-object refresh address those concrete gaps. The existing model supports a detached candidate projected over captured slots. Engine already reserves distinct units during merge, and the Shared Python module already has a GIL release boundary. Those are viable routes for the proposed admission and callback implementation, with separate-process and real-runner qualification still required. Existing ordinary removal records also provide a localized option for P2-11.

`MIGRATION_IMPLEMENTATION_PLAN.md:84–107` limits member changes to Core, Engine, Core Py, Python, Test Py, Memory, Shared, Shared Py and user documentation in `gyldan`. Validator, Query, Journal, Catalog, Files, mapped storage, Generations, Store and other lower libraries are reference dependencies. The source supports work inside those boundaries. Earlier-alpha release compatibility and durable multi-handle cutover are outside the authorized deliverable.

## 1. Findings

### [P2-11] A rebound storage name can retain values excluded from the validated target

**Location and invariant.** `MIGRATION_CONTRACT.md:205–210, 624–649, 884–895, 905–915` requires incompatible or rebound fields to be excluded from the detached baseline and commits the final patch with a receipt. Current target reads after attachment and recovery must agree with the validated detached result. The existing slot identity is record, storage name and key. It omits the definition UUID. See `gyldan-core/include/gyldan/core/definition.h:8–12`, `gyldan-engine/include/gyldan/engine/model_layout.h:173–186` and `gyldan-engine/include/gyldan/engine/model_view.h:248–290`.

**Counterexample and impact.** Schema A has a map definition D1 at storage name `parts`, with the stored key `legacy`. Schema B replaces D1 with D2 at the same storage name and the same value type. The converter populates `parts["fresh"]` on the new object. Since D1 and D2 differ, the detached target correctly contains only `fresh` and can pass all B checks. Attaching only the assignment and receipt leaves D1's physical `legacy` slot visible by name. `keys("parts")` can then return both entries under D2 when the receipt makes the record current. Type validation would accept both values. Preflight, the live record, a query using that key, and reopen can consequently disagree. An A→B→C chain can reach the same state when B drops the field and C reuses the storage name.

**Correction and closure.** Require the final patch or effective target projection to preserve the detached target's exclusions and absences at reused names and keys. Collision masks implemented as ordinary tombstones are one available route. Ordinary removal records already carry the required coordinate at `gyldan-core/include/gyldan/core/records.h:216–224`. Preserve fixed historical reads and ordinary raw reads of removed fields that have no active target binding. Qualify a rebinding with an old-only key, a new assigned key and a compatible control field. Assert detached and live `get`/`keys`/query parity across staging, rollback, commit, close, reopen and replay. Verify that the pre-transition fixed view still reads the old key. Include the intermediate drop and reintroduction case in the chain qualification.

### [P3-4] The high-level runner configuration has no documented disable operation

`MIGRATION_CONTRACT.md:524–530` specifies that null unsets the endpoint-scoped provider runner. The facade at lines 663 and 682–696 uses `runner=None` to select the built-in runner when omitted. The plan at `MIGRATION_IMPLEMENTATION_PLAN.md:329–341` shows enabling and reconfiguring an endpoint. It supplies no public facade operation to return an idle `ObjectHandle` to the unconfigured state. The current facade uses its private `_backend` for provider access. Document a public disable spelling, using a separate operation or distinguishing omission from explicit `None`. Walk through enabling, disabling and verifying a named refusal on a conversion that requires the runner. Captures retain their runner according to the existing capture rule.

## 2. Invariant analysis

- **Transaction and capture identity.** `MIGRATION_CONTRACT.md:698–706, 799–811, 865–875` covers a replaced same-base attempt, copied database, wrong endpoint, and resumed cursor with a later target edit. The cursor keeps its captured conversion baseline, and attachment refusal precedes candidate emission when a relevant dependency changed.
- **Overlay persistence.** `MIGRATION_CONTRACT.md:884–897` closes the virtual-value counterexample by making surviving assignments durable local writes. G7 specifically tests external input changes, equal assignments, rollback, replay, later parent assignments and tombstones, and untouched inheritance. Engine's existing equality elision compares effective value at `gyldan-engine/include/gyldan/engine/transaction.h:519–546`. G7 must show that migration-owned writes preserve local ownership across that path.
- **COW provenance and merge.** `MIGRATION_CONTRACT.md:968–993` confines local proposal and replay authority to the captured parent prefix plus child journal. The operation in `MIGRATION_IMPLEMENTATION_PLAN.md:734–788` assesses the receiving parent for each direct hop, scopes converted outputs to the authorized selection, and leaves an earlier successful hop durable if a subsequent hop refuses.
- **Public first use.** The planned module groups configuration, installation, preparation, assessment and staging coherently. An author can configure an idle endpoint, install in an ordinary setup transaction, prepare the named example, inspect its report, and stage inside `with handle.transaction() as transaction`. A transaction rollback undoes staging. Committed reversal uses a fresh assessed transition and preserves history. Later reads reuse a transaction or open an implicit attempt, and the documented handle commit and rollback close it. The remaining lifecycle gap is P3-4.

## 3. Risks and next action

Correct the rebound-slot projection rule and add its qualification case, then re-review the settled Phase 0 delta. The prior digest, callback, overlay, COW and naming findings have source-level closure. The provider proofs, cross-process admission, focused rollback and replay pass, and application examples remain implementation gates.
