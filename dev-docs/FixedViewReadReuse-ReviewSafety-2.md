# Fixed-view typed read reuse — Safety-AXIS RE-VERDICT (round 2)

**Review object:** DRAFT `dev-docs/FixedViewReadReuse-Proposal.md` and its scratch evidence at `1aec1f05f5a33337cd84f7fafc1cd40b1d93d26d` on branch `codex/fixed-view-read-reuse-review`, worktree `E:/projects/limbo/fixed-view-read-reuse-review`. The changed range is `e64b635d5fcd6aeec7539d7ce3dd8eeafa5587a5..1aec1f05f5a33337cd84f7fafc1cd40b1d93d26d`. It covers the remediation plan, the revised proposal, the evidence README, and the new files `admission.py`, `lifecycle_admission.py` and `lifecycle-results.json`. Status is DRAFT. Target is `main`, GyldanDB alpha, with no backport.
**Baseline:** Root `c91d0c1e4b154ab6400c42fbd350fcb4606780f9`, with `gwz.conf/gwz.lock.yml` blob `4526e03fbfdab81a60438ac67049f1ce3ab9485e`. Members:
- Python `5ee434b30c9946c109809b13dd773449c21fb2a7`
- Shared Py `43b83528c210bd3f3b5d2256d94ac034d1219e03`
- Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7`
- Engine `102cbf696398a18cac8a94033fef758d04ee88bb`
- Core `d8fe8089eb310d4759125515b5642659294b40f9`
- Shared `6ff1d14613813fbbe343e5dd6574c6b565493458` (matches the lock)

Member sources were read with `git -C <member> show <sha>:<path>`. Review documents were read with `git show HEAD:` and `git diff`.
**Date:** 2026-12-01
**Axis:** Safety: what the text permits to go wrong in admission, lifecycle, decline and fallback, and lazy references. Independent, adversarial, read-only. The other axis runs in parallel, and nothing here relies on it. Filed verbatim by the lane owner.
**Reviewer continuity:** I am a **fresh replacement reviewer for round 2**. The round-1 Safety reviewer was a subagent of the Codex drafting session and cannot be reached. I take over every round-1 Safety finding (S-P2-1 and S-P3-1). I re-ran or re-traced each original counterexample myself on the tuple above.

**Verdict: GO.** No P0, P1, P2 or P3 findings are open. S-P2-1 is closed by an independent re-run, and S-P3-1 is closed by the text.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| S-P2-1 | Fix (blocking). The scope declines admission on the session guard's `storage_closed` or `forked`, and on native `closed_handle`. The ordinary operation then decides the error. | **Yes, re-run.** My script set up a warm fixed committed reader, closed the session before entering the scope, then read an unknown attribute and a known field inside it. Arms: ordinary, the original `fixed_probe.batch` scope and the corrected `admission.batch` scope. Both scoped arms had the `fixed_probe.patched` hooks installed. Results as (stage, error, reason):<br>• Unknown attribute: ordinary `(read, AttributeError, None)`; original `(entry, NotAllowed, storage_closed)`; corrected `(read, AttributeError, None)`.<br>• Known field: ordinary `(read, NotAllowed, storage_closed)`; original `(entry, NotAllowed, storage_closed)`; corrected `(read, NotAllowed, storage_closed)`.<br>The original scope diverges and the corrected scope matches. I also re-ran `lifecycle_admission.py`: exit 0, all asserts passed, and its output equals the committed `lifecycle-results.json` as parsed JSON. | **Closed** |
| S-P3-1 | Fix: the limitation is now stated and a qualification is added | **Yes, re-traced.**<br>• The new proposal paragraph after "Reference behavior" says the cycle run read each link once from a cold cache. It also says the scratch hook, which selects by `prop.shape == "scalar"` (`fixed_probe.py` 34–48), would reuse a warm link reading.<br>• It says production excludes reference-typed properties. This matches the admission paragraph's exclusion list.<br>• It requires one link to be read twice in a scope, with two ordinary native readings and no new wrappers. The "Native traffic" row repeats the requirement.<br>• `reference_laziness.py` (lines 44–60) confirms that the recorded run follows two distinct links once each.<br>The label is accurate, and the requirement tests exactly the warm fallback that round 1 found untested. | **Closed** |

## Changed-range analysis

`git diff --stat 6083601..1aec1f0` shows that the only changes since the round-1 object are:
- the two filed round-1 reports (at `e64b635`)
- the proposal (+17/−6 lines)
- the new `RemPlan.md`
- the README (+7 lines)
- the three new evidence files

`fixed_probe.py`, `qualify.py`, `build.py`, `summarize.py`, `timings.jsonl`, `summary.txt`, `semantic-results.json`, `reference_laziness.py`, `reference-results.json` and `regressions.log` are byte-identical to `6083601`. The timing evidence is therefore intact, as the operator directed.

Proposal changes, mapped to dispositions:
- **Pre-query poll kept in `Query.__iter__`; the scratch omission is labelled; the "3,002" figure:** C-P3-1.
- **New lifecycle-decline paragraph:** S-P2-1.
- **Warm-link limitation and native target-instance trace:** S-P3-1 and C-P3-2.
- **Provenance qualification and the "three ways" limitation sentence:** C-P3-3.
- **"Native traffic" qualification row:** C-P3-1, C-P3-2 and S-P3-1.

Every change falls inside a recorded disposition. None widens scope: none adds an API, a format, a dependency, or a behavior beyond declining. The scratch `admission.py` changes only the exception branch of scope entry. It reuses `ReadView` and `_active_view` from `fixed_probe` unchanged, so the read hooks are the same code that produced the timings.

**No new root cause, architectural or otherwise, was found in the changed range.**

## 0. Evidence base

**Tuple checks**
- Start and end: review HEAD = `1aec1f05…`, `git status --porcelain` empty. Root HEAD and lock blob as above. All five named member HEADs as given, and Shared at its lock pin.
- Probe-folder copies of `admission.py`, `lifecycle_admission.py`, `fixed_probe.py`, `qualify.py` and `reference_laziness.py` have SHA-256 equal to the committed blobs.
- `_native.pyd` has SHA-256 `40ceabfe…3e06`, equal to the hash recorded in `lifecycle-results.json`.
- Scratch member sources `objects.py`, `query.py` and `core_provider.py`, and the probe package's `core_provider.py` and `provider.py`, hash equal to the pinned members.

**Documents read**
- Full range diff: proposal, RemPlan, README, `admission.py`, `lifecycle_admission.py`.
- Round-1 `FixedViewReadReuse-ReviewSafety.md`.
- `fixed_probe.py` 1–83, `build.py` 1–38, `reference_laziness.py` 30–75, and `qualify.py` imports and `batch` call sites.

**Pinned sources read**
- Shared Py `provider.py` 84–200: `NativeDatabaseSession._check` raises `forked`, then `storage_closed`. `is_closed` and `close` also check the PID.
- Shared Py `core_provider.py` 241–245 (`CoreHandle._core` runs the session guard before `core_call`) and 352–386.
- Shared Py `core_provider.h` 715–790 (`CommittedReadLease` raises `closed_handle` on `!storage || releasing_storage`; `core_require_callback_free`) and 1665–1690.
- Shared Py `module.cpp` 420–460 (StateError reason translation) and 600–720 (`NativePayload::get` and `native_payload` raise `closed_handle`; `Connection::close` waits for committed reads to drain).
- Python `objects.py` 200–275 and 690–760: `_read_attribute` turns only `storage_closed` into `AttributeError` for unknown attributes, and `forked` propagates.
- Core `errors.h` StateFault enum.
- Engine `database.h`: `Session::check` 766–790, the fixed `Handle` constructor and accessors 2775–2845, `current()` 1653–1656, and `Guard` 1552–1560. On a fixed reader the read path reaches only `process->check()` (native `forked_session`) and `closed` (`closed_handle`).

**Commands run** (Python 3.13.5 env and PYTHONPATH as in the README, `ASTICHI_LOWER_ENGINE=python`; all output went to `C:/Users/gianni/AppData/Local/Temp/fvr-safety2-Hx8e/`)

1. `lifecycle_admission.py` → exit 0, output JSON equal to the committed `lifecycle-results.json`. This run includes the corrected-scope reruns of `qualify.semantics`, external publication and `reference_laziness.py`, each asserted equal to the recorded traces.
2. `qualify.py semantics` (original scope) → equal to `semantic-results.json`.
3. `reference_laziness.py` → equal to `reference-results.json`.
4. `summarize.py` (from the review worktree) → identical to `summary.txt`.
5. My own `repro.py`:
   - The S-P2-1 three-arm reproduction above.
   - Nested scope: the outer scope is admitted, the session closes, and an inner scope for the same owner declines. Unknown attribute, known field and point get inside and after the inner scope gave `AttributeError`, `storage_closed`, `storage_closed`, the same as the ordinary arm. After inner exit the view was restored to the outer proof, and after outer exit it was `None`.
   - Exit after an in-scope close: a `RuntimeError` raised inside the scope propagated as the same object.
   - Closed before entry with no read in the scope: no error, and the scope declined.
   - 200 rounds of a racing close on another thread: every round declined, then both reads matched ordinary.
6. My own `race2.py`: the real session guard passes, then a real `db.close()` starts on another thread before the native admission call. In 300 of 300 rounds the scope declined with no error at entry. Afterwards the known field gave `storage_closed` and the unknown attribute gave `AttributeError`, as on the ordinary path.

Both scripts wrote databases only under fresh system temp directories.

## Problem, requirement provenance, and scope

- **Requested outcome and authority.** The user asked for a probe to test speed savings while preserving semantics, with references kept lazy, and then for a review loop. The round-2 operator directive names S-P2-1 as the only blocker and sets its correction: an expected lifecycle rejection declines the optimization and the ordinary operation decides the error. It also asks for dispositions for the four P3 findings. It requires that references stay lazy, scalar reads leave unrelated reference instances untouched, live reads keep their visibility, and the timings stay intact. Fixes targeting `main` are labelled alpha (AGENTS.md).
- **Observed problem.** Round 1 found that the scratch scope entry raised `storage_closed` before the requested read, which changed the error type for unknown attributes. I reproduced it (closure table).
- **Blocking prerequisites or scope changes.** None. The remedy is a local change to the entry's exception branch plus text. No dependency, format or API is added.
- **Alternatives considered.** One option is to drop eager admission and admit lazily on the first eligible read. That also avoids the stage change, but it restructures the certificate lifecycle. The chosen decline is the narrower remedy, and it is the one the operator specified.
- **Authorized components.** Lane-editable: root `dev-docs` files on the review branch and the scratch evidence. Reference-only: all member sources. The range edits only lane-editable files, confirmed by the diff stat.
- **Conclusion.** The remedy matches the observed problem and the authority. No evidence gap blocks the verdict.

## 1. Findings

None.

## 2. Invariant analysis

**Attacks that failed**

- **I1: a declined scope is invisible.** When admission declines, every hook sees `view is None` and delegates to the original methods (`fixed_probe.py` 25, 36). Declined reads are therefore the ordinary code by construction. This held for closed-before-entry, the simulated inherited session, the simulated close after the guard, the real close after the guard, and the nested declined inner scope. Declining cannot let a read succeed that the ordinary path refuses, and it cannot surface an error the ordinary path would not raise. The only error it suppresses is the admission call's own lifecycle error, which the ordinary path never raises at entry. In the empty-scope case, the corrected scope matches no scope at all: no error.
- **I2: the decline set is complete for lifecycle rejections a fixed reader meets at admission.**
  - Python order: `CoreHandle._core` → `NativeDatabaseSession._check` gives `forked`, then `storage_closed`.
  - Native order: the capsule/connection checks and `CommittedReadLease` give `closed_handle`, on `!storage || releasing_storage` or a released payload.
  - Below that, the Engine fixed handle's `current()` → `Session::check(false)` reaches only `process->check()` (`forked_session`) and `closed` (`closed_handle`).
  - `stale_after_io_failure` and `rebuilding` are raised only on write, endpoint or capture paths. Fixed handles have no endpoint (constructor line 2779).
  - Native `forked_session` cannot be reached at admission today, because the Python PID guard runs first and both guards observe the same process.
  - `admit()` returns before any native call when in a migration callback, so the migration faults are excluded.
  - The set {`storage_closed`, `forked`, `closed_handle`} is complete for the reachable paths.
- **I3: simulation fidelity.**
  - *Inherited session.* Setting `db._pid` makes the same `_check` line raise `forked` as a real fork, and it does so before any native call. A real fork would hit that line first.
  - *Close after the guard.* `db._check = lambda: None` on a closed session sends the native call to a closed connection, giving `closed_handle`. My `race2.py` used a real close that started after the real guard had passed, and every round produced the same decline.
  - *Close that begins after the lease is taken.* `Connection::close` waits for `committed_reads == 0`, so admission succeeds and later reads hit the hooks' `_database._check()`. This is the "closed inside scope" row, which matched ordinary in both my runs and the committed results.
- **I4: nesting and exit.** A declined inner scope sets `None` and restores the outer proof on exit (`ContextVar.reset`). Reads after the close under the outer proof still pass through `_database._check()` in the hook, and unknown attributes never reach the hook. Exit makes no native call and raises nothing. An in-scope exception propagated as the same object.
- **I5: "other failures propagate."** This rule is inherited unchanged from round 1. The only other admission outcomes, `committed_read_requires_serialization` and the not-fixed `ValueError`, still decline. The rule does not widen the blast radius beyond the reviewed round-1 design. See Risks for a non-lifecycle residual.
- **I6: operator constraints with the corrected entry.**
  - Lazy references, and unrelated instances untouched: the corrected-arm `reference_laziness` trace equals the record. That is 0 scalar native readings over 1,000 passes, one object wrapped, and three after following two edges, with the wrapped set asserted.
  - Live visibility: the corrected and baseline semantic traces equal `semantic-results.json`, including staged-live and live-interleaved cases. `admit()` returns `None` for any non-`_fixed` owner.
  - Timings intact: the evidence is byte-identical to `6083601`.
- **I7: text accuracy.**
  - The new proposal paragraph's claims hold exactly in my re-runs.
  - The RemPlan table correctly records that the ordinary path raises `forked` (not `AttributeError`) for an unknown attribute on an inherited session. `objects.py` converts only `storage_closed` to `AttributeError`.
  - The claim that only the closed-before-entry unknown-attribute case changes the error type holds.

## 3. Risks and next action

These residuals are below the finding bar. They should go into the implementation plan, not into this draft.

1. **Guard order.** Production admission must keep the Python session guard ahead of any native call. Otherwise it should also decline native `forked_session`, which is reachable only if that guard is bypassed.
2. **Non-lifecycle native faults.** A storage fault during the admission's single migration-vocabulary probe would propagate at entry, possibly where an ordinary read would not touch that record. This is inherited from round 1, is not a lifecycle rejection, and was not reproduced.
3. **Wording of "no new wrappers".** The S-P3-1 qualification phrase should be measured against the ordinary arm, or with the target already wrapped. A first-time link read legitimately creates one wrapper.
4. **Copied contexts.** `ContextVar.reset` across copied contexts or async tasks is already listed under "copied contexts" in the lifecycle qualification row.
5. **Qualification still owed.** Integrated correctness and performance qualification remain outstanding, as the proposal states.

**Next action:** The Safety axis supports proceeding to implementation on `main` (alpha) under the revised proposal. Under the RemPlan, that also needs GO on the same commit from the parallel axis.
