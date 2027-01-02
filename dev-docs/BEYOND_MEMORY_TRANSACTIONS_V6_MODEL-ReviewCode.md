# Ordinary v6 transactions — CODE-AXIS REVIEW

**Review object:** `dev-docs/BEYOND_MEMORY_TRANSACTIONS_V6_MODEL.md`, draft at `9978d726fc2f3539eacf3c5fa6778f84247d8711`, lock blob `6a6e04775524da0577e3eb8cf03b6ae48c93378f`  
**Baseline:** Workspace `7617757`, Engine `531746b..b6afce40983005dd925ea5e32befda12b61b33bb`, Shared `ed83228..6da342105e375749d996d32156c1ec3e00aae59b`  
**Date:** 2027-01-02  
**Axis:** Code contracts and integration. Independent, adversarial, read-only, peer-blind.

**Verdict: NO-GO** — A GO, B NO-GO, C NO-GO, integration NO-GO. Two P2 findings. I pre-commit to GO on a revision resolving both as specified.

## 0. Evidence base

`git rev-parse` matched all four pins before and after inspection. Read member diffs, `stream_live.h` 1–266, `stream_recovery.h` 1–307, `native_capacity.h` 1–215, `stream_publication.h` 1–157, `stream_session.h` 1–94, publication/session tests and native commit paths. No tests run independently.

## Problem, requirement provenance, and scope

The user requested internal v6 integration without compulsory small-transaction scratch files. The design identifies repeated rollover prefix replay. Engine and Shared can resolve both findings locally on `main`, next alpha, proposed RC3, no backport. Other members remain reference-only. No infrastructure prerequisite or public activation identified.

## 1. Findings

### [P2-1] Capacity spills based on segment capacity before measuring work

Shared `native_capacity.h` 40–53, 104 allocates the entire active shadow segment immediately. With a supported 128 MiB segment (`generations/types.h` 210–238), default 64 MiB allowance, lightly populated tail and one store write, preparation creates and allocates a 128 MiB temporary file. Scratch exhaustion can refuse this tiny transaction. Make shadow backing demand-driven against actual usage. Test this configuration with temporary-file creation refused and confirm successful publication.

### [P2-2] Receiver validation consumes resolver-private cells

Engine `stream_live.h` 26–40, 56, 167–173 interprets `Table::instances` as big-endian operation numbers. `stream_recovery.h` 266–274 now specifically preserves that representation. This violates Interfaces §State and failure boundaries 2 and 4. A conforming resolver with a private creation index and valid ranked effects fails validation on a scalar targeting its new instance. Expose typed creation lookup on `Resolved` or perform validation inside each resolver. Test publication with an independently encoded creation index.

## 2. Invariant analysis

Speculative validation precedes staging. Equal rewrites alone cannot number a change. Native verification precedes the journal hook and disables rollover retries. Recovery checks framing before synchronization.

## 3. Risks and next action

Close both findings and rerun focused and integrated tests. Whole-process qualification remains separate.
