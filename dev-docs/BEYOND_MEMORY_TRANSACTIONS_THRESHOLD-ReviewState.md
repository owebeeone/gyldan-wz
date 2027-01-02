# BEYOND_MEMORY_TRANSACTIONS_THRESHOLD — STATE-AXIS REVIEW

**Review object:** `2fe863ca320b8d8cfd610f6c33c4399dce6b86e9`, lock `e73c6d22bd3c966a6a429d376e325dac09f39e74`.  
**Baseline:** `711a5a5`. Engine `2c43e9d→3da533f`, Shared `231e45d→fed6d34`, Shared-py `3910369→b7f1e20`.  
**Date:** 2027-01-02  
**Axis:** Durable state and adversity. Independent, adversarial, read-only.

**Verdict: GO** — No blocking findings.

## 0. Evidence base

Verified the tuple and member lock transitions at both boundaries. Reviewed committed diffs, `THRESHOLD.md`, Python option tests, public API tests, scratch spill tests, pipeline workload and recovery cursor tests. No tests executed independently.

## Problem, requirement provenance, and scope

The user requested configurable open-time scratch thresholds and measurement of 4,000 Gadren identities with ten changed properties each. The three member changes implement session plumbing and reduce candidate workspace consumption. No additional infrastructure or persistent format change is required.

## 2. Invariant analysis

Session thresholds remain independent across reopen. Python rejects invalid values before filesystem access. Scratch allocation respects partial final pages and ring boundaries. Spill advances the disk frontier after successful append. Compact index widths preserve full offsets and lengths. Decision blocks retain ordinal alignment. Replay validates original streams before exposing ranked creations and effective writes through independently pinned cursors.

## 3. Risks and next action

The committed workload denies scratch creation at 64 MiB and verifies all 40,000 recovered ordinals. Reported byte counts describe synthetic private workspace consumption. Production v5 routing, actual Gadren runtime and whole-process memory qualification remain outstanding.

Proceed with integration qualification on `main`, next alpha, proposed RC3, no backport.
