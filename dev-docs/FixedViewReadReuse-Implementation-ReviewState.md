# Fixed-view typed read reuse implementation — State-axis review

**Review object:** Committed implementation at workspace `225e7d962be4a8428ae024d1a1a4360e38dcb47c`, lock blob `7a311ab7f650e08bdff946ee4baa8551283f8145`, governed by design `1aec1f05f5a33337cd84f7fafc1cd40b1d93d26d`.

**Baseline:** Workspace `c91d0c1e4b154ab6400c42fbd350fcb4606780f9`. Python `5ee434b30c9946c109809b13dd773449c21fb2a7` → `d2b28b83283bddfc536f97dbc48a5e3f0300f228`. Shared Py `43b83528c210bd3f3b5d2256d94ac034d1219e03` → `f2e3ef37d97d176c1f4afc6ce88191bf00ab8020`. Core Py `cffa41030d0f0f8b4ba768d108f9213d091744c7` and Engine `102cbf696398a18cac8a94033fef758d04ee88bb` are unchanged.

**Date:** 2026-12-01  
**Axis:** State. Independent, adversarial, peer-blind, and read-only.  
**Verdict: GO** — one P3 coverage finding and no blockers. Target `main`, GyldanDB alpha.

## 0. Evidence base

I inspected both first-parent diffs, the proposal, design verdict, implementation note, and archived native reference trace. The lifecycle trace through code covered Python `objects.py:238–293,333–359,637–672`, `query.py:413–445`, Shared Py `native/core_provider.h:423–454,729–777,1253–1268,1373–1483`, `native/module.cpp:670–698,1108–1120`, and `tests/test_fixed_read_scope.py:75–632`. `git rev-parse`, `git status --porcelain`, and `gwz status` confirmed the pinned, clean tuple at entry and exit. I ran no tests or builds in the review lane.

## Problem, requirement provenance, and scope

The operator authorized reducing repeated native token capture and transaction polling on warm fixed typed reads while preserving live visibility and lazy references. The existing fixed Engine handle supplies the needed immutable view, and the existing connection mutex supports the close check. Retaining ordinary reads on ineligible paths keeps the changes within the two authorized Python members. Core and Engine remain reference dependencies. I found no additional infrastructure prerequisite.

## 1. Findings

### [P3-1] Close coverage misses the post-success check

`tests/test_fixed_read_scope.py:318–368` closes the session before a read or during admission. Neither test exercises `ObjectHandle._read_from_provider` at `objects.py:342–359` after a successful provider operation. Deleting its `proof.check_open()` would let a point get return metadata after close at that boundary. A cursor step returning EOF could likewise report normal exhaustion. The accepted proposal requires the facade to preserve the liveness check when it omits the post-success poll. Add a focused regression that pauses after native `describe_instance` or an EOF `cursor_next` returns, completes close, then expects `NotAllowed("storage_closed")` in both ordinary and scoped paths. The current implementation checks this boundary.

## 2. Invariant analysis

The scope retires the shared entry before restoring its predecessor. A copied context cannot reset the entering context’s token, and cursor steps revalidate the current scope as they advance. The query pre-poll remains in place.

Admission releases its native lease before yielding and declines pending captures, migration vocabulary, and expected lifecycle errors. Every optimized use checks the process before native liveness, which is serialized with close under the connection mutex. Fixed handles retain their existing snapshot ownership. The proof adds no native lease or durable write. The token compares ordered layers, transaction UUID, revision, and mode, with an independent pending-state check.

The tests exercise rollback, external publication, and reference fallback. The archived native trace shows zero target descriptions during scalar passes in either arm, one on the cold link, and zero on its warm token hit.

## 3. Risks and next action

Proceed to the merged verdict and integrated qualification. This review establishes neither full-suite results nor a production speedup.
