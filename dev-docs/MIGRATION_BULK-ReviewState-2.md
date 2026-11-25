# Migration Phase 4 bulk conversion — State-axis re-verdict 2

- **Review object** — Phase 4 bulk conversion receipt-recovery correction on `main` for GyldanDB alpha, 2026-11-25.
- **Candidate** — Workspace `cae596d4c968daeab8316ac8d2b60cff4e7917ad`, GWZ lock blob `faee82959d18a47382e2f6b0c0d6c78e9573b5c4`.
- **Baseline** — Workspace `cb471af1d92ecffcbaf95beccede88dc9962361e`, GWZ lock blob `f11fd56a4210dd256ed2d93ff71fd676e12154de`.
- **Axis** — Independent, peer-blind State and Recovery re-review of the exact amended tuple.

**Verdict GO.** P2-1 closed. No new blocking findings.

## Prior-finding closure table

| ID | Disposition in the remediation plan | Original counterexample rerun on corrected tree | Status |
| --- | --- | --- | --- |
| State P2-1 | Classify commit-time receipt digest append failure through the ordinary attempt-scoped staging recovery path. Preserve the cause, phase, attempt, rollback-only state and same-session repair. | The Engine controlled fault and the Shared torn physical append both ran after bulk conversion and a valid edit that changed an owned output. The original failure was recognized, the failed attempt withdrew, the other unit committed, and repair allowed a fresh bulk attempt in the same session. Journal-only replay restored the retry's values, exact accepted receipt and original fixed history. | Closed |

## Changed-range analysis

Relative to the baseline, Engine extracts the existing staging fault handler and invokes it before the generic pre-publication release on receipt-finalization I/O. It prepares the failure views before the digest batch can append. Shared adds a native fault witness without a production change. Python adds help and workflow documentation, with no change to transaction handling. Core, Core Py, Reference, Shared Py, Journal and Memory remain pinned. I traced the normal and fault paths around the moved classification and found no new mutation boundary, format change, provider dependency, or architectural root cause.

## 0. Evidence base

| Member | Candidate HEAD |
| --- | --- |
| gyldan-core | `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c` |
| gyldan-engine | `ddff5a539aad0e7886212361cdbe69cc8eb2386a` |
| gyldan-shared | `3367e17b5da8ffb41e3706227a3860248f2d29e4` |
| gyldan-core-py | `e74f51ef70544af82f2adde4466e82d8d30f7254` |
| gyldan-test-py | `f66c867ac3133c06f7b8985c524c201bc0296e8d` |
| gyldan-python | `837818a18845235531629ef524023a61ace6fd69` |
| gyldan-shared-py | `719fc6bd1815b41b2e33be314adab3230aaeb826` |

I read the workspace instructions, the review-loop skill and template, migration contract §§4–7, the approved implementation plan, the initial State finding, the merged remediation plan, the Phase 4 status and the amended member diffs. Commands were run in Git Bash from `/e/projects/limbo/gyldan-wz` against existing binaries.

```bash
gwz status
gwz status --porcelain
git rev-parse HEAD HEAD:gwz.conf/gwz.lock.yml
git hash-object gwz.conf/gwz.lock.yml
gwz forall -- git log -1 --format=%H
```

The start and finish checks matched the tuple, showed `main`, and had empty porcelain output. The working lock hash matched the committed blob. The Engine, Shared and Python changed-range `git diff --check` commands passed. The root changed-range diff check reports the Markdown hard line breaks in the archived initial State review.

```bash
gyldan-engine/build/release-Windows/tests/Release/gyldan_engine_database_test.exe bulk-receipt-staging-fault
cmake_dir='/c/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin'
"$cmake_dir/ctest.exe" --test-dir gyldan-shared/build/attempt-inline-debug-Windows -C Debug --output-on-failure -R '^(shared\.native_fault|SourceRules)$'
```

The exact Engine reproduction exited 0 in **1.38 seconds**. The Shared native fault and source rules checks passed **2 of 2 in 104.87 seconds**.

```bash
stage=gyldan-shared-py/build/native/migration-bulk-remediation-verified
native_module=$(find "$stage/gyldan_shared" -maxdepth 1 -name '_native*.pyd' -type f -print -quit)
printf '%s  %s\n' 5cf0856804d521f30773a97ff1f12fb45f0d6606e38b4a932fccc85954fc4a6d "$native_module" 403d12405a63ff4844dc7a28e1a5ddb5992d14b9c6d6817e3d8035fcfe9a42f5 "$stage/shared_py_fixture.exe" | sha256sum -c
for mapping in gyldan-core-py:gyldan_core gyldan-python:gyldan gyldan-test-py:gyldan_testing gyldan-shared-py:gyldan_shared; do
  member=${mapping%:*}
  package=${mapping#*:}
  while IFS= read -r path; do
    cmp "$member/$path" "$stage/${path#src/}"
  done < <(git -C "$member" ls-files "src/$package")
done
```

Both installed hashes and all 62 tracked Python package files matched. The amended installed four-command result in the implementation status is 29 passed and one Windows skip. This review independently reran the exact fault witnesses above, with installed rollback/reopen and replay evidence from the initial review and the amended author qualification.

## Problem, requirement provenance, and scope

The operator requires explicit bulk conversion to stage one isolated batch in the active caller attempt. Record-local conversion, normal commit and rollback, fixed history, and exact receipt/replay behavior are in scope. Contract §6 preserves the attempt-scoped definite and unknown outcomes for journal errors. My initial finding showed that receipt refinement on commit could stop a native journal before the change was selected and then exit without the context and repair registration. The amended fault fixture directly exercises that supported input and the intended recovery.

Engine already owns this classification and Shared already owns torn journal repair. Reusing those paths is sufficient, with no new journal format, runtime contract or infrastructure prerequisite. Shared's added witness uses the existing writer fault seam to prove real partial-append recovery. Python documentation describes the existing public contract. Cross-record converter reads remain outside the operator's supported scope, and subsequent COW local-migration and merge qualification remain outside this gate.

## 1. Invariant analysis

- **Failure is classified at the right boundary.** Receipt finalization recomputes the digest from final writes, snapshots failure views if an append is needed, then attaches the digest edits. The commit catch recognizes staging I/O while `change` is still absent and calls the same handler as ordinary mutation. That handler sets exact context and enters `rollback_only` for a definite noncommit before releasing or returning to the caller. Acknowledgment rethrows the saved exception. The Engine witness checks the identical cause, no durability call, authoritative immediate noncommit outcome, pinned Version, absent receipt and new attempt after repair. [Commit catch](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1227) · [Receipt digest staging](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1315) · [Engine counterexample](E:/projects/limbo/gyldan-wz/gyldan-engine/tests/database_test.cpp:1966)
- **Known refusal remains local.** The Native fixture sizes a buffered padding record to one byte below the flush threshold, then injects a torn physical append when commit adds the digest record. It checks phase, exact handle and attempt, original append error, rollback-only state and removal of failed pending state. A child commits while root is rollback-only. Root acknowledges the original error and obtains a repaired writer on the same session before drawing a fresh attempt. The existing bridge now has both identifiers required to construct `StagingIOError`, for which the facade performs its existing cleanup without taking the plain-`OSError` stale branch. [Native counterexample](E:/projects/limbo/gyldan-wz/gyldan-shared/tests/native_fault_test.cpp:872) · [Attempt recovery](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:701) · [Python translation](E:/projects/limbo/gyldan-wz/gyldan-shared-py/native/module.cpp:275) · [Facade cleanup](E:/projects/limbo/gyldan-wz/gyldan-python/src/gyldan/objects.py:982)
- **Unknown and confirmed publication outcomes retain their existing meaning.** The native staging append path reports refused because its chunk cannot commit. The extracted handler preserves unknown and retires the session if such a result reaches it. The post-durability commit path still records a confirmed, unknown or refused outcome separately and retires the session where required. The existing confirmed-commit failure witness ran in the native suite. No test in this re-review simulates an unknown result from a staging-only append. [Staging handler](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:894) · [Commit outcomes](E:/projects/limbo/gyldan-wz/gyldan-engine/include/gyldan/engine/database.h:1251) · [Native append classification](E:/projects/limbo/gyldan-wz/gyldan-shared/include/gyldan/shared/journal_adapter.h:262)
- **Physical recovery matches accepted state.** After the native router repaired the journal, public Shared outcome lookup proved the aborted attempt noncommitted from physical evidence. The test then removed the fixture's working set and reconstructed from journals. Recovery found the accepted retry's exact receipt and edited value, the child's committed write and the pre-migration fixed value. The abandoned receipt instance and padding write were absent. The reproduced process needs no Python callback during recovery. [Outcome and journal-only replay](E:/projects/limbo/gyldan-wz/gyldan-shared/tests/native_fault_test.cpp:935)

## 2. Risks and next action

The Python typed-error boundary was verified by source tracing and matched installed artifacts. The injected partial append was run in the native Shared fault fixture. The filed installed qualification covers ordinary Python bulk, rollback and replay for this same candidate. Merge this GO with the independent Code verdict for the Phase 4 `main` / alpha gate.
