# BEYOND_MEMORY_TRANSACTIONS_INTERFACES — CODE-AXIS REVIEW

**Review object:** `23624edb220b4621fe6ff8ca0a86422f675dc12a`, lock `9496c21efea81436b52329ef86ecdf6f523b83bb`, main, next alpha, proposed RC3, no backport.
**Baseline:** Root `e990b1a`, Core `055f474..96e0f01`, Engine `03090ea..0ee08dc`.
**Date:** 2027-01-02
**Axis:** Independent, adversarial, read-only Code review. Filed verbatim by lane owner.

**Verdict: NO-GO** — Two P2, one P3.

## 0. Evidence base

Verified tuple twice. Read headers cold, then INTERFACES.md, member diffs, approved design and transaction tests. Focused passes reported separately.

## Problem, requirement provenance, and scope

Parallel implementation requires consistent ownership, revision and failure contracts. Core and Engine declarations alone are authorized.

## 1. Findings

### [P2-1] Revision semantics diverge

`transaction_workspace.h:37` counts calls. Existing `transaction.h:458–462` counts logical operations and excludes materialization. One two-operation call or migration batch diverges. Specify existing semantics and test both cases.

### [P2-2] Terminal failure phase ambiguous

`transaction_workspace.h:83` combines metadata staging and commit. A mid-metadata I/O failure needs CORE-149 handling distinct from CORE-143 commit failure. Specify staging exceptions versus terminal results and test both.

### [P3-1] Lifetime fixture retains owner

`transaction_interfaces_test.cpp:162–171` retains the source through capture. Destroy capture before advancing effects.

## 2. Invariant analysis

Typed metadata and publication ordering otherwise compose.

## 3. Risks and next action

Pause before parallel implementation.
