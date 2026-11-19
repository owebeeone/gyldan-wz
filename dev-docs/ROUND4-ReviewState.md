# Round Four — State-axis review

**19 November 2026 · Independent State axis · NO-GO**

Reviewed `main` at workspace root `97517aa64916550d59b2a0c5be45866f7cb9a9d6` and all 27 full member SHAs in the committed [workspace lock](../gwz.conf/gwz.lock.yml). The root and all 27 member HEADs matched those pins at the start and end, with zero discrepancies. The uncommitted root `AGENTS.md` was applied as instructions and excluded from the review object. The uncommitted `dev-docs/ROUND3-SUMMARY.md` was excluded. The comparison baseline is the Round Three tuple at `52ec114`.

The source-only checkpoint has three open P2 findings. Proposed fixes target **alpha on `main`**. No backports were assessed.

## Prior finding closure

| Finding | Source disposition |
| --- | --- |
| R3-003 · Shared journal replacement | **Source-resolved for the original counterexample.** Admission detects the different physical journal, forwards a typed refusal, captures the last admitted state, abandons the active writers and retires the open lease. The checked-in regression also asserts pending and uncached retained reads, and the ability to acquire exclusive locks while the original session remains alive. Confirmed loss and another replacement path remain open under P2-1. [Native Factory](../gyldan-shared/include/gyldan/shared/native_factory.h#L152), [Native Open](../gyldan-shared/include/gyldan/shared/native_open.h#L673), [Engine](../gyldan-engine/include/gyldan/engine/database.h#L736), [regression](../gyldan-shared/tests/native_fault_test.cpp#L265) |
| R3-006 · GCI interrupted source update | **Source-resolved for the original interruption.** GCI verifies the incoming archive, replaces the ownership ledger with the union before moving files, and narrows it only after refreshing the live tree. A subsequent run with the baseline manifest can find and delete the omitted file. An unchanged file follows the hash-equal path and retains its timestamp. [Worker](../gyldan-gci/src/gyldan_gci/worker.py#L163), [regression](../gyldan-gci/tests/test_gci.py#L276) |
| R3-007 · Store nested layout allocation | **Source-resolved.** The allocation guard is per writer state and is acquired before reading or changing allocation placement. Nested allocation fails before registration and unwinding releases the guard. The caller initializer starts after successful allocation and can still nest. The post-hook liveness check precedes block registration and frontier update. [Guard](../gyldan-store/include/gyldan/store/plain_store.h#L100), [allocation](../gyldan-store/include/gyldan/store/plain_store.h#L649), [initializer](../gyldan-store/include/gyldan/store/plain_store.h#L567) |
| R3-014 · Docs late read and partial refresh | **Source-resolved for the original failure and the process interruption tested in source.** The late read and validation work occurs in staging. If publication is interrupted after moving the old vendor directory, the backup can be restored. If the new vendor is already live, recovery checks it against the staged manifest before moving it away and restoring the old tree. After the manifest is installed, recovery retires the pending directory. [Sync and recovery](../gyldan-docs/tools/sync_sources.py#L188), [regressions](../gyldan-docs/tests/test_provenance.py#L75) |

## Changed-range analysis

Fourteen member pins changed since Round Three. Shared and Engine introduce the admission-loss transition and final-schema checks. Store adds the writer-local guard. Radix changes batch liveness and deferred folding. Docs adds staged refresh and rename recovery. GCI changes the cache ownership protocol and adds named filesystem test environments. Shared Python preflights schema edits, changes metadata traversal and separates wheel preparation from installed-wheel tests. Python and Core Python change the staged edit baseline and key normalization. Test Python protects built-in validation. Log pins routing across argument evaluation. Base, B+ Tree and Generations carry formatting changes in the sampled range.

GCI `16446bc` and Shared Python `ae081fe` introduce filesystem qualification changes in addition to the Round Three fixes. The new installation and mount-placement defects attach to that changed behavior. Files, Journal, Catalog, Mapped and Memory have unchanged pins but provide state and authority to changed call paths.

## Evidence base and coverage

Controlling evidence was the committed [Round Three review](ROUND3.md), [Round Three summary](ROUND3-SUMMARY.md), [workspace C++ standard](CPP_CODING_STANDARDS.md), and the member contracts cited below. I inspected source and regression code. No tests, builds, formatting checks, runtime probes, repository mutations or network requests were performed. The Round Three summary's reported test passes are historical evidence.

| Member | Pin prefix | Actual coverage |
| --- | --- | --- |
| Base | `a789934c` | Sampled CRC table, accumulator and tail code. |
| BigInt | `3b1ba722` | Sampled stateful allocator ownership checks. |
| B+ Tree | `118d29e8` | Traced directory mutation through `prepared_state` and installation. |
| Catalog | `a11564be` | Sampled alias physical identity comparisons and their use by Shared. |
| Core | `73396f06` | Read stale retention and handle-operation contract. |
| Core Python | `4dac9126` | Sampled normalization of keyed query looks. |
| Docs | `72921348` | Traced staged verification, refresh exclusion, publication and rollback after each rename. |
| Engine | `b8b4f654` | Traced admission, retained views and writer retirement, commit validation and replay. |
| Files | `dba3d968` | Sampled open-file identity, lock proofs and old-file lifetime. |
| GCI | `5a2a3115` | Traced archive verification, ownership ledger, cache locking, build mount and test/install stages. |
| Generations | `869c3bd5` | Read allocation and object lifetime paths plus candidate freeze and publication ordering. |
| Grow List | `7959f31c` | Sampled prepared radix slot and stored-root token installation. |
| Journal | `b441bb73` | Traced append and two-sync checkpoint commit, error classification and recovery-input physical identity. |
| Key Encoding | `c47ecece` | Sampled typed key writers and float canonicalization requirements. |
| Log | `1358b222` | Sampled route pin acquisition and channel mutex boundaries. |
| Mapped | `dba14d8c` | Read segment attachment and readiness/replacement checks. |
| Memory | `d5316f0a` | Sampled Engine heap assembly, replay and process guard. |
| Object Table | `3dbd38a6` | Sampled reference install and allocation refusal boundaries. |
| Python | `2913988d` | Traced staged baseline after partial flush refusal and default/type ordering. |
| Query | `cdff2508` | Sampled index/executor cursor contract. |
| Radix Map | `d85d9ac8` | Traced base and look-aside batch mirrors, fault paths and deferred token installation. |
| Shared | `189dbb13` | Traced live admission, physical identity, retained reader capture, lease retirement and journal catch-up. |
| Shared Python | `e0cd49c0` | Traced schema preflight/staging, iterative metadata traversal and wheel/fixture separation. |
| Store | `80d1cb11` | Traced creation, cloning, reservation guard, allocation registration and field-token contract. |
| Test Python | `520b2d2a` | Sampled mandatory built-in schema bindings and validator topology checks. |
| Testing | `2c98b28d` | Sampled typed world registration and allocation accounting ownership. |
| Validator | `0577b594` | Sampled compiled evaluation interfaces at the schema boundary. |

## Problem, necessity and authorized scope

Round Three established that journal replacement could leave a live writer session, a failed cache refresh could leave source files outside the ownership ledger, reentrant allocation could publish overlapping logical placement, and a late Docs input failure could prevent retry. Each repair has a direct connection to the observed failure. The native admission signal crosses Shared and Engine because Shared detects physical identity loss while Engine owns the logical views and active writers. The Store guard is local to preparation. GCI's write-ahead ownership ledger and Docs' fully staged bundle address different publication requirements.

The operator authorized an adversarial, parallel, source-only re-review. The committed Round Three documents record the fixes and historical verification. Repository contracts control the expected state behavior. No separate program checkpoint authority was identified. The Pi instruction establishes an XFS preference for routine Shared Python qualification. GCI's `build_mount` is an optional control whose documented configured guarantee is reviewed here. The review does not reopen the Files fork policy decision or treat the disclosed opt-in B+ Tree round-trip coverage gap as newly discovered.

## Findings

### P2-1 — Confirmed admission loss can leave a Shared session writable

**Invariant.** SHR-66 requires an unexpected loss or replacement of storage already admitted by a live session to refuse the operation and retire the session under SHR-100. A fresh session must be able to recover without old write authority blocking it. [Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md#L555), [Core retention contract](../gyldan-core/dev-docs/REQUIREMENTS.md#L165)

**Trace and impact.** Start from an admitted child whose working files remain present. If its journal becomes unavailable, an attempted child write reaches `open_unit` under a newly acquired unit lease. `UnitCatalog::inspect` requests the child's journal chain from the fresh inventory. Discovery reports `journal_missing` as plain `DatabaseRefused`. `open_unit` forwards that exception without the `StorageAdmissionLost` signal on which Engine's retirement depends. The refused child's attempted writer unwinds, but the session and unrelated active writers remain healthy. They can accept further writes and retain the database-open lease. During catch-up, the dependency journal physical-mismatch check likewise raises a plain refusal even when the dependency was already admitted. [Writer admission](../gyldan-shared/include/gyldan/shared/native_factory.h#L369), [catalog inspection](../gyldan-shared/include/gyldan/shared/unit_catalog.h#L39), [missing journal](../gyldan-shared/include/gyldan/shared/discovery.h#L186), [dependency replacement](../gyldan-shared/include/gyldan/shared/native_open.h#L867), [staling dispatch](../gyldan-engine/include/gyldan/engine/database.h#L759)

**Correction and closure.** Route confirmed loss and physical replacement of admitted storage through the session retirement signal while preserving the public reason. Keep coordinated rebuilds and unavailable units that were never admitted under their existing rules. Extend the replaced-journal regression with confirmed absence and a dependency replacement during catch-up. Assert the primary refusal, preserved reads, rejection of further mutations and release of active writer and open locks.

### P2-2 — GCI installs a package after a named test environment fails

**Invariant.** Installation follows qualification for the preset. The single-environment path aborts before `cmake --install` upon CTest failure. Named filesystem environments should preserve that property while reporting each selected test result. [Runner design](../gyldan-gci/dev-docs/DESIGN.md#L6), [run sequence](../gyldan-gci/README.md#L147)

**Trace and impact.** With installation enabled by default, a named environment records a filesystem mismatch or CTest failure, marks the preset failed and continues. After the environment loop, the unconditional installation step writes to the same `install/<preset>/<snapshot>` prefix used by a successful run. Only afterward does the worker set the target status to failed. A normal configured qualification failure therefore leaves a newly installed package at the usual artifact path. The existing environment failure regression opts out of installation. [Worker](../gyldan-gci/src/gyldan_gci/worker.py#L500), [regression](../gyldan-gci/tests/test_gci.py#L36)

**Correction and closure.** Install a preset only after every selected environment passes. Exercise the default installation setting with a failed first environment and a successful second one. Verify both test results and no installation. Verify one installation when all selected environments pass.

### P2-3 — GCI checks the configured build mount but can use a different filesystem

**Invariant.** When `build_mount` is configured, the effective build cache and build scratch must be on the designated non-system storage. [Runner documentation](../gyldan-gci/README.md#L113)

**Trace and impact.** The worker queries `findmnt` for the configured mount path. For the resolved cache root and scratch/cache children it checks only path ancestry. An ordinary second filesystem mounted at a descendant directory remains lexically under the configured path. If the cache is on that descendant mount, or only `tmp` is on it, admission passes and the worker sends build artifacts or scratch to the wrong filesystem. This can invalidate the reported storage placement during Raspberry Pi qualification. [Worker mount validation](../gyldan-gci/src/gyldan_gci/worker.py#L422), [preset build path](../gyldan-gci/src/gyldan_gci/worker.py#L476)

**Correction and closure.** Validate the actual mount containing the effective destinations, using the nearest existing ancestor for directories that will be created. Exercise a root backed by the configured mount, a root on a separate nested mount, and a scratch directory on a separate nested mount.

### P3-1 — Radix batches install repeated tokens against Store's field lifetime contract

**Invariant.** A prepared field token requires its field to stay unchanged until installation. [Store API](../gyldan-store/dev-docs/API.md#L288)

**Trace and impact.** Two ordinary inserts into one base radix leaf bitmap word prepare two tokens for that word. Commit installs both in order. The first assignment changes the field after the second token's preparation. The look-aside batch does the same for head metadata across entries and folds. The current installer writes the captured value directly, which explains why this sequence can work with the shipped bindings. The batch depends on behavior outside Store's documented token contract. [Base preparation](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L231), [base installation](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L375), [look-aside preparation](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L258), [Store installer](../gyldan-store/include/gyldan/store/reference.h#L266)

**Correction and closure.** Keep the final prepared assignment per destination, or explicitly define and support ordered writes to the same destination in Store's contract. Cover two keys sharing a bitmap word and a look-aside batch with repeated updates across folds. Confirm final values and unchanged old state after failed preparation.

## Invariant analysis

- **Authority and retained state.** The original Shared replacement trace now preserves immutable and pending views before dropping writer and open authority. That proof is specific to operations that emit the admission-loss signal. Known-loss classification is incomplete.
- **Journal publication.** The reviewed Journal commit path syncs appended records before updating the end slot, syncs the slot before acknowledging success, and checks captured physical identity before repair. Engine's final-schema validation precedes publication and addresses the reviewed live/replay mismatch.
- **Preparation and installation.** Plain/Test Store now protects its allocation frontier from layout reentry. Radix's closed and failed base-Batch checks precede mirror lookups, while installation retains the documented live-token precondition. Repeated destinations remain a contract gap.
- **Tool restart.** The GCI ledger and Docs staged bundle handle the traced process interruption windows. Those traces are evidence about ordered file replacement during process failure. Power-loss durability and filesystem-specific crash persistence were outside the available evidence.

## Risks and next action

Keep the source-only checkpoint at NO-GO pending P2-1 through P2-3. The suggested closure regressions remain unexecuted. Files fork teardown and the opt-in B+ Tree round-trip gap remain previously disclosed follow-ups. No remediation was performed.
