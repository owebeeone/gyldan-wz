# PAGING — Code-axis review

**Review object:** Candidate `bb1291cef439f0cc05e32af73aae569cd63886d5`, lock `ac5dfabe58660c3889ff74b715c246fb05d51f36`  
**Baseline:** `edbfb6f`, Engine `cd41bdb→0e74129`, Shared `271c971→231e45d`  
**Date:** 2027-01-02  
**Axis:** Independent, adversarial, read-only interface and compatibility review.

**Verdict: NO-GO** — One P2. I pre-commit to GO on closure as specified.

## 0. Evidence base

Verified root, lock and member revisions at both boundaries. Inspected PAGING.md, Engine publication, metadata, history and index diffs, Shared scratch and workspace diffs, and focused tests. No builds or tests executed.

## Problem, requirement provenance, and scope

The user requested configurable memory-first paging below existing interfaces. Shared’s bounded resident tail and Engine’s lazy selector projection address unnecessary scratch opens and retained selector arrays. No infrastructure changes required.

## 1. Findings

### [P2-1] Explicit history lists bypass duplicate validation

Engine `database.h:4005–4019` now collects selectors directly through `visit_selectors`. For adopted lazy publications this calls `UnitMetadata::visit_history`, bypassing the duplicate rejection retained in `unit_metadata.h:400–405,584–601`.

Load an adopted publication whose creation block repeats a UUID while its declared count matches both rows. `created_instances` now returns duplicate identities instead of raising `Damage::not_canonical`. The same regression applies to duplicate touched slots in `changed_properties`. These public lists previously used validated `history_metadata()`.

Restore uniqueness validation for explicit list results, preserving bounded point-history traversal. Test duplicate creation and touch blocks through the public APIs and retain the existing wide-history tests.

## 2. Invariant analysis

Scratch exact fit, zero threshold, ring wrap and failed spill preserve accepted ranges. Charges survive through the backing pin. Read-index admission preflights the suffix before installing marks.

## 3. Risks and next action

Correct P2-1 on `main`, next alpha, proposed RC3, no backport. Recheck before integration qualification.
