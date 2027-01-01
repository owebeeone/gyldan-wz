# BEYOND_MEMORY_TRANSACTIONS_PARALLEL — STATE-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_PARALLEL.md`, candidate at `7711d1bd33da97e139a9956278899ba4890a68a5`, lock `b9728059c34b356e8a6d8ace6d7679eb3a14f542`.  
**Baseline:** `9357977`. Core `96e0f01→1fc8b79`, Engine `3e3609a→cd41bdb`, Shared `6190887→6e48866`.  
**Date:** 2027-01-02  
**Axis:** Durable state and adversity. Independent, adversarial, read-only.

**Verdict: NO-GO** — One P2. I pre-commit to GO on a revision resolving P2-1 as specified.

## 0. Evidence base

Verified HEAD, lock blob, member HEADs and parents at both boundaries with `git rev-parse`, lock diff and `gwz status`. Read committed provider headers via `git show HEAD:`, focused tests, frozen interfaces and all checkpoint sections. No builds or test executions. `CurrentProgramCheckpoint.md` was absent.

## Problem, requirement provenance, and scope

The user requested three implementation tracks, focused testing and review, then full-suite integration. The checkpoint authorizes speculative scratch, logical codec/conversion, recovery and publication in Shared, Core and Engine. Existing key encoding is reference-only. Supporting Core-admitted records requires a local scratch correction. No dependency or production format change is necessary.

## 1. Findings

### [P2-1] Scratch rejects valid records after key escaping

Shared `stream_workspace.h` lines 29–39, 95–103, 116–119 and 336–343 apply Core’s 16 MiB document ceiling to derived keys. Stage `SetStore("p", Key::text(std::string(8388608, '\0')), Value::null())` with ample quota. Core `record_codec.h` lines 50–54 permits this 8 MiB string. Key encoding `writer.h` lines 63–75 doubles every NUL, then adds framing. Engine `stream_writer.h` lines 22–24 and `stream_recovery.h` lines 227–238 therefore exceed the ceiling. A valid encoding-5 input adapted through Core encounters deterministic replay refusal regardless of available space.

Give derived keys a checked expansion allowance throughout lookup, mutation and scan, or use a compact unambiguous scratch encoding. Test staging, conversion and replay of this boundary key alongside a distinct neighbor, verifying exact effects and pin release.

## 2. Invariant analysis

Discarded batches preserve prior roots. Failed scratch appends poison further writes. Core rejects truncated pages and inconsistent totals. Replay checks final-write and creation uniqueness. Shared `stream_pipeline.h` lines 104–112 publishes only after confirmed durability.

## 3. Risks and next action

Correct P2-1 on `main`, next alpha, proposed RC3, no backport. Recheck the counterexample before acceptance. Actual crash qualification remains outstanding.
