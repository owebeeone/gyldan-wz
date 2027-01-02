# NATIVE_DIRECTORY — Code-axis review

**Review object:** Candidate `2c50b531b1a81877ebe76005f25797e6847abadc`, lock `489af62e5d6b04ce79bbe88d431edc1a8d9aa9db`  
**Baseline:** `9dc9c3a`, Journal `a90f206→522d9d7`, Engine `3da533f→c1a856c`, Shared `f8b1e55→5f1940c`, Shared-py `280ffbf→7fb2c22`  
**Date:** 2027-01-02  
**Axis:** Independent, adversarial, read-only code review.

**Verdict: GO** — No blocking findings within the checkpoint.

## 0. Evidence base

Verified workspace, lock and member revisions at both boundaries. Inspected implementation diffs, Core RecordedUnit validation, Journal location scanning, NativeOpen integration, replay and fault fixtures, Python rebuild tests and documentation. No tests executed independently.

## Problem, requirement provenance, and scope

The user requested production memory-first paging. Replacing resident effect directories in writable recovery addresses that requirement while preserving encoding 5. No additional infrastructure prerequisite emerged.

## 2. Invariant analysis

Record locations retain the original file pin. Each visit copies its read window. Core checks creation membership before resolution. Separate key prefixes prevent store/property collisions. Big-endian ordinals preserve write order, while creation lookup follows commit rank. Dropped writes remain subject to final-write validation. Read-only access disables paging, and lifecycle units avoid directory creation.

The seeded checkpoint fixture observes scratch creation and retains its pre-cut read fence.

## 3. Risks and next action

Each retained plan has an independent allowance. Aggregate admission, receiver deltas and live writes remain outstanding. Record pending native qualification results before acceptance on `main`, next alpha, proposed RC3. No backport.
