# Gyldan Phase 3 guarded publication — Code-axis acceptance re-review

**Review object:** Operator-authorized Reference writer-selection correction on `main` for GyldanDB alpha. Reviewed `dev-docs/MIGRATION_PUBLICATION-RemPlan-4.md`, the controlling migration contract, and the qualification filed in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** The prior Code review stopped at root `11690500672823d94a5ff9a856df832978d34acf` with Reference at `d9f25019e770b074ed71d0cf7d294611d9c082ac`. The corrected review tuple is below.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `1aa2ec00eec493a9cd5a1aced4fb7566c6e20a12` |
| Core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| Engine | `76b3785377bc330effe22f9b8791df99c7d3039a` |
| Shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| Core Py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| Reference | `63376fff6e29806b1d8f6f60baa7efb9349f76c5` |
| Python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| Shared Py | `94abedeb0c1c5c400ecda527ed8424810b4f78f3` |

**Date:** 2026-11-25

**Axis:** Code, with prior Surface closure retained. Independent, peer-blind and read-only. Filed verbatim by the lane owner.

**Verdict: GO** — Code P2-6 is closed. All prior Code closures stand. No new Code blocker was found in the authorized correction.

---

## 0. Evidence base

- Ran the commands below at entry and exit. Both checks reported clean `main`, the same member SHAs, and lock blob `ce29c952cbc83ca7b3fc6a9a58e54e84a311b7b5`.

```bash
gwz status
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared \
  --target gyldan-core-py --target gyldan-test-py --target gyldan-python \
  --target gyldan-shared-py forall -- git rev-parse HEAD
```

- Read the Reference first-parent diff, `_migration_publication.py:143–190` and its stage and final verification call sites, `migrations.py:245–301`, and the new tests in `test_reference_migration_publication.py:666–746`. Compared reservation selection with Engine `database.h:2060–2110` and checked the authority and COW rules in contract §7.2.
- The focused Reference selection, including guarded staging, passed **9 tests with 34 deselected in 2.16s**. The complete Reference guarded-publication file passed **43 tests in 13.70s**.

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -q -p no:cacheprovider --tb=short \
  gyldan-test-py/tests/test_reference_migration_publication.py \
  -k "overlay_detachment_reserves_only or contended_reservations or current_committed_topology or does_not_reserve_retained_cow or guarded_overlay_publication_uses_the_same_frozen_boundary"
"$source_python" -m pytest -q -p no:cacheprovider --tb=short \
  gyldan-test-py/tests/test_reference_migration_publication.py
```

- Re-ran the original inline public-API parity probe from ReviewCode-4 in Reference and installed Shared. The Reference launcher was `gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -` with `GYLDAN_CODE_PROBE_PROVIDER=reference` and the source environment above. The Shared launcher and environment were as follows. Both processes exited 0. The probe used `MemoryStorage` for Reference and a fixture-seeded system temporary database for Shared.

```bash
export GYLDAN_CODE_PROBE_PROVIDER=shared
suite_root=gyldan-shared-py/build/native
stage="$suite_root/migration-publication-cleanup-verified"
export PYTHONPATH="$(cygpath -aw "$stage")"
export GYLDAN_SHARED_PY_FIXTURE="$(cygpath -aw "$stage/shared_py_fixture.exe")"
"$suite_root/migration-preflight-env/Scripts/python.exe" -
```

- `sha256sum "$stage"/gyldan_shared/_native*.pyd "$stage/shared_py_fixture.exe"` matched the filed extension hash `d2a28e51b22ef3b89638e0002f0889d0c7676368f1e49a71aca9ab8c5b7a2d5c` and fixture hash `2aead744a4f440f80427230cded3284ca6c0ae953e51028d3ac67cda36093124`. The reviewed members, source, and builds were unchanged by the review.

## Problem, requirement provenance, and scope

Code P2-6 established that Reference treated every captured ancestor as a current writer participant. A root writer above a COW boundary therefore aborted a valid ordinary transaction in a descendant overlay. Shared committed the same operation. CORE-1 requires provider parity, CORE-14 permits independent layer transactions, and CORE-26 gives the COW layer its original parent state. Contract §7.2 requires authority over units that can change the proof and preserves exact captured ancestry.

The operator authorized the focused Reference correction and this fresh review after the prior stop. The change was necessary to remove the false contention and local to the shared reservation helper. It uses the existing topology and writer locks. A separate ordinary-detachment path would leave guarded staging with the same mistaken writer set. Removing frozen layers from the topology itself would discard the full evidence used to compare an issued assessment with the staged and final state. The reviewed change preserves that evidence and filters the writer set at acquisition. Production changes are confined to Reference. Engine and Shared remain the parity controls. The correction adds no journal or API change, compatibility work for earlier alpha revisions, or later-gate implementation.

## Prior-finding closure

| Finding | Disposition | Verified evidence |
| --- | --- | --- |
| Code P2-6 | **Closed** | The original two-writer probe committed independently in Reference and Shared. The Reference live-parent control still refused with `WriterBusy`, preserved the other attempt, and rolled back only the overlay attempt. The fixed and reopened views retained the frozen root state. |
| Code P2-5 | **Remains closed** | The Reference publication file rechecked valid empty detachment and refusal for committed affected records, obsolete pending receipts, and the net-zero ancestry case. |
| Code P2-4 | **Remains closed** | The Reference publication file rechecked competing heads, both creation orders, and prospective validation in live receiving overlays. The retained COW control also passed. |
| Code P2-3 | **Remains closed** | The Reference publication file rechecked direct and indirect migration ancestry refusal for older records. The Engine and installed Shared evidence remains on unchanged member revisions. |
| Code P2-2 | **Remains closed** | Shared's cache-mode implementation and installed artifacts are unchanged from the verified closure. |
| Code P2-1 | **Remains closed** | The focused controls preserved ordinary independent publication and true live-writer contention. The Engine authority boundary and its earlier overlay evidence are unchanged. |
| Code P3-1 | **Remains closed** | The verified authoring surface is unchanged. |

## Invariant analysis

`_reservation_ids` walks the publisher's base from the current unit through the first COW unit, including that boundary unit. It excludes the older frozen ancestors from the writer set and preserves the topology's deterministic order. Descendant participants continue to come from the original topology capture. The ordinary path still excludes retained COW descendants, while guarded staging keeps its existing assessment participants.

`_reserve` re-derives the writer set after taking the holds. A changed set triggers retry through the existing release path. The admission check receives the full topology capture, including frozen ancestry, and final guarded verification compares that full topology with the assessment. The focused tests retained stale-topology refusals, genuine contention, and release of partially acquired holds.

The original parity probe published a root identity Migration, attached an empty concept to the migrated subject, and then created a COW child with a live overlay below it. The overlay removed the inheritance edge while the root held an unrelated caption edit. **Both providers committed the detachment while the root attempt remained open.** Only the overlay layer advanced, its edge was absent, its ancestor coordinates remained identical, and it returned idle. The root then committed its caption edit independently. The root saw the new caption and the overlay continued to read the original captured caption. The guarded-staging control also committed its local Migration while the frozen root writer remained active, and the root never saw that local Migration.

## Next action

Record the Code GO on the exact reviewed tuple. This verdict covers the authorized Reference correction and Phase 3 guarded publication on `main` for alpha. Gate acceptance still requires the independent State verdict and completion of the filed qualification.
