# Sparse segments amendment: remediation plan, round 1

Lane owner, 2026-11-23. Every finding of
[SparseSegments-ReviewConsistency.md](SparseSegments-ReviewConsistency.md) (C)
and [SparseSegments-ReviewSafety.md](SparseSegments-ReviewSafety.md) (S), with
the disposition from [SparseSegments-Triage.md](SparseSegments-Triage.md).
All changes are in one patch: revision 4 of
`dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`.

- Reviewed: revision 3, sha256
  `5f529aca8f94b4e3fff4d0a35ca6d3e34587f37fff42d1628de810548af220ea`.
- Revision 4: sha256 recorded in the re-verdict requests.
- Member revisions are unchanged from the stakes statement.

| ID | Disposition | Change in revision 4 | Closure test |
|---|---|---|---|
| C-P2-1 | fix | FILES-74 "The limit, on POSIX" bullet (rules 4–5 cases); MAP-12 "within the limit FILES-74 states". | FILES-74 and MAP-12 name every declined-store case of rules 4–5. |
| C-P2-2 | fix | D2: GEN-63, GEN-64, GEN-66 amended; `failed` state, still abandonable; destroying the commit or destroying/releasing the writer runs `abandon_publication` (noexcept). MAP-96 restore covers those paths. New mapped test: failed commit destroyed without explicit abandon. | The reviewer's sequence: exception destroys the commit, writer released, other process publishes into P, this process reads its bytes, next commit succeeds. |
| S-P2-1 | fix, (a) | New D9; MAP-96 "One thread (D9)"; FILES-74 "Opening, checking and closing" (closing from another thread marks closed); rule 3 ignores closed scopes. New tests: other-thread write refused; scope closed from another thread. | T1 begins, T2 `put` refused by name; destruction on another thread restores; process survives. |
| S-P2-2 | fix, document | FILES-74 "One exception: SIGBUS handlers installed later"; D1 lists it among what gyldan-python documents. | Line 161's claim no longer contradicts rule 2. |
| S-P2-3 | fix | Rule 6: refault guard is per-thread, not the record; rule 5 points to it. Test: no loop after the record is full on tmpfs. | Full tmpfs, record past capacity: contained or declined, within a time bound. |
| S-P2-4 | fix | FILES-75: a failed restore call ends the process; restoring never throws; MAP-96 and D1 follow; DESIGN restoring says so. | Restore-call failure under a reader: same bytes or process end, never SIGSEGV with the process continuing. |
| C-P3-1 | fix | Section 13 (643–645); §16 795; §18 852–854; generations DESIGN 621. | Grep finds only text the amendment rewrites. |
| C-P3-2 | fix + accept | API call-site table (all eight); install/repair full-capacity copy recorded under D4. | Every `allocate(` call has a named policy. |
| C-P3-3 | fix | API `close()`; destructor closes; `check()` valid after close; FILES-74 states it. | The D2 hook's operation is in the API. |
| C-P3-4 | fix | `AllocationUnsupported`: `IoFault::allocate`, file subject, file-system accessor. `MappedStoreFailed`: `IoFault::mapped_store`, Gyldan-defined code categories; "one case" sentence removed. | Every carried field has a slot in `types.h`'s model. |
| C-P3-5 | fix | New "MAP-40 (cross-reference added)"; removed from mapped "Unchanged" and "Not changed"; note under "relies on". | MAP-40 is in no "unchanged" list. |
| C-P3-6 | fix | FILES-43: "on either route", with the copy-on-write reason. | No route restriction narrower than MAP-96. |
| C-P3-7 | fix | FILES-74 and rule 3: `make_read_only` and unmapping refuse by name while in a scope. Test added. | Other-thread `make_read_only` on a scoped mapping is refused. |
| C-P3-8 | fix | FILES-75 and DESIGN restoring remove armed, unwritten pages. Test added. | Arm, abandon, restore, read: file's bytes. |
| C-P3-9 | fix | D8 test checked through native route selection with each fallback code; no memory capability. | The test traces to existing clauses. |
| C-P3-10 | fix | PY-68 citations removed from D1 and V6; D1 lists what gyldan-python documents; SHR-102 replaced by SHR-23/SHR-43. | Each cited clause supports its sentence. |
| C-P3-11 | fix | D7 costs name `StoredSegmentPtr::store(std::nullptr_t, …) noexcept` and the other segment-writing `noexcept` members. | Grep of generations REQUIREMENTS/API finds only amended entries. |
| S-P3-1 | fix | D7: `/EHa` through `INTERFACE` compile options; destructors count as noexcept frames. | A linking-only consumer compiles with `/EHa`. |
| S-P3-2 | fix | FILES-76 "What a test may arm". | Restriction documented in FILES-76. |
| S-P3-3 | fix | Rule 1: `SIG_DFL`/`SIG_IGN`/none → restore default and return. Test added. | SIGBUS ignored before Gyldan: declined fault ends the process. |
| S-P3-4 | reject (operator) | None. One handler on every POSIX system. | — |
| S-P3-5 | accept and record | Rule 5 and D2 say the bound holds at 4 MiB; D5 adds the map-count check. | D5 names the check. |

Also added from S's residuals: rule 3 consults every open scope on the thread
(nesting), with a test.
