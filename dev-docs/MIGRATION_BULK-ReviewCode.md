# Phase 4 bulk schema migration — Code and Surface review

**Review object** — Explicit bulk conversion on `main` for alpha, 2026-11-25. Independent, peer-blind Code review with the public Surface mandate.

**Verdict** — **GO**. One non-architectural P3 documentation finding. No P0, P1 or P2 findings.

## 0. Evidence base

The baseline workspace was `ed08d92d9069f1bf4c2aed66a39dec82ff9a8119`. `gwz status` reported a clean `main` before and after review. `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml`, the committed lock, and individual member `git rev-parse HEAD` readings agreed with the supplied candidate.

| Component | Reviewed identity |
| --- | --- |
| Workspace | `cb471af1d92ecffcbaf95beccede88dc9962361e` |
| Lock blob | `f11fd56a4210dd256ed2d93ff71fd676e12154de` |
| Core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| Engine | `e9d805deed5b0fa901e26709ef38b8548d5a02ca` |
| Shared | `30f97a12d0e9b3607b99ac30d9fba1bd1285a250` |
| Core Py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| Reference | `f66c867ac3133c06f7b8985c524c201bc0296e8d` |
| Python | `34a34980ed031b3048bd356778105a51ec6cb5fc` |
| Shared Py | `719fc6bd1815b41b2e33be314adab3230aaeb826` |

Read the root workspace instructions and review procedure. Read the Python and Reference READMEs, the Core Py object-layer addendum and `python -m pydoc gyldan.migrations` before the migration implementation and controlling documents. Compared the member diffs with the baseline lock and inspected the surrounding provider, transaction, callback and capture routes. Read Migration Contract §§4–7 and the implementation plan's explicit bulk and Phase 4 clauses. The implementation status records the native package and replay evidence.

Independent commands from the workspace root in Git Bash:

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py gyldan-python/tests/test_migration_publication.py
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe
```

Pytest passed 53 tests in 14.01 seconds. The existing Engine Release executable exited 0. Its SHA-256 was `81ff22b5d61ca2abe604ef5a4b331577320e422cbd9458ac6c5d3cf9cfef594b`. A binary string check found the new bulk failure assertion in that executable.

An independent public Reference smoke used the same Python executable with `-`. It installed migration vocabulary, used the built-in stored-Python runner, prepared and assessed a field split on a base with a derived instance, and staged the publication. Bulk refused outside a transaction. Inside a transaction, selecting by a same-handle concept object returned 2, selecting by name again returned 0, and rollback preserved the historical seconds. A new transaction returned 2 and committed the expected values under the original IDs. Clearing the runner still allowed a zero-count run. The smoke exited 0. The installed Shared Py evidence was traced to `test_migration_bulk_integration.py` and the status ledger.

## Problem, requirement provenance, and scope

The approved plan and operator gate order require the caller to materialize all outstanding conversions for a concept and its descendants in one explicit run. An application loop around existing reads or `ensure_migrated` attaches successful records incrementally, so a late conversion failure could leave part of the requested run staged. Rolling back the entire transaction would discard work the caller had already accepted.

The new provider operation reuses captured selection, path resolution, detached conversion and transactional batch attachment. It adds the same entry point to Core, Engine, Core Py, Reference and the Shared Py bridge, with a thin facade. Those are the components needed to make the operation usable with both supported providers. Shared and the underlying storage, journal and validator dependencies stay at the baseline revisions. This checkpoint covers record-local conversion with the earlier alpha compatibility policy. Cross-record callbacks and the separate COW and merge qualification are outside this gate.

## 1. Findings

### [P3-1] Public Python docs leave the bulk lifecycle undiscoverable

`gyldan-python/README.md:38–42` says migrations remain separate work, and its linked `dev-docs/IMPLEMENTATION.md:3–6` repeats that account. The public `run_migrations` docstring at `gyldan-python/src/gyldan/migrations.py:1163–1164` describes staging in an active transaction. Cold help gives no accepted concept forms, descendant selection, count definition, exception boundary or commit and rollback guidance. The public walkthrough required the contract/source to discover how to author and publish a runnable transition. Users following the package documentation can miss the shipping API or guess incorrectly about derived records, zero-count retries and who ends the attempt.

Update the package documentation and callable help to match the supported API. Include a short install, assess, publish, bulk-run and rollback example with the required caller transaction and accepted name or same-handle concept argument. Verify the walkthrough from the updated public docs and pydoc. This can be corrected without changing signatures, transaction boundaries or durable state.

## 2. Invariant analysis

- **Authority and callback refusal.** The facade uses `_writable()` before concept lookup and flush (`migrations.py:1163–1172`, `objects.py:278–295`). Shared Py checks both the provider wrapper and the native dispatcher (`core_provider.py:264–266`, native `core_provider.h:678–710,758–766`). Engine checks the callback scope in writing admission before capture (`database.h:654–676,2311–2334,2677–2684`). Reference checks its mutation scope and active transaction before constructing the capture (`storage.py:201–243,348–351`).
- **Capture and selection.** Engine uses `listing()` with one pending view then `instances_of` for the concept and all descendants (`database.h:1359–1372,2677–2695`, `model_view.h:453–495`). Reference uses one `ReadCapture` and tests membership against its pinned view and pending state (`_migration_live.py:613–619,735–749`). The implementations can visit records in different orders. The reviewed contract specifies set membership and atomic attachment, with no cross-record callback order guarantee.
- **Attach and count.** Engine evaluates privately, deduplicates completed record IDs and counts the new baselines after preparing one metadata and slot batch (`database.h:1649–1735,2690–2696`). Reference builds the private result batch, checks its live attempt and observations, then swaps in one fully constructed transaction state (`_migration_live.py:751–771,1080–1095`). Both exclude current records and earlier accepted work from the returned count in the supported scope. The test witnesses exercise a late failure, successful earlier pending work, retry, rollback and persisted results.
- **Bridge and provider reality.** The new C++ virtual and Core Py abstract method have production implementations in the active Engine and both Python providers. The native bridge returns a Python integer from the provider's `size_t`, using the existing callback-aware native execution route. The source tests exercised Reference and the facade against the exact checked-out Python sources. The Engine run exercised the existing Release artifact, and the ledger identifies the installed Shared candidate and its replay witness.

## 3. Risks and next action

Batch size affects peak temporary memory because conversions are held until the entire batch validates. The reviewed API specifies atomic staging and gives no resource bound. The only filed finding is documentation. Merge this verdict with the independent State verdict for this exact tuple before advancing the bulk checkpoint.
