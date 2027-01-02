# UPGRADE — Code-axis review

**Review object:** Candidate `f7f72dc422590be851810ce835a52496fa7b79ba`, lock `4a66f4ef17102036b91d32dc8e99c4a271806597`  
**Baseline:** `6584948`, Core `1fc8b79→e019730`, Shared `4ae4339→271c971`, Shared-py `438257a→e2a8979`  
**Date:** 2027-01-02  
**Axis:** Independent, adversarial, read-only interface and compatibility review.

**Verdict: NO-GO** — One P2. I pre-commit to GO on closure of P2-1 as specified.

## 0. Evidence base

Verified root, lock and member revisions before and after inspection. Read UPGRADE.md, member diffs, native conversion and inspection fixtures, attempt fault tests, Core packed-page tests and Journal resume checks. No tests executed.

## Problem, requirement provenance, and scope

The user authorized offline candidate conversion using the existing v5 decoder one transaction at a time. Core, Shared and Shared-py changes fit this scope. Normal open and public conversion remain unchanged. No infrastructure prerequisite emerged.

## 1. Findings

### [P2-1] Converter can publish records beyond candidate capture limits

`native/journal_upgrade.cpp:865–869,914–917` decodes with source overrides and copies opening and operations unchanged. Convert a valid v5 SetStore containing an 8 MiB plus one byte string with `--max-decode-string-bytes 9000000`. Conversion can succeed, but `stream_pipeline.h:92–95` always uses Core’s 8 MiB default. `scan_changes` offers no corresponding override. The candidate cannot replay its own output.

Enforce destination record limits before copying, reporting an explicit candidate limitation without source retry advice, or support matching limits throughout capture and scratch. Test this source and require successful replay or refusal before publication.

## 2. Invariant analysis

Transaction-local records retire per visitor. Packed readers reject overlapping pages. Partial staging poisons attempts. Unknown terminal outcomes remain distinct from refusals.

## 3. Risks and next action

Correct P2-1 on `main`, next alpha, proposed RC3, no backport. Recheck before integrated qualification.
