# Private handle release — STATE-AXIS REVIEW

**Review object:** `19fad2f558957109aa6b1b1cdf544f2bc1dc39b4`, main, next alpha.

**Baseline:** `1d789ea`, Mapped `ffbd4be..fe8e0e0`, Shared `a2ecdeb..ed13ed2`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: GO** — no findings.

## 0. Evidence base

Verified tuple twice and clean workspace. Read HANDLES.md, both member diffs, Mapped `segment_files.h:588–687,1239–1290,1501–1575,1761–1909`, seal decoding and API contracts. Results reviewed as reported.

## Problem, requirement provenance, and scope

The approved bounded-memory investigation exposed retained handles after ordinary unmapping. Explicit private detachment addresses that limitation without changing transaction selection or formats.

## 2. Invariant analysis

Quiescent detachment retains binding and extent metadata. Reopening checks physical identity and header coordinates. Checkpoint pins survive concurrent reattachment. Copied targets fail before publication. Seal failures retain retry state. Frozen replay checks required handles.

## 3. Risks and next action

Accept private handle release. Keep activation, contention and metadata scaling unqualified.
