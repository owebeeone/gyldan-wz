# BEYOND_MEMORY_TRANSACTIONS_PARALLEL — STATE-AXIS RE-REVIEW

**Verdict: GO** — P2-1 closed. No regression identified in the correction.

**Review object:** `b95a681ebc6765e4f1af64cd5c44b793a19bd683`, lock `f2a8fdf9cae17d8ed7b8cbe001db356ebdf5aa05`. Shared `6e48866..25325e0f7d43e845c8ae4aa0c01c34c7e94fda74`. Verified at both boundaries.

| Finding | Closure evidence |
|---|---|
| P2-1 | `stream_workspace.h` lines 32–36, 98–121, 194–206 and 341–352 consistently allow twice the document ceiling plus 128 bytes for derived keys. Scans also allow the table tag. Values retain their original ceiling. |

The new `boundary` regression exercises the original 8 MiB NUL key and its neighbor through staging, scanning, discarded erasure, freeze, journal capture, replay and encoding-5 adaptation. It verifies exact effects and reservation retirement. The lane owner reported Linux Release `shared.stream_pipeline` passed in 3.93 seconds. I reviewed the committed delta read-only.

Scope remains the candidate checkpoint on `main`, next alpha, proposed RC3, no backport.
