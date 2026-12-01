# BulkWriteOptimization-Implementation-ReviewCode-2.md

**Review object** — Round-two settled DRAFT in `E:/projects/limbo/gyldan-fixed-view-impl` at `34b85939a353868d5f335526fef158dfcec95018`. Lane `codex/bulk-write-optimization`. Target `main`, GyldanDB alpha.

**Baseline** — Round-one workspace `9dc93b5495e83d746e62c8200f403583591c3fb6`. Original member baselines are Shared `6ff1d146`, Engine `102cbf69`, Shared Py `a52cb0b`, and Python `4440b18`.

**Date** — 2026-12-01.

**Axis** — Code. Independent, adversarial, read-only re-verdict by the original Code reviewer.

**Verdict: GO** — P2-1 and P3-1 are closed. No new findings.

## 0. Evidence base

Start and end checks returned the same tuple. `gwz status` reported a clean workspace, and `git -C <member> rev-parse HEAD` matched the lock for all 32 members on both checks.

| Object | Verified revision |
| --- | --- |
| Workspace | `34b85939a353868d5f335526fef158dfcec95018` |
| Lock blob | `335c8f5428bde1a408df3dde1dd627cf8ab73add` |
| `dev-docs/BulkWriteOptimization-Implementation.md` blob | `e002addd88935ac486d66a3822ba89c3c109c781` |
| `dev-docs/BulkWriteOptimization-Implementation-RemPlan.md` blob | `261711df183cb5b9f3b574a5d249d8964bd5db6f` |
| Shared | `a8662ee1e109db0df357d46d43c0fc5292a6fb37` |
| Engine | `a2331d524f44d75de48f0e396691bd3def8b1f01` |
| Shared Py | `6667d6391e485ea04d67fd96f4a04543cfc28dec` |
| Python | `99a377e3e0cb369d2b089bf4db76be75b881b39a` |
| Core | `d8fe8089eb310d4759125515b5642659294b40f9` |
| Core Py | `cffa41030d0f0f8b4ba768d108f9213d091744c7` |
| Mapped | `39be3d155f3758ea078d9e4f1976df09742f609a` |

I read the committed implementation checkpoint and merged remediation plan, inspected the round-one to round-two root and member diffs, and ran `git diff --check` for the root and both revised members. I retraced the counterexamples against `gyldan-python/src/gyldan/objects.py:175–177,425–437`, `gyldan-shared-py/tests/test_typed_create_reuse.py:53–70,262–286`, and the scratch `repro-metaclass.py` and `validate_release.py` harnesses.

I read `r1-repro-metaclass.log`, `r2-metaclass.log`, `r2-typed-proof.log`, `r2-mixed-history.log`, and `r2-install.log` in `C:/Users/gianni/scratch/bulk-write-implementation`. The round-one log records the original exception. The round-two standalone reproducer log is empty, as expected from the assertion-only script on success. The focused pytest log independently records 11 passes. The installation log records the revised wheel installation. I reviewed those outputs without independently running tests or builds.

## Problem, requirement provenance, and scope

The operator authorized writer-local intern reuse, typed staging reuse, and bounded per-commit history packing after the plan received dual GO. The observed costs were repeated intern lookups, repeated typed staging, and one derived metadata write per history selector. Typed API parity, durable semantics, and unchanged journal encoding control the implementation. The accepted plan also calls for checking ordered creations and keyed touches in a real old-build catalog.

The round-two production change is confined to the Python scalar predicate. The only other member change is the Shared Py regression test. The revised cross-version fixture exercises the existing supported open, append, reopen, and journal rebuild paths. Both corrections fit the approved scope and use the existing provider and storage interfaces.

## Prior-finding closure

| Finding | Disposition | Verification |
| --- | --- | --- |
| P2-1 — Typed-create admission invokes equality on user-defined classes | Closed | `_is_builtin_scalar` uses `is` for each supported builtin and for `None`. The original `Items` class fails the scalar check without invoking `ItemsMeta.__eq__`, then reaches the ordinary list encoder. The committed native-provider regression verifies `[7, 9]`, exactly one ordinary `create_instance`, one rollback registration, and one committed creation. The focused log reports 11 passes, including the original scalar case that asserts one preparation and two optimized creates. |
| P3-1 — The real old-build fixture cannot detect reordered creations | Closed | `seed_old` creates two distinguishable rows in one old-build commit and asserts native creation order against the order of calls. It retains both UUIDs and 16 touches. `assert_history` compares the raw creation sequence and ordered typed property keys on normal candidate open, after append, after reopen, and after journal rebuild. Reversing the old UUIDs at any of these checks fails the fixture. The revised mixed log confirms these counts and successful indexed reads, rollback, and byte-identical journal rebuild. |

## 2. Invariant analysis

The identity predicate admits the same exact builtin scalar types without running application code. Collection subclasses and providers without a private proof keep the ordinary create route. The optimized scalar path retains its native attempt and revision checks, and its post-create fallback still completes the UUID already staged.

The revised history oracle preserves native creation order despite the public Python history method returning sorted UUIDs. It also compares ordered `PropertyKey` values for heterogeneous keys and checks both historical rows after rebuild. The scratch log identifies the same candidate native binary hash as round one, and the lock confirms the Shared and Engine revisions are unchanged from that review.

## 3. Risks and next action

The focused re-verdict used the retained Windows Release evidence. Full-suite results are tracked independently. Merge this GO with the independent State-axis verdict for the same exact tuple.
