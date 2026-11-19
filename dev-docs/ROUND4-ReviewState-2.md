# Round Four remediation — State-axis review

**Review object** — Local Round Four remediation diffs governed by [ROUND4-RemPlan.md](ROUND4-RemPlan.md), targeting **alpha on `main`**.

**Date** — 19 November 2026.

**Axis** — Independent, adversarial, read-only review of admission loss, recovery, publication ordering and failed preparation.

**Verdict: NO-GO.** Three P2 findings remain open across R4-002 and R4-004. This verdict covers the local patch.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| R4-002 | Retire the session on confirmed loss or replacement of an admitted journal. | Missing admitted child journals now enter the Engine retirement path. A dependency replacement between replay-plan capture and writable reopen enters the same path. Confirmed root-journal absence and dependency replacement before plan capture still bypass it. [Native admission](../gyldan-shared/include/gyldan/shared/native_open.h#L672), [fault regressions](../gyldan-shared/tests/native_fault_test.cpp#L278) | **Open**, P2-1 and P2-2 |
| R4-004 | Reject aliases among incoming manifest paths before changing the owned source cache. | Exclusive staging rejects both file aliases and aliases between logical parent directories when staging and live source share lookup rules. The original counterexample still reaches publication when the live directory folds names and the staging directory distinguishes them. [Staging and live refresh](../gyldan-gci/src/gyldan_gci/worker.py#L149) | **Open**, P2-3 |
| R4-005 | Install only after all selected environments pass for a preset. | A named environment failure sets the preset status before later environments execute. The install gate reads that status after the loop. The regression covers refusal and one install when all pass. [Worker](../gyldan-gci/src/gyldan_gci/worker.py#L530), [regression](../gyldan-gci/tests/test_gci.py#L38) | Source-resolved |
| R4-009 | Check the effective mount of cache, scratch and other selected destinations. | A cache or scratch directory on a different nested mount is refused before scratch or cache creation. An absent destination is checked using its nearest existing ancestor. [Mount check](../gyldan-gci/src/gyldan_gci/worker.py#L78), [destinations](../gyldan-gci/src/gyldan_gci/worker.py#L464), [regression](../gyldan-gci/tests/test_gci.py#L87) | Source-resolved |
| R4-010 | Install one final token per Store field and preserve prior state on a refusal. | Base Radix retains one token per logical branch link, entry and bitmap word. Look-aside retains one per head array element, count, deletion mask and base-root pair. Accumulated mirrors remain private through a failed preparation. [Base preparation](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L180), [look-aside preparation](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L207), [regressions](../gyldan-radix-map/tests/look_aside_test.cpp#L177) | Source-resolved |

Source resolution records the counterexample trace. Runtime closure was outside this review's commands.

## Changed-range analysis

Shared extends the existing admission-loss signal to missing journals and two dependency reopen checks. GCI adds exclusive staging, effective mount checks and an installation gate. Radix keeps the latest prepared token per destination and checks writer liveness during look-aside root inspection. The Engine cross-check covered final-schema validation and compound property-definition admission. The open findings are incomplete paths in the existing admission and publication boundaries. I identified no new architectural root cause.

## 0. Evidence base

The start and end checks returned identical workspace HEAD, member base SHAs and patch digest. The combined digest was `641a199cb244295ba6fb0be2c93c91f641075154a219301aeabef984cd1e6d87`. Workspace HEAD was `97517aa64916550d59b2a0c5be45866f7cb9a9d6`.

| Member | Base HEAD |
| --- | --- |
| Core | `73396f06d37c9fa54e6e324b668c6bff9233424c` |
| Core Python | `4dac9126e40007d0e811c71a10fb6bfbad95d2cd` |
| Engine | `b8b4f6545eea72344106e8bc6ded955f5522d47f` |
| Shared | `189dbb138789ce29dd919e6f807a49f2df8fb4e9` |
| Shared Python | `e0cd49c090efb70e8efb583098fc9d39ac0825bc` |
| GCI | `5a2a311506ace0262a1efbdd76836c8f1e9272d8` |
| Log | `1358b2223f864e882d1f1a788119f138932c10a4` |
| Radix Map | `d85d9ac8a02e1e6d9f12b6974e2721a78a5903ff` |

I read the local patch with `git diff` and traced callers, contracts and regression code using `rg` and `Get-Content`. The controlling plan and prior Round Four reports establish the counterexamples. I ran no builds, tests, network calls or Git mutations. The pre-existing `AGENTS.md` and `ROUND3-SUMMARY.md` edits were excluded from the review object. [Remediation plan](ROUND4-RemPlan.md), [Round Four summary](ROUND4-SUMMARY.md), [prior State review](ROUND4-ReviewState.md)

## Problem, requirement provenance, and scope

The operator requested parallel implementation of all 12 Round Four findings in this checkout. The State scope covered fixes to Shared admission, GCI cache qualification and publication, and Radix token preparation, plus an Engine cross-check. The workspace's alpha policy requires updating affected interfaces and callers together. The patch targets alpha on `main`, with no assigned release or backport.

Shared's storage-loss contract requires the session to go stale when a rescan confirms loss or physical replacement of files it already uses. Catalog already distinguishes a missing root in its inventory, and Engine already implements retirement and retained views. Those mechanisms support local corrections. GCI needs a precondition based on effective destination lookup behavior because the original counterexample can pass archive content validation. Preset status already provides the installation gate. Store's existing token API supports replacing the uninstalled prepared value in each batch mirror without changing Store or its contract. Catalog, Journal and Store were read as dependencies. No external editing, continuous monitoring, publication or new infrastructure was required for these conclusions. [Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md#L555), [Catalog root diagnosis](../gyldan-catalog/include/gyldan/catalog/inventory.h#L463), [Engine retirement](../gyldan-engine/include/gyldan/engine/database.h#L736), [Store field-token contract](../gyldan-store/dev-docs/API.md#L288)

## 1. Findings

### [P2-1] Missing admitted root journal bypasses session retirement

With an exposed root and an active child writer, move the root journal out of the database directory while leaving the working files present. Starting a root transaction reaches `UnitCatalog::inspect`, which selects by database ID. `Discovery::select` finds the database but cannot find a root journal. It throws `DatabaseRefused(Refusal::role_conflict)` before `journal_chain` can produce a unit-specific `journal_missing`. The new catch in `open_unit` recognizes only `StorageReplaced` and `journal_missing` with an admitted unit. Engine therefore never receives `StorageAdmissionLost`. The child writer and database-open lease survive this discovery of admitted journal loss, contrary to SHR-66. [Catalog admission](../gyldan-shared/include/gyldan/shared/unit_catalog.h#L39), [missing root path](../gyldan-shared/include/gyldan/shared/discovery.h#L370), [retirement dispatch](../gyldan-shared/include/gyldan/shared/native_open.h#L672)

Preserve the distinction between confirmed root absence and an ambiguous root conflict. Carry confirmed absence through retirement while preserving the applicable public refusal. Extend the fault regression to remove the admitted root journal while a child writer is active. Assert the refusal, retained reads, stale mutation responses, and release of the child writer and database-open leases.

### [P2-2] Catch-up uses a replacement dependency already present when the replay plan is captured

Start with the existing catch-up regression's admitted root and child and its unpublished child change. Move the root journal aside and put a byte-identical copy with a distinct physical identity at the original name before starting the child transaction. Admission verifies the child's journal against the existing factory entry. The dependency replay plan then takes its root journal identity from the new inventory. Native Factory can give the checking owner the existing mapped root from its cache. The later writable comparison checks the copied journal against the same copied journal from the plan, so it succeeds and syncs the replacement. The typed exception closes the replacement window after plan capture. This earlier replacement window can consume the replacement and leave the session writable. [Current-unit admission and plan capture](../gyldan-shared/include/gyldan/shared/native_open.h#L762), [dependency sync](../gyldan-shared/include/gyldan/shared/native_open.h#L865), [cached native entry](../gyldan-shared/include/gyldan/shared/native_factory.h#L132)

Compare each already-admitted dependency with its admitted journal identity before replay validation consumes it, retaining the post-capture writable reopen comparison. Test the physical replacement both before capture and on writable reopen. Assert the original refusal, stale session, retained reads and released authority.

### [P2-3] Staging can distinguish names that alias in the live source tree

The new check creates paths exclusively inside a fresh `incoming-*` sibling. The live refresh can use an existing directory with different case lookup rules. For example, on ext4 with casefold support, a worker can have a case-folded live `source/include` directory on the same filesystem as an ordinary case-sensitive staging directory. No filesystem changes during transfer are needed. Send `include/Header.h` and `include/header.h` with different bytes. The staging directory can hold both. During live refresh, the second `os.replace` resolves the same live name and overwrites the first. The worker writes a two-entry ledger and reports a successful source refresh with one effective file. The regression probes at one ancestor and assumes the same result for both trees. [Exclusive staging](../gyldan-gci/src/gyldan_gci/worker.py#L149), [live publication](../gyldan-gci/src/gyldan_gci/worker.py#L197), [case behavior regression](../gyldan-gci/tests/test_gci.py#L384)

Establish distinctness under the lookup rules of the live destinations before changing the manifest or owned source files. A regression with different lookup behavior in staging and the live destination should assert refusal and unchanged prior manifest and source bytes.

## 2. Invariant analysis

- **Engine final schema, R4-001.** A reverted schema slot still has a last admitted operation. Commit preparation marks it as a schema edit before filtering out its net effect. It validates surviving writes before allocating the new publication or writing commit metadata. Failure takes the existing rollback and writer-release path. The source regression tests rejection with no new committed journal snapshot and a subsequent compatible write. [Preparation](../gyldan-engine/include/gyldan/engine/transaction.h#L526), [commit and rollback](../gyldan-engine/include/gyldan/engine/database.h#L1017), [regression](../gyldan-engine/tests/database_test.cpp#L314)
- **Compound journal mutation, R4-003.** Definition creation and owner attachment reach one `accept` call after validation of the joint candidate. An inherited-name conflict throws before the journal receives the record batch. Engine reserves operation capacity before Journal admission and installs the pending state after the batch succeeds. Native Journal prepares the complete batch before appending frames and retains its existing stopped-writer behavior on append failure. [Compound preparation](../gyldan-engine/include/gyldan/engine/transaction.h#L416), [Engine admission](../gyldan-engine/include/gyldan/engine/transaction.h#L294), [Journal batch preparation](../gyldan-journal/include/gyldan/journal/writer.h#L205)
- **Shared retirement.** On a typed admission-loss signal, Engine captures last admitted and pending views before dropping write authority. Those steps cover the new admitted child-loss and dependency reopen checks. P2-1 and P2-2 concern cases that never enter this sequence. [Engine admission guard](../gyldan-engine/include/gyldan/engine/database.h#L759)
- **Store preparation and install.** Successive preparations update private mirrors and replace an uninstalled token for the same destination. Commit installs only the surviving tokens. A preparation exception marks the batch failed before publication. Look-aside root inspection also checks the writer's liveness in both the empty and populated cases. [Base install](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L377), [look-aside inspection and install](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L306), [Store preconditions](../gyldan-store/dev-docs/API.md#L295)

## 3. Risks and next action

Remediate P2-1 through P2-3 within the existing admission and publication boundaries and re-trace each counterexample on the corrected digest. The regressions cited for source-resolved rows still require runtime verification.
