# Fixed-view typed read reuse — Safety-AXIS REVIEW

**Review object:** DRAFT `dev-docs/FixedViewReadReuse-Proposal.md` and scratch evidence at `6083601c5dd7975db21bc1f28cc68a85eb136de1`, 2026-12-01. Target `main`, alpha.  
**Baseline:** Workspace `c91d0c1e4b154ab6400c42fbd350fcb4606780f9`, Python `5ee434b30c9946c109809b13dd773449c21fb2a7`, Shared Py `43b83528c210bd3f3b5d2256d94ac034d1219e03`, Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7`, Engine `102cbf696398a18cac8a94033fef758d04ee88bb`. Remaining members pinned by the root lock.  
**Date:** 2026-12-01  
**Axis:** Admission, lifecycle, fallback and lazy-reference safety. Independent, adversarial, read-only.

**Verdict: NO-GO** — One P2 blocks. I pre-commit to GO on a revision that resolves P2-1 as specified.

## 0. Evidence base

The docs checkout was clean and the tuple matched at both boundaries. Read the proposal, probe scripts and recorded traces, plus pinned sources via `git show`, including `objects.py` 206–275 and 694–747, `query.py` 413–438, `core_provider.h` 425–480, 717–764 and 1344–1443, and Engine `database.h` 2947–2950. `python -B .../summarize.py` reproduced the 36.51% and 43.55% reductions.

## Problem, requirement provenance, and scope

The user requested faster reads with existing semantics and lazy reference traversal. Fixed handles repeat token checks and transaction polls. Shared Py can reuse existing admission machinery and fall back locally. Only design and scratch evidence are editable in this lane. No dependency or storage changes are required.

## 1. Findings

### [P2-1] Eager admission can change typed error precedence

Proposal lines 9–15 promise fallback, but leave close-time admission unspecified. Scratch `batch` lines 67–76 propagates `storage_closed` before the body. Close a warmed fixed reader, then access an unknown attribute inside a scope. Ordinary typed access raises `AttributeError` (`objects.py` 709–715). The scratch scope raises `NotAllowed` at entry. Shared Py should decline admission on expected lifecycle rejection and let the ordinary operation determine its error. Test closed-before-entry missing and known fields for `AttributeError` and `storage_closed` respectively.

### [P3-1] The cycle probe omits warm reference fallback

`fixed_probe.py` 34–47 admits scalar-shaped references. `reference_laziness.py` 53–60 follows two cold links. This validates lazy wrapping but leaves repeat-link fallback untested. Label that experiment limitation and count ordinary native readings for the same link twice in integrated qualification.

## 2. Invariant analysis

Native admission rejects pending identity and migration vocabulary. Exact owner, session, token and selector constrain reuse after publication. Production explicitly requires context retirement and close serialization. The cycle evidence distinguishes descriptor traversal from instance wrapping.

## 3. Risks and next action

Specify admission refusal semantics before implementation. The recorded timings exclude the final lifecycle guards.
