# Round Five remediation plan

19 November 2026. Target **alpha on `main`**. The
[Round Five findings](ROUND5.md) were traced at workspace `02b9456`. The repair
base is `d1d6c7f`, which adds the Generations and Object Table performance
commits from origin.

| Finding | Owner | Correction and closure evidence |
| --- | --- | --- |
| R5-001 | Shared | Confirm journal absence with one fresh inventory and route loss of an admitted journal through retirement. Cover disappearance at reopen, the named refusal, retained reads and release of the session's writer and open leases. |
| R5-002 | Shared | Compare the freshly observed journal chain with the admitted identities before returning from healthy child admission. Cover an admitted ancestor replacement with a current child and preserve the healthy path's journal I/O and lock behavior. |
| R5-003 | Test Python | Validate surviving effective writes against the final pending schema if an admitted edit changed write validation. Cover a restored numeric definition, refusal of an incompatible value, and successful reuse for a compatible value. |
| R5-004 | Shared Python | Check the kind and raw metadata of an existing definition before attaching it. Cover refusal of incomplete definitions, acceptance of complete definitions, and commit of unrelated valid work after a refusal. |
| R5-005 | GCI | Match actual warm-cache directory spelling to the verified snapshot, or refuse safely when the cache cannot represent it. Compare directory enumeration on warm and cold workers and preserve the cache's interruption and ownership guarantees. |
| R5-006 | Workspace documentation | Record the published revision of the Round Four fixes and describe the current 27-member workspace and native Shared entry points. Verify referenced paths and preserve historical qualification notes. |

Each owner edits only their assigned repository or document. Verify focused
regressions first, then recheck the original counterexamples independently.

## Remediation and verification

All six findings were addressed. The independent source re-reviews found no
remaining blockers in the corrections. DABEEST ran the native Debug checks and
the Python suites in parallel. The Generations and Object Table performance
commits remained in the build.

| Area | Results at publication |
| --- | --- |
| Shared | All four selected integration checks passed, including native open and native processes. The native fault suite passed with the final fixture, and Shared source rules and formatting passed. |
| Engine | All seven selected checks passed, including database, commit schema, property definition and value limits. |
| Generations and Object Table | 82 and 137 checks passed, respectively, including the new performance-change regressions. |
| Core Python and Test Python | 40 and 90 tests passed, respectively. Test Python skipped one platform-specific case. |
| Shared Python | The rebuilt Debug extension passed both attachment regressions and the final-schema conformance case. The full suite had 20 passes with no failures reported and was still running at this checkpoint. |
| GCI | 38 tests passed and two platform-specific cases skipped. The case-only rename checks used a Windows case-insensitive directory. |
| Documentation | Verified the README links and the member list against all 27 pins. |

The later JournalRouter open and the previously recorded Shared derived-repair
case remain separate follow-ups. The Debug checks verify correctness around
the retained optimizations. This round recorded no performance measurements.

- [Code-axis re-review](ROUND5-ReviewCode-2.md)
- [State-axis re-review](ROUND5-ReviewState-2.md)
- [Final Shared fixture addendum](ROUND5-ReviewState-3.md)
