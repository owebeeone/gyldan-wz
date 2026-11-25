# Gyldan Phase 3 guarded publication — Code-axis re-review

**Review object:** Operator-authorized Reference frozen-closure correction on `main` for GyldanDB alpha. Reviewed `dev-docs/MIGRATION_PUBLICATION-RemPlan-5.md`, the candidate diff, and the qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** Root `1aa2ec00eec493a9cd5a1aced4fb7566c6e20a12`, with Reference at `63376fff6e29806b1d8f6f60baa7efb9349f76c5`.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `5c1fb11b963e0fde45853302e876899ee37276a1` |
| Core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| Engine | `76b3785377bc330effe22f9b8791df99c7d3039a` |
| Shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| Core Py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| Reference | `3523effd37175b286e9db2fb6443c0d4efccee97` |
| Python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| Shared Py | `94abedeb0c1c5c400ecda527ed8424810b4f78f3` |

**Date:** 2026-11-25

**Axis:** Code with prior Surface closure retained. Independent, peer-blind and read-only. Filed verbatim by the lane owner.

**Verdict: GO** — the frozen-closure correction behaves as specified, prior Code closures stand, and no new Code blocker was found in the authorized scope.

## 0. Evidence base

- Ran the commands below at entry and exit. Both checks reported clean `main`, the same member SHAs, and lock blob `4f3d7e66c231ed520810b5852baedf546649de37`.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared \
  --target gyldan-core-py --target gyldan-test-py --target gyldan-python \
  --target gyldan-shared-py forall -- git rev-parse HEAD
```

- Reviewed the Reference first-parent diff, `state.py:43–54,110–162`, `storage.py:880–943`, `migrations.py:246–303`, the unchanged writer-selection and seal call sites in `_migration_publication.py`, and the new publication witnesses. Compared the frozen-boundary behavior with contract §7.2 and the prior unchanged Engine and Shared parity evidence.
- The exact focused selection passed **11 tests with 35 deselected in 2.50s**. The ordinary layering suite and the unsupported multi-parent migration control passed **12 tests in 0.25s**.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -q -p no:cacheprovider --tb=short \
  gyldan-test-py/tests/test_reference_migration_publication.py \
  -k "uses_frozen_ancestor_closure or overlay_detachment_reserves_only or current_committed_topology or contended_reservations or guarded_overlay_publication_uses_the_same_frozen_boundary"
"$source_python" -m pytest -q -p no:cacheprovider --tb=short \
  gyldan-test-py/tests/test_layers.py \
  gyldan-test-py/tests/test_migration_preflight.py::test_callback_reentry_cancellation_and_unsupported_multi_parent_are_read_only
```

- Ran an additional in-memory Reference probe through `"$source_python" -` using the publication test's `_world`, `_note_proposal`, `_assess` and `_stage` helpers. It exercised `root → overlay → outer COW → overlay → inner COW → receiving overlay` twice, with the root closing before or after the outer COW birth. Both sequences verified the expected topology flags, committed a local Migration, and recovered the same Migration head and version on reopen. No tracked files, reports, or builds were modified. The unchanged installed Shared control was carried forward from the prior review.

## Problem, requirement provenance, and scope

The operator authorized correcting Reference's treatment of the frozen COW boundary. CORE-26 fixes the inherited parent state at creation, and contract §7.2 requires the exact captured ancestry during staging and final verification. The previous writer-selection correction stopped reserving the frozen root. Reading that root's current closure bit during verification still let an operation outside the receiving view invalidate the seal despite identical captured coordinates.

The change records an immutable set of closed ancestor identities alongside the existing COW birth capture under the same owner lock. Topology construction reads current closure for live participants through the first COW unit and uses that unit's birth evidence beyond it. Ignoring all ancestor closure would lose the already-closed distinction and live topology checks. Holding the frozen ancestor's current writer would recreate Code P2-6. The selected correction preserves both kinds of evidence within Reference. Ordinary view construction, numbered versions, writer selection, public interfaces, and the existing refusal of multi-parent migration are unchanged. No lower-layer change or earlier-alpha compatibility prerequisite is needed.

## Prior-finding closure

| Finding | Disposition | Evidence |
| --- | --- | --- |
| State P2-6, frozen closure in the publication seal | **Correction independently verified on the Code axis** | Reference committed when the frozen root closed after prepare or after stage. A root already closed at COW birth remained closed in assessment evidence. The committed Migration survived reopen with the same ancestor coordinates. |
| Code P2-6, frozen writer reservation | **Remains closed** | The two ordinary controls still allow the frozen root writer and reject the live parent writer. Guarded staging still succeeds with the frozen root writer active. |
| Code P2-1, P2-3, P2-4 and P2-5 | **Remain closed** | The change leaves ordinary admission, compatible-tail proofs, competing-head checks, and pending receipt validation in place. Earlier closure evidence stands. The focused selection independently reran the ordinary detachment and contention path. |
| Code P2-2 and P3-1 | **Remain closed** | The Shared cache boundary and public authoring workflow are unchanged from their verified closures. |

## Invariant analysis

The nested probe closed the outer COW before creating the inner COW. The inner birth evidence included that closure and retained the root's closure from the outer birth, even when the root had since closed. After assessment, the probe closed the intermediate overlay, which was frozen by the inner COW birth. Both stages and commits succeeded, advancing only the receiving overlay and preserving all ancestor coordinates. Reopening recovered the exact local Migration head.

Live participant closure still comes from the current state. The focused stale-topology and contention controls passed. The ordinary layering tests passed against the same Reference source, including multi-parent creation and ordered layer behavior. The existing migration-specific multi-parent refusal also passed.

## Next action

Record the Code GO for Phase 3 guarded publication on this exact `main` alpha tuple. Gate acceptance remains subject to the independent State verdict and the filed qualification requirements.
