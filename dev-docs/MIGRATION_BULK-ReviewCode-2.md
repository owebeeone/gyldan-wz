# Phase 4 bulk schema migration — Code and Surface re-review 2

**Review object** — First remediation of Phase 4 explicit bulk conversion, `main` for alpha, 2026-11-25. Independent, peer-blind Code and Surface re-review.

**Verdict** — **GO**. Code P3-1 is closed. No new findings or architectural root causes.

## Prior-finding closure

| Finding | Disposition | Verification on corrected tree | Status |
| --- | --- | --- | --- |
| Code P3-1 | Document the public migration workflow and caller ownership in the Python guides and callable help. | Read the public material cold again and executed both Reference examples directly from the package README. The migration example installed vocabulary, assessed and staged publication, selected by name and by same-handle concept object, rolled back and retried, and committed the accepted conversion. A new attempt returned 0. Actual pydoc describes descendants, allowed selectors, active transaction, count, failure isolation and caller commit or rollback. | Closed |

## Changed-range analysis

The baseline is workspace `cb471af1d92ecffcbaf95beccede88dc9962361e`. The revised checkpoint updates the Engine's error dispatch for receipt digest appends during commit preparation. It adds focused Engine and Shared native fault witnesses, updates the Python public documentation and docstring, and records the review and qualification evidence. The bulk selection, evaluation and attachment code and the executable Python facade API retain the reviewed behavior. The change reuses an established recovery path for an additional caller and does not add an architectural root cause.

## 0. Evidence base

`gwz status` reported a clean `main` before and after review. `git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml` and individual member `git rev-parse HEAD` matched the expected tuple.

| Component | Reviewed identity |
| --- | --- |
| Workspace | `cae596d4c968daeab8316ac8d2b60cff4e7917ad` |
| Lock blob | `faee82959d18a47382e2f6b0c0d6c78e9573b5c4` |
| Core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| Engine | `ddff5a539aad0e7886212361cdbe69cc8eb2386a` |
| Shared | `3367e17b5da8ffb41e3706227a3860248f2d29e4` |
| Core Py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| Reference | `f66c867ac3133c06f7b8985c524c201bc0296e8d` |
| Python | `837818a18845235531629ef524023a61ace6fd69` |
| Shared Py | `719fc6bd1815b41b2e33be314adab3230aaeb826` |

Read the remediation plan, implementation status, and candidate changes in Engine, Shared and Python. Ran the following checks from the workspace root in Git Bash:

```bash
export ASTICHI_LOWER_ENGINE=python
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src)"
python_path=gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe
"$python_path" -m pydoc gyldan.migrations.run_migrations
# Execute the status ledger's literal README test through "$python_path" -.
git -C gyldan-python diff --check 34a3498 HEAD
git -C gyldan-engine diff --check e9d805d HEAD
git -C gyldan-shared diff --check 30f97a1 HEAD
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe bulk-receipt-staging-fault
```

Pydoc matched the public contract. Both Reference examples passed. The additional committed no-op assertion passed. The diagnostics block compiled. All three diff checks and the targeted Engine executable exited 0. The existing Engine Release artifact contained the target selector string and had SHA-256 `9bc78422892554f6bb1c2dc3786c3835fb22ad4929be2f6e5a130ab6f1cb97b8`.

In a separate invocation, reran the focused Python source selection:

```bash
export GYLDAN_VALIDATOR_NATIVE="$(cygpath -aw .gwz/gyldan-docs-check/Lib/site-packages/gyldan_validator/_native/gyldan_validator.dll)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(cygpath -aw gyldan-core-py/src);$(cygpath -aw gyldan-python/src);$(cygpath -aw gyldan-test-py/src);$(cygpath -aw gyldan-test-py/tests)"
gyldan-shared-py/build/native/round5-test-env/Scripts/python.exe -m pytest -xq -p no:cacheprovider --tb=short gyldan-test-py/tests/test_reference_migration_publication.py gyldan-python/tests/test_migration_publication.py
```

Result: 53 passed in 14.11 seconds. The Shared physical partial-append and replay results and installed package checks come from the implementation status ledger.

## Problem, requirement provenance, and scope

The approved Phase 4 scope requires an isolated run in the caller's attempt and retains established staging I/O behavior. A valid caller edit after bulk conversion changes a receipt's writes digest. The digest rewrite can append during commit preparation before the writer assigns a change. The original generic branch abandoned the attempt without its normal staging error context or repair. The bounded requirement is to apply the existing attempt-scoped recovery rules to that append, with no new journal format or public recovery API. Engine holds the implementation and primary fault witness, Shared changes only its physical-fault and replay test, and Python changes its public guidance and help. The Reference implementation and storage, journal and schema dependencies keep their prior revisions. Cross-record callbacks and distinct COW and merge qualification remain outside this gate.

## 2. Invariant analysis

- **Failure classification.** The commit exception handler at `gyldan-engine/include/gyldan/engine/database.h:1227–1249` recognizes a staging I/O or unknown-durability error before a change is assigned. It forwards the current unit and attempt to the same `handle_staging_error` used by ordinary writes. Other pre-publication preparation failures still abandon the attempt. Later durability handling remains in the established commit path.
- **Error and retained view.** Receipt finalization prepares failure views before an actual digest update at `database.h:1315–1338`. The dispatcher sets exact context, records the outcome and uses the existing definite-failure rollback-only repair or uncertain-failure session path at `database.h:879–911`. The targeted Engine witness reproduced failure at the digest append and proved the original cause and attempt, unchanged Version and absent receipt, sticky acknowledgment, and repaired same-session retry with an edited converted output.
- **Surface and bulk semantics.** Public guides and pydoc describe the same operation tested by the provider. The README uses both supported selectors and demonstrates install, prepare, assess, stage, run, rollback, rerun and commit. Fixed history and bulk isolation retain the previously reviewed behavior. The repeated source selection covers failed late-record validation, prior pending work, retry, idempotence and recovery.

## 3. Next action

Merge this Code/Surface GO with the independent State re-verdict for the revised tuple before closing the bulk checkpoint.
