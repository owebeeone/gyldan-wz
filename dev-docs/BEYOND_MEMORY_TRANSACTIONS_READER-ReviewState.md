# Windowed reader — STATE-AXIS REVIEW

**Review object:** `132b9b83660869b22610698a4f122a5e173d12a2`, main, next alpha.

**Baseline:** `c173b0a`, Mapped `64d3229..fe179d0`, Shared `ab866f6..a6d6563`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: GO** — no findings.

## 0. Evidence base

Verified tuple twice and clean workspace. Read READER.md, member diffs, MAP-15, Mapped `segment_files.h:824–907,1265–1297`, attachment helpers and Shared restart checks. Results reviewed as reported.

## Problem, requirement provenance, and scope

The approved resource investigation reproduced eager-open refusal under the additional mapping allowance. Optional reader eviction preserves ordinary admission without changing production selection.

## 2. Invariant analysis

Both opens inspect the same inventory and physically map listed members. Quiescent unmap retains identity bindings. Remapping checks physical and logical identity before admission. Tests exercise seal verification, captured head stability, eager refusal cleanup, independent model reads and mapping release.

## 3. Risks and next action

Accept isolated reader admission. Keep live catalog concurrency and total resource qualification deferred.
