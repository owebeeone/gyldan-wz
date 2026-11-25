# Migration preflight — Code-axis review

**Review object** — Phase 1 detached schema preparation and assessment, workspace `e71f5d0f8f21898fc13f0cfacb76462b7742f205`, against the accepted contract and plan at `038f0e912296a95e67aa35cdda79d87ed8306e7a`.  
**Target** — `main` for alpha.  
**Date** — 25 November 2026.  
**Axis** — Independent, adversarial, read-only review of provider interfaces, capture, callback ownership, validation and evidence parity.

**Verdict — NO-GO.** Seven P2 findings block Phase 1 acceptance.

## 0. Evidence base

At entry and exit, `gwz status`, `git rev-parse HEAD` and `gwz forall -- git rev-parse HEAD` reported the same clean `main` tuple. I reviewed each changed member’s `HEAD~..HEAD`. A root diff verified the contract and plan were unchanged from the accepted revision. The other 24 member revisions match the Phase 0 Safety report. [Baseline member tuple](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT-Redesign-ReviewSafety.md:39>)

| Changed member | Revision |
| --- | --- |
| `gyldan-core` | `6a99f81e69e755aa1e0178dbfc4e1cbda96310ba` |
| `gyldan-engine` | `c7223ea96b4ec2c18ecde4ea2b1e4fff6f94c3e9` |
| `gyldan-memory` | `13085fcf308dfc1a213bddfdc36d5f7582015865` |
| `gyldan-core-py` | `eaa5984ee22d184bd600f6eed09e8b1a72aa8e16` |
| `gyldan-test-py` | `9b4bedc85fc0878b47ebb177a289b2f35fddc6ac` |
| `gyldan-python` | `3faca159f14ea720fd6d595ccaedbc00291a4025` |
| `gyldan-shared-py` | `a7b2c4e8d1b20b8333db7d0c41d2ffd54842b2f8` |

From Git Bash at the workspace root, I reran the status document’s migration-focused Core Py, Reference and Python pytest command with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`. All 24 passed. I reran the installed Shared command with the same flags and configured fixture paths. It passed 10 with one skip. In-memory Python probes reproduced the Shared builder buffer change, Reference report truthiness mutation, Reference active-overlay rebase, extra Reference evidence rows, a Reference temporary assignment refusal and Reference allowance of an undeclared copied target input. Native behavior not exercised in those probes is traced to the specific call sites below. I made no source, build or Git changes. [Recorded commands](<E:/projects/limbo/gyldan-wz/dev-docs/IMPLEMENTATION_STATUS.md:126>)

## Problem, requirement provenance, and scope

The operator requires schema evolution within an existing concept, retaining record IDs, concept IDs and history. Phase 1 must prepare and assess proposed graphs and exact Python converters before opening the publisher’s transaction, without making model or journal changes. It must scan the relevant committed effective views, preserve the accepted overlay and COW semantics, and produce equivalent evidence through the independent Reference and native providers. The operator also explicitly required refusal at the first callback mutation point, including buffered edits. The accepted contract specifies canonical evidence, runtime attestation, report behavior and the per-assignment validator boundary. [Phase sequence](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:817>), [Callback requirements](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:741>), [Assessment gate](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:1077>)

The changed seven members fall within the authorized implementation boundary. Engine uses the existing `gyldan-json` parser for canonical manifests, and the recorded installed-package consumer test exercised the dependency route. The lower and reference-only sources are unchanged. Existing capture and transaction paths are sufficient to address the findings. The fixes require no lower-library changes, publication, broader topology support or earlier-alpha compatibility. Live reads, durable publication, previously committed lazy paths, bulk conversion, and COW local migration and merge remain at their scheduled gates. [Member boundary](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_IMPLEMENTATION_PLAN.md:84>), [Engine qualification](<E:/projects/limbo/gyldan-wz/dev-docs/IMPLEMENTATION_STATUS.md:104>)

## 1. Findings

### [P2-1] Shared Python checks reentry after a public builder can buffer a write

`NativeBuilder.set_keyed_property()` changes `_values` after checking session lifetime and builder consumption. Its first callback guard is a later native dispatch from `build()`. I created a real `NativeBuilder` with a stubbed session-lifetime check and called its public `set_property()` inside `migration_callback()`. It returned normally and left the injected `("string", "callback injected")` value in `_values`. A caller with a real preexisting builder can let assessment return and then call `build()`. That operation forwards the buffer to the provider. Reference’s corresponding setter already refuses reentry before editing its buffer. [Shared builder](<E:/projects/limbo/gyldan-wz/gyldan-shared-py/src/gyldan_shared/core_provider.py:672>), [Reference builder](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/model.py:258>)

The Shared Python `CoreHandle` also forwards mutations through its Python entry point with only a session check. The C++ dispatch protects its own thread-local scope. That scope is absent during a Reference Python callback, which establishes the Core Py scope. A Reference report or converter can therefore call `set_property()` on an independent Shared Core Py endpoint with an active transaction and reach native staging. The existing guard requirement covers independently opened provider endpoints. [Shared Python entry](<E:/projects/limbo/gyldan-wz/gyldan-shared-py/src/gyldan_shared/core_provider.py:179>), [Native dispatch](<E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/core_provider.h:622>), [Core Py scope](<E:/projects/limbo/gyldan-wz/gyldan-core-py/src/gyldan_core/migrations.py:219>)

Apply the Core Py guard at the Shared Python mutation entries, including the builder buffer, while retaining native checks for native callbacks. Close with a Shared builder acquired before a callback and a mixed Reference-to-Shared callback operating on a warm independent transaction. Verify the named refusal and commit only the legitimate prior work.

### [P2-2] Reference report truth conversion can stage an unrelated write

The Reference provider exits `migration_callback()` before testing `keep_going`. Because the provider accepts truth-value coercion, the returned object’s `__bool__` runs as part of report delivery outside the scope. In a Reference in-memory database, I opened a second endpoint and started its transaction. The report returned a `Decision` whose `__bool__` set the existing record’s `title` on that endpoint and returned `True`. Assessment reported eligible. Committing the second endpoint subsequently persisted `title="reentered"`. The Shared bridge evaluates `bool(report(...))` inside the scope. [Reference delivery](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:970>), [Shared delivery](<E:/projects/limbo/gyldan-wz/gyldan-shared-py/src/gyldan_shared/_migration.py:137>)

Evaluate the report result inside the guarded scope or consistently require an exact Boolean result without invoking user truth coercion. Close with the active second-endpoint case and verify the committed title is unchanged.

### [P2-3] The publisher can run preflight during its own write transaction

The Python facade refuses an active publisher in `prepare_schema_change()`. Its `check_migrations()` forwards a preparation issued while idle even if that same endpoint now has an active writer. Both provider preparation entries also admit an active publisher. This contradicts the required order for the selected publisher and creates incompatible capture behavior. [Required order](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:31>), [Facade entries](<E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:725>), [Engine entries](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1665>)

I opened a Reference overlay transaction at parent committed change 1, then committed parent change 2 separately. The overlay still read its attempt’s parent change 1. Public Core Py prepare from the active overlay reported parent change 2. Reference `_pin()` uses the attempt base only when stale, while the Engine path selects the active transaction’s base. Both providers can return evidence during the mandatory idle stage using different views. [Reference capture](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:215>), [Engine capture](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1257>)

Consistently refuse same-publisher prepare and check with a writer open. Preserve ordinary assessment on a separate read-only endpoint while an independent writer is active, and preserve fixed and retained captures. Close with both public facade sequences, the direct provider overlay interleaving and the existing read-only-behind-a-writer control.

### [P2-4] Equivalent trials attest different observed-read sets

For a one-record proposal with no converter, a new optional field and an existing compatible `title`, Reference emits an existence read on both sides and source `keys` and `slot` evidence for `title`. I confirmed those rows in the in-memory assessment. Native reads source existence before the trial. Its compatible-field projection branch skips `title`, and validation emits only target `keys` and `slot` reads for it. Native emits no target existence on this fixture. The pure encoding fixtures canonicalize the supplied rows correctly, but cannot reconcile different rows produced for the same observation. With identities aligned, the canonical preimages differ before hashing. Native also adds a zero-row scan digest for a visible retained COW binding that Reference includes solely in topology. [Native trial and projection](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:877>), [Native existence and scan](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:1118>), [Reference trial](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:675>), [Reference COW capture](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:245>), [Required digests](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:271>)

Align the semantic observations and retained-binding scan treatment through both assessment paths. Close with equivalent native and Reference trials using aligned identities, and compare actual read-set, scan and assessment digests for an identity/default case, a rebound keyed field, a retained-invalid value and a retained COW child.

### [P2-5] Native trial validation misses an invalid assignment overwritten by a later write

`Trial::assign()` checks the output binding, key shape and payload size, then stores the latest write. It does not validate the value type, validator or reference target. `Trial::validate()` later sees only the last value. For a target validator `duration_seconds >= 0`, a converter assigning `-1` and then `1` to the same field therefore leaves a valid final value and no native issue. Reference validates each setter call. My in-memory Reference probe returned an ineligible assessment and `validator_failed` on `duration_seconds`. The contract requires every script assignment to pass, including an assignment equal to a retained invalid value. [Native assignment](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:864>), [Native final validation](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:926>), [Reference assignment](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:609>), [Validator boundary](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:644>)

Apply per-assignment validation to the trial target while preserving full final target validation and named property/key context. Close with an invalid temporary assignment followed by a valid overwrite, plus the control where an untouched retained-invalid value remains reportable without blocking.

### [P2-6] The built-in resolver can certify an artifact different from the loaded dependency

`_LocalResolver.module_digest()` hashes the file at `find_spec(name).origin`. `verified_import()` rechecks that digest and then calls Python’s ordinary import. When the dependency is already loaded, import uses the cached module. If a running process loads dependency version A and the deployment replaces its file with B before proposal preparation, both manifest generation and rechecking hash B. The converter still runs A. A fresh process with the same reported manifest runs B. This is a certification mismatch even when both converters return valid target values. The contract requires verified module artifacts and refusal when the loaded environment cannot be attested. [Local resolver](<E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:119>), [Verified import](<E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/migrations.py:219>), [Manifest rule](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:260>)

Attest the artifact from which the running dependency was loaded, or require a resolver able to do so and refuse when verification is unavailable. Close with a preloaded dependency followed by on-disk replacement, and verify that preflight cannot certify the stale module under the new artifact digest. Keep a control for a verified unchanged dependency.

### [P2-7] Declared inputs constrain copied target reads on only one provider

With `input_definitions` containing only the `duration_seconds` definition, I ran a Reference converter that read `new.get("title")` before making any writes. It observed the copied `"Original"` and the assessment passed. Engine rejects the same target read because its value is still supplied by an undeclared compatible source binding. Reference `_check_input()` only checks old-side calls. This produces different publication eligibility for the same converter and declaration. Both providers can distinguish a copied slot from a newly assigned slot at the point of the read. [Reference input check](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:508>), [Engine input check](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:778>), [Declared fields](<E:/projects/limbo/gyldan-wz/dev-docs/MIGRATION_CONTRACT.md:134>)

Enforce one interpretation of declared source inputs across both providers, including target reads that resolve copied values and full keyed reads. Close with equivalent raw converters reading an undeclared copied scalar, reading a copied keyed set and reading a newly assigned output.

## 2. Invariant analysis

- The qualified public Python field split, default-only addition and strict/retained validator cases exercised the detached paths on installed Shared. The read-only publisher case stayed outside a transaction, and default assessment left the old record’s field set intact. The focused Reference suite exercised an overlay-local value, a child-only subclass and record, historical reads and a pin evaluated after the parent advanced. [Shared integration](<E:/projects/limbo/gyldan-wz/gyldan-shared-py/tests/test_migration_preflight_integration.py:50>), [Reference pinned trial](<E:/projects/limbo/gyldan-wz/gyldan-test-py/tests/test_migration_preflight.py:124>)
- Native and Reference pin preparation to process-owned provider state. Native checks database and issuer identity on the underlying object. Reference checks its issuer and issued-object map. The ordinary wrong-endpoint path refuses instead of reconstructing a token from digests. Native callback proxies expire at the end of a call, and the Shared callback bridge releases its connection mutex before invoking converters or reports. [Native issuer check](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1689>), [Reference issuer check](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/migrations.py:950>), [Native bridge ownership](<E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/migration_bridge.h:286>)
- Both candidate paths distinguish property-definition identity, storage name, type, shape and target reference when copying. They check incompatible prospective overlay bindings independently of current stored keys. Native conversion projection can mask an obsolete physical slot, and Reference performs an additional effective visibility comparison. These paths establish the relevant approach for detached assessment without adding writes or changing ancestry. [Native compatibility](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:69>), [Native fallback](<E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/migration.h:497>), [Reference fallback](<E:/projects/limbo/gyldan-wz/gyldan-test-py/src/gyldan_testing/_migration_schema.py:364>)

## 3. Risks and next action

Remediate the Phase 1 findings on one settled tuple and rerun the original counterexamples and positive provider controls before starting live conversion. Keep persistence, replay, attached query behavior and per-hop merge in their assigned gates.
