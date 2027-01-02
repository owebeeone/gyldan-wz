# BEYOND_MEMORY_TRANSACTIONS_V6_MODEL — STATE-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_V6_MODEL.md`, DRAFT at `9978d726fc2f3539eacf3c5fa6778f84247d8711`, lock `6a6e04775524da0577e3eb8cf03b6ae48c93378f`  
**Baseline:** Workspace `7617757`, Engine `531746b..b6afce40983005dd925ea5e32befda12b61b33bb`, Shared `ed83228..6da342105e375749d996d32156c1ec3e00aae59b`  
**Date:** 2027-01-02  
**Axis:** Durable state, failure and restart. Independent, adversarial, read-only and peer-blind.

**Verdict: NO-GO** — one P2. A live GO, B capacity NO-GO, C mapped publication GO, integration NO-GO.

## 0. Evidence base

`git rev-parse` confirmed the tuple at both boundaries. Inspected `git diff`, `git show`, `git grep` and `Get-Content` across the DRAFT, interface failure boundaries, Engine live, writer, recovery and metadata changes, Shared capacity, session, attempt, publication and native commit paths, rollover, publication and session tests. No tests run under this mandate.

## Problem, requirement provenance, and scope

The operator requested ordinary v6 transactions without forced scratch disk for small writes, with a configurable 64 MiB default. The two-pass implementation addresses rollover retries within Engine and Shared. Other members were reference only. No dependency change is necessary. The capacity pass introduces a separate disk requirement tied to segment geometry.

## 1. Findings

### [P2-1] Shadow reserves the entire segment before measuring any write

Shared `native_capacity.h:40–53,104–107` creates the tail at full capacity. A supported 128 MiB segment (`location.h:16–23`, Generations `types.h:210–233`) with a small bootstrapped prefix and one scalar assignment unconditionally creates and allocates a 128 MiB temporary file at the default threshold. Disk exhaustion can therefore refuse a tiny transaction with ample existing mapped space. Shared must size resident scratch by occupied and newly required ranges, spilling only on actual demand. Test this configuration with temporary file creation refused, require successful commit and replay, and retain an above-threshold spill test. Target `main`, next alpha, proposed RC3, no backport.

## 2. Invariant analysis

Speculative validation precedes staging and installation. Creation rank survives replay lookup. Capacity verification runs before the durability hook. Refusal unwinds publication, while the retained outcome distinguishes confirmation from visibility. Recovery verifies the resume boundary and clean physical scan before synchronization and private application.

## 3. Risks and next action

Correct P2-1 and rerun focused capacity and integrated publication tests before re-review. Whole-process qualification remains deferred.
