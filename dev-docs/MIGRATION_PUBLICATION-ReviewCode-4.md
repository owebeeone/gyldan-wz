# Gyldan Phase 3 guarded publication — final Code-axis re-review

**Review object:** Phase 3 bounded cleanup on `main` for GyldanDB alpha at workspace root `11690500672823d94a5ff9a856df832978d34acf`. The review covers `dev-docs/MIGRATION_PUBLICATION-RemPlan-3.md`, the controlling migration contract and the bounded-cleanup qualification in `dev-docs/IMPLEMENTATION_STATUS.md`.

**Baseline:** Prior Code re-review at `316c5726526f97e3f504dc2cc4b9dd0408822bbf`. Reviewed the changed members' first-parent diffs and the clean sources at this tuple.

| Repository | Reviewed HEAD |
| --- | --- |
| Workspace | `11690500672823d94a5ff9a856df832978d34acf` |
| Core | `e09de235f12b74ef8bad918e31ca3069399d362d` |
| Engine | `76b3785377bc330effe22f9b8791df99c7d3039a` |
| Shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| Core Py | `9fb72f1d2c79cf6be51945924e63a08ddbf11ef2` |
| Reference | `d9f25019e770b074ed71d0cf7d294611d9c082ac` |
| Python | `bd907e6c30d96b75cd2a63bae6ddc4238c3ca286` |
| Shared Py | `94abedeb0c1c5c400ecda527ed8424810b4f78f3` |

**Date:** 2026-11-25

**Axis:** Code with prior Surface closure retained. Independent, peer-blind and read-only. Filed verbatim by the lane owner.

**Verdict: NO-GO** — all prior Code findings are closed. One newly reproduced P2 blocks provider parity for ordinary empty-concept detachment. Its cause is bounded to Reference writer selection.

---

## 0. Evidence base

- At entry and exit, `gwz status` reported clean `main`. `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml` returned the root above and lock blob `4d5851fa210af4da381bdad06d87edd3216487a5`. The following command matched every member SHA at both checks.

```bash
gwz --target @root --target gyldan-core --target gyldan-engine --target gyldan-shared \
  --target gyldan-core-py --target gyldan-test-py --target gyldan-python \
  --target gyldan-shared-py forall -- git rev-parse HEAD
```

- Read `MIGRATION_PUBLICATION-RemPlan-3.md`, `IMPLEMENTATION_STATUS.md:1183–1275`, and migration contract §7.2. Compared Engine `database.h:2060–2111,2141–2203`, `migration_publication.h:369–443` and the staged receipt validation in `migration_metadata.h:1211–1226` with Reference `_migration_publication.py:142–178,458–576` and `migrations.py:245–301`.
- Ran the Engine Release aggregate at the path recorded in `LastTest.log`. It exited 0. The aggregate includes `ordinary_schema_commit_keeps_empty_concepts_on_one_valid_path`, which covers both creation orders, competing heads visible only in a receiving overlay, empty detachment, obsolete pending receipts and forced replay. Ran the focused Reference tests. **10 passed, 30 deselected in 4.24s.**

```bash
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe

export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
source_python=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$source_python" -m pytest -xq -p no:cacheprovider --tb=short \
  gyldan-test-py/tests/test_reference_migration_publication.py \
  -k 'competing_ordinary_heads or checks_competing_heads or detaching_respects'
```

- The filed installed Shared gate passed the two dedicated closures, including reopen and journal rebuild. Independently verified the installed extension SHA-256 `d2a28e51b22ef3b89638e0002f0889d0c7676368f1e49a71aca9ab8c5b7a2d5c` and fixture SHA-256 `2aead744a4f440f80427230cded3284ca6c0ae953e51028d3ac67cda36093124` under `gyldan-shared-py/build/native/migration-publication-cleanup-verified`.
- With separate authorization, ran the same inline public-API parity probe in both providers. Reference used `MemoryStorage` and the source interpreter above. Shared used the installed prefix for `PYTHONPATH`, its `shared_py_fixture.exe`, and `gyldan-shared-py/build/native/migration-preflight-env/Scripts/python.exe -`. The fixture database lived in a system temporary directory and was cleaned up. Both probe processes exited 0. The operation sequence and observed results are in Code P2-6. No source, report or build was modified.

## Problem, requirement provenance, and scope

The operator authorized guarded publication on `main` for alpha with the caller's explicit transaction, record-local conversion, and ordinary overlay and COW visibility. This cleanup addresses ordinary admission after a Migration has already been published. A prospective receiving graph must reject competing heads. It must also allow an empty concept to leave a path when no existing record or pending receipt would lose its valid epoch.

The existing graph, transaction, receipt and reservation mechanisms are sufficient for those outcomes. The publisher and affected live receivers need an authority hold when a writer there could invalidate the proof. Contract §7.2 expressly excludes live fallback across a COW creation boundary. CORE-14 permits independent transactions on different handles, CORE-26 fixes COW's inherited state, and CORE-1 requires provider parity. Code P2-6 uses a Migration published on the root before the COW exists, then an ordinary edit on a live receiving overlay. It involves no COW-local migration, adoption or merge. The correction needs no persisted format, lower-layer dependency, cross-record callback guarantee, or earlier-alpha compatibility.

## Prior-finding closure

| Finding | Disposition | Verified evidence |
| --- | --- | --- |
| Code P2-4 | **Closed** | Engine and Reference refuse competing prospective heads for an existing empty class and a newly defined class. Both creation orders are covered. The tests preserve the version and discard pending edges and records. The receiving-overlay case catches heads absent from the publisher, and Reference's retained-COW control still admits a root change outside that birth view. The filed Shared closure also verifies reopen and replay. |
| Code P2-5 | **Closed for the reported case** | Engine and Reference allow the empty detachment and first ordinary record, and reject detachment with a committed affected record or an obsolete pending receipt. The attach/create/detach case refuses even though the final ancestry equals the start graph. Engine replay and filed Shared rebuild preserve the valid detachment and exclude the refused records and receipts. Code P2-6 is a separate reservation defect with a second writer across a COW boundary. |
| Code P2-3 | **Remains closed** | The Engine aggregate repeats direct and indirect refusal for populated concepts and preserves existing values through fixed access and replay. |
| Code P2-1 | **Remains closed** | The Engine aggregate repeats the ordinary overlay commit that keeps its pinned ancestor base after an independent parent edit. The compatible-tail proof still applies to unchanged protected paths. |
| Code P2-2 | **Remains closed** | No Shared bridge or cache-mode implementation changed in this cleanup. The prior installed closure verified fixed and committed transient cache isolation from read-only live admission. |
| Code P3-1 | **Remains closed** | The verified public workflow and runnable authoring examples are unchanged. |

## 1. Findings

### [P2-6] Reference reserves a frozen ancestor for an ordinary overlay detachment

**Location.** `gyldan-test-py/src/gyldan_testing/_migration_publication.py:154–170,550–576` feeds every topology row to the writer reservation loop. `gyldan-test-py/src/gyldan_testing/migrations.py:245–301` excludes retained COW descendants when requested but records every layer in the publisher's captured ancestry. Engine separates these purposes at `gyldan-engine/include/gyldan/engine/database.h:2060–2110`, where the live generation check and reservation set stop at the first COW layer.

**Invariant and reproduction.** Publish a root identity Migration for concept `Left`. Make an existing empty concept extend `Left` and commit. Create a COW child at that version, then a live overlay under the COW. In the overlay, start an ordinary transaction and remove the empty concept's only `extends` entry. In the outer root, start an independent transaction and write an unrelated record's caption. Leave the root's attempt active while committing the overlay.

| Provider | Overlay commit while outer root writer active | Observed state |
| --- | --- | --- |
| Reference | `WriterBusy(writer_busy)` | Version unchanged, inherited edge still present, overlay idle. The identical edit committed after the root writer ended. |
| Installed Shared | Committed | Only the overlay advanced, the edge was absent, the ancestor coordinates stayed fixed, and the overlay was idle. |

In both probes, the root subsequently committed its own data change. The overlay continued to read the original caption through the COW birth view. The frozen root writer could not affect the detachment proof.

**Impact.** Reference aborts and discards a valid ordinary edit on contention with a writer outside the live receiving topology. Shared commits the same operation, so provider qualification can give a different outcome from the deployed provider.

**Required correction.** Keep frozen ancestors in the captured coordinates and topology evidence. Select writer holds from the live frontier, including the COW boundary unit itself and excluding its frozen ancestors. Retain holds for affected live descendants and the existing checks for contention from a genuinely participating writer.

**Closure test.** Run the exact two-writer sequence in Reference with the installed Shared outcome as the control. Both providers should commit independently, advance only their own layer at each commit, preserve the captured ancestor coordinates, and expose the root's old value in the overlay. Keep a companion test in which a genuinely live ancestor writer still refuses the guarded commit.

**Architecture classification.** Bounded provider authority selection. Engine already demonstrates the required boundary with the existing interfaces. The fix does not require a new transaction model, COW policy, compatibility rule or durable-state representation.

## 2. Invariant analysis

The ambiguity check now runs on the prospective graph and includes newly defined concepts. When migration heads are visible only in a receiving overlay, a publisher-only check is insufficient and the final admission consults the live receiving views. A retained COW birth view continues to admit root changes outside its captured ancestry. Both cases are covered by the focused Reference selection.

The empty-detachment path separates changes in participation from edits to a path that continues to govern the concept. Its record and receipt checks cover committed records and pending creations under a temporary ancestry, including the net-zero final graph. The earlier born-later resolver, exact history rules and read-mode cache boundary were unchanged. The remaining problem is which current writers the Reference provider requires as a condition of committing an otherwise valid detachment.

## 3. Risks and next action

Keep Phase 3 open on `main` for alpha. Record the verified Reference parity blocker for the lane owner and apply the review-loop stop and escalation rules before any further correction or later gate.
