# Fixed-view typed read reuse — remediation plan

**Object:** DRAFT `dev-docs/FixedViewReadReuse-Proposal.md` and its scratch evidence in `dev-docs/fixed-view-read-reuse/`. Round 1 reviewed `6083601c5dd7975db21bc1f28cc68a85eb136de1`, and the two reports were filed verbatim at `e64b635d5fcd6aeec7539d7ce3dd8eeafa5587a5`.
**Target:** `main`, GyldanDB alpha. No backport. This lane covers design and feasibility only. Product implementation, merging and pushing are outside it.
**Remediation round:** 1 of at most 2. A single commit carries this plan, the proposal revision and the new evidence.
**Date:** 2026-12-01

## Round-1 verdicts

| Axis | Report | Verdict | Findings |
| --- | --- | --- | --- |
| Consistency | [FixedViewReadReuse-ReviewConsistency.md](FixedViewReadReuse-ReviewConsistency.md) | GO | P3-1, P3-2, P3-3 |
| Safety | [FixedViewReadReuse-ReviewSafety.md](FixedViewReadReuse-ReviewSafety.md) | NO-GO, with a pre-commitment to GO if P2-1 is resolved as specified | P2-1, P3-1 |

The merged verdict was NO-GO. Both reports number their findings from 1, so this plan prefixes each ID with its axis: C for Consistency, S for Safety. The axes did not converge on a root cause. Both questioned the reference evidence, but from different roots: native traversal (C-P3-2) and warm fallback (S-P3-1).

## Triage

The operator directive of 2026-12-01 made S-P2-1 "the sole blocker" and set its correction: "expected lifecycle rejection declines the optimization and lets the ordinary operation decide its error." It also asks for recorded dispositions for the four nonblocking findings. That directive serves as the triage record, so there is no separate triage file. No finding was rejected and no severity changed. The directive also sets constraints that each disposition must respect:

- References stay lazy.
- Scalar reads leave unrelated reference instances untouched.
- Live reads keep their existing visibility.
- The original timing evidence stays intact.

## Dispositions

| ID | Finding | Disposition | Change | Closure test |
| --- | --- | --- | --- | --- |
| S-P2-1 | Eager admission can change typed error precedence | **Fix** (blocking) | New proposal paragraph after the poll paragraph. Scope entry never raises a lifecycle error of its own. Shared Py admission declines on the session guard's `storage_closed` or `forked`, or on native `closed_handle` when a close completes after the guard. Every read then takes the ordinary path, which decides the error. Ineligible receivers decline as before, other admission failures propagate, and exit adds no error. Evidence: `admission.py` (corrected entry), `lifecycle_admission.py`, `lifecycle-results.json` | See the S-P2-1 closure evidence below. The Safety re-verdict re-runs the original counterexample on the corrected tree. |
| C-P3-1 | Scan timing includes an extra poll omission | **Fix**: text and qualification | The poll paragraph keeps the pre-query poll in `Query.__iter__`. The feasibility paragraph labels the omission as scratch-only, gives the production figure of 3,002 for that fixture, and states that the recorded scan time includes the omission without a separate measurement. A new "Native traffic" qualification row requires one pre-query `transaction_info` per scan. The limitations sentence lists the omission. The timings are unchanged and were not re-measured. | The Consistency re-verdict confirms the text. Integrated qualification counts exactly one pre-query poll per production scan. |
| C-P3-2 | Reference qualification misses native traversal | **Fix**: qualification | The reference section requires a trace of native target-instance lookups from admission onward. Scalar passes make none, and each explicitly accessed edge makes one. Schema concept lookups and the admission's single migration-vocabulary probe are allowed. The requirement is repeated in the "Native traffic" row. The scratch admission operation in `build.py` lines 16–25 takes the lease, runs the migration-vocabulary probe (one `concept_of` lookup) and reads the view identity. It walks no instances. | The Consistency re-verdict confirms the text. Integrated qualification records the trace. |
| C-P3-3 | Provenance qualification can pass on token checks alone | **Fix**: qualification and stated limitation | The "View and visibility" row requires zero scoped hits for a constructed reading carrying the matching selector and current token. It also requires zero hits for a genuine same-selector reading from another session, and a hit for the genuine same-owner control. The limitations sentence states that the scratch hook checks only type, selector and token, so it shows stale-token rejection, not provenance. | The Consistency re-verdict confirms the text. Integrated qualification records zero, zero and one hits. |
| S-P3-1 | Cycle probe omits warm reference fallback | **Fix**: stated limitation and qualification | The reference section labels the limitation: the cycle run followed each link once, from a cold cache, and the scratch hook would reuse a warm link reading by scalar shape. Production excludes reference-typed properties, so link reads stay ordinary. Integrated qualification reads one link twice in a scope and must count two ordinary native readings and no new wrappers. The requirement is repeated in the "Native traffic" row. | The Safety re-verdict confirms the text. Integrated qualification records the counts. |

The P3 dispositions change text and qualification requirements only. They do not change the scratch read hooks, because those hooks produced the timing evidence, which must stay intact.

## S-P2-1 closure evidence

`lifecycle_admission.py` ran from the scratch probe folder with the Release extension that produced the timings, SHA-256 `40ceabfe…3e06`. Every row is (raising stage, error, reason):

| Session state, read | Ordinary | Original scope | Corrected scope |
| --- | --- | --- | --- |
| Closed before entry, unknown attribute | operation, `AttributeError` | **entry**, `NotAllowed("storage_closed")` | operation, `AttributeError` |
| Closed before entry, known field | operation, `NotAllowed("storage_closed")` | **entry**, `NotAllowed("storage_closed")` | operation, `NotAllowed("storage_closed")` |
| Closed before entry, point get or typed scan | operation, `storage_closed` | **entry**, `storage_closed` | operation, `storage_closed` |
| Closed inside scope, all four reads | as before entry, raised by the operation | same as ordinary, admitted | same as ordinary, admitted |
| Simulated inherited session, all four reads | operation, `NotAllowed("forked")` | **entry**, `forked` | operation, `forked` |
| Simulated close after the session guard, entry only | — | entry, `NotAllowed("closed_handle")` | declined |

The first two rows reproduce both reported cases. In the unknown-attribute case the original scope changes the error type. In the other rows it changes where the same error is raised. The corrected scope differs from ordinary in no row. The script asserts all of this.

## Preserved invariants

The correction changes only the branch of scope entry that handles exceptions. The read hooks are reused unchanged from `fixed_probe.py`. With the corrected entry, the same run reproduced the recorded traces exactly:

- **Live visibility:** `qualify.py semantics` and external publication, baseline and corrected arms, equal `semantic-results.json`. That includes "staged live" and "live interleaved commit". Live receivers are never admitted.
- **Lazy references, and scalar reads leaving unrelated instances untouched:** `reference_laziness.py` equals `reference-results.json`. Across 1,000 scalar passes there were zero scalar native readings and one wrapped object. Following two edges left three wrapped objects. The script also asserts which instances are wrapped.

## Evidence kept intact

`fixed_probe.py`, `qualify.py`, `build.py`, `summarize.py`, `timings.jsonl`, `summary.txt`, `semantic-results.json`, `reference_laziness.py`, `reference-results.json` and `regressions.log` are byte-identical to `6083601`. The scratch Windows Release results stand as recorded: 36.51% lower point-read time and 43.55% lower scan time on warm fixed snapshots. Integrated performance still needs qualification.

## Reviewer continuity

The round-1 reviewers were subagents of the Codex session that drafted the proposal. Their prompts came from that session's `make_review_prompts.py` and its review-loop template. They are not addressable from this Claude Code session, which took over the lane. Two fresh reviewers replace them, one per axis, within the two-reviewer cap. Each reviewer inherits every round-1 finding on its axis, re-runs the original counterexample and reports a prior-finding closure table. The Safety reviewer re-runs the S-P2-1 counterexample: a warmed fixed reader whose session closed before entry, reading an unknown attribute and a known field inside a scope. Both prompts are generated from this session's review-loop template and state the replacement.

The re-verdict is focused. It covers the changed range from `e64b635` to the commit that adds this plan, closure of the round-1 findings, and the common check of problem, necessity and scope. The design proceeds only with GO from both axes on that same commit.
