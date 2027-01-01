# Journal-backed effects — STATE-AXIS REVIEW

**Review object:** `fdf1882cca5c121d62d034ced3beaf2c68dd51f1`, main, next alpha, proposed RC3.

**Baseline:** `20fced0`, Journal `a7e243e..a90f206`, Engine `a30f633..03090ea`, Shared `dc04fc0..2c7b205`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: GO** — no findings.

## 0. Evidence base

Verified tuple twice and clean workspace. Read EFFECTS.md, three member diffs, Engine `database.h:5395–5750`, replay application and fault tests. Runtime qualification pending.

## Problem, requirement provenance, and scope

Wide recovery retained overlapping decoded payloads. Pinned locations and receiver buffer transfer address this measured cost under immutable-range authority.

## 2. Invariant analysis

Admission validates all rows before application. Pins survive reader destruction. Encounter ordinals preserve commit-directed creation ordering and effective writes. Each application receives an independent window. Load failures abort unpublished candidates. Validation spans expire before buffer transfer. Placement checks consume transferred values. Diagnostic checksums remain optional.

## 3. Risks and next action

Complete runtime qualification. Index, receiver and model growth remain open.
