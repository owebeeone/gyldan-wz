# Staged stores — STATE-AXIS REVIEW

**Review object:** `BEYOND_MEMORY_TRANSACTIONS_STORES.md` and candidates at `db6cd246e014604f6fd360857f5dc5a8b928eb45`, `main`, next alpha, no backport.

**Baseline:** `4eeba9e`, lock `af1364a0cb908b54c435023b58490267062bab5d`, Shared `2f6de1c..02c5d7840fd20b0413102aa08e8bdce3f8495066`.

**Date:** 2027-01-02

**Axis:** Independent, adversarial, read-only state review. Parallel review excluded. Filed verbatim by lane owner.

**Verdict: GO** — zero findings within scope.

## 0. Evidence base

Verified tuple twice and clean workspace. Reviewed Shared diff, Engine store preparation, subprocess boundaries, replay oracle and disclosures. No runtime reruns.

## Problem, requirement provenance, and scope

The approved plan requires bounded staging and journal-only restart controls. Isolated store comparisons and generic journal fixtures exercise those requirements without changing production behavior.

## 2. Invariant analysis

Suppressed preflight errors prevent sink invocation. Partial staging restores baseline visibility, retains earlier snapshots and latches failure through abort. Final writes follow Engine’s last-assignment and equality rules. Precommit verification requires surviving unfinished records. Postcommit verification requires a trusted terminal and complete ordered payloads. Scratch refusal precedes two independent reopens with unchanged journal contents.

## 3. Risks and next action

Continue semantic integration and durability fault injection. These controls establish process-exit behavior only. Power loss, actual disk exhaustion and full Shared recovery remain unqualified.
