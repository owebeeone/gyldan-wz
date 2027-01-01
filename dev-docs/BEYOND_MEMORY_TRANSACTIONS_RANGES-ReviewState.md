# Streaming journal ranges — STATE-AXIS REVIEW

**Review object:** `BEYOND_MEMORY_TRANSACTIONS_RANGES.md` and candidates at `a5c518540b1e9acaa9fab9c82cf87a36f3933da8`, `main`, next alpha, no backport.

**Baseline:** `b733d60`, lock `f5e90bef962ba75d95f1758135f11954e5b166b2`, Shared `6f20f58..2f6de1c`, Journal `6ba51a0..4df8061`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only state review. Parallel review excluded. Filed verbatim by lane owner.

**Verdict: GO** — zero findings within scope.

## 0. Evidence base

Verified tuple twice and clean workspace. Inspected both member diffs, scanner assembly and charging, recovery checksum, frame validation, decision failure tests and experiment disclosures. No runtime reruns.

## Problem, requirement provenance, and scope

RC2’s decision overflow and whole-transaction reader retention justify bounded metadata and range replay experiments. The approved phase permits an internal scanner sink and Shared candidates. Existing writer defaults remain intact.

## 2. Invariant analysis

Charging precedes indexing. Aborted and unfinished attempts lack terminal entries. Attempt-start coordinates distinguish reused identities. Historical cuts require exact scanned commits. Replay checks source identity, checksums, frame order and terminal coverage. Decision failures close the affected state machine. Consumers remain provisional through final verification.

## 3. Risks and next action

Proceed to active-state admission and recovery integration. The reported scale experiment establishes neither physical-RAM exceedance nor production crash safety.
