# Fixed-view typed read reuse — Consistency-AXIS RE-VERDICT (round 2)

**Review object:** The remediation range `e64b635d5fcd6aeec7539d7ce3dd8eeafa5587a5..1aec1f05f5a33337cd84f7fafc1cd40b1d93d26d` on branch `codex/fixed-view-read-reuse-review`, judged as part of the full DRAFT `dev-docs/FixedViewReadReuse-Proposal.md` and its scratch evidence at `1aec1f05f5a33337cd84f7fafc1cd40b1d93d26d`. The proposal is in DRAFT status. Target is `main`, GyldanDB alpha. Dated 2026-12-01.
**Baseline:** Root `c91d0c1e4b154ab6400c42fbd350fcb4606780f9`, lock blob `gwz.conf/gwz.lock.yml` = `4526e03fbfdab81a60438ac67049f1ce3ab9485e`. Python `5ee434b30c9946c109809b13dd773449c21fb2a7`, Shared Py `43b83528c210bd3f3b5d2256d94ac034d1219e03`, Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7`, Engine `102cbf696398a18cac8a94033fef758d04ee88bb`, Core `d8fe8089eb310d4759125515b5642659294b40f9`. I read member sources with `git -C <member> show <sha>:<path>` and review-branch files with `git show HEAD:` or directly from the clean worktree.
**Date:** 2026-12-01
**Axis:** Consistency: the document against its controlling graph, meaning the pinned facade, provider and Core contracts, the round-1 reports, the remediation plan and its own evidence. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.
**Reviewer continuity:** I am a **fresh replacement reviewer for round 2**, a Claude Code subagent. I replace the round-1 Consistency reviewer, a Codex-session subagent that cannot be reached. I inherit C-P3-1, C-P3-2 and C-P3-3, and I re-traced or re-ran each original counterexample myself on `1aec1f05`.

**Verdict: GO** — No P0, P1 or P2 finding. There is one new nonblocking P3 documentation finding, P3-1. All three round-1 Consistency findings are closed.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| C-P3-1 | **Text change.** Keep the pre-query poll, label the scratch omission, state 3,002, and add a qualification row. | **Source.** Pinned `query.py` lines 413–416 call `handle._sync_transaction()` before the provider call. Proposal line 15 now keeps that poll.<br>**Accounting.** Scratch `fixed_probe.py` lines 23–31 replace `_sync_transaction` wholesale, so the hook also suppresses the pre-query poll.<br>**Re-run, 3-row fixture.** Baseline makes 12 `transaction_info` calls: 1 pre-query, 1 after `instances_of`, 4 cursor steps and 6 readings. Exactly 1 occurs before `instances_of`. With hooks, 0 occur. At 1,000 rows this gives 1 + 1 + 1,001 + 2,000 = 3,003, which matches `summary.txt`. Production keeps 1, so it removes 3,002. That matches line 32.<br>**Labelling.** Lines 32 and 41 say the recorded scan time includes the omission and that it was not separately measured. The "Native traffic" row requires one pre-query poll per scan. | **Closed** |
| C-P3-2 | **Qualification change.** Trace native target-instance lookups from admission onward. Allow schema concept lookups and one migration-vocabulary probe. | **Requirement.** Proposal line 23 and the "Native traffic" row name the observable and set expected counts: none for scalar passes, one per accessed edge.<br>**Admission traffic, traced in source.** `build.py` lines 16–25 run `require_outside_migration_callback`, then the `CommittedReadLease`. Pinned `core_provider.h` lines ~717–741 use only the mutex, `pinning()` and `view_identity()`. Next comes `core_require_callback_free` at ~753–765, which makes exactly one `concept_of(migration_concept)` call. Last, `core_token` at line 436 only formats the view identity. Nothing walks any instance.<br>**Bridge traffic, re-run.** Admission made only the single `scratch_fixed_read_token` operation. | **Closed** |
| C-P3-3 | **Qualification change and stated limitation.** Require a matching-token counterfeit, a genuine same-selector reading from another session, and a same-owner control. | **Requirement.** The "View and visibility" row now requires zero, zero and one hits for those three cases.<br>**Limitation sentence checked.** Line 41 is accurate against `fixed_probe.py` lines 34–48. Those lines check type, instance ID, property name, key, entries, order and token, but not origin.<br>**Re-run.** A `dataclasses.replace` copy carrying the same token was returned as-is with 0 native `reading` calls. A same-selector reading from a second fixed owner had an equal token and was also accepted. So the scratch hook really does show stale-token rejection, not provenance, exactly as the proposal states. | **Closed** |

## Changed-range analysis

`git diff --stat e64b635..1aec1f0` shows six files, all under root `dev-docs`. No member repository changed.

| File | Lines changed | Assessment |
| --- | --- | --- |
| `FixedViewReadReuse-Proposal.md` | +11/−6 | **Within dispositions:** the header link to the remediation plan, the pre-query poll clause, the new lifecycle paragraph (line 17) for S-P2-1, the reference paragraph (line 23) for C-P3-2 and S-P3-1, the poll accounting text, three amended qualification rows plus the new "Native traffic" row, and the limitation sentences. Every new sentence traces to a row of the remediation plan. |
| `FixedViewReadReuse-RemPlan.md` | new | Its factual claims were checked (§0). P3-1 is not here; it is in the README. |
| `fixed-view-read-reuse/README.md` | +7 | Adds the run line and the remediation section. One sentence is inaccurate (P3-1). |
| `fixed-view-read-reuse/admission.py` | new | Differs from `fixed_probe.batch` lines 64–83 only by also declining on `LIFECYCLE_REJECTIONS` in the `NotAllowed` branch. The precondition, the `ValueError` branch, the ineligible decline and the ContextVar set/reset are equivalent. Refactoring into `admit()` changes no behaviour. |
| `fixed-view-read-reuse/lifecycle_admission.py` | new | The evidence harness for the lifecycle correction. |
| `fixed-view-read-reuse/lifecycle-results.json` | new | My re-run output equals it as parsed JSON. |

- **Nothing outside the dispositions.** The 10 earlier evidence files listed in the remediation plan have the same git blob IDs at `6083601` and `1aec1f0`.
- **No new architectural root cause.** The only design change is inside the existing admission step, in its exception branch.
- **No unstated impact on uncited documents.** No product documentation, format or API was touched.

## 0. Evidence base

**Tuple checks**
- At start and at end: review HEAD was `1aec1f05…`, `git status --porcelain` was empty, the root was `c91d0c1…`, the lock blob was `4526e03…`, and all five member HEADs matched the tuple.
- My runs left the probe folder's listing unchanged. Python ran with `-B`, and all databases went to system temp or `C:/Users/gianni/AppData/Local/Temp/fvr2-*`.

**Documents read**
- In full: the proposal (lines 1–43), the remediation plan (1–68), both round-1 reports, the README, `fixed_probe.py`, `admission.py`, `build.py`, `lifecycle_admission.py`, `reference_laziness.py`, `summary.txt` and `lifecycle-results.json`.
- In part: `qualify.py` lines 1–60.

**Pinned sources read**
- `objects.py` 200–310 (`_sync_transaction`, `get`, `_read_from_provider`) and 690–750. Lines 709–715 turn `storage_closed` into `AttributeError` but leave `forked` alone.
- `query.py` 405–440.
- Shared Py `provider.py` 80–115. `NativeDatabaseSession._check` raises `NotAllowed("forked")` and then `NotAllowed("storage_closed")`.
- `core_provider.py` 212–245 (`_NativePropertyReading`, and `CoreHandle._core`, which calls `_database._check()` first).
- `core_provider.h` 436–448 (`core_token`) and 700–765 (`CommittedReadLease` throws `StateError(closed_handle)` or `invalid_argument("committed read requires a fixed committed handle")`, plus `core_require_callback_free`).
- `module.cpp` 430–470 and 1679–1680. These map a `StateError` to `NotAllowed` with its text, spaces replaced by `_`, and map `CommittedReadRequiresSerialization` to `committed_read_requires_serialization`.
- Core `errors.h` 203–204: `closed_handle` has the text "closed handle".
- Conclusion: the three rejection names in proposal line 17 and `admission.py` line 21 are exactly what the pinned code raises.

**Integrity checks**
- The probe-folder copies of `admission.py`, `lifecycle_admission.py`, `fixed_probe.py`, `qualify.py` and `reference_laziness.py` match the committed blobs by SHA-256.
- `_native.pyd` is `40ceabfe…3e06`.
- The probe folder's `lifecycle-results.json`, `semantic-results.json` and `reference-results.json` equal the committed files as parsed JSON. `timings.jsonl` and `summary.txt` are identical apart from line endings.
- The package's `gyldan_shared` Python files and the member-source snapshot match the pinned `objects.py`, `query.py`, `core_provider.py`, `provider.py` and `core_provider.h`.

**Runs** (environment as in the README, from the probe folder)
- `lifecycle_admission.py`: exit 0, all assertions held, output equals the committed `lifecycle-results.json`.
- `reference_laziness.py`: equals `reference-results.json`.
- `qualify.py semantics`: equals `semantic-results.json`.
- `summarize.py` from the review worktree: reproduced `summary.txt`.
- My own `repro.py` in `C:/Users/gianni/AppData/Local/Temp/fvr2-repro-jipU`: produced the results quoted in the closure table.

**Remediation plan, claim by claim**
- The closure-evidence table matches `lifecycle-results.json` row for row.
- The "Evidence kept intact" list is exact.
- `build.py` lines 16–25 are cited correctly.

## Problem, requirement provenance, and scope

- **Requested outcome:** Original task authority was the user's request for a probe that measures the speed savings while preserving semantics, with reference traversal staying lazy, followed by a review loop. The round-2 operator directive named S-P2-1 as the sole blocker and fixed its correction: "expected lifecycle rejection declines the optimization and lets the ordinary operation decide its error". It also asked for dispositions of the four P3 findings, with references kept lazy, live visibility retained and timings intact.
- **Observed problem:** Scratch scope entry raised `storage_closed` or `forked` before the requested read ran. Reproduced: `lifecycle-results.json` and my re-run show the original scope raising at entry in 8 rows, with a different error type for "closed before entry / unknown attribute".
- **Prerequisites and scope changes:** None. No dependency, infrastructure, format or member change. The remedy is localized to admission's exception branch, which is the minimal remedy the directive asked for.
- **Alternatives considered:** Always declining at entry (losing the optimization) and propagating every error (the defect itself) are both worse. Declining only on the three named lifecycle reasons, and propagating everything else, is the narrowest choice.
- **Authorized components:** Only root `dev-docs` files on the review branch and the scratch evidence changed. Member sources are untouched and remain reference only.
- **Conclusion:** Within authority and necessary. No evidence gap. The operator's rulings are deferred and were not re-litigated: S-P2-1 is the sole blocker, the P3 severities stand, and the timings stay intact.

## 1. Findings

### [P3-1] The evidence README misstates which earlier files the remediation left unchanged

- **Location:** `dev-docs/fixed-view-read-reuse/README.md` line 25, which reads "The remediation added three files and left every earlier file unchanged."
- **Violated invariant:** Every factual claim in the filed evidence must be exact against the tree.
- **Reproduction:** `git rev-parse 6083601:dev-docs/fixed-view-read-reuse/README.md` differs from `HEAD:`, because this very section was appended to the README. `dev-docs/FixedViewReadReuse-Proposal.md` also changed. The remediation plan's explicit 10-file list (line 62) is correct, so the README contradicts its own controlling plan.
- **Impact:** An auditor checking "every earlier file" byte-for-byte finds a mismatch and must work out whether the evidence was tampered with. This is low impact; the timing evidence itself is intact (verified).
- **Remedy:** Name the unchanged set instead. For example: "added three files, appended this section, and left every other earlier file in this folder unchanged". Alternatively, reference the remediation plan's list.
- **Closure test:** For each file the sentence names as unchanged, `git rev-parse 6083601:<f>` equals `HEAD:<f>`.

## 2. Invariant analysis

**Attacks that failed**

- **The rejection names match the code.**
  - `storage_closed` and `forked` come from `provider.py` `_check`.
  - `closed_handle` comes from the `CommittedReadLease` `StateError`, which `module.cpp` translates using the `errors.h` text "closed handle".
  - The ineligible declines (`committed_read_requires_serialization` and the `invalid_argument` text) match `module.cpp` 1680 and `core_provider.h`.
  - The simulated close after the guard really produced `closed_handle` (original scope), which the corrected scope declined.
- **The unknown-attribute asymmetry is reported correctly.**
  - The proposal claims `AttributeError` only for the closed case. Pinned `objects.py` 711–715 converts only `storage_closed`. The forked unknown-attribute case therefore stays `NotAllowed("forked")`, as the results and the remediation table record.
- **The lifecycle paragraph is coherent with the rest of the proposal.**
  - Line 17 "enters without a certificate" fits line 9 ("An ineligible scope uses ordinary reads").
  - Line 17 "Exit restores the prior entry and raises nothing" fits line 11 ("restore it on exit if it remains valid" together with "active entry on every use"). Validity is checked when the entry is used, not when it is restored, so the two do not conflict.
  - Line 15 "A close completed before a read must still yield `storage_closed` where the original path would" stays consistent, because the qualifier covers the `AttributeError` case.
  - The qualification table's "Every declined entry yields the ordinary error" matches line 17.
- **The scratch hooks are unchanged, so the timing evidence holds.** `fixed_probe.py` is byte-identical to `6083601`. `admission.py` alters only the declining branch, and every timed pass was admitted. The README and `admission.py` docstring say this, and the `"admitted"` fields in the results are consistent with it.
- **The README run instructions are satisfiable.** Each script imports siblings from its own folder, which Python puts on `sys.path`. Writes go only to temp directories. `lifecycle_admission.py` patches `qualify.batch` and `fixed_probe.batch` before `runpy` re-executes `reference_laziness.py`, so its `from fixed_probe import batch` correctly binds the corrected entry.
- **Directive constraints hold on the corrected tree:**
  - lazy references: scalar native readings 0, wrapped objects 1 then 3;
  - live visibility: "staged live" and "live interleaved commit" unchanged;
  - timings intact.

## 3. Risks and next action

**Residual risks below the finding bar**

- The remediation plan's line 51 says "In the other rows it changes where the same error is raised". Strictly, that is true only of the before-entry and inherited-session rows, not the closed-inside row. The table directly above states the closed-inside case correctly.
- `admission.py` line 22 comments "the two declines" above a one-element set. The second decline is the `ValueError` branch.
- "One per explicitly accessed edge" (line 23 and the "Native traffic" row) should be read as one per access. That reading is what makes it consistent with "two ordinary readings for a link read twice". Integrated qualification should pin that reading.
- Integrated performance and production provenance remain unqualified, as the proposal acknowledges.

**Next action:** Proceed to implementation design on `main` (alpha), provided the parallel axis also returns GO on this same commit. Correct the README sentence (P3-1) at the next documentation touch; it does not block.
