# Final writes — STATE-AXIS REVIEW

**Review object:** `6809777e713e74283dafc4f49df069ad1b6d0d98`, main, next alpha, proposed RC3.

**Baseline:** `bcafb75`, Engine `5f3ed11..e4c8fb4`, Shared Python `89c0f11..042fd8c`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only State review. Parallel review excluded.

**Verdict: GO** — no findings.

## 0. Evidence base

Verified tuple twice and clean workspace. Read FINAL_WRITES.md, both diffs, Engine `transaction.h:386–472,535–630,840–933`, immutable trie traversal and pending key encoding. Results reviewed as reported.

## Problem, requirement provenance, and scope

Phase 3 targets accepted-operation retention. The capped control demonstrated repeated payload retention. Resolving final assignments from existing immutable roots addresses that failure locally.

## 2. Invariant analysis

Suffix allocation precedes journal admission. Refusal preserves roots and ordinals. Captured roots keep traversal references alive. Sorting restores final-write order. Equal local writes remain conditional on a winning change. Creation decisions and migration boundaries preserve one-based numbering independently of logical revision.

## 3. Risks and next action

Accept writer retention. Recovery and first-read resource qualification remain blocked.
