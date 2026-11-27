# GyldanDB alpha main Order By publication — State-axis review

**Review object:** `gyldan-wz` `4463458fdcd4d9d2b3427098b349dd8e4a2a7225..0970d7a1f32585874c55a6b5d60f3087e32404cd` and the eight member ranges below, all on `main`. Controlling draft `dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` at the candidate root. Committed locally, awaiting remote publication.  
**Baseline:** Both lockfiles and all changed product files were read with `git show <sha>:<path>` or `git diff <base> <tip>`. The table below records the changed ranges and the candidate lock retains the exact 23 unchanged reference-only revisions.  
**Date:** 28 November 2026, Australia/Sydney.  
**Axis:** Durable state, transaction attachment, failure atomicity and publication recoverability. Independent, adversarial, read-only. The other axis runs in parallel and this report relies solely on State-axis evidence. Filed verbatim by the lane owner.

**Verdict: GO** — zero P0, P1 or P2 findings and two nonblocking P3 findings.

---

## 0. Evidence base

At entry and exit I ran `gwz status` and verified `HEAD`, its symbolic branch and empty `git status --porcelain=v1` for the root and all 31 members. I compared both committed lockfiles and verified their recorded SHA-256 values and the unchanged configuration hash against the committed Git blobs. Each changed repository has one new commit whose sole parent is the listed baseline.

| Repository | Baseline | Reviewed |
| --- | --- | --- |
| gyldan-wz | `4463458fdcd4d9d2b3427098b349dd8e4a2a7225` | `0970d7a1f32585874c55a6b5d60f3087e32404cd` |
| gyldan | `355bf9146965bd9dade35043ed7095028797fe86` | `8d0bd0eb832eca8221a1a1c2e050ac3ff47a3407` |
| gyldan-core | `71186a4d894bafd29e9e8936fee74ace70360c14` | `0fd27a60f2f5418c551a90b93afe76609a3682bd` |
| gyldan-core-py | `ac1e99c74991fd45c1e510c9e46646759b0a5347` | `1d17aa854b30cbdf69137f86bf0eb414f2b2e87a` |
| gyldan-engine | `577877b2bcbda54531335d95b31e9946b554e60a` | `95027e889dd89d01be68b3bad4c19d47066aa3eb` |
| gyldan-python | `4f74c8e0bdac077507726918d25249f829796122` | `609ff8a301642686d25c3f10b2866188b4fc8722` |
| gyldan-query | `88161fc32c60a0a944f27cbdde1fef0d5344a919` | `f11ebf1112077221d76ea7b4ce0bfa2e029b08be` |
| gyldan-shared-py | `0dd5027bae55b740ab7dc5795023d2b65af791a6` | `ae395cd022b576fe53fa1dacd60929f8dec8e932` |
| gyldan-test-py | `6f188e1d828ee81cc05e8130206d15f9e2e7b874` | `eb691d5938843965350df64994440ba9e6131726` |

I compared the changed file list against the 22-product-file `FILES.json` from implementation seal `39d165969c70068e96aa7b1a0750fedb8eb9a1e4` and checked its candidate file digests. Eighteen committed product blobs are byte-identical to the sealed files. The remaining four agree after CRLF normalization, in Core requirements and `errors.h`, Engine `query_test.cpp`, and Python `query.py`. The manifest comparison includes the new `gyldan-core/include/gyldan/core/query_order.h`. I checked that the two retained bundle headers advertise the stated G0 and implementation seal revisions and contain pack data. I resolved 43 local Markdown links in the proposal, plan, merged verdicts and product guide against the committed tuple, including heading and line anchors. P3-2 records line anchors that exist and point to unrelated text.

I read the proposal's public behavior and provider implementation, the plan's G1 and G2 sections, the design and implementation verdicts, the prior implementation State reports, and the query sections in the pinned Core, Engine and Query requirements. The runtime trace covered Engine `query.h` lines 274–375 and 405–460, `database.h` lines 1533–1585, 1788–1948, 1972–2023 and 3094–3107, Reference `queries.py` lines 198–318 and `_migration_live.py` lines 610–777 and 1114–1169, Native Shared `core_provider.py` lines 362–371 and 764–801, and Python `query.py` lines 413–440.

The retained Core log reports 59 passed. The installed Shared, validated Reference and Python logs and JUnit totals agree with the implementation verdict at 187 passed and 8 skipped, 292 passed and 1 skipped, and 141 passed, respectively. The retained `installed-shared-python` CTest log records the collection failure disclosed in that verdict. The successful direct invocation used the installed wheels under `--import-mode=prepend` with Reference helpers on `PYTHONPATH`. I recalculated the nine-sample medians in `.gwz/order-by-first-result.json` at 0.1308 ms ordinary and 0.2492 ms ordered. They describe the measured warmed 300-record fixture.

I independently ran the following from the workspace root with `PYTHONDONTWRITEBYTECODE=1`. The source environment used the five `PYTHONPATH` entries from the implementation verdict. The installed environment used its `PYTHONPATH`, `GYLDAN_SHARED_PY_FIXTURE` and `ASTICHI_LOWER_ENGINE` settings.

| Command | Result |
| --- | --- |
| `gyldan-shared-py/build/native/python-checks/environment/Scripts/python.exe -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-test-py/tests/test_query_conformance.py gyldan-python/tests/test_probe_queries.py` | 28 passed |
| `gyldan-shared-py/build/bpw/python-checks/Release/environment/Scripts/python.exe -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-shared-py/tests/test_migration_live_binding.py -k "ordered_query_materializes or native_query_materializes or native_delayed_cursor or native_rebuild_replays"` | 4 passed, 13 deselected |
| Each interpreter above invoked with `-` for two independent stdin probes using the pinned test helpers | Both providers passed late-failure and overlay/copy-on-write probes. Native Shared also verified read-only reopen against the committed result. |

## Problem, requirement provenance, and scope

The operator requested ordinary query ordering, publication of the changes and reviewed documents to `main` for GyldanDB alpha, and review of those changes. The observed gap is that existing provider predicates yield matching instances in listing order. Sorting object attributes in the caller cannot preserve captured raw-field semantics. Those attributes can resolve through a live handle after an edit or return a presentation default for an absent slot. A provider scan already has the immutable matching view, candidate identities and class metadata needed to produce the requested order. Reusing that path with typed `find` options directly addresses the gap. No storage format, journal change, ordered index or earlier-alpha compatibility mechanism is required.

The changed members match the authorized guide, Core types and requirements, Engine capture and ranking, Core Python conformance and API, Reference evaluator, Native Shared binding, Python object API, and Query requirements. Other members are unchanged and pinned. The workspace diff contains the review documents, eight member pin updates and the generated lock digest change. The source configuration is byte-identical. The local bundles, verifiers, scratch builds and test logs are evidence under ignored `.gwz` or external paths. The reviewed commits carry all source files necessary for the ordinary feature. Page transport, index acceleration, server scheduling and client changes remain later checkpoints.

## 1. Findings

### [P3-1] Checked-in failure coverage stops before the first complete key

`gyldan-engine/tests/query_test.cpp:628` sets `fail_next_slot` before the first `next()`. A cursor that incorrectly emits its first fully ranked row before attempting later keys can pass that case. The Python rollback coverage at `gyldan-shared-py/tests/test_migration_live_binding.py:139–164` covers only successful materializations. The invariant is that a later preparation failure yields zero ordered rows, with any already staged conversion remaining in the caller's attempt. I independently verified the invariant in both providers, so this carries the prior State coverage finding forward without blocking publication. Add a checked-in case that completes the first key, fails the next matching candidate, requires the initial read to raise and verifies `invalid_cursor` on reuse. A provider-level case should also assert that rollback removes the first staged receipt.

### [P3-2] Proposal source links drifted when the implementation moved their targets

`dev-docs/QUERY_ORDER_BY_PROPOSAL.md:25–27,77–78,322` links by relative line number without pinning those source files. In a workspace materialized from the reviewed lock, the link for Engine cursor setup lands on `query.h:265`, a closing brace. The Reference comparison link lands in the imports at `queries.py:40`. The Python query link lands at a condition-syntax comment in `query.py:340`. These links resolve as paths while failing to take an auditor to the code cited for capture and comparison. Update the relative anchors to the relevant code at the published pin, or link to the precise research baseline if that is the intended evidence. Check the anchor text against the cited function at the revision that readers will open.

## 2. Invariant analysis

- **Publication interruption.** The root review commit pairs the complete 31-member lock with its integrity digest. It changes no source mapping. Each of the eight changed member tips is a fast-forward from the old pinned revision, so a failure after any prefix of the member pushes leaves the old root pins reachable from the member histories. Advancing root first would expose a lock that a clean checkout could fail to materialize. The lane owner's proposed order advances the members, checks all 31 remote pins, then advances the root using a non-forced push. The root and all eight changed members' local `origin/main` tracking refs still showed the baselines. Actual remote publication and a clean remote reconstruction have no observed result at this gate.
- **Complete preparation and rollback.** Native sets its attempt flag before accumulating ranked rows and marks preparation complete only after the whole buffer is sorted and the view guard is checked. Reference assigns its row and metadata caches after successful key evaluation and sort. In both independent probes a two-record ordered scan staged the first migration, then the second callback raised. The very first cursor read raised, the first receipt existed only in the open caller attempt, the second receipt was absent, and reuse raised `invalid_cursor`. Rollback removed both receipts from the effective view. A retained pre-publication fixed cursor still ordered by the old field and returned the old values.
- **Capture identity across adversity.** In both providers an ordered cursor captured in a caller attempt refused with `migration_context_ended` after rollback and replacement of that attempt, before invoking another conversion. A prospective overlay cursor captured after schema publication refused with `migration_capture_changed` after an unrelated parent commit, with zero converter callbacks and no overlay writer. A fresh ordered overlay cursor attached to the overlay's explicit attempt, with no parent transaction. The copy-on-write cursor kept its birth schema and order. This exercises attachment and view ownership independently of the earlier sealed evidence.
- **Durability.** A subsequent successful Native Shared query committed the conversions and updated held live references. A read-only reopen with no configured runner returned the same stored ranks and ordered identities without opening a writer. The focused installed replay test passed the existing recovery invariant that committed migration values and receipts survive reconstruction and rolled-back ones are excluded. The ordinary ordering diff adds no persisted record type or replay action. The Reference follow-up query reused committed ranks without further converter calls.

## 3. Risks and next action

The registered installed Shared CTest collection issue remains recorded. The direct installed suite and the focused rerun supply ordinary Order By provider evidence. Seal bundles and raw qualification logs are local evidence, while the committed source can be reconstructed from the lock once its refs are remotely reachable. Raspberry Pi native live qualification remains at the later activation checkpoint. The next action under this State verdict is the lane owner's merged publication decision, followed by member-first remote verification and root publication if the merged verdict is GO.
