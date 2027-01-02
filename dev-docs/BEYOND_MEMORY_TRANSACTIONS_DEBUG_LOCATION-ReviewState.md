# DEBUG_LOCATION — STATE-AXIS REVIEW

**Review object:** `3480f24cfd05734662222e38004769467025d083`, lock `297afe78dc4b2ea00d9ddc6a7e44c957495cd3a8`.  
**Baseline:** `ab29543`, Journal `522d9d7→a0af758`.  
**Date:** 2027-01-02  
**Axis:** Independent, read-only state review.

**Verdict: GO** — No findings.

## 0. Evidence base

Verified tuple stability and inspected committed diffs and `DEBUG_LOCATION.md`.

## Problem, requirement provenance, and scope

The user authorized debug-only checks of internal invariants.

## 2. Invariant analysis

`reader.h:229–234` accepts exact endpoints and short-circuits invalid offsets before subtraction. The assertion has no side effects and disappears under `NDEBUG`. Required runtime error handling remains unchanged.

## 3. Risks and next action

Execution probes remain pending. Target `main`, next alpha, proposed RC3, no backport.
