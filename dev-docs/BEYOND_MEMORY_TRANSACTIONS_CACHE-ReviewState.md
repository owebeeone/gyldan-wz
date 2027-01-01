# Private mapping cache — STATE-AXIS REVIEW

**Review object:** `78ed7a702841e583c8f8f35c7c15ffef35bb23bf`, main, next alpha.

**Baseline:** `3cab2ad`. Engine `79dac15..1491dbc`, Shared `c3ff475..725f405`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only durable-state review. Parallel review excluded.

**Verdict: GO** — no findings.

## 0. Evidence base

Verified tuple twice and clean workspace. Read CACHE.md, member diffs, Engine `model_layout.h:577–590`, Shared `transaction_fresh.h:258–402`, capacity fixture and cache regression. Test results reviewed as reported.

## Problem, requirement provenance, and scope

The approved plan requires bounded-memory measurement. Observed admission failures justify localized private eviction and read retries. Engine’s warning correction preserves optional run semantics. Other dependencies remain unchanged.

## 2. Invariant analysis

Eviction preserves registered payloads and occurs between complete operations. Refused reads unwind before one retry. Persistent shortfall propagates without restarting mutations. The oracle checks publication, previous-reader isolation, reconstructed values, ranks, stamps and physical extents.

## 3. Risks and next action

Accept the measurement. Keep activation blocked pending scalable traversal and lifetime evidence.
