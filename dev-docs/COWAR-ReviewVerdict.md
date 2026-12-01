# COWAR initial design review verdict

**GO. The [COWAR design](COWAR_DESIGN.md) is accepted at root `b51f2611bcb1e5bd33dd4692e128e825b63dc6cf` after [Consistency](COWAR-ReviewConsistency-2.md) and [Safety](COWAR-ReviewSafety-2.md) both reported GO on that revision.** Acceptance covers the initial design of the standalone C++23 archiver. Command syntax, numeric wire assignments and native implementation qualification remain open.

The design commits each file's logical length, metadata and extent map alongside the unique payload bytes in a single transferable file. Same-volume range cloning can share those bytes with a source. The archive can still be verified and extracted after an ordinary byte copy and source deletion. By the operator's final scope correction, ordinary capture can observe different moments within or between files. The optional existing Gyldan format-reader lease protects one database against incompatible-format rebuilds. Catalog reopen and known-value verification apply to a deliberately stable fixture.

## Review history

| Round | Exact root revision | Consistency | Safety | Disposition |
| --- | --- | --- | --- | --- |
| Initial draft | `2083d8d828856e5a51c275d3cbf4adb44456a021` | [NO-GO](COWAR-ReviewConsistency.md), two P2 and one P3 | [NO-GO](COWAR-ReviewSafety.md), two P2 | Both axes independently found ambiguous treatment of unavailable stream inventory. The [remediation plan](COWAR-RemPlan.md) records every disposition and closure test. |
| One remediation | `b51f2611bcb1e5bd33dd4692e128e825b63dc6cf` | [GO](COWAR-ReviewConsistency-2.md), all prior findings closed, one new P3 | [GO](COWAR-ReviewSafety-2.md), all prior findings closed | Accepted. Each replacement reviewer retraced the original counterexamples on their axis. |

Both rounds used one peer-blind reviewer per axis on the same committed document, under the review-loop skill's ordinary P0–P2 blocking gate. The Windows staging correction changed a platform assumption, triggering a fresh pair under step 5.5. The first revision and the merged correction remain in the local branch history. The four reports preserve the reviewers' final text.

## What changed

- The capture table gives separate decisions for inaccessible descriptive metadata, unknown stream or fork inventory, and a failed read of promised content. It covers directory-owned streams, including on the root and empty directories.
- A junction or unknown reparse tag can only produce an inert omission record under a preselected partial-capture policy. The reader can report the lost entry without creating it or following its target.
- Windows restore must keep each staged descendant private through installation. If applying ownership or an ACL would make that impossible, the extractor keeps restrictive access and reports the loss, or refuses exact replay before the grant.

**Open finding — Consistency P3-2.** When specifying the collision test, force unequal pages into the same candidate bucket. Expect successful publication with distinct units and restoration of both byte sequences. Malformed or over-budget input must be refused. The design's creation algorithm already supplies the equality rule. Its qualification table groups these expectations ambiguously. The ordinary gate permits this test-description issue to remain open.

## Evidence and scope

The accepted design blob is `27fd867981763dfbcb07ea41bcd9e822a785a42f`, SHA-256 `46f3eed710190c25b9450b6db795c382d542fa312fbc5855e7d66e776fbce925`. The root baseline is `6e3f577918221867bc737cc1203179a56c04ccf0`. The lane owner checked 19 reference paths in eight members at their root-lock revisions and replayed the worked example's maps. They reconstructed 28,684 logical bytes across three distinct regular-file objects from 8,195 payload bytes, before archive overhead.

Only the root development documents were changed. The local branch is `codex/cowar-design-review`, based on root `main` in the alpha workspace. COWAR has no assigned release or backport. Implementation tests, native clone measurements, Windows access checks and catalog reopen runs belong to future qualification. This gate used design traces, source inspection and the worked-example check.
