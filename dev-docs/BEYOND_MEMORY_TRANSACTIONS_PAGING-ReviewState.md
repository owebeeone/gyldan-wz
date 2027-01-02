# BEYOND_MEMORY_TRANSACTIONS_PAGING — STATE-AXIS REVIEW

**Review object:** `bb1291cef439f0cc05e32af73aae569cd63886d5`, lock `ac5dfabe58660c3889ff74b715c246fb05d51f36`.  
**Baseline:** `edbfb6f`. Engine `cd41bdb→0e74129`, Shared `271c971→231e45d`.  
**Date:** 2027-01-02  
**Axis:** Durable state and adversity. Independent, adversarial, read-only.

**Verdict: NO-GO** — One P2. I pre-commit to GO upon verified closure.

## 0. Evidence base

Verified committed tuple and member parents at both boundaries. Read `PAGING.md`, member diffs, Engine publication adoption, history decoding, read-index admission and focused tests. No builds or tests executed.

## Problem, requirement provenance, and scope

The user requested configurable memory-first paging below existing interfaces. Shared scratch and Engine history changes address unnecessary disk opens and selector allocations. Existing history APIs must preserve damage detection. No dependency or format change is necessary.

## 1. Findings

### [P2-1] Explicit history lists bypass duplicate-selector validation

Engine `database.h:4005–4019` now returns lists directly from `visit_selectors`. For adopted publications this reaches `unit_metadata.h:737–775`, bypassing `validate` at lines 584–600. Previously both APIs used `history_metadata`, which rejects duplicate selectors.

Replace the second UUID reference in a two-creation history block with the first, preserving counts and valid intern references. Reopen the derived root and request `created_instances`. The new path returns duplicate IDs and silently omits the second creation. The equivalent defect affects `changed_properties`.

Restore canonical duplicate detection for explicit list reads, retaining bounded point traversal. Test both malformed creation and touch blocks through adopted API calls, expecting `Damage::not_canonical`.

## 2. Invariant analysis

Scratch spill advances its disk frontier only after verified append. Ring reuse and reads share a mutex. Cache charges survive pins. Index admission preflights the suffix before installing marks.

## 3. Risks and next action

Correct P2-1 on `main`, next alpha, proposed RC3, no backport. Full crash qualification remains separate.
