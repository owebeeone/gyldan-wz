# Migration implementation status

Updated 25 November 2026. Lane: `migration` at
`/Volumes/projects/limbo/gyldan-wz-migration`. Integration target: `main`, alpha;
no backport. Original main checkout is outside this task's write boundary.

**Current state: phase 0 active; contract ready for root review, not frozen.**
The concrete [MIGRATION_CONTRACT.md](MIGRATION_CONTRACT.md) defines source/target
schema identity, stored vocabulary/markers, C++/Core Py/Python signatures,
two-object Python execution, transaction adoption/lifetime/error defaults,
capture/read-set semantics and guarded single-parent publication. This is a
contract deliverable. Implementation streams are still pending.

The [implementation plan](MIGRATION_IMPLEMENTATION_PLAN.md) now includes the
approved explicit staging transaction, the stored-source examples, live
references following converted records, and the per-hop merge decisions.
The draft contract has been aligned with those decisions and remains open for
review of the technical details.

| Work | State | Next bounded assignment after contract freeze |
| --- | --- | --- |
| Phase 0 shared gate | Ready for root review; active until freeze | Review selected engineering defaults and freeze shared interfaces. |
| A — authoring/assessment | Waiting for contract freeze; not launched | Python loader/facade, detached proposal/scan/report/token; G1/G2. |
| B — effective reads/metadata | Waiting for contract freeze; not launched | Core shapes/runner, Engine reader/copy/provenance/query capture/replay, Memory; G4/G5/G7. |
| C — transactions/publication | Waiting for contract freeze; not launched | Origin/adoption, implicit lifecycle, atomic batches/guards, Shared recovery; G3/G5/G6/G7. |
| D — bridge/conformance | Waiting for contract freeze; not launched | Core Py/Shared Py callback/proxies, ObjectHandle integration and independent reference cases; G1/G3/G4/G5/G7. |
| Merge/adoption integration | Waiting for basic read/publication gates | G8 dependency-closure and conflict cases after G1–G7. |

Verified by targeted source inspection: existing captured Version/query metadata,
tagged values/keys, atomic ordinary per-unit journals, unit authority, CPython
host and SHA-256 are viable extension points. No lower-dependency change has
been demonstrated necessary. Real Python native-query/capture, cross-process
guard and recovery proofs are pending; publication remains gated on them.

Phase 0 documentation changes cover the plan, contract and this status file.
No member source/requirements/tests/runtime, staging, commits, pushes or GWZ
configuration were changed. No implementation stream or subagent was launched.
Review the remaining engineering choices before freezing the contract.
