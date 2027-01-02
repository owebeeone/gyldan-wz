# BEYOND_MEMORY_TRANSACTIONS_UPGRADE — STATE-AXIS REVIEW

**Review object:** `f7f72dc422590be851810ce835a52496fa7b79ba`, lock `4a66f4ef17102036b91d32dc8e99c4a271806597`.  
**Baseline:** `6584948`. Core `1fc8b79→e019730`, Shared `4ae4339→271c971`, Shared-py `438257a→e2a8979`.  
**Date:** 2027-01-02  
**Axis:** Durable state and adversity. Independent, adversarial, read-only.

**Verdict: NO-GO** — One P2. I pre-commit to GO upon verified closure.

## 0. Evidence base

Verified tuple and member parents at both boundaries. Read committed diffs, `UPGRADE.md`, native conversion and inspection tests, Shared attempt tests, structural index, journal boundary verification and existing decode contracts. No builds or tests executed.

## Problem, requirement provenance, and scope

The user authorized RC3 candidate conversion using the existing v5 decoder one transaction at a time. Core, Shared and Shared-py implement that path. No production switch or additional infrastructure is required.

## 1. Findings

### [P2-1] Source overrides can publish unreadable candidate records

`journal_upgrade.cpp:865–869,914–922` accepts overridden source budgets and copies records without checking destination limits. A valid v5 SetStore carrying a 9 MiB string passes with `--max-decode-string-bytes 10485760`. Conversion can publish successfully, yet Shared `stream_pipeline.h:92–95` decodes with the default 8 MiB ceiling and `stream_workspace.h:362` independently enforces defaults. `scan_changes` exposes no corresponding override.

Check destination record limits before publication and diagnose unsupported candidate records separately from retryable source limits. Alternatively propagate supported destination budgets throughout capture and scratch. Test the oversized record with explicit source override, requiring readable exact replay or refusal without published destination.

## 2. Invariant analysis

Packed pages require complete drainage. Partial staging poisons the attempt. Terminal uncertainty remains distinct from refusal. Resume verification precedes enumeration. Staging publication follows structural reconciliation.

## 3. Risks and next action

Correct P2-1 on `main`, next alpha, proposed RC3, no backport. Model rebuild and crash qualification remain separate.
