# Mapping windows — STATE-AXIS REVIEW

**Review object:** `894d6468a0b1fece37a39bd973ac111030d630ef`, `main`, next alpha, no backport.

**Baseline:** `bdb31b8`, lock `0789a8f5e7aae7a0eb81be41c95a108335498b63`, Mapped `20869bd`, Object Table `dc5b7c9`, Shared `c3ff475`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only. Parallel review excluded.

**Verdict: NO-GO** — one P2. I pre-commit to GO upon verified closure.

## 0. Evidence base

Verified tuple twice and clean workspace. Inspected member diffs, Mapped publication and attachment, Files handle ownership. No runtime reruns.

## Problem, requirement provenance, and scope

Measured residency justifies safe detach. Production Mapped must preserve concurrent reader safety under MAP-5.

## 1. Findings

### [P2-1] Cold attachment races checkpoint file access

`segment_files.h:621,1496,1520` replaces `existing->file` under `cold`, while checkpoint preparation accesses that same handle without synchronization. Reopen a populated tail, extend through rollover, detach quiescently, then race an old reader’s cold attachment against origin reading. Concurrent shared-pointer replacement risks invalid handle access. Serialize checkpoint file access or pin its handle under `cold`. Regression-test coordinated attachment during origin reading.

## 2. Invariant analysis

Frozen remapping preserves pending extent and read-only protection.

## 3. Risks and next action

Close the production race before acceptance.
