# BEYOND_MEMORY_TRANSACTIONS_PARALLEL — CODE-AXIS REVIEW

**Review object:** Candidate checkpoint `7711d1bd33da97e139a9956278899ba4890a68a5`, lock `b9728059c34b356e8a6d8ace6d7679eb3a14f542`  
**Baseline:** Workspace `9357977`, Core `96e0f01→1fc8b79`, Engine `3e3609a→cd41bdb`, Shared `6190887→6e48866`. Read member files at verified HEADs.  
**Date:** 2027-01-02  
**Axis:** Code, interfaces, compatibility. Independent, adversarial, read-only. Filed verbatim by lane owner.

**Verdict: NO-GO** — One P2. I pre-commit to GO on a revision resolving P2-1 as specified.

## 0. Evidence base

Verified root, lock and member revisions at start and end using `git rev-parse` and GWZ. Inspected lock diff, PARALLEL.md, complete new provider headers, frozen `transaction_stream.h` and `transaction_workspace.h`, focused test cases and pipeline fixture. Inspected Core `record_codec.h` lines 50–54, 203–205 and 666–673, Engine `model_view.h` lines 54–78 and Key Encoding `writer.h` lines 63–74. No builds or tests run.

## Problem, requirement provenance, and scope

The directive authorizes incremental providers and integration for transactions exceeding resident memory. Core, Engine and Shared changes fit that scope. Existing record limits and canonical key representation govern the boundary. A localized Shared correction suffices. No production switch, infrastructure changes or new journal release required.

## 1. Findings

### [P2-1] Shared applies the wire record limit to expanded index keys

`stream_workspace.h` lines 29–35, 96, 118, 203, 338 and 349 reject legal canonical keys. Stage `Records::set_store("p", Key::text(std::string(8388608, '\0')), Value::null())` with ample reservations. The string meets Core’s 8 MiB limit and the record fits 16 MiB. KeyWriter doubles each zero before adding framing. `stream_writer.h:64` throws `length_error`. Replay independently fails at `stream_recovery.h:236` for equivalent captured input. Shared must accommodate canonical expansion across writes, reads, scans and materialization. Keep record limits intact. Test this boundary through staging, freeze, capture and replay with adequate quota.

## 2. Invariant analysis

Speculative abort preserves prior snapshots. Legacy cursors pin source ownership. Metadata checks reject incomplete groups. Replay distinguishes creation ranks from write ordinals. Publication requires confirmed durability.

## 3. Risks and next action

Correct P2-1 on `main`, next alpha, proposed RC3, no backport. Rerun focused integration and review before full qualification.
