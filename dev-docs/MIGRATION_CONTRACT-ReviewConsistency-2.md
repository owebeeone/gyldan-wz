# MIGRATION_CONTRACT — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/MIGRATION_CONTRACT.md`, revised Phase 0 draft at `e94990210558b8980c65015fe6c33d4ed7ddb216`.  
**Baseline:** `31841b8efc2e05fa0a1faa44e41df4225c1b3389`, with the member revisions below.  
**Target:** `main` for alpha.  
**Date:** 25 November 2026.  
**Axis:** Consistency and public API Surface. Independent, adversarial, and read-only. The parallel current-round review did not inform this report.

**Verdict: NO-GO** — three P2 findings block the freeze. One is a new architectural root cause. One P3 concerns the public proposal default.

---

## Prior-finding closure table

This fresh Consistency reviewer retraced the prior Consistency counterexamples. Closure here applies to the contract. The corresponding runtime proofs remain in the implementation gates.

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Bind staging to the exact active transaction attempt, endpoint and runtime database. | Contract lines 455–463, 638–646 and 799–809 require the expected attempt UUID and opaque issuer identities. Replacing T1 with T2 at the same base now changes a required admission check. A valid T2 stage remains private pending caller commit or rollback. | Closed in contract |
| P2-2 | Preserve the prior materialization epoch across a compatible definition tail. | Lines 859–877 leave the head at B after a default-only edit to C. The untouched A record follows A→B and gets C’s default. The materialized B record reads C without another marker. Fixed B keeps its definition. A later explicit transition captures C in its exact source graph. | Closed in contract |
| P2-3 | Keep matching inherited outputs under parent target authority. | Lines 811–824 select ownership by effective bindings and source provenance. Parent conversion followed by a target assignment in the same commit supplies the authoritative value, even when it differs from the derived baseline. A sibling’s relevant source override gives it a local result. | Closed in contract |
| P2-4 | Separate captured candidate evaluation from live transaction attachment. | Lines 723–745 preserve the earlier captured score for the paused cursor while the active attempt retains the later `score = 2` edit and one marker. A changed reference dependency that makes attachment unsafe yields `migration_capture_changed` before candidate emission. | Closed in contract |
| P2-5 | Include schema/transition dependencies in tracked lens reuse. | Lines 765–772 require invalidation before the existing physical-touch shortcut can return the old outward result. They also require outward lookup and projection to propagate conversion failure. G5 includes the inheriting overlay and unchanged COW control. | Closed in contract |
| P2-6 | Declare report fields, callback termination rules and eligible token access. | Lines 414–448 and 596–620 specify the required row context, aggregate blocking count and facade token. A nonblocking retained failure raises the repair outcome count, a blocking repair raises the blocking count, and a stopped callback produces an incomplete report without a usable token. | Closed in contract |
| P2-7 | Specify canonical escaping, collection ordering and golden fixtures. | Lines 215–229 now exclude alternate slash/control escaping and specify row order and deduplication. The provided golden text hash reproduced. The nested read and assessment digest preimages still admit different encodings for the same evidence. | Open as P2-7 |
| P2-8 | Separate raw migration views from the generated application record. | Lines 526–556 make `migration_view(record)` an external adapter. Generated fields `get` and `uuid` can use their descriptors while the adapter supplies raw tagged access and record identity. | Closed in contract |
| P3-1 | Align the example with the loader’s entry point. | Lines 541–543 define `PersonNames.migrator`. Lines 577–581 construct the class and invoke the same method. The plan’s static-method example is also callable on an instance. | Closed in contract |
| P3-2 | Document installation, runner configuration, reopen, default validator policy and reversal. | Contract lines 613–636 and plan lines 318–337 specify idle runner setup, transactional installation, repeated setup after reopen, rollback and a fresh assessed reversal following commit. Plan lines 398–400 supply the validator default. Proposal naming is a separate Surface finding. | Closed in contract |

## Changed-range analysis

`git diff --name-only 31841b8efc2e05fa0a1faa44e41df4225c1b3389 e94990210558b8980c65015fe6c33d4ed7ddb216` lists the contract, plan, status, remediation plan and two prior review reports. The changes principally establish the review dispositions. The plan also records the later implementation authorization, separates runner setup into a usable first step and clarifies the default-only tail. The status records the preceding gate and starting test commands.

The **NEW ARCHITECTURAL** finding P2-9 arises from the changed COW representation. It is distinct from the prior missing ancestry rule. Retaining the child’s data ancestry now has a defined route. Writing several child-local transition edges in one commit exposes a separate inability to identify their intermediate schema state under the frozen snapshot shape. P2-10 is a remaining route through prior Safety P2-2’s callback mutation boundary. P2-7 continues the prior canonical encoding issue.

## 0. Evidence base

Git Bash inspection at the workspace root used `git rev-parse HEAD`, `gwz forall -- git rev-parse HEAD` and `gwz status` at the start and end. Both returned the same root and all 31 member revisions, with clean `main`. The implementation members match the prior Consistency report.

| Repository | Verified HEAD |
| --- | --- |
| Workspace | `e94990210558b8980c65015fe6c33d4ed7ddb216` |
| `gyldan-core` | `0d134391ac8f62cebfa414265cf1f09c63831c2e` |
| `gyldan-engine` | `848acfb7922505f194eddffc9ed56b5a354e2db1` |
| `gyldan-core-py` | `1d21acef1d4d5713197ffbfd575958b35e799e3a` |
| `gyldan-python` | `fff5637ae41d1a43f64ffd57c247e41bfbc0fb83` |
| `gyldan-test-py` | `06661aa44af913e5b0596c88d04aa60ac47ed324` |
| `gyldan-memory` | `494eef36e6817aaf2e094ccb2b64d3b7cb2654e0` |
| `gyldan-shared` | `6a54f4e454c1e0b3c655d4093420aea85a85ea8e` |
| `gyldan-shared-py` | `2bbba89b6c8b73c5f2d10012fdc3e4598e1c0f85` |
| `gyldan` | `572a862a408fecc6d9dc3f708e0c76089a5c5eef` |

I read the public declarations and converter example first, then the contract, plan, status and prior-round documents using `git show` on the settled revision. I read `AGENTS.md`, `AGENTS_GWZ.md` and the review-loop skill. This workspace has none of the skill’s optional program checkpoint and process documents. Source checks used `cat`, `sed` and `rg` on Core identities, descriptors and requirements, Engine capture and migration requirements, Core Py query and value types, and the Python object facade and collection views. A `printf %s … | xxd -r -p | sha256sum` check reproduced `f99b73ed8530539c4ff94207ff653aea874c0e774c901aae98da013ea059a2f8` from the contract’s golden hex bytes. No build or runtime migration suite ran.

## Problem, requirement provenance, and scope

The operator authorized same-concept schema evolution on `main` for alpha. The implementation must preserve record UUIDs, concept UUIDs and committed history, use stored Python source and class identity tied to exact old and new definitions, provide read-only preparation and assessment, then atomically publish in an explicitly supplied transaction. Live conversion belongs to the owning transaction, updates existing aliases and respects rollback and fixed views. Each adoption or merge hop must be assessed against its receiving parent and refuse incompatible work atomically. The authorized order is detached preflight, live conversion, guarded publication, bulk conversion, then adoption and merge.

The current Engine defers evaluating migrations for existing records. The current Python object layer caches by record and class signature and raises `definition_changed` when a held object’s schema no longer matches its class. That establishes a need for a shared effective-value reader and facade integration. A detached reader over existing capture coordinates is a localized route for preflight. Existing per-unit journals, writer admission and the native CPython host give credible routes for publication and callbacks. Their real cross-process, replay and callback behavior still requires the named implementation proofs.

Core, Engine, Core Py, Python, Test Py, Memory, Shared, Shared Py and user documentation in `gyldan` are authorized within the plan’s boundaries. Client applications and lower libraries, including Validator, Query and Journal, remain reference-only. The inspected blockers can be addressed in the authorized components. No new infrastructure prerequisite is established. Separate concept/type migrations, durable multi-handle cutover and earlier alpha compatibility remain outside this assignment.

## 1. Findings

### [P2-7] Canonical digest preimages are still incomplete

**Location and invariant.** Contract lines 144, 172, 215–276 and 799–803. A persisted digest intended to be canonical must have one prescribed byte preimage for equivalent evidence. The revision specifies the enclosing read-evidence row and its order, while treating the inner `digest` as a supplied value. It names a canonical successful assessment digest and per-handle scan digest without defining their preimages.

**Counterexample and impact.** Take one keyed read of a property with keys `"a"` and `"b"` under definition D. Two encoders following line 272 can hash canonical JSON `{ "definition": <D>, "keys": <typed keys> }` or canonical JSON `[<effective definition stamp>, <typed keys>]`, with the same effective stamp and the same key order in both. The rule that typed keys and stamps “form the digest” allows either layout. Sorting the resulting full evidence rows cannot reconcile their different digests. The same ambiguity applies to composing versions, counts and flags into the stored `assessment_digest`. Independent providers can disagree on the persisted provenance for identical inputs.

**Correction and closure.** Specify the versioned preimages for all four read-evidence kinds, including absent value/definition handling, and for the referenced read-set, scan and assessment digests. State field/array ordering and duplicate rules where relevant. Use byte-and-digest fixtures for a missing slot, a full typed key-set read, and a two-handle assessment with different outcomes. Require the reference and native encoders to produce the prescribed values.

### [P2-9] A multi-edge COW adoption has no committed coordinate for its intermediate schema

**NEW ARCHITECTURAL ROOT CAUSE.** The revised contract introduces per-edge child-local persisted schema snapshots for a single adoption commit. The permitted exact graph and Version representation has no defined coordinate for an intermediate graph reached only during that commit.

**Location and invariant.** Contract lines 147–161, 320–336 and 881–900. Plan lines 204–206 and 773–775. CORE-131/133/135/137 and Engine `database.h` lines 126–138 define real view coordinates and COW creation ancestry. The adoption must preserve that ancestry, commit once and retain a replayable exact schema for every approved step.

**Counterexample and impact.** A COW child is born at A and stores a local duration override. The parent publishes A→B, the duration split, then B→C, which consumes the split fields and replaces one of them. The child adopts the ordered path in one commit. Its pre-adoption Version has schema A. Its first post-adoption Version has C. No committed child Version has B, although the B→C edge needs B as its exact child-local source schema and §3.2 says the source `view` is already committed. The parent's B Version represents the parent’s ancestry and values. Substituting it for the child view can lose the child’s override or otherwise change the source. Pointing both edges at the final child Version leaves no defined interpretation for the persisted intermediate graph or the values produced by A→B. A conforming reader or replay validator has no specified resolution.

**Correction and closure.** Define how a stored intermediate snapshot identifies its exact graph, committed child data base and place in the local path, including how the next step sees the preceding detached result. Specify which part recovery verifies against committed history and which part is verified against the recorded edge sequence. Preserve the single child publication and original COW ancestry. Qualify two already approved edges in one adoption. The second must consume an output computed from the child override. Verify the same result after reopen and replay, exactly one child commit, unchanged parent history and a stable pre-adoption fixed view.

### [P2-10] The callback guard misses deferred writes through the Python object facade

**Location and invariant.** Contract lines 54–59, 677–690 and G2 at line 944. The contract promises refusal of supported synchronous Gyldan mutations during callback execution and preservation of already accepted pending work. The specified enforcement point is the provider API. In `gyldan-python/src/gyldan/objects.py` lines 138–150, 423–460 and 552–565, ordinary object edits can be buffered above it. `collections.py` lines 10–27 and 69–88 provide the corresponding mutable collection path.

**Counterexample and impact.** Open a transaction through a second `ObjectHandle` and assign an unrelated scalar once so its baseline is already captured. While an assessment invokes a converter, have the stored class obtain that live object through a host module and assign the scalar again. `_writable()` can pass its read-only `is_closed()` check. The facade updates `working[name]` without a provider mutation. After assessment returns and its scope clears, the second transaction’s ordinary flush can persist the injected value. An already-buffered list or map entry gives the same route. This is the original active-transaction counterexample from prior Safety P2-2 exercised through the supported facade.

**Correction and closure.** Extend the synchronous callback mutation boundary to all supported facade and provider entry points where a change can first become pending. Check it before editing Python scalar or collection buffers, while allowing detached `new` edits. In the real-runner guard test, attempt assignments with warmed scalar and collection state in the second active transaction. Verify the named refusal, commit only the preceding legitimate edits, and confirm the assessment made no version, journal or marker changes.

### [P3-3] The public examples omit a mandatory normalized migration name

**Location and consequence.** Contract lines 130–144, 337–347 and 605–620. Plan lines 375–395 and 453–462. Both documented authoring dictionaries omit a name. Their normalized `MigrationProposal` requires `name`, and the stored field must satisfy the existing identifier rule. No rule tells the facade or an author which value to supply, including for the validator-only migration with no converter class. A caller following the examples can encounter a missing-field refusal if the facade requires the declared shape.

**Correction and closure.** Specify a default derived by the facade or add a `name` key to the declared public proposal and examples. Load both examples through the same public facade and verify the normalized name, persisted name and named refusal for an invalid explicit name if supported.

## 2. Invariant analysis

- **Ownership and historical reads.** Expected attempt identity and opaque issuer binding close the same-base and copied-database staging routes. The amended capture rule preserves subsequent target edits and their owning attempt. Fixed, closed and retained failure views have explicit transient interpretation rules. Existing commit outcome handling provides the recovery authority.
- **Compatible definition edits.** The conservative compatible-tail proof is consistent with the approved ordinary default-only extension. It retains the Migration head, so it can serve an already materialized record directly and reach that same epoch for an untouched older record.
- **Overlay and merge.** The same-commit parent edit trace now preserves inherited output ownership. The plan’s per-hop rules still validate selected outputs against the receiving parent and refuse unsupported directions before publication. The COW counterexample concerns the metadata for multiple approved edges in one adoption. It leaves the independent direct-parent merge rule intact.
- **Validation and reporting.** The report and token shapes distinguish an eligible retained failure from required repair and incomplete assessment. The text requires validation of equal-value explicit assignments before treating them as no-ops. Real provider qualification still needs those cases.

### Surface

`gyldan.migrations` fits the existing Python API. The first-day sequence is now discoverable from the plan: configure the idle trusted endpoint, install in a transaction, prepare and inspect the preflight report, then explicitly stage with the caller’s transaction. The remaining proposal field ambiguity is P3-3.

A staged publication has an ordinary transaction rollback. Read-triggered work can be ended through `ObjectHandle.commit()` or `ObjectHandle.rollback()`, and a later explicit transaction context adopts the implicit attempt. Reversal after commit uses a new assessed transition, preserving the original publication and fixing the prior lifecycle omission. Reopen instructs the author to configure the runner before an operation that needs Python. The raw converter utility is discoverable without reserving application field names.

## 3. Risks and next action

Resolve P2-7, P2-9 and P2-10 in the committed Phase 0 contract on `main` for alpha, then re-review the exact revised object under the review-loop rules. The status document records the fresh Shared Python build and replacement command. Add that replacement test run’s outcome when available so the baseline records both the command and its result. The provider, rollback, reopen, replay and two-process gates remain implementation evidence.
