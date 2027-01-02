# BEYOND_MEMORY_TRANSACTIONS_NATIVE_DIRECTORY — STATE-AXIS REVIEW

**Review object:** `2c50b531b1a81877ebe76005f25797e6847abadc`, lock `489af62e5d6b04ce79bbe88d431edc1a8d9aa9db`.  
**Baseline:** `9dc9c3a`. Journal `a90f206→522d9d7`, Engine `3da533f→c1a856c`, Shared `f8b1e55→5f1940c`, Shared-py `280ffbf→7fb2c22`.  
**Date:** 2027-01-02  
**Axis:** Independent, adversarial, read-only state review.

**Verdict: GO** — One nonblocking P3.

## 0. Evidence base

Verified tuple stability. Reviewed committed diffs, recovery scan and receiver contracts, journal location handling, native replay tests and Python rebuild tests. Native qualification remained underway. No independent execution.

## Problem, requirement provenance, and scope

The user requested production memory-first paging. Writable recovery now pages effect directories through existing scratch primitives. Read-only and nonpaging paths retain their existing behavior. No encoding switch is required.

## 1. Findings

### [P3-1] Malformed scratch lengths lack a final bounds check

Shared `replay_directory.h:91–100` supplies scratch-derived locations to Journal `reader.h:229–243`. A damaged size extending beyond the captured end can produce a shorter window followed by an invalid `subspan`. As optional hardening, reject sizes exceeding the remaining captured range before slicing. Test a location ending one byte beyond the range. This requires scratch corruption outside the validated-location contract.

## 2. Invariant analysis

Creation ranks, effective write ordering and independent reader windows survive repeated application. Exceptions abort unpublished candidates. Read-only opens disable paging.

## 3. Risks and next action

Complete pending NativeOpen, replay-plan and recovery qualification. Aggregate plan memory remains separate. Target `main`, next alpha, proposed RC3, no backport.
