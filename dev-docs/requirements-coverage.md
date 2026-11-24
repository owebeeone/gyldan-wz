# Requirements coverage across the Gyldan workspace

Audit date: **19 November 2026**. Target: **`main`, alpha**. Snapshot: `d1d6c7f43e10b93c41493e4e3b38322c6114ea31`.

**The evidence does not support saying that every requirement in every repository is met.** The working database, native Shared Python bridge and most component behavior are implemented. There are also concrete contract mismatches, missing testing infrastructure and native Python surfaces, incomplete prescribed acceptance coverage, explicit deferrals and documentation drift. These are different kinds of remaining work; this report keeps them separate.

## Scope and how to read this report

Twelve parallel reviewers covered all **27 member repositories**. The workspace root is assessed separately below; it is a coordinator/documentation repository, not a 28th database library. Every defined prefixed requirement ID was reconciled against its primary source. Shared Python’s 14 local numbered clauses and named unnumbered acceptance, API, deferral and documentation clauses were inventoried as well. Third-party requirements and vendored documentation snapshots were not counted as live member requirements.

This was a **read-only implementation/test-source and recorded-evidence audit**. No component builds, test suites, benchmarks, profiles, remote hosts or fixes were run for this audit. Reviewers inspected relevant implementation and test bodies rather than relying only on test names or old status prose. Existing results are qualified by their source snapshot and scope. A static finding is not an independently reproduced runtime failure.

| Status | Meaning |
|---|---|
| Supported | Current code and inspected tests/contracts support the behavior. This is not a universal correctness or platform-certification claim. |
| Partial | A concrete subclause, acceptance obligation or contract boundary is not fully satisfied. Read the classification: many are test or wording gaps rather than runtime defects. |
| Missing | A required surface or required test/helper was not found after tracing the owning implementation. |
| Unverified | Evidence is insufficient, qualification remains open, or the contract needs resolution. Absence of evidence is not proof of broken implementation. |
| Deferred | An owning contract explicitly excludes this work from the current first build. It is listed, but is not silently made an alpha prerequisite. |
| Superseded | An older contract/status statement was explicitly replaced or moved to another owner. It is not another unimplemented feature. |

Evidence levels in the detailed ledgers are `static` (inspection), `reported` (recorded execution), and `current-run` (a previously recorded result whose relevant source bytes match this snapshot). **Current-run does not mean rerun by this audit.** Unnumbered anchor labels are reviewer locators, not newly invented official requirement IDs. “Alpha claim” in an exception means the item limits an unqualified statement that the current baseline is complete; it does not say every ordinary use of that package is blocked. A record that asserts no additional alpha gate does not waive a defined requirement or turn an unresolved contract into a deferral; only an explicit owning deferral does that.

## Coverage inventory

The audit accounts for **1,183 prefixed requirement definitions**, **14 Shared Python local numbered clauses**, and **413 additional anchors** (1,610 inventory entries total). There are **201 grouped exception records**. A group can cover several clauses; the ledgers preserve each inventory entry.

| Inventory | Supported | Partial | Missing | Unverified | Deferred | Superseded |
|---|---:|---:|---:|---:|---:|---:|
| Defined prefixed IDs | 1060 | 53 | 27 | 18 | 17 | 8 |
| All inventoried clauses/anchors | 1289 | 132 | 36 | 60 | 73 | 20 |

These counts are an accounting check, **not a completion percentage**. Requirements differ in size, unnumbered test lists have different granularity, and the same cross-layer issue can be visible in multiple owners. Superseded and explicitly deferred work must not be added to a defect count.

## Repository overview

Counts include the additional acceptance/API anchors; `P/M/U/D` means partial/missing/unverified/deferred. The detailed sections distinguish current requirements from optional future scope.

| Repository | Defined IDs / extra anchors | Supported / reviewed | P / M / U / D | Overall reading |
|---|---:|---:|---:|---|
| [gyldan-base](#gyldan-base) | 41 / 14 | 52 / 55 | 2 / 0 / 1 / 0 | Current contract/implementation gaps |
| [gyldan-bigint](#gyldan-bigint) | 13 / 11 | 23 / 24 | 1 / 0 / 0 / 0 | Current behavior supported; recorded follow-up |
| [gyldan-key-encoding](#gyldan-key-encoding) | 28 / 21 | 44 / 49 | 1 / 0 / 0 / 4 | Current behavior supported; recorded follow-up |
| [gyldan-store](#gyldan-store) | 38 / 11 | 41 / 49 | 3 / 0 / 3 / 1 | Required acceptance remains incomplete |
| [gyldan-generations](#gyldan-generations) | 84 / 14 | 78 / 98 | 12 / 0 / 4 / 3 | Current contract/implementation gaps |
| [gyldan-bplus-tree](#gyldan-bplus-tree) | 55 / 7 | 57 / 62 | 0 / 0 / 1 / 3 | Current behavior supported; recorded follow-up |
| [gyldan-grow-list](#gyldan-grow-list) | 43 / 12 | 46 / 55 | 6 / 0 / 0 / 2 | Current contract/implementation gaps |
| [gyldan-object-table](#gyldan-object-table) | 34 / 10 | 38 / 44 | 1 / 0 / 2 / 2 | Required acceptance remains incomplete |
| [gyldan-files](#gyldan-files) | 66 / 11 | 67 / 77 | 2 / 0 / 7 / 1 | Current contract/implementation gaps |
| [gyldan-catalog](#gyldan-catalog) | 55 / 8 | 60 / 63 | 0 / 0 / 0 / 3 | Current behavior supported; recorded follow-up |
| [gyldan-journal](#gyldan-journal) | 59 / 40 | 86 / 99 | 9 / 0 / 1 / 3 | Required acceptance remains incomplete |
| [gyldan-mapped](#gyldan-mapped) | 69 / 49 | 83 / 118 | 24 / 0 / 3 / 7 | Current contract/implementation gaps |
| [gyldan-core](#gyldan-core) | 131 / 17 | 121 / 148 | 6 / 0 / 12 / 4 | Current contract/implementation gaps |
| [gyldan-engine](#gyldan-engine) | 107 / 12 | 95 / 119 | 4 / 0 / 9 / 7 | Current contract/implementation gaps |
| [gyldan-memory](#gyldan-memory) | 16 / 8 | 16 / 24 | 1 / 0 / 4 / 3 | Required acceptance remains incomplete |
| [gyldan-shared](#gyldan-shared) | 86 / 86 | 126 / 172 | 26 / 9 / 3 / 5 | Current contract/implementation gaps |
| [gyldan-core-py](#gyldan-core-py) | 45 / 6 | 46 / 51 | 2 / 0 / 1 / 2 | Current contract/implementation gaps |
| [gyldan-test-py](#gyldan-test-py) | 25 / 3 | 23 / 28 | 4 / 0 / 1 / 0 | Current contract/implementation gaps |
| [gyldan-python](#gyldan-python) | 107 / 6 | 74 / 113 | 19 / 3 / 6 / 11 | Current contract/implementation gaps |
| [gyldan-radix-map](#gyldan-radix-map) | 29 / 10 | 31 / 39 | 2 / 0 / 1 / 4 | Required acceptance remains incomplete |
| [gyldan-testing](#gyldan-testing) | 35 / 2 | 9 / 37 | 4 / 24 / 0 / 0 | Current contract/implementation gaps |
| [gyldan-gci](#gyldan-gci) | 0 / 15 | 15 / 15 | 0 / 0 / 0 / 0 | No gap found in reviewed scope; prose baseline |
| [gyldan-query](#gyldan-query) | 17 / 2 | 17 / 19 | 1 / 0 / 0 / 1 | Current behavior supported; recorded follow-up |
| [gyldan-log](#gyldan-log) | 0 / 14 | 10 / 14 | 1 / 0 / 0 / 2 | Current behavior supported; recorded follow-up; prose baseline |
| [gyldan-shared-py](#gyldan-shared-py) | 0 / 17 | 15 / 17 | 0 / 0 / 0 / 2 | Current behavior supported; recorded follow-up |
| [gyldan-docs](#gyldan-docs) | 0 / 11 | 7 / 11 | 1 / 0 / 1 / 2 | Current behavior supported; recorded follow-up; prose baseline |
| [gyldan-validator](#gyldan-validator) | 0 / 10 | 9 / 10 | 0 / 0 / 0 / 1 | Current behavior supported; recorded follow-up; prose baseline |

## Findings to address first

The first three findings were independently spot-checked by a second reviewer. They are source/contract findings, not newly executed counterexamples. No fix is authorized by this report.

| Area and owning clauses | Finding and practical next action |
|---|---|
| Generations / Store lifecycle | `GenerationStore::transaction` defaults its move while `Commit` moves its shared owner to null; calling `number()` on the moved-from object dereferences it, rather than reporting the Store API’s `not_open`. Add the missing lifecycle guard and moved-from regression. This existed before the owner-copy optimization; that optimization did not introduce the gap. See [Generations](#gyldan-generations) and [Store](#gyldan-store). |
| Core `CORE-121` / Engine `ENG-44` | Pending creations are appended per exact concept before later derived-concept committed results. The existing test codifies that order, conflicting with “all pending after all committed.” Resolve implementation/test order against the owning contract. See [Core](#gyldan-core) and [Engine](#gyldan-engine). |
| Shared `SHR-84` | Narrow rebuild cleanup exists, but general proved-leftover cleanup after healthy writable open / first writer acquisition is incomplete. Preserve the requirement’s protected references and ownership rules; do not delete every old or unreferenced-looking file. See [Shared](#gyldan-shared). |
| Base `BASE-50` | Automatic address-containing aggregate rejection is weaker than the literal requirement: nested members rely on authors opting out through a trait. Agree the trust boundary or strengthen admission; do not infer that current stored objects have actually leaked addresses. See [Base](#gyldan-base). |
| Workspace alpha compatibility policy | Files staging names, Mapped segment formats and Engine unit metadata deliberately retain old readers/upgrade paths despite the current no-earlier-alpha-compatibility rule. Align those contracts/formats together, or explicitly revise the policy; do not quietly treat compatibility as required. See [workspace policies](#workspace-level-findings) and the three owning sections. |
| Testing `TEST-*` | 24 of 35 defined helper requirements are missing; three more are partial. The design’s “no testing requirement is deferred” acceptance statement conflicts with README planning language. Implement the required helpers or explicitly rebaseline them. This is testing infrastructure scope, not 24 distinct database runtime failures. See [Testing](#gyldan-testing). |
| Python native and object contracts | The Shared native bridge is implemented. Remaining broader Python goals include native Memory, native test hooks/open metadata and several path/refusal/equality/object-layer behaviors. Do not replace these with the obsolete claim that all native binding is absent. See [Python](#gyldan-python), [Core Py](#gyldan-core-py), [Test Py](#gyldan-test-py), [Shared Py](#gyldan-shared-py). |
| Required conformance and failure qualification | Heap sealing, complete heap/mapped test parity, exported structure suites, randomized cross-layer workloads, exhaustive crash/cut matrices and some platform qualification remain incomplete. “Tests passed” does not establish coverage of scenarios not present in the suite. See each owner’s acceptance records. |

## Qualification boundaries and current evidence

- Existing **current-byte Mac Release** validation passed **249 native checks** (Generations/ObjectTable integration, source/consumer coverage) and **83 installed Shared Python tests**, with three expected skips. It used 11 workers. The captured 27-member source hashes still match the committed source; Generations/ObjectTable HEADs advanced when those tested bytes were committed. This does **not** mean all 27 standalone suites, Debug, sanitizers or all platforms were rerun.
- The two skipped opt-in performance cases are deliberate. The third skip requires actual local ReFS. These skips do not by themselves mean the corresponding runtime feature is missing.
- Existing older GCI/provider matrices remain evidence for their named snapshots. Later fixes, logging/dependency changes or contract additions do not automatically inherit those matrices. Native Windows 10, boot/fork/device/power-cut and particular compiler/filesystem claims need their own exact evidence.
- Strict Windows local-NTFS creation is implemented and has reported qualification. ReFS has an explicitly opted-in **best-effort** route. Earlier Magenta ReFS runs demonstrated functional persistence/reopen/history with source-identical Files/Catalog/Mapped/Journal, but later Shared assembly changes were not rerun there. That is neither “ReFS cannot persist” nor strict crash-durability certification. Remote/unsupported strict routes retain their documented limits.
- Physical power-cut survival is not proved by controlled exception injection, normal reopen, synthetic tests, a green GCI matrix or the static protocol inspection in this audit.

The local current-byte execution record is [the implementation validation report](/Volumes/projects/limbo/gyld-n-wz/scratch/perf-implementation-20261119/validation/REPORT.md). It is a local artifact, not a file shipped with this Markdown. The scope/counts above are included here so the assessment does not depend on access to that machine.

## Workspace-level findings

| Root contract or document | Assessment |
|---|---|
| [Alpha compatibility policy](../AGENTS.md#L5) | Current rule forbids earlier-alpha compatibility. The Files, Engine and Mapped legacy paths are recorded owner exceptions, not authorized compatibility requirements. This report makes no migrations or fixes. |
| [GWZ workspace instructions](../AGENTS_GWZ.md#L1) | Initial workspace was clean, member/lock state was consistent, and all 27 materialized members were included. Only this root report is written; no `gwz.conf` file is edited. |
| [Repository roadmap](REPOSITORY_STATUS_AND_ROADMAP.md#L3) and [map](repo-map.md) | The dated 24-member narrative predates today’s 27-member inventory and includes older native/provider milestone text. Its green borders are not an all-requirements acceptance certificate. Update the inventory/maturity narrative separately. |
| [Shared dependency contracts](DEPENDENCY_CONTRACTS.md#L1) and [open decisions](open-decisions.md#L1) | Cross-owner promises remain authoritative where incorporated. Several older open choices are now implemented, while some wording conflicts remain; owner sections identify them rather than imposing a new design. |
| [Deferred storage features](DEFERRED_STORAGE_FEATURES.md#L1) | Explicitly excludes oversized-object segment growth and sealed-tail truncation from first-build prerequisites. Full-length sealing, exact extents, checksums and required verification remain obligations. |
| Coding/source rules | The recent changed Generations/ObjectTable sources pass the current braced-control-flow checks. Some other packages’ promised acceptance/source-check tooling is incomplete. This audit does not claim a completed workspace-wide legacy style migration. |

## Explicitly deferred work

Every deferred inventory entry is listed here, including non-runtime documentation and test/API scope. The owner’s exact deferral remains the authority; this table does not add a prerequisite.

| Repository | Requirement / anchor | Deferred scope |
|---|---|---|
| [gyldan-key-encoding](#gyldan-key-encoding) | KEY-27 | *Later.* A reference with no target is a value of its own. Optional later index/reference work; no current alpha completion block. [REQUIREMENTS.md:104][S0001] |
| [gyldan-key-encoding](#gyldan-key-encoding) | KEY-DEFER-numeric-order | Revisit integer/float mixed numerical index ordering. Future index design choice, not an unmet current primitive-format requirement. [REQUIREMENTS.md:328][S0002] |
| [gyldan-key-encoding](#gyldan-key-encoding) | KEY-DEFER-null-placement | Revisit no-value and explicit-null placement. Future index design choice, not an unmet current primitive-format requirement. [REQUIREMENTS.md:338][S0003] |
| [gyldan-key-encoding](#gyldan-key-encoding) | KEY-DEFER-owner-selection | Choose UUID versus dense-number index-owner part with null-reference representation. Future index design choice, not an unmet current primitive-format requirement. [REQUIREMENTS.md:340][S0004] |
| [gyldan-store](#gyldan-store) | STORE-deferred-named-roots | Generic named-root capability and placement decision. Optional future contract addition; not a current alpha completion gate. [REQUIREMENTS.md:377][S0005] |
| [gyldan-generations](#gyldan-generations) | GEN-deferred-larger-segments | Automatic larger allocation segments/varying capacities. Current fixed-capacity behavior is intentional. [REQUIREMENTS.md:1002][S0006] |
| [gyldan-generations](#gyldan-generations) | GEN-deferred-tail-trimming | Physical truncation of sealed unused tails. No current requirement to trim or reclaim; not an optimization prerequisite. [REQUIREMENTS.md:1002][S0006] |
| [gyldan-generations](#gyldan-generations) | GEN-deferred-cross-runtime-registry | Registry-sharing ABI for independently loaded native runtimes. Mapped and Heap typed provider routing covers current single-runtime contract. [REQUIREMENTS.md:1038][S0007] |
| [gyldan-bplus-tree](#gyldan-bplus-tree) | BPT-U-UUID-INTERNING | UUID-to-model-object directory and reverse identity route. Not required for current tree/key-pool acceptance. [REQUIREMENTS.md:180][S0008] |
| [gyldan-bplus-tree](#gyldan-bplus-tree) | BPT-U-POOL-RECLAMATION | Pool eviction, reference counting, cross-domain pools and physical reclamation. Separate policies, not a failed BPT-78 retention guarantee. [DESIGN.md:171][S0009] |
| [gyldan-bplus-tree](#gyldan-bplus-tree) | BPT-U-INLINE-SLOT-PACKING | Pack small metadata directly into radix slot words. Optional binding optimization; no measurable throughput/space requirement demands it. [VALIDATION.md:84][S0010] |
| [gyldan-grow-list](#gyldan-grow-list) | unnumbered:provider-existing-directory-binding | Substitute mixed-slot binding reuses production provider existing directory. Implemented production provider can consume default adapter; specialized single-directory binding remains future owner/integration work, not a blocker to standalone behavior. [API.md:24][S0011] |
| [gyldan-grow-list](#gyldan-grow-list) | unnumbered:newest-inline-head | Keep newest entries inline in copied head. Optional optimization; constant newest access already has source/count evidence. [REQUIREMENTS.md:360](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L360) |
| [gyldan-object-table](#gyldan-object-table) | TABLE-41 | A process may keep a private record of where objects are, so that reading the same object again does not walk the table. Deferred ID→location memoization is distinct from the implemented ephemeral address-index predecessor cache. [REQUIREMENTS.md:324][S0013] |
| [gyldan-object-table](#gyldan-object-table) | TABLE-U-RECLAMATION | Reclaim copies no retained transaction can reach. No adapter reclamation policy supplied; historical storage and diagnostics have separate retention costs. [REQUIREMENTS.md:305][S0014] |
| [gyldan-files](#gyldan-files) | FILES-UNNUMBERED-SEALED-TAIL | Sealed-segment tail truncation. Explicit future feature; ordinary file cutback is implemented. [REQUIREMENTS.md:440][S0015] |
| [gyldan-catalog](#gyldan-catalog) | CAT-UNNUMBERED-COPY-PROVENANCE | Copy remembers family/provenance. Ordinary copies remain valid separate instances; ancestry of a copy is not stored. [REQUIREMENTS.md:583][S0016] |
| [gyldan-catalog](#gyldan-catalog) | CAT-UNNUMBERED-MULTIFOLDER | Catalog-managed multi-folder databases. Filesystem links are ordinary resolution, not catalog-managed spanning. [REQUIREMENTS.md:586][S0017] |
| [gyldan-catalog](#gyldan-catalog) | CAT-UNNUMBERED-MULTIPARENT | Multiple-parent handle inheritance. Wire list support is present; multi-parent runtime inheritance is deliberately unavailable. [REQUIREMENTS.md:589](../gyldan-catalog/dev-docs/REQUIREMENTS.md#L589) |
| [gyldan-journal](#gyldan-journal) | JRN-DEFER-group-commit | Shared barriers/group commit. Explicit future feature; no current-alpha compatibility or implementation obligation. [REQUIREMENTS.md:590][S0019] |
| [gyldan-journal](#gyldan-journal) | JRN-DEFER-multiple-parents | Multiple-parent handle inheritance. Explicit future feature; no current-alpha compatibility or implementation obligation. [REQUIREMENTS.md:46][S0020] |
| [gyldan-journal](#gyldan-journal) | JRN-DEFER-file-splitting | Journal rotation/splitting. Explicit future feature; no current-alpha compatibility or implementation obligation. [REQUIREMENTS.md:574][S0021] |
| [gyldan-mapped](#gyldan-mapped) | MAP-91 | **Deferred:** sealed-segment EOF trimming is not part of the first build; every segment retains its configured full length for life. Optional future format/storage feature. [REQUIREMENTS.md:305][S0022] |
| [gyldan-mapped](#gyldan-mapped) | MAP-DEFER-oversized-variable | Oversized allocations and variable-size retained reuse. Optional future feature; no measured performance target or first-build dependency. [REQUIREMENTS.md:783][S0023] |
| [gyldan-mapped](#gyldan-mapped) | MAP-DEFER-size-tuning | Replay/restart-derived segment-size tuning. Optional future feature; no measured performance target or first-build dependency. [REQUIREMENTS.md:786][S0024] |
| [gyldan-mapped](#gyldan-mapped) | MAP-DEFER-background-integrity | Background sealed checksum sweeping. Optional future feature; no measured performance target or first-build dependency. [REQUIREMENTS.md:791][S0025] |
| [gyldan-mapped](#gyldan-mapped) | MAP-DEFER-multiple-parents | Multiple-parent handle inheritance. Optional future feature; no measured performance target or first-build dependency. [REQUIREMENTS.md:793][S0026] |
| [gyldan-mapped](#gyldan-mapped) | MAP-DEFER-reclamation | Space reclamation. Optional future feature; no measured performance target or first-build dependency. [REQUIREMENTS.md:757][S0027] |
| [gyldan-mapped](#gyldan-mapped) | MAP-DEFER-runtime-ABI | Shared registry ABI for independently loaded runtimes. Optional future feature; no measured performance target or first-build dependency. [API.md:175][S0028] |
| [gyldan-core](#gyldan-core) | UNNUMBERED-deferred-multiple-handles | Multiple-parent handle inheritance. CORE-144 singleton-parent validation remains current; concept multiple inheritance is not deferred. [REQUIREMENTS.md:1154][S0029] |
| [gyldan-core](#gyldan-core) | UNNUMBERED-deferred-query-indexes | Index-backed query execution and optional concept-instance index. Scans suffice for current alpha; post-alpha priority without fixed production criteria. [REQUIREMENTS.md:1160][S0030] |
| [gyldan-core](#gyldan-core) | UNNUMBERED-deferred-historical-indexed-query | Historical query policy once indexes execute queries. Existing fixed scan-query captures retain their required semantics. [REQUIREMENTS.md:1169][S0031] |
| [gyldan-core](#gyldan-core) | UNNUMBERED-instance-deletion | Instance deletion and its history. Not a current-alpha missing feature. [REQUIREMENTS.md:1130][S0032] |
| [gyldan-engine](#gyldan-engine) | ENG-51 | *Later.* A change to a concept's definition is compared with the. Explicitly deferred; not a current-alpha acceptance gap. [REQUIREMENTS.md:315][S0033] |
| [gyldan-engine](#gyldan-engine) | ENG-52 | *Later.* A record that lacks a migration its reading schema. Explicitly deferred; not a current-alpha acceptance gap. [REQUIREMENTS.md:321][S0034] |
| [gyldan-engine](#gyldan-engine) | ENG-62 | *Later.* An index on a property of a concept is a derived. Explicitly deferred; not a current-alpha acceptance gap. [REQUIREMENTS.md:368][S0035] |
| [gyldan-engine](#gyldan-engine) | ENG-63 | *Later.* An index can be dropped and built again from the state. Explicitly deferred; not a current-alpha acceptance gap. [REQUIREMENTS.md:372][S0036] |
| [gyldan-engine](#gyldan-engine) | ENG-U-deferred-larger-segments | Automatic larger segments/sealed-tail trimming.  [REQUIREMENTS.md:1078][S0037] |
| [gyldan-engine](#gyldan-engine) | ENG-U-deferred-multiple-parents | Multiple-parent handle read/query/merge semantics.  [REQUIREMENTS.md:1088][S0038] |
| [gyldan-engine](#gyldan-engine) | ENG-U-deferred-plain-store | Direct plain Store execution and plain/test-store Engine worlds.  [REQUIREMENTS.md:1113][S0039] |
| [gyldan-memory](#gyldan-memory) | MEM-U-deferred-plain-store | Direct plain Store backend.  [REQUIREMENTS.md:252][S0040] |
| [gyldan-memory](#gyldan-memory) | MEM-U-deferred-larger-segments | Automatic larger segments for one oversized allocation.  [REQUIREMENTS.md:254][S0041] |
| [gyldan-memory](#gyldan-memory) | MEM-U-deferred-file-journal | Saving/loading an in-memory database via journal files.  [REQUIREMENTS.md:257][S0042] |
| [gyldan-shared](#gyldan-shared) | SHR-103 | Deferred. Sealed-segment EOF truncation is outside the first. Explicitly outside first build; full physical capacity is current contract. [REQUIREMENTS.md:423][S0043] |
| [gyldan-shared](#gyldan-shared) | DEFERRED.snapshot-file | Optional standalone working-state snapshot to shorten rebuild while preserving complete journal. Optional future feature; no implementation is required for current alpha. [REQUIREMENTS.md:1151][S0044] |
| [gyldan-shared](#gyldan-shared) | DEFERRED.multiple-parent | Multiple-parent handle inheritance; first build root/one-parent only. Optional future feature; no implementation is required for current alpha. [REQUIREMENTS.md:1155][S0045] |
| [gyldan-shared](#gyldan-shared) | DEFERRED.oversized-object | Dedicated larger segments/oversized objects beyond fixed unit capacity. Optional future feature; no implementation is required for current alpha. [REQUIREMENTS.md:1158][S0046] |
| [gyldan-shared](#gyldan-shared) | DEFERRED.replay-cursor-optimization | Journal-owned pull cursor to improve quadratic initial replay baseline. Optional performance opportunity, not an unmet time-complexity requirement; healthy bounded checkpoints must remain bounded. [API.md:438][S0047] |
| [gyldan-core-py](#gyldan-core-py) | PYC-DEFER-FIELD-VALIDATORS | Cross-field application rules excluded from first integration.  [OBJECT_LAYER_API.md:52][S0048] |
| [gyldan-core-py](#gyldan-core-py) | PYC-DEFER-DIRECT-UUID | Dedicated direct handle UUID accessor remains undecided.  [DESIGN.md:70][S0049] |
| [gyldan-python](#gyldan-python) | PY-30 | A change to a concept's definition is made inside a block that. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:607][S0050] |
| [gyldan-python](#gyldan-python) | PY-31 | A migration is a function from an instance as the old definition. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:609][S0051] |
| [gyldan-python](#gyldan-python) | PY-32 | A database refuses a change to a definition that comes with no. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:612][S0052] |
| [gyldan-python](#gyldan-python) | PY-33 | An instance written under an older definition is read through. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:614][S0053] |
| [gyldan-python](#gyldan-python) | PY-34 | A migration can be checked against the instances that exist. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:617][S0054] |
| [gyldan-python](#gyldan-python) | PY-35 | When a concept's definition changes, the new definition is. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:619][S0055] |
| [gyldan-python](#gyldan-python) | PY-36 | A migration can be declared by one call on the class that says,. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:623][S0056] |
| [gyldan-python](#gyldan-python) | PY-101 | A migration never changes a committed value. A. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:627][S0057] |
| [gyldan-python](#gyldan-python) | PY-102 | Migration code runs inside a transaction it did not. Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later. [REQUIREMENTS.md:631][S0058] |
| [gyldan-python](#gyldan-python) | PY-DEFER-EXTRA-OBJECT-FUNCTIONS | Additional handle/view/history helper functions on objects.  [REQUIREMENTS.md:992][S0059] |
| [gyldan-python](#gyldan-python) | PY-DEFER-UNRELATED-CALLS | Calls beyond current promoted interface.  [REQUIREMENTS.md:985][S0060] |
| [gyldan-radix-map](#gyldan-radix-map) | unnumbered:future-compact-adaptive-nodes | Packed/adaptive compact nodes. Optional optimization, not current-alpha prerequisite. [OPTIMIZATION_AND_REPLAY.md:3][S0061] |
| [gyldan-radix-map](#gyldan-radix-map) | unnumbered:future-path-compression-and-pruning | Path compression and empty-subtree pruning. Optional alternative representation; current RADIX retained-node behavior is supported. [OPTIMIZATION_AND_REPLAY.md:55][S0062] |
| [gyldan-radix-map](#gyldan-radix-map) | unnumbered:future-bplus-base-overlay | B-plus base/radix overlay or replacement backend. Do not confuse implemented bounded look-aside delta with this unimplemented architecture. [OPTIMIZATION_AND_REPLAY.md:89][S0063] |
| [gyldan-radix-map](#gyldan-radix-map) | unnumbered:future-representative-replay-evaluation | Full representative logical replay and agreed memory/latency adoption budget. Some narrower-width/delta experiments completed; full candidate/representative-query evaluation remains future work without being an acceptance blocker. [OPTIMIZATION_AND_REPLAY.md:113][S0064] |
| [gyldan-query](#gyldan-query) | DESIGN.md §Implemented integration and remaining work | Concrete full-value/keyed interval policies, statistics, nondecoding scans and planner budgets. Explicit future optimization scope, with no measured performance acceptance target beyond QRY-20. [DESIGN.md:154][S0065] |
| [gyldan-log](#gyldan-log) | unnumbered:startup-fallback | Pre-root-selection/process-startup fallback destination. Explicit initial limitation; root-selected opening/recovery route exists. [GYLDAN_INTEGRATION.md:183][S0066] |
| [gyldan-log](#gyldan-log) | unnumbered:rotation-blocking | Rotation and blocking overflow mode. Optional, non-current features; no durable-delivery/performance requirement. [GYLDAN_INTEGRATION.md:175][S0067] |
| [gyldan-shared-py](#gyldan-shared-py) | REQUIREMENTS.md clause 10: multiple-parent inheritance | Multiple-parent native extension. Current alpha single-parent scope is supported. [REQUIREMENTS.md:29](../gyldan-shared-py/dev-docs/REQUIREMENTS.md#L29) |
| [gyldan-shared-py](#gyldan-shared-py) | REQUIREMENTS.md clause 14: additional qualifications | Free-threaded/subinterpreter and physical power-cut claims. No guarantee currently claimed. [REQUIREMENTS.md:48][S0069] |
| [gyldan-docs](#gyldan-docs) | unnumbered:unpublished-hosting | Private source and gated future public publishing. Prepared workflow/build present; publication intentionally disabled. [README.md:3][S0070] |
| [gyldan-docs](#gyldan-docs) | unnumbered:stable-edition | Stable release-coordinated manifest/output. Optional future release deliverable, not current alpha prerequisite. [publishing.md:75][S0071] |
| [gyldan-validator](#gyldan-validator) | VALIDATOR_SYNTAX.md §Cross-field validation and publication | General schema cross-field final-view scheduling/publication. Standalone field callbacks work; schema integration/scheduling/atomic merge acceptance remain deferred to consuming owners. [VALIDATOR_SYNTAX.md:218][S0072] |

Important distinctions: the deferred ObjectTable **ID-to-location** cache is not the delivered diagnostic address-ownership cache; generic Query planning/ranking is implemented even though broader physical model indexes are deferred; concept inheritance is distinct from deferred multiple-parent native handles; optional radix/look-aside code can already exist without becoming the production default. Optional performance opportunities are not missing requirements unless an owning contract actually promises them.

## Per-repository evidence and open items

Each section includes every recorded exception, then a collapsible complete inventory. Source links are relative to the materialized workspace and carry one-based line anchors. The snapshot commit identifies which source was inspected; lines can move after later edits. The ledger’s evidence column is a compact pointer, not a replacement for reading the cited implementation and test bodies. Additional unnumbered acceptance clauses are included rather than silently treating a complete prefixed-ID list as complete acceptance.

### gyldan-base

Snapshot: [a789934c6d3d](https://github.com/owebeeone/gyldan-base/commit/a789934c6d3d067653101cd41b7c21a6f40014cb). 41 defined prefixed IDs; 14 additional/local clauses.

Target main, alpha. Core vocabulary, codecs, checksums and typed arithmetic have concrete source/test support. BASE-50 has an address-admission enforcement gap; BASE-44 instruction-level qualification is incomplete; promised syntax-aware brace-check coverage is narrower than the member check.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-base/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-base/dev-docs/DESIGN.md#L1); [README.md:1](../gyldan-base/README.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| BASE-50 | partial; defect; limits alpha completion claim; confidence high | StoreObject accepts unregistered standard-layout trivially-destructible classes with pointer members because holds_no_address defaults true. Only explicit owner opt-out closes a particular class.<br>**Impact:** An address-bearing aggregate may satisfy the advertised store-admissibility concept; this does not prove any current stored type contains an address.<br>**Next:** Choose an enforceable address-free admission contract and test an unregistered pointer-bearing/nested record. Do not treat the design’s proposed schema mechanism as uniquely required Target: main, alpha; no backport assigned. | [store_object.h:25][S0076]; [store_object.h:52](../gyldan-base/include/gyldan/base/store_object.h#L52); [storage_concept_test.cpp:83](../gyldan-base/tests/storage_concept_test.cpp#L83); [REQUIREMENTS.md:154](../gyldan-base/dev-docs/REQUIREMENTS.md#L154) |
| BASE-44 | unverified; qualification-gap; limits alpha completion claim; confidence medium | The exact one-instruction property and compile-time rejection of every incapable accepted target are not established by static lock-free/alignment predicates alone. Historical README reports optimized FixedU64 checks.<br>**Impact:** Required low-level access guarantee has narrower available qualification than its all-fixed-width wording; no torn-access failure is demonstrated.<br>**Next:** Retain compiler/target/width-specific generated-access evidence tied to the source snapshot and make unsupported capability refusal explicit Target: main, alpha; no backport assigned. | [fixed.h:204][S0080]; [fixed.h:243](../gyldan-base/include/gyldan/base/fixed.h#L243); [DESIGN.md:224](../gyldan-base/dev-docs/DESIGN.md#L224); [README.md:144](../gyldan-base/README.md#L144) |
| BASE-DESIGN-source-checks | partial; qualification-gap; no additional alpha gate asserted; confidence high | Bundled SourceRules check does not inspect control-flow bodies; it searches directive/access text.<br>**Impact:** Advertised syntax-aware braced-body acceptance coverage is absent; no present code violation asserted.<br>**Next:** Add the preferred syntax-aware all-source brace check or accurately document the narrower member check Target: main, alpha; no backport assigned. | [DESIGN.md:401](../gyldan-base/dev-docs/DESIGN.md#L401); [check_source_rules.cmake:33][S0085] |
| BASE-50 | partial; documentation-drift; no additional alpha gate asserted; confidence high | DESIGN describes recursive field schemas plus completeness auditing; implementation and README select opt-out class annotation instead.<br>**Impact:** Design acceptance rows no longer describe the chosen implementation. This is separate from the underlying address-free semantic enforcement gap.<br>**Next:** Reconcile design acceptance text with the selected approach while retaining the actual BASE-50 semantic requirement Target: main, alpha; no backport assigned. | [DESIGN.md:295](../gyldan-base/dev-docs/DESIGN.md#L295); [README.md:71](../gyldan-base/README.md#L71) |

Validation limits:

- Read-only source/test-body audit; no build, test, disassembly, benchmark or remote operation run.
- README:126-153 reports 16 November seven-platform Debug/Release 79-test results and U64 O2 instruction inspection, with Rosetta emulation and hosted CI not run. No revision/hash is attached to those README results; current CRC/source/tests changed later, so these are historical reported qualification only.
- Both endian conversion branches have executable simulation tests; no native big-endian hardware qualification established.
- No fresh downstream adoption audit or universal proof is implied by local source support.

<details>
<summary>Complete coverage ledger: 55 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| BASE-1 | supported / static | It depends on nothing but the C++ standard library | [CMakeLists.txt:24][S0088] |
| BASE-2 | supported / static | It is header-only | [CMakeLists.txt:24][S0088] |
| BASE-3 | supported / static | It names no idea of the model (concept, instance, property, layer) and no idea of storage (segment, generation, journal) | [uuid.h:60][S0089] |
| BASE-4 | supported / static | Nothing here is a second way to do something | [uuid.h:60][S0089] |
| BASE-10 | supported / static | It supplies the machinery for a typed number: a number that is its own type, compares only with its own type, and converts to or from a built-in integer only where its author allows | [number.h:41][S0090] |
| BASE-11 | supported / static | A typed number has no public way to read its representation | [number.h:41][S0090] |
| BASE-12 | supported / static | Each typed number has only the operations that mean something for it | [number.h:41][S0090] |
| BASE-13 | supported / static | It defines the typed numbers that more than one repository needs and that belong to none of them: a count of bytes, a byte alignment, and a byte offset | [byte_quantity.h:44][S0091] |
| BASE-14 | supported / static | The representation of a typed number is a template parameter, so that a test can use a narrow one to reach wrap-around | [number.h:41][S0090] |
| BASE-15 | supported / static | A byte count and a byte offset are each made from a built-in integer by a named call, and by no implicit conversion | [byte_quantity.h:44][S0091] |
| BASE-16 | supported / static | It supplies a concept for a typed number over an unsigned integer | [number.h:41][S0090] |
| BASE-17 | supported / static | No byte count is a multiple of a zero count | [byte_quantity.h:120](../gyldan-base/include/gyldan/base/byte_quantity.h#L120) |
| BASE-18 | supported / static | Adding two byte counts, adding a count to an offset, aligning an offset upwards, and making a count from a number of kibibytes or mebibytes are each refused, with a named reason, when the result does not fit the representation | [byte_quantity.h:31](../gyldan-base/include/gyldan/base/byte_quantity.h#L31) |
| BASE-20 | supported / static | It defines the one UUID type: 16 bytes, with the text form 8-4-4-4-12 in hexadecimal, a nil value, a total order and a hash | [uuid.h:60][S0089] |
| BASE-21 | supported / static | Parsing accepts hexadecimal digits in either case | [uuid.h:60][S0089] |
| BASE-22 | supported / static | It defines what a source of new UUIDs must provide, as a concept, so that every user of UUIDs takes the source as a parameter | [uuid_source.h:21][S0094] |
| BASE-23 | supported / static | It supplies a counting source that gives UUIDs in a fixed, repeatable order, for tests | [uuid_source.h:21][S0094] |
| BASE-24 | supported / static | A source for production takes each UUID from the operating system's entropy, and a process made by `fork` never repeats its parent's UUIDs | [gyldan-files/native_operations.cpp:76][S0095] |
| BASE-25 | supported / static | The UUID type is plain data of exactly 16 bytes, with the alignment of a byte and no padding | [uuid.h:60][S0089] |
| BASE-26 | supported / static | A UUID can be made at compile time, from its bytes or from its text, so that an identity fixed in code is a constant and costs nothing when a program starts | [uuid.h:60][S0089] |
| BASE-30 | supported / static | It defines the type for a growable run of bytes and the type for a read-only view of bytes | [bytes.h:19][S0096] |
| BASE-31 | supported / static | It supplies CRC-32C and SHA-256 over a view of bytes, each usable in one call and incrementally | [crc32c.h:68](../gyldan-base/include/gyldan/base/crc32c.h#L68) |
| BASE-32 | supported / static | It supplies reading and writing of 8, 16, 32 and 64-bit numbers and of UUIDs at a position in a run of bytes, in the byte order of BASE-40 | [byte_codec.h:34](../gyldan-base/include/gyldan/base/byte_codec.h#L34) |
| BASE-33 | supported / static | It supplies a read-only view of the bytes of a piece of text, and appending a view of bytes to a growable run | [bytes.h:19][S0096] |
| BASE-40 | supported / static | It supplies fixed-width number types whose bytes are in one byte order on every machine: big-endian | [fixed.h:56][S0099] |
| BASE-41 | supported / static | Such a type is plain data with the size and the alignment of the integer it holds, and no padding | [fixed.h:56][S0099] |
| BASE-42 | supported / static | Only the fixed-width integer types are accepted | [wire.h:53][S0100] |
| BASE-43 | supported / static | A conversion into such a type that could lose a value is refused at compile time, judged by type alone | [wire.h:53][S0100] |
| BASE-44 | unverified / static | A read of a fixed-order number is exactly one load of its bytes, and a write is exactly one store: never torn, split or merged | [fixed.h:204][S0080] |
| BASE-45 | supported / static | A fixed-order number offers compound assignment (`+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `\|=`, `^=`, `<<=`, `>>=`), `++` and `--` | [fixed.h:116](../gyldan-base/include/gyldan/base/fixed.h#L116) |
| BASE-46 | supported / static | A host whose byte is not eight bits, or whose byte order is neither big-endian nor little-endian, is refused at compile time | [host.h:16](../gyldan-base/include/gyldan/base/detail/host.h#L16) |
| BASE-47 | supported / static | A fixed-order number gives its encoded bytes, most significant first, and is set from them, each with one load or one store | [fixed.h:56][S0099] |
| BASE-48 | supported / static | A fixed-order number converts to the integer type it holds | [fixed.h:56][S0099] |
| BASE-50 | partial / static | It defines, as concepts, what may be placed in store memory: - a plain value: trivially copyable and standard layout, needing no stricter alignment than a word of eight bytes; - a store object: standard layout and trivially destructible, holding no address of its own or of anything else | [store_object.h:25][S0076] |
| BASE-51 | supported / static | These concepts are the only place those rules are written | [plain_value.h:18](../gyldan-base/include/gyldan/base/plain_value.h#L18) |
| BASE-60 | supported / static | Every error type in gyldan carries a named reason that a caller or a test can ask for | [error.h:17][S0104] |
| BASE-61 | supported / static | It defines the one error that many repositories share: stored bytes that are not what this code wrote | [error.h:17][S0104] |
| BASE-62 | supported / static | Building an error's message costs nothing unless the error is raised | [error.h:103](../gyldan-base/include/gyldan/base/error.h#L103) |
| BASE-63 | supported / static | The shared error's reasons say what is wrong with the bytes, not what the bytes hold, so that they mean the same in every repository: the bytes end early; the bytes are not the kind of thing their place holds, or are of a kind or version that is not known; a value is outside what its place allows; a value is not in its one form; contents do not match their checksum; bytes follow the end; two parts that must agree do not; a value that must be present is absent | [error.h:17][S0104] |
| BASE-64 | supported / static | gyldan-base's own refusals are one error, an invalid argument, with a named reason for each: an alignment that is not a power of two; a distance that runs downwards; a result that does not fit (BASE-18); text that is not a UUID (BASE-21); and a read past the end of a view (BASE-32) | [error.h:17][S0104] |
| BASE-65 | supported / static | No reason of the shared error names what a repository stores | [error.h:17][S0104] |
| BASE-TESTS-1 | supported / static | Each typed number: that it does not compare with, or convert from, another | [number_test.cpp:63](../gyldan-base/tests/number_test.cpp#L63) |
| BASE-TESTS-2 | supported / static | Byte counts and offsets: made from an integer by the named call; no count a | [byte_quantity_test.cpp:44](../gyldan-base/tests/byte_quantity_test.cpp#L44) |
| BASE-TESTS-3 | supported / static | The concept for a typed number over an unsigned integer: accepted and | [number_test.cpp:103](../gyldan-base/tests/number_test.cpp#L103) |
| BASE-TESTS-4 | supported / static | `Uuid`: text out and in for random values; uppercase and mixed-case text | [uuid_test.cpp:25](../gyldan-base/tests/uuid_test.cpp#L25) |
| BASE-TESTS-5 | supported / static | The counting source: never nil, ascending, no UUID twice, and the same | [uuid_source_test.cpp:46](../gyldan-base/tests/uuid_source_test.cpp#L46) |
| BASE-TESTS-6 | supported / static | Checksums: the published test vectors for CRC-32C and SHA-256; incremental | [checksum_test.cpp:64](../gyldan-base/tests/checksum_test.cpp#L64) |
| BASE-TESTS-7 | supported / static | Bytes: each width and a UUID written and read back at a position; a read | [bytes_test.cpp:74](../gyldan-base/tests/bytes_test.cpp#L74) |
| BASE-TESTS-8 | supported / static | Fixed-order numbers: the same bytes on a little-endian and a big-endian | [fixed_test.cpp:161](../gyldan-base/tests/fixed_test.cpp#L161) |
| BASE-TESTS-9 | supported / static | Fixed-order numbers, conversions: each accepted and each refused pair of | [fixed_test.cpp:88](../gyldan-base/tests/fixed_test.cpp#L88) |
| BASE-TESTS-10 | supported / static | Fixed-order numbers, arithmetic: every compound assignment and increment | [fixed_test.cpp:262](../gyldan-base/tests/fixed_test.cpp#L262) |
| BASE-TESTS-11 | supported / static | The two concepts of BASE-50: accepted and refused types, as compile-time | [storage_concept_test.cpp:94](../gyldan-base/tests/storage_concept_test.cpp#L94) |
| BASE-TESTS-12 | supported / static | Every refusal of BASE-64, by its reason. | [error_test.cpp:60](../gyldan-base/tests/error_test.cpp#L60) |
| BASE-TESTS-13 | supported / static | The shared error: raised and caught with each reason of BASE-63, the reason | [error_test.cpp:33](../gyldan-base/tests/error_test.cpp#L33) |
| BASE-DESIGN-source-checks | partial / static | Acceptance source checks inspect syntax and enforce braced bodies | [check_source_rules.cmake:33][S0085] |

</details>

### gyldan-bigint

Snapshot: [3b1ba7222e7c](https://github.com/owebeeone/gyldan-bigint/commit/3b1ba7222e7cf22acd4e1a47cedcc01148a6c383). 13 defined prefixed IDs; 11 additional/local clauses.

Target main, alpha. All 13 numbered BigInt requirements have concrete implementation and test-body support, including exact float comparison and both magnitude orders. No missing first-build numeric operation found; source-check acceptance and exact-snapshot qualification remain limited.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-bigint/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-bigint/dev-docs/DESIGN.md#L1); [README.md:1](../gyldan-bigint/README.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| BIGINT-DESIGN-source-checks | partial; qualification-gap; no additional alpha gate asserted; confidence high | SourceRules only scans preprocessor directive lines and does not inspect braced bodies or syntax.<br>**Impact:** Advertised control-flow source-check coverage is missing; no present source rule violation established.<br>**Next:** Add all-source syntax-aware braced-body verification or document the actual narrower member check Target: main, alpha; no backport assigned. | [DESIGN.md:289](../gyldan-bigint/dev-docs/DESIGN.md#L289); [check_source_rules.cmake:18][S0123] |

Validation limits:

- Read-only static source/test-body audit; no suites/builds run.
- README:132-177 reports 16 November 43-test real-machine Debug/Release/sanitizer results and seven-platform GCI, with Rosetta emulated Mac x86 coverage and no hosted CI run. No exact current revision binding is supplied there; current head includes later allocator fixes/tests. Treat as historical reported results.
- Core record usage, Python integer interchange and engine key adaptation are consumer-owned integration checks, not new standalone prerequisites.

<details>
<summary>Complete coverage ledger: 24 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| BIGINT-1 | supported / static | It depends on nothing but the C++ standard library, and is header-only | [CMakeLists.txt:24](../gyldan-bigint/CMakeLists.txt#L24) |
| BIGINT-2 | supported / static | A value is held exactly, whatever its size | [value.h:226][S0125] |
| BIGINT-3 | supported / static | Each value has one form | [value.h:226][S0125] |
| BIGINT-4 | supported / static | A value is made from a signed or unsigned 64-bit integer, from decimal text, from a sign and magnitude bytes, and from a double that holds an integer | [bigint.h:41][S0126] |
| BIGINT-5 | supported / static | Making a value from a double refuses NaN, an infinity and any value with a fractional part | [value.h:100](../gyldan-bigint/include/gyldan/bigint/detail/value.h#L100) |
| BIGINT-6 | supported / static | Decimal text that is read is an optional sign, `+` or `-`, and one or more digits | [decimal.h:66](../gyldan-bigint/include/gyldan/bigint/detail/decimal.h#L66) |
| BIGINT-7 | supported / static | A value gives back its sign, its magnitude as bytes, its decimal text, and its value as a 64-bit integer when it fits | [bigint.h:41][S0126] |
| BIGINT-8 | supported / static | The magnitude bytes are least significant first, with no leading zero bytes, and empty for zero | [magnitude.h:52][S0129] |
| BIGINT-9 | supported / static | Two values compare exactly, with a total order | [value.h:207](../gyldan-bigint/include/gyldan/bigint/detail/value.h#L207) |
| BIGINT-10 | supported / static | A value compares with a double exactly, with no rounding of either | [binary_float.h:77](../gyldan-bigint/include/gyldan/bigint/detail/binary_float.h#L77) |
| BIGINT-11 | supported / static | The only arithmetic is negation | [bigint.h:115](../gyldan-bigint/include/gyldan/bigint/bigint.h#L115) |
| BIGINT-12 | supported / static | The decimal text a value gives back has one form: a leading `-` when negative and no other sign, no leading zeros, and `0` for zero | [decimal.h:104](../gyldan-bigint/include/gyldan/bigint/detail/decimal.h#L104) |
| BIGINT-13 | supported / static | A value also gives its magnitude most significant byte first, with no leading zero bytes and empty for zero, and is made from a sign and a magnitude in that order | [magnitude.h:52][S0129] |
| BIGINT-TESTS-1 | supported / static | Text out and in, for values around every power of two up to several | [decimal_test.cpp:47](../gyldan-bigint/tests/decimal_test.cpp#L47) |
| BIGINT-TESTS-2 | supported / static | Text that is read: a leading `+`, a leading `-`, leading zero digits and | [decimal_test.cpp:70](../gyldan-bigint/tests/decimal_test.cpp#L70) |
| BIGINT-TESTS-3 | supported / static | One form per value: zero made each way, and magnitudes given with leading | [construction_test.cpp:66](../gyldan-bigint/tests/construction_test.cpp#L66) |
| BIGINT-TESTS-4 | supported / static | The 64-bit limits: the smallest and largest signed 64-bit integers out and | [construction_test.cpp:89](../gyldan-bigint/tests/construction_test.cpp#L89) |
| BIGINT-TESTS-5 | supported / static | Magnitude bytes out and in, for values on either side of a byte boundary | [magnitude_test.cpp:52](../gyldan-bigint/tests/magnitude_test.cpp#L52) |
| BIGINT-TESTS-6 | supported / static | A value made from a double far beyond 64 bits, and from negative zero. | [double_test.cpp:37](../gyldan-bigint/tests/double_test.cpp#L37) |
| BIGINT-TESTS-7 | supported / static | Order against a slow reference comparison, for random values of mixed size | [order_test.cpp:44](../gyldan-bigint/tests/order_test.cpp#L44) |
| BIGINT-TESTS-8 | supported / static | Comparison with doubles at the edges: the largest exact integers a double | [double_test.cpp:103](../gyldan-bigint/tests/double_test.cpp#L103) |
| BIGINT-TESTS-9 | supported / static | Every refusal of BIGINT-5 and BIGINT-6. | [decimal_test.cpp:112](../gyldan-bigint/tests/decimal_test.cpp#L112) |
| BIGINT-DESIGN-lifecycle-failure | supported / static | Independent ownership, canonical moved-from zero, strong assignment and equal-allocator contract | [value.h:38](../gyldan-bigint/include/gyldan/bigint/detail/value.h#L38) |
| BIGINT-DESIGN-source-checks | partial / static | Syntax-aware all-source checks enforce braced control flow | [check_source_rules.cmake:18][S0123] |

</details>

### gyldan-key-encoding

Snapshot: [c47ececec62f](https://github.com/owebeeone/gyldan-key-encoding/commit/c47ececec62fbc5f6020056ae26af4bffc3acd93). 28 defined prefixed IDs; 21 additional/local clauses.

Target main, alpha. All 27 current numbered requirements have substantive implementation evidence; KEY-27 and 3 index decisions remain explicitly deferred. Detailed comparator exists and has allocation-free/static/test support, with one concrete integer-length-transition acceptance-test gap. No new missing primitive codec behavior was confirmed.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-key-encoding/dev-docs/DESIGN.md#L1); [README.md:1](../gyldan-key-encoding/README.md#L1); [VALIDATION.md:1](../gyldan-key-encoding/dev-docs/VALIDATION.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| KEY-27, KEY-DEFER-numeric-order, KEY-DEFER-null-placement, KEY-DEFER-owner-selection | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Null-reference representation and future index numeric ordering/null placement/owner selection remain explicit later choices. First-build tags, separate integer/float kinds, tuples and bounds already exist.<br>**Impact:** A reference without a target has no selected dedicated index-key form; choosing index schemes is future work. Current primitive codec scope remains usable.<br>**Next:** Resolve these together when index representation is authorized; preserve caller key-list order and integer/float distinction Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:104][S0001]; [REQUIREMENTS.md:307](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#L307); [VALIDATION.md:69][S0149] |
| KEY-TESTS-13 | partial; qualification-gap; no additional alpha gate asserted; confidence high | Required detailed-comparison integer-length-boundary coverage is not in the inspected tests: the 254/255 transition loop only decodes and invokes raw compare; randomized compare_parts uses magnitudes below 35 bytes.<br>**Impact:** Specific acceptance coverage is missing, although Format::scan/compare_parts implementation supports extended integer lengths statically; no incorrect result is demonstrated.<br>**Next:** Add explicit compare_parts matched-count/stopping-part/order cases around short/extended lengths in both signs and directions Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:285](../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#L285); [codec_test.cpp:204][S0151]; [codec_test.cpp:402](../gyldan-key-encoding/tests/codec_test.cpp#L402); [codec_test.cpp:480][S0153] |

Validation limits:

- Read-only static source/test-body audit; no build, suite, allocation probe or platform execution run.
- VALIDATION:15-47 reports 16 November seven-platform Debug/Release (17 entries each, 238 top-level executions) and Clang18 ASan/UBSan for snapshot digest 56bd5fde3466dae528be29d30e4bce376d7ccb46a9404306340502b2b0db7459. That digest is not the Git head; current checkout correspondence was not independently reproduced. Use as reported historical evidence only.
- Reported Mac x86 result uses Rosetta; native Intel hosted workflow was not run during that task.
- Optional boundary caches/byte-region diagnostics are intentionally absent; direct comparison does not need them.
- Engine-owned key bridge source/test was inspected as reference only; no engine edits or runtime integration verification performed.

<details>
<summary>Complete coverage ledger: 49 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| KEY-1 | supported / static | It depends on nothing but the C++ standard library | [CMakeLists.txt:14](../gyldan-key-encoding/CMakeLists.txt#L14) |
| KEY-2 | supported / static | It takes an integer of any size as a sign and magnitude bytes, so that it does not depend on any big-integer library | [format.h:70][S0155] |
| KEY-3 | supported / static | The order is defined by this document and by test vectors kept in this repository | [compare.h:10][S0156] |
| KEY-10 | supported / static | Two encoded keys are compared as unsigned bytes, with a shorter key that is a prefix of a longer one coming first | [compare.h:10][S0156] |
| KEY-11 | supported / static | For two values of one kind, byte order equals the order of the values | [compare.h:10][S0156] |
| KEY-12 | supported / static | Values of different kinds are different keys, and order by kind in a fixed order of kinds | [compare.h:10][S0156] |
| KEY-13 | supported / static | An integer has one form whatever its size, so the same number given as a 64-bit integer or as a magnitude is the same key | [format.h:70][S0155] |
| KEY-14 | supported / static | Negative zero and zero are the same float key | [format.h:92][S0157] |
| KEY-15 | supported / static | Text orders by its bytes | [format.h:92][S0157] |
| KEY-16 | supported / static | Writing an integer from a sign and a magnitude gives the one form of the number, whatever zero bytes the magnitude carries at its most significant end | [format.h:70][S0155] |
| KEY-17 | supported / static | Detailed comparison returns the same less/equal/greater ordering as KEY-10 and the position of the tuple part that caused comparison to stop | [compare.h:24][S0158] |
| KEY-18 | supported / static | Detailed comparison works directly from canonical tuple bytes, without requiring separately stored boundary metadata | [compare.h:24][S0158] |
| KEY-19 | supported / static | Detailed comparison performs no allocations or construction of decoded values | [compare.h:24][S0158] |
| KEY-20 | supported / static | An encoded key is a sequence of parts | [writer.h:9][S0159] |
| KEY-21 | supported / static | A tuple of several parts is a first-class form: it is written by this repository and read back part by part by this repository | [writer.h:9][S0159] |
| KEY-22 | supported / static | The parts are: no value, a boolean, an integer, a float, text, an explicit null, a UUID, and a fixed-width unsigned number | [writer.h:9][S0159] |
| KEY-23 | supported / static | Every value the database can store has a part, including a reference | [writer.h:25](../gyldan-key-encoding/include/gyldan/key_encoding/writer.h#L25) |
| KEY-24 | supported / static | A part can be marked descending | [writer.h:96][S0161] |
| KEY-25 | supported / static | A part that is read back says its kind, its direction and its value | [writer.h:9][S0159] |
| KEY-26 | supported / static | An integer that is read back is given as its sign and magnitude, in the one form of a number: no zero byte at the most significant end, and an empty magnitude for zero | [reader.h:88](../gyldan-key-encoding/include/gyldan/key_encoding/reader.h#L88) |
| KEY-27 | deferred / static | *Later.* A reference with no target is a value of its own | [VALIDATION.md:69][S0149] |
| KEY-28 | supported / static | Every key the database accepts has a part | [format.h:210](../gyldan-key-encoding/include/gyldan/key_encoding/detail/format.h#L210) |
| KEY-30 | supported / static | An index holds many entries for one indexed value, one for each owner of that value | [bounds.h:10][S0164] |
| KEY-31 | supported / static | For a given leading tuple, it supplies the two bounds of every key that starts with it: the lowest such key, and the first key after all of them | [bounds.h:10][S0164] |
| KEY-32 | supported / static | A bound can be made from an incomplete tuple and from one whose last part is a range end, inclusive or exclusive | [bounds.h:10][S0164] |
| KEY-40 | supported / static | Reading bytes that are not a key in its one form is refused, with a named reason | [format.h:101][S0165] |
| KEY-41 | supported / static | A length that says more bytes follow than there are is refused as cut short whatever its size, with no overflow and before any memory is taken for it | [format.h:101][S0165] |
| KEY-42 | supported / static | Writing a value that has no key, which is NaN, is refused with an error of this repository and a named reason of its own | [format.h:92][S0157] |
| KEY-TESTS-1 | supported / static | **Test vectors.** A plain data file of tuples and their expected bytes, in | [codec_test.cpp:120](../gyldan-key-encoding/tests/codec_test.cpp#L120) |
| KEY-TESTS-2 | supported / static | Order: for random pairs of tuples, byte order equals the order of the | [codec_test.cpp:480][S0153] |
| KEY-TESTS-3 | supported / static | Round trip: every tuple reads back as its parts, each with its kind, its | [codec_test.cpp:140](../gyldan-key-encoding/tests/codec_test.cpp#L140) |
| KEY-TESTS-4 | supported / static | Edges: integers around every length boundary; the largest and smallest | [codec_test.cpp:204][S0151] |
| KEY-TESTS-5 | supported / static | One number, one form: the same number written as a 64-bit integer and as a | [codec_test.cpp:160][S0168] |
| KEY-TESTS-6 | supported / static | Keys of different kinds (KEY-28): no value, the integer 1, the float 1.0, | [keys.tsv:1](../gyldan-key-encoding/tests/data/keys.tsv#L1) |
| KEY-TESTS-7 | supported / static | Integers read back: the smallest and largest 64-bit integers given as | [codec_test.cpp:160][S0168] |
| KEY-TESTS-8 | supported / static | Bounds: every key that starts with a leading tuple lies between its two | [codec_test.cpp:581](../gyldan-key-encoding/tests/codec_test.cpp#L581) |
| KEY-TESTS-9 | supported / static | Descending parts, alone and between ascending ones. | [codec_test.cpp:480][S0153] |
| KEY-TESTS-10 | supported / static | Every fault of KEY-40, one case for each thing it lists, checked by its | [codec_test.cpp:534](../gyldan-key-encoding/tests/codec_test.cpp#L534) |
| KEY-TESTS-11 | supported / static | A length close to the largest 64-bit number refused as cut short, with no | [codec_test.cpp:732](../gyldan-key-encoding/tests/codec_test.cpp#L732) |
| KEY-TESTS-12 | supported / static | Writing NaN refused with its own reason (KEY-42). | [codec_test.cpp:259](../gyldan-key-encoding/tests/codec_test.cpp#L259) |
| KEY-TESTS-13 | partial / static | Detailed comparison: independently verify the ordering, count of complete | [codec_test.cpp:274](../gyldan-key-encoding/tests/codec_test.cpp#L274) |
| KEY-TESTS-14 | supported / static | Direct field-aware comparison requires no boundary index and agrees with raw | [compare.h:24][S0158] |
| KEY-TESTS-15 | supported / static | If boundary metadata is implemented, writer-produced/reconstructed indexes agree; | [VALIDATION.md:61](../gyldan-key-encoding/dev-docs/VALIDATION.md#L61) |
| KEY-TESTS-16 | supported / static | Failed writer appends leave both the preceding tuple and any boundary index | [codec_test.cpp:696](../gyldan-key-encoding/tests/codec_test.cpp#L696) |
| KEY-DESIGN-ownership-failure | supported / static | Borrowed input/output lifetimes, owned decoded values and failure-atomic writer/reader | [writer.h:96][S0161] |
| KEY-DESIGN-source-checks | supported / static | Project source checks inspect all library and test sources for braced bodies and conditionals | [check_source_rules.py:7](../gyldan-key-encoding/tools/check_source_rules.py#L7) |
| KEY-DEFER-numeric-order | deferred / static | Revisit integer/float mixed numerical index ordering | [REQUIREMENTS.md:328][S0002] |
| KEY-DEFER-null-placement | deferred / static | Revisit no-value and explicit-null placement | [REQUIREMENTS.md:338][S0003] |
| KEY-DEFER-owner-selection | deferred / static | Choose UUID versus dense-number index-owner part with null-reference representation | [REQUIREMENTS.md:340][S0004] |

</details>

### gyldan-store

Snapshot: [80d1cb119a41](https://github.com/owebeeone/gyldan-store/commit/80d1cb119a415c500fd8588a3f590fe55c09c815). 38 defined prefixed IDs; 11 additional/local clauses.

Core provider/type/reference/copy/lease machinery is supported by source and meaningful local tests. Full acceptance is limited by portable conformance omissions and specific required name-test gaps; generic named roots remain explicitly deferred. Target current main, alpha; no implementation changes authorized or made.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-store/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-store/dev-docs/API.md#L1); [DESIGN.md:1](../gyldan-store/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| STORE-31, STORE-43 | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Consumer-wide deterministic calls and every-structure two-world instantiation cannot be established from Store alone.<br>**Impact:** Provider conformance is not proof that every consumer meets its obligations.<br>**Next:** Use parent structure-repository audit results to close these obligations; do not add provider features. | [REQUIREMENTS.md:237](../gyldan-store/dev-docs/REQUIREMENTS.md#L237); [REQUIREMENTS.md:274](../gyldan-store/dev-docs/REQUIREMENTS.md#L274) |
| STORE-44, STORE-tests-required-reusable | partial; qualification-gap; limits alpha completion claim; confidence high | Reusable suites have5 allocation and3 copying cases. They omit required portable checked stale/holder/future-fixed behavior and use generic null EXPECT_THROW; relevant local tests cannot be rerun by another world via these patterns.<br>**Impact:** Downstream conformance can pass while important required failure behavior is unexercised.<br>**Next:** Expand exported patterns within capability/checking constraints and assert named faults; retain provider-specific controls locally. | [REQUIREMENTS.md:303](../gyldan-store/dev-docs/REQUIREMENTS.md#L303); [allocation_conformance.h:120](../gyldan-store/include/gyldan/store/testing/allocation_conformance.h#L120); [copying_conformance.h:84](../gyldan-store/include/gyldan/store/testing/copying_conformance.h#L84); [store_test.cpp:338](../gyldan-store/tests/store_test.cpp#L338) |
| STORE-tests-required-object-types | partial; qualification-gap; limits alpha completion claim; confidence high | Required1/8-byte acceptance, length-distinct identity and constant-invalid compilation tests are not present in inspected Store test/consumer sources.<br>**Impact:** Domain code is supported, but explicit acceptance evidence is incomplete.<br>**Next:** Add focused valid boundary assertions and negative compilation fixtures; no object-name redesign needed. | [store_test.cpp:321][S0187]; [REQUIREMENTS.md:333](../gyldan-store/dev-docs/REQUIREMENTS.md#L333) |
| STORE-deferred-named-roots | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Generic named roots deliberately omitted.<br>**Impact:** Engine continues to use Generations root slots.<br>**Next:** Retain current owner boundary; schedule only if a generic engine/store contract needs it. | [REQUIREMENTS.md:382](../gyldan-store/dev-docs/REQUIREMENTS.md#L382) |
| STORE-validation-current-matrix | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Existing Store full matrix is historical; current Mac Release integration results are not a full standalone Store suite.<br>**Impact:** No current universal/compiler/configuration certification can be claimed.<br>**Next:** When qualification is requested, match exact source/dependency manifest to full standalone Debug/Release suites; audit itself runs no tests. | [VALIDATION.md:8][S0190] |
| STORE-docs-historical-status | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Older unimplemented Radix and pending contract-integration remarks remain adjacent to live API links.<br>**Impact:** Readers can mistake stale checkpoints for current gaps.<br>**Next:** Label historical checkpoint scope and link current consumer/integration evidence. | [VALIDATION.md:46][S0191]; [DESIGN.md:531](../gyldan-store/dev-docs/DESIGN.md#L531) |

Validation limits:

- Static/read-only audit; no tests/builds performed.
- All files captured in earlier SOURCE_BEFORE.json match current27-member source files; that Release249-native/83-Python result exercises Generations/ObjectTable consumers and source/consumer checks, not Store standalone tests.
- Historical Store54-check Debug/Release seven-platform/sanitizer report has explicit older source manifests. Current exact all-platform coverage not inferred.
- Store validates semantics under documented serialized writer, live facade, callback no-escape and prepared-token preconditions; arbitrary raw C++ alias misuse is not a promised detected operation.

<details>
<summary>Complete coverage ledger: 49 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| STORE-1 | supported / static | Provider-associated opaque storage vocabulary | [concepts.h:7][S0193] |
| STORE-2 | supported / static | Provider-associated opaque storage vocabulary | [concepts.h:7][S0193] |
| STORE-3 | supported / static | Distinct zero-null stored/runtime references and recursive StoreObject types | [reference.h:42][S0194] |
| STORE-4 | supported / static | Distinct zero-null stored/runtime references and recursive StoreObject types | [reference.h:42][S0194] |
| STORE-5 | supported / static | Distinct zero-null stored/runtime references and recursive StoreObject types | [reference.h:42][S0194] |
| STORE-9 | supported / static | Identity-preserving type change with checked type and extent diagnostics | [plain_store.h:453][S0195] |
| STORE-18 | supported / static | Eight-byte injective nonzero-byte object names with named refusals | [types.h:54](../gyldan-store/include/gyldan/store/types.h#L54) |
| STORE-19 | supported / static | Identity-preserving type change with checked type and extent diagnostics | [plain_store.h:453][S0195] |
| STORE-6 | supported / static | Reference access and stored extraction require an explicit transaction | [reference.h:75](../gyldan-store/include/gyldan/store/reference.h#L75) |
| STORE-7 | supported / static | Transaction numbers and per-version creating ownership | [plain_store.h:78][S0198] |
| STORE-8 | supported / static | Transaction numbers and per-version creating ownership | [plain_store.h:78][S0198] |
| STORE-10 | supported / static | Snapshot-selected direct reads retain published versions | [plain_store.h:468][S0199] |
| STORE-11 | supported / static | Snapshot-selected direct reads retain published versions | [plain_store.h:468][S0199] |
| STORE-12 | supported / static | Bounded allocation-free immutable snapshot reads | [plain_store.h:493][S0200] |
| STORE-13 | supported / static | Bounded allocation-free immutable snapshot reads | [plain_store.h:493][S0200] |
| STORE-14 | supported / static | Distinct copied-null/absent and checked future-fixed refusals | [plain_store.h:468][S0199] |
| STORE-15 | supported / static | Snapshot-selected direct reads retain published versions | [plain_store.h:468][S0199] |
| STORE-20 | supported / static | Open writer and one first copy per object per transaction | [plain_store.h:514][S0201] |
| STORE-21 | supported / static | Open writer and one first copy per object per transaction | [plain_store.h:514][S0201] |
| STORE-22 | supported / static | Owned-holder assignment and checked stale mutable tokens | [plain_store.h:747][S0202] |
| STORE-23 | supported / static | Owned-holder assignment and checked stale mutable tokens | [plain_store.h:747][S0202] |
| STORE-24 | supported / static | Zero-fill/construct/initialize before exposing identity; preparation reentrancy refused | [plain_store.h:561](../gyldan-store/include/gyldan/store/plain_store.h#L561) |
| STORE-25 | supported / static | Removal changes current binding while retaining earlier versions | [plain_store.h:621](../gyldan-store/include/gyldan/store/plain_store.h#L621) |
| STORE-26 | supported / static | Fixed creator ownership and abandonment isolation | [plain_store.h:417][S0205] |
| STORE-27 | supported / static | Fixed creator ownership and abandonment isolation | [plain_store.h:417][S0205] |
| STORE-28 | supported / static | Lawful exact fixed-object copying including stored fields and padding | [plain_store.h:602](../gyldan-store/include/gyldan/store/plain_store.h#L602) |
| STORE-29 | supported / static | Uniform named allocation refusals and failure placement atomicity | [plain_store.h:649](../gyldan-store/include/gyldan/store/plain_store.h#L649) |
| STORE-16 | supported / static | Central held-value acceptance and runtime/stored conversion | [reference.h:345][S0208] |
| STORE-17 | supported / static | Central held-value acceptance and runtime/stored conversion | [reference.h:345][S0208] |
| STORE-30 | supported / static | Deterministic logical layout and bytes | [plain_store.h:685](../gyldan-store/include/gyldan/store/plain_store.h#L685) |
| STORE-31 | unverified / static | Consumer algorithms make deterministic storage call sequences | [plain_store.h:353][S0210] |
| STORE-32 | supported / static | Compile-time checked/unchecked binding choice | [plain_store.h:134][S0211] |
| STORE-33 | supported / static | Canonical eight-byte stored words and fixed-order values | [reference.h:135](../gyldan-store/include/gyldan/store/reference.h#L135) |
| STORE-40 | supported / static | Retained-memory PlainStore and instrumented checked TestStore | [plain_store.h:134][S0211] |
| STORE-41 | supported / static | Retained-memory PlainStore and instrumented checked TestStore | [plain_store.h:134][S0211] |
| STORE-42 | supported / static | No file, lock or generations production dependency | [plain_store.h:1](../gyldan-store/include/gyldan/store/plain_store.h#L1) |
| STORE-43 | unverified / static | Each structure runs on both supplied Store worlds | [concepts.h:49](../gyldan-store/include/gyldan/store/concepts.h#L49) |
| STORE-44 | partial / static | Externally instantiable world/conformance suite with required behavior coverage | [concepts.h:25](../gyldan-store/include/gyldan/store/concepts.h#L25) |
| STORE-API-lifecycle | supported / static | Move-only writer lifecycle, named closed/moved refusal and RAII abandonment | [plain_store.h:214](../gyldan-store/include/gyldan/store/plain_store.h#L214) |
| STORE-API-leases-prepared | supported / static | Provider-neutral checked leases, no escaping mutable aliases and noexcept prepared install | [reference.h:177](../gyldan-store/include/gyldan/store/reference.h#L177) |
| STORE-API-nested-field | supported / static | Nested FieldSlot member/array indexing retains validated authority | [reference.h:309](../gyldan-store/include/gyldan/store/reference.h#L309) |
| STORE-API-layout | supported / static | Lawful construct/clone hooks and exact-byte reference-bearing copies | [layout.h:47](../gyldan-store/include/gyldan/store/layout.h#L47) |
| STORE-API-shared-binding | supported / static | Independent shared-ownership allocation-only test provider | [shared_store.h:162](../gyldan-store/include/gyldan/store/testing/shared_store.h#L162) |
| STORE-tests-required-reusable | partial / static | Required reusable conformance covers checked6–29 behaviors | [allocation_conformance.h:18](../gyldan-store/include/gyldan/store/testing/allocation_conformance.h#L18) |
| STORE-tests-required-object-types | partial / static | Required name boundary and constant-invalid compilation cases | [store_test.cpp:321][S0187] |
| STORE-deferred-named-roots | deferred / static | Generic named-root capability and placement decision | [REQUIREMENTS.md:377][S0005] |
| STORE-validation-current-matrix | unverified / static | Current standalone provider Debug/Release/platform qualification | [VALIDATION.md:8][S0190] |
| STORE-docs-historical-status | superseded / static | Historical radix/unimplemented and pending-interface evidence statements | [VALIDATION.md:46][S0191] |
| STORE-API-bytes-diagnostics | supported / static | Logical byte extents and detached bounded deterministic administration | [plain_store.h:353][S0210] |

</details>

### gyldan-generations

Snapshot: [489264758ca2](https://github.com/owebeeone/gyldan-generations/commit/489264758ca22d4102820d03fdb914459a87f6ab). 84 defined prefixed IDs; 14 additional/local clauses.

Position-independent storage, deterministic allocator, immutable snapshots, retryable publication and checkpoint APIs are substantially supported. Confirmed Store moved/closed-number contract mismatch, deliberate missing logical heap sealing, and incomplete reusable/full named-fault/provider test acceptance prevent blanket full-GEN fulfillment. Later mapped integration supersedes several historical pending statements. Target main, alpha; no production edits.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-generations/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-generations/dev-docs/API.md#L1); [CHECKPOINT_API.md:1](../gyldan-generations/dev-docs/CHECKPOINT_API.md#L1); [DESIGN.md:1](../gyldan-generations/dev-docs/DESIGN.md#L1); [IMPLEMENTATION_PLAN.md:1](../gyldan-generations/dev-docs/IMPLEMENTATION_PLAN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| GEN-21, GEN-81, GEN-91, GEN-92, GEN-93, GEN-94, GEN-96, GEN-100 | partial; deferred-feature; limits alpha completion claim; confidence high | HeapSegments reports every view unsealed/full capacity and advertises sealing_supported=false. It has no retained seal generation/exact sealed-end state or completion hook; generic writer does prepare and dispatch for capable providers.<br>**Impact:** GEN-81 and heap portions of sealing/known-bound/named-sealed-refusal requirements are not fully delivered. Mapped support does not close the explicit heap requirement.<br>**Next:** Implement and qualify OS-free logical heap sealing/generation/exact extents with named refusal, or obtain an explicit requirements scope amendment. Durable heap files are not required. | [heap_segments.h:109][S0227]; [heap_segments.h:175](../gyldan-generations/include/gyldan/generations/heap_segments.h#L175); [generation_test.cpp:592](../gyldan-generations/tests/generation_test.cpp#L592); [API.md:131](../gyldan-generations/dev-docs/API.md#L131); [IMPLEMENTATION_PLAN.md:154](../gyldan-generations/dev-docs/IMPLEMENTATION_PLAN.md#L154) |
| GEN-4, GEN-API-store-moved-closed-number | partial; defect; limits alpha completion claim; confidence high | Default transaction move empties Commit::data_; checked_generation unconditionally dereferences it. Store contract promises moved/closed not_open; live closed Generations writer instead raises InvalidUse(commit_not_open). This is an existing lifecycle gap: the prior number() path also called context()->require_open() on the empty moved-from Commit; the optimization did not introduce it.<br>**Impact:** Calling number() on a moved-from Store transaction cannot safely deliver promised named error; provider conformance does not currently catch this.<br>**Next:** Target main/alpha: add explicit moved-owner/lifecycle guard at Store facade with agreed Store fault translation and focused moved-from/closed tests; preserve low-level Generations error contract. | [gyldan-store/API.md:65](../gyldan-store/dev-docs/API.md#L65); [store.h:78][S0233]; [writer.h:98](../gyldan-generations/include/gyldan/generations/writer.h#L98); [writer.h:124](../gyldan-generations/include/gyldan/generations/writer.h#L124); [generation_test.cpp:655](../gyldan-generations/tests/generation_test.cpp#L655) |
| GEN-82 | partial; qualification-gap; limits alpha completion claim; confidence high | Mapped instantiates exported4-provider/3-generation/5-allocation cases, while local atomics/fault/writer/checkpoint tests are separately heap-specific. Requirement says every test reruns on segment files.<br>**Impact:** Partial reusable provider coverage is not complete literal test parity.<br>**Next:** Create a behavior-level parity matrix and export remaining provider-neutral checks or explicitly amend acceptance wording; do not require impossible heap-only diagnostics on native providers. | [REQUIREMENTS.md:531](../gyldan-generations/dev-docs/REQUIREMENTS.md#L531); [gyldan-mapped/mapped_test.cpp:867][S0238]; [CMakeLists.txt:1](../gyldan-generations/tests/CMakeLists.txt#L1) |
| GEN-tests-required-fault-matrix | partial; qualification-gap; limits alpha completion claim; confidence high | Required every-reason assertions and forced-new-base/absent fake-space scenario are not covered by inspected local/exported test bodies. Existing remap test may remap at same address and cold provider autoattaches.<br>**Impact:** The broad pointer/failure acceptance claim remains stronger than demonstrated tests.<br>**Next:** Add missing named-fault and controlled relocation/absent fixtures, grouping provider-owned cases with Mapped. | [REQUIREMENTS.md:876](../gyldan-generations/dev-docs/REQUIREMENTS.md#L876); [generation_test.cpp:552](../gyldan-generations/tests/generation_test.cpp#L552); [gyldan-mapped/mapped_test.cpp:635][S0242] |
| GEN-tests-required-admission-world | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Generations fault space is a blanket view failure; native cold-I/O runtime-pointer coverage is present, but all stored/fixed/wrapper checked+unchecked mapped-but-unverified checksum transitions are not established here.<br>**Impact:** Full GEN-22/29 acceptance cannot be inferred from a generic exception propagation test.<br>**Next:** Reconcile with Mapped reviewer current body-level matrix; request only missing fixtures, preserving provider admission/error policy. | [REQUIREMENTS.md:964](../gyldan-generations/dev-docs/REQUIREMENTS.md#L964); [generation_test.cpp:247][S0244]; [gyldan-mapped/failure_test.cpp:288][S0245] |
| GEN-deferred-larger-segments | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Larger/varying-capacity segment allocation remains explicitly deferred.<br>**Impact:** Optional future capability; current fixed-capacity retained-storage/single-native-runtime route remains supported.<br>**Next:** Retain explicit deferred scope; design only when separately requested. | [REQUIREMENTS.md:1002][S0006] |
| GEN-deferred-tail-trimming | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Physical unused-tail truncation remains explicitly deferred.<br>**Impact:** Optional future capability; current fixed-capacity retained-storage/single-native-runtime route remains supported.<br>**Next:** Retain explicit deferred scope; design only when separately requested. | [REQUIREMENTS.md:1002][S0006] |
| GEN-deferred-cross-runtime-registry | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Registry ABI between independently loaded native runtimes is outside first package.<br>**Impact:** Optional future capability; current fixed-capacity retained-storage/single-native-runtime route remains supported.<br>**Next:** Retain explicit deferred scope; design only when separately requested. | [REQUIREMENTS.md:1038][S0007] |
| GEN-open-lower-tier-data | unverified; contract-gap; no additional alpha gate asserted; confidence high | Where/how to standardize lower-tier coordinates and whether all pointers must point backward are still open decisions.<br>**Impact:** Callers use opaque roots/plain metadata; no standard lower-tier codec can be assumed.<br>**Next:** Settle at an application/engine integration boundary if a common codec is needed; do not silently add cross-tier pointers. | [REQUIREMENTS.md:1011](../gyldan-generations/dev-docs/REQUIREMENTS.md#L1011) |
| GEN-docs-historical-mapped-pending | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Design opening/old heap VALIDATION and stale writer comment retain pending mapped/seal dispatch wording, while MAPPED_INTEGRATION and callbacks already describe implemented provider integration. Checkpoint factory validation warning predates present test.<br>**Impact:** Can cause false missing-bridge/mapped claims; heap seal gap must still be retained.<br>**Next:** Consolidate current delivery/remaining-scope index while retaining dated historical manifests. | [DESIGN.md:5][S0247]; [MAPPED_INTEGRATION.md:25](../gyldan-generations/dev-docs/MAPPED_INTEGRATION.md#L25); [writer.h:276](../gyldan-generations/include/gyldan/generations/writer.h#L276); [CHECKPOINT_API.md:96](../gyldan-generations/dev-docs/CHECKPOINT_API.md#L96) |
| GEN-validation-current-platforms | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Current matching-source recorded run is Mac Release. Historical103-check checkpoint matrix predates current owner-accessor change and dependencies; no current Debug/full native-provider certification established.<br>**Impact:** Green current Release regression is useful but not full multi-platform requirements acceptance.<br>**Next:** When requested, run exact-snapshot qualification by required configurations/providers; do not rerun as part of this read-only audit. | [CHECKPOINT_API.md:85](../gyldan-generations/dev-docs/CHECKPOINT_API.md#L85) |
| GEN-native-typed-lifetime-gate | unverified; qualification-gap; no additional alpha gate asserted; confidence medium | Generations written lifetime argument is expressly heap-only; its design assigns typed persisted-byte ownership proof here, with Mapped supplying fixtures. Complete current proof/byte-preserving fresh-process read-only evidence must be reconciled with the Mapped audit.<br>**Impact:** No claim that arbitrary persisted noncopyable typed payload access is certified solely by heap tests or current Python reopen success.<br>**Next:** Cross-reference the current Mapped binding lifetime mechanism, supported type domain and fresh-process/read-only exact-byte fixture; only add missing evidence after that review. | [DESIGN.md:158][S0252]; [HEAP_LIFETIME_ARGUMENT.md:44](../gyldan-generations/dev-docs/HEAP_LIFETIME_ARGUMENT.md#L44) |

Validation limits:

- Static/read-only audit; no tests/builds run.
- Current snapshot Gen HEAD489264758ca22d4102820d03fdb914459a87f6ab has exactly the file hashes captured before/after earlier implemented-checkout validation, including checked_generation and lifecycle regression. All27member captured source files match; root bookkeeping commit differs.
- Recorded current-source Mac Release249/249 combined native checks include Generations both-default-policy tests, headers/consumers and ObjectTable integration. Installed SharedPy83passed/3skipped is downstream composition evidence, not every GEN assertion. Source artifact: /Volumes/projects/limbo/gyld-n-wz/scratch/perf-implementation-20261119/validation/SOURCE_BEFORE.json and REPORT.md.
- Old75/87/93/103 checks in reports are dated snapshot evidence, not additional current checks or current full Debug/Release matrix. No Windows/Pi/sanitizer requalification performed in audit.
- Mapped tests inspected only as reference evidence for remapping/cold I/O/exported suite registrations; full native filesystem/recovery findings belong to parent Mapped audit.
- One independently committed tier per Space is the selected API. It enforces cross-tier exclusion by cross-context rejection; no generic multi-tier-in-one-space support is inferred from unused tier_violation enum.
- No performance thresholds are specified; remaining lookup/copy/checksum costs are optimization topics, not requirements failures.

<details>
<summary>Complete coverage ledger: 98 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| GEN-1 | supported / static | Header-only provider-generic storage independent of files/model | [segment_space.h:108][S0254] |
| GEN-2 | supported / static | Header-only provider-generic storage independent of files/model | [segment_space.h:108][S0254] |
| GEN-3 | supported / static | Header-only provider-generic storage independent of files/model | [segment_space.h:108][S0254] |
| GEN-4 | partial / static | AllocationStore facade with transaction-selected checked access | [store.h:306][S0255] |
| GEN-10 | supported / static | Canonical nontransactional stored coordinates and runtime space identity | [segment_pointer.h:36][S0256] |
| GEN-11 | supported / static | Canonical nontransactional stored coordinates and runtime space identity | [segment_pointer.h:36][S0256] |
| GEN-12 | supported / static | Canonical nontransactional stored coordinates and runtime space identity | [segment_pointer.h:36][S0256] |
| GEN-13 | supported / static | Provider-owned bounded source-address registration | [heap_segments.h:140][S0257] |
| GEN-14 | supported / static | Lock-free canonical atomic stored pointer updates | [segment_pointer.h:249](../gyldan-generations/include/gyldan/generations/segment_pointer.h#L249) |
| GEN-15 | supported / static | Canonical nontransactional stored coordinates and runtime space identity | [segment_pointer.h:36][S0256] |
| GEN-16 | supported / static | Canonical nontransactional stored coordinates and runtime space identity | [segment_pointer.h:36][S0256] |
| GEN-17 | supported / static | AllocationStore facade with transaction-selected checked access | [store.h:306][S0255] |
| GEN-18 | supported / static | Provider-owned bounded source-address registration | [heap_segments.h:140][S0257] |
| GEN-19 | supported / static | Coordinate/foreign-address/null named pointer refusals | [segment_pointer.h:53][S0259] |
| GEN-110 | supported / static | Address-independent hash/order and compatible implicit target/policy conversion | [segment_pointer.h:76][S0260] |
| GEN-111 | supported / static | Address-independent hash/order and compatible implicit target/policy conversion | [segment_pointer.h:76][S0260] |
| GEN-20 | supported / static | Checked pointer validation and preflight atomic refusal | [segment_pointer.h:148][S0261] |
| GEN-21 | partial / static | Checked pointer validation and preflight atomic refusal | [segment_pointer.h:148][S0261] |
| GEN-22 | supported / static | Admitted bounded follow with original provider failure propagation | [segment_pointer.h:101][S0262] |
| GEN-23 | supported / static | Admitted bounded follow with original provider failure propagation | [segment_pointer.h:101][S0262] |
| GEN-24 | supported / static | Checked pointer validation and preflight atomic refusal | [segment_pointer.h:148][S0261] |
| GEN-25 | supported / static | Coordinate/foreign-address/null named pointer refusals | [segment_pointer.h:53][S0259] |
| GEN-26 | supported / static | Checked pointer validation and preflight atomic refusal | [segment_pointer.h:148][S0261] |
| GEN-27 | supported / static | Coordinate/foreign-address/null named pointer refusals | [segment_pointer.h:53][S0259] |
| GEN-28 | supported / static | Runtime coordinates survive provider detach/reattach | [segment_pointer.h:101][S0262] |
| GEN-29 | supported / static | Admitted bounded follow with original provider failure propagation | [segment_pointer.h:101][S0262] |
| GEN-30 | supported / static | Deterministic upward zeroed aligned allocation above published floor | [allocation.h:68][S0263] |
| GEN-31 | supported / static | Deterministic upward zeroed aligned allocation above published floor | [allocation.h:68][S0263] |
| GEN-32 | supported / static | Deterministic upward zeroed aligned allocation above published floor | [allocation.h:68][S0263] |
| GEN-33 | supported / static | Deterministic upward zeroed aligned allocation above published floor | [allocation.h:68][S0263] |
| GEN-34 | supported / static | Restore used ends and reuse retained fixed-capacity storage on rewind/abort | [allocation.h:146][S0264] |
| GEN-35 | supported / static | Restore used ends and reuse retained fixed-capacity storage on rewind/abort | [allocation.h:146][S0264] |
| GEN-36 | supported / static | Restore used ends and reuse retained fixed-capacity storage on rewind/abort | [allocation.h:146][S0264] |
| GEN-37 | supported / static | Uniform configured payload limit and named allocation refusals | [allocation.h:62][S0265] |
| GEN-38 | supported / static | Uniform configured payload limit and named allocation refusals | [allocation.h:62][S0265] |
| GEN-39 | supported / static | Restore used ends and reuse retained fixed-capacity storage on rewind/abort | [allocation.h:146][S0264] |
| GEN-112 | supported / static | Validated allocation-mark coordinates | [types.h:247](../gyldan-generations/include/gyldan/generations/types.h#L247) |
| GEN-90 | supported / static | Only published frontier and higher uncommitted segments are writable | [writer.h:184](../gyldan-generations/include/gyldan/generations/writer.h#L184) |
| GEN-91 | partial / static | Publication-boundary logical sealing and exact retained extent protocol | [writer.h:234][S0268] |
| GEN-92 | partial / static | Publication-boundary logical sealing and exact retained extent protocol | [writer.h:234][S0268] |
| GEN-93 | partial / static | Publication-boundary logical sealing and exact retained extent protocol | [writer.h:234][S0268] |
| GEN-94 | partial / static | Publication-boundary logical sealing and exact retained extent protocol | [writer.h:234][S0268] |
| GEN-95 | supported / static | Restore used ends and reuse retained fixed-capacity storage on rewind/abort | [allocation.h:146][S0264] |
| GEN-96 | partial / static | Publication-boundary logical sealing and exact retained extent protocol | [writer.h:234][S0268] |
| GEN-40 | supported / static | Canonical immutable descriptor with16 opaque roots | [descriptor.h:21][S0269] |
| GEN-41 | supported / static | Canonical immutable descriptor with16 opaque roots | [descriptor.h:21][S0269] |
| GEN-42 | supported / static | Canonical immutable descriptor with16 opaque roots | [descriptor.h:21][S0269] |
| GEN-43 | supported / static | Bootstrapped first generation and out-of-segment publication word | [heap_segments.h:183][S0270] |
| GEN-44 | supported / static | Release publication and root carry-forward/empty commit | [writer.h:35][S0271] |
| GEN-45 | supported / static | Bootstrapped first generation and out-of-segment publication word | [heap_segments.h:183][S0270] |
| GEN-46 | supported / static | Release publication and root carry-forward/empty commit | [writer.h:35][S0271] |
| GEN-47 | supported / static | Bootstrapped first generation and out-of-segment publication word | [heap_segments.h:183][S0270] |
| GEN-48 | supported / static | Bootstrapped first generation and out-of-segment publication word | [heap_segments.h:183][S0270] |
| GEN-50 | supported / static | Acquire captured snapshot without writer lock/reader registration | [generation.h:55][S0272] |
| GEN-51 | supported / static | Acquire captured snapshot without writer lock/reader registration | [generation.h:55][S0272] |
| GEN-52 | supported / static | Historical descriptor capture, generation-bound access and root equality | [generation.h:178][S0273] |
| GEN-53 | supported / static | Historical descriptor capture, generation-bound access and root equality | [generation.h:178][S0273] |
| GEN-54 | supported / static | Descriptor acquisition validated in both policies with provider errors preserved | [generation.h:122](../gyldan-generations/include/gyldan/generations/generation.h#L122) |
| GEN-55 | supported / static | Historical descriptor capture, generation-bound access and root equality | [generation.h:178][S0273] |
| GEN-60 | supported / static | One excluded writer, owned/borrowed lock and named lifecycle misuse | [writer.h:336][S0275] |
| GEN-61 | supported / static | One excluded writer, owned/borrowed lock and named lifecycle misuse | [writer.h:336][S0275] |
| GEN-62 | supported / static | One excluded writer, owned/borrowed lock and named lifecycle misuse | [writer.h:336][S0275] |
| GEN-63 | supported / static | Frozen retryable publication, abandonment and open/own checks | [writer.h:204][S0276] |
| GEN-64 | supported / static | Frozen retryable publication, abandonment and open/own checks | [writer.h:204][S0276] |
| GEN-65 | supported / static | Frozen retryable publication, abandonment and open/own checks | [writer.h:204][S0276] |
| GEN-66 | supported / static | Frozen retryable publication, abandonment and open/own checks | [writer.h:204][S0276] |
| GEN-67 | supported / static | One excluded writer, owned/borrowed lock and named lifecycle misuse | [writer.h:336][S0275] |
| GEN-68 | supported / static | Frozen retryable publication, abandonment and open/own checks | [writer.h:204][S0276] |
| GEN-69 | supported / static | One excluded writer, owned/borrowed lock and named lifecycle misuse | [writer.h:336][S0275] |
| GEN-70 | supported / static | Independent one-tier spaces and no cross-space stored references | [segment_pointer.h:230][S0277] |
| GEN-71 | supported / static | Independent one-tier spaces and no cross-space stored references | [segment_pointer.h:230][S0277] |
| GEN-72 | supported / static | Independent one-tier spaces and no cross-space stored references | [segment_pointer.h:230][S0277] |
| GEN-73 | supported / static | Independent one-tier spaces and no cross-space stored references | [segment_pointer.h:230][S0277] |
| GEN-74 | supported / static | Optional compile-time target rule and checked target validation | [segment_pointer.h:215](../gyldan-generations/include/gyldan/generations/segment_pointer.h#L215) |
| GEN-100 | partial / static | Provider views expose capacity/body bounds/seal metadata; heap supplies process storage | [heap_segments.h:109][S0227] |
| GEN-101 | supported / static | Common segment domain/constants and named duplicate/invalid creation refusal | [types.h:209][S0279] |
| GEN-102 | supported / static | Common segment domain/constants and named duplicate/invalid creation refusal | [types.h:209][S0279] |
| GEN-103 | supported / static | Common segment domain/constants and named duplicate/invalid creation refusal | [types.h:209][S0279] |
| GEN-80 | supported / static | Provider views expose capacity/body bounds/seal metadata; heap supplies process storage | [heap_segments.h:109][S0227] |
| GEN-81 | partial / static | Provider views expose capacity/body bounds/seal metadata; heap supplies process storage | [heap_segments.h:109][S0227] |
| GEN-82 | partial / static | Same complete requirements tests on heap and file-backed segment worlds | [provider_model.h:12](../gyldan-generations/include/gyldan/generations/testing/provider_model.h#L12) |
| GEN-83 | supported / static | OS-free nonwaiting process heap exclusion with copyable identity | [heap_lock.h:7](../gyldan-generations/include/gyldan/generations/heap_lock.h#L7) |
| GEN-84 | supported / static | Whole4096-aligned heap segments and empty allocation-only facade | [heap_segments.h:31][S0282] |
| GEN-85 | supported / static | Whole4096-aligned heap segments and empty allocation-only facade | [heap_segments.h:31][S0282] |
| GEN-API-store-moved-closed-number | partial / static | AllocationStore moved/closed writer number named rejection | [store.h:78][S0233] |
| GEN-API-leases-freeze-rewind | supported / static | Generation leases retain lifetime/revision and expire on rewind/completion/freeze | [store.h:119](../gyldan-generations/include/gyldan/generations/store.h#L119) |
| GEN-CHECKPOINT-wire | supported / static | Context-free192-byte canonical checkpoint framing/CRC/semantic validation | [checkpoint.h:60](../gyldan-generations/include/gyldan/generations/checkpoint.h#L60) |
| GEN-CHECKPOINT-resume-bind | supported / static | Cached snapshot binding/explicit resume without descriptor admission and stale-base rejection | [generation.h:90](../gyldan-generations/include/gyldan/generations/generation.h#L90) |
| GEN-CHECKPOINT-provider-origins | supported / static | Freeze all retained extents before hook and discard private origins on failed/RAII writer lifecycle | [writer.h:264](../gyldan-generations/include/gyldan/generations/writer.h#L264) |
| GEN-tests-required-fault-matrix | partial / static | Every pointer/writer refusal, raw-word corruption and remapped-base scenario | [generation_test.cpp:79][S0287] |
| GEN-tests-required-admission-world | unverified / static | Demand admission, mapped-but-unverified CRC and all pointer/reference wrappers in both policies | [generation_test.cpp:247][S0244] |
| GEN-deferred-larger-segments | deferred / static | Automatic larger allocation segments/varying capacities | [allocation.h:75](../gyldan-generations/include/gyldan/generations/allocation.h#L75) |
| GEN-deferred-tail-trimming | deferred / static | Physical truncation of sealed unused tails | [heap_segments.h:31][S0282] |
| GEN-open-lower-tier-data | unverified / static | Standard place/codec for lower-tier identity+generation and within-tier backward-only pointers | [API.md:75](../gyldan-generations/dev-docs/API.md#L75) |
| GEN-deferred-cross-runtime-registry | deferred / static | Registry-sharing ABI for independently loaded native runtimes | [REQUIREMENTS.md:1038][S0007] |
| GEN-docs-historical-mapped-pending | superseded / static | Older mapped/sealing/metadata-factory qualification claims | [DESIGN.md:5][S0247] |
| GEN-validation-current-platforms | unverified / static | Current full Debug/Release/compiler/native-provider acceptance | [VALIDATION.md:11](../gyldan-generations/dev-docs/VALIDATION.md#L11) |
| GEN-native-typed-lifetime-gate | unverified / static | Lawful noncopyable typed access on fresh/read-only persisted reopen | [DESIGN.md:158][S0252] |

</details>

### gyldan-bplus-tree

Snapshot: [118d29e873cc](https://github.com/owebeeone/gyldan-bplus-tree/commit/118d29e873cc1f962679254e34cee400be676e19). 55 defined prefixed IDs; 7 additional/local clauses.

All55current numbered BPT semantics have static implementation/test-body support; no confirmed missing current tree/key-pool implementation found. Current complete standalone platform qualification remains unverified; UUID identity and reclamation are explicitly future work. No throughput/space optimum is a requirement.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-bplus-tree/dev-docs/API.md#L1); [DESIGN.md:1](../gyldan-bplus-tree/dev-docs/DESIGN.md#L1); [INTERNED_REFERENCE_KEYS.md:1](../gyldan-bplus-tree/dev-docs/INTERNED_REFERENCE_KEYS.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| BPT-U-CURRENT-MATRIX | unverified; qualification-gap; no additional alpha gate asserted; confidence high | 17 November matrix covers its captured bundle; current BPlus source now includes an additional BufferedWorld policy, while dependencies have advanced. No matching complete current standalone matrix was located.<br>**Impact:** Implementation support is static; cannot claim latest main has fresh seven-target Debug/Release/sanitizer qualification.<br>**Next:** Run the declared BPlus current-source acceptance matrix when qualifying the snapshot; retain existing historical record. | [REQUIREMENTS.md:171](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#L171); [VALIDATION.md:5][S0296] |
| BPT-U-UUID-INTERNING | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Model UUID directory and reverse UUID recovery layout are explicitly future work.<br>**Impact:** No shared model-object UUID directory/reverse route is supplied by the byte-key pool alone.<br>**Next:** Design under its owning model/identity scope when separately scheduled. | [REQUIREMENTS.md:180][S0008]; [dev-docs/UUID_INTERNING_FUTURE.md:3][S0297] |
| BPT-U-POOL-RECLAMATION | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Canonical key retention lasts with allocation domain; eviction/reclamation/cross-domain pooling not implemented here.<br>**Impact:** Long-lived domains retain keys removed from target trees; not an interning memory-saving guarantee.<br>**Next:** Choose explicit retention/reclamation policy with historical-snapshot safety if required. | [DESIGN.md:171][S0009]; [API.md:142](../gyldan-bplus-tree/dev-docs/API.md#L142) |
| BPT-U-INLINE-SLOT-PACKING | deferred; optimization; no additional alpha gate asserted; confidence high | Small slot metadata remains allocated in immutable held records.<br>**Impact:** Additional field allocations/memory remain; no contractual performance target is violated.<br>**Next:** Benchmark a separate binding optimization only if requested. | [VALIDATION.md:84][S0010]; [binding.h:40][S0299] |
| BPT-U-OLD-REPRESENTATION | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Older copied-node/inline-prefix/probe API statements were explicitly superseded by selected17 November contracts.<br>**Impact:** Reading the historical probe as current would incorrectly report missing erase/atomicity or demand a32-byte threshold.<br>**Next:** Use current REQUIREMENTS/API; preserve clear historical labels. | [REQUIREMENTS.md:4](../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#L4); [INTERNED_REFERENCE_KEYS.md:65][S0301] |

Validation limits:

- Read-only static audit; no builds/tests/benchmarks/remotes executed.
- 17 November VALIDATION reports30/30Debug/Release on7targets andASan/UBSan, captured manifestb327042d; this is historical reported qualification, not current-run evidence.
- Current HEAD 118d29 includes BufferedWorld/look-aside policy test beyond historical30checks;19 November249native record did not execute standalone BPlus suite.
- Shared_ptr map-copy fixture validates behavior and real C++ lifetime, not performance or native durable storage. Native rollover/durability/recovery/cross-process publication/reclamation belong to owning consumers.
- Root/context, State/root publication and callback/lifetime preconditions remain caller obligations; raw spans cannot detect arbitrary later use.

<details>
<summary>Complete coverage ledger: 62 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| BPT-1 | supported / static | Template the tree over binding, key policy, value and capacity | [bplus_tree.h:10](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L10) |
| BPT-2 | supported / static | The core and framework-independent binding contract require only base/store among Gyldan providers | [binding.h:93](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L93) |
| BPT-3 | supported / static | Every accessing operation takes its snapshot or writer context | [binding.h:128](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L128) |
| BPT-4 | supported / static | Nodes have immutable descriptors with distinct reserved IDs for all mutable fields | [bplus_tree.h:34](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L34) |
| BPT-5 | supported / static | Owners keep the runtime root: top descriptor, height and count | [bplus_tree.h:61](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L61) |
| BPT-6 | supported / static | Empty/root queries are pure runtime inspections | [bplus_tree.h:76](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L76) |
| BPT-7 | supported / static | Zero-filled StoredRoot is empty | [bplus_tree.h:91](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L91) |
| BPT-8 | supported / static | Stable key-policy/layout identities distinguish leaf/branch objects | [bplus_tree.h:174](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L174) |
| BPT-9 | supported / static | Internal counts, heights, lengths, IDs and other numeric metadata are big-endian | [nodes.h:7](../gyldan-bplus-tree/include/gyldan/bplus_tree/nodes.h#L7) |
| BPT-10 | supported / static | One value per policy-equivalent key, in policy order | [bplus_tree.h:719](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L719) |
| BPT-11 | supported / static | Offer find, lower_bound, begin/next, traversal, size, insert/assign and erase, with named inserted/assigned and erased/absent outcomes | [bplus_tree.h:523](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L523) |
| BPT-12 | supported / static | Scans descend once and then follow forward leaf links, without another root search for each leaf | [bplus_tree.h:500](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L500) |
| BPT-13 | supported / static | Erase removes the key from the writer and later published states | [bplus_tree.h:784](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L784) |
| BPT-14 | supported / static | Every retained published root/context pair continues to read its original contents through later changes | [binding.h:113](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L113) |
| BPT-15 | supported / static | Merge fitting siblings deterministically; remove empty leaf paths, repair links and collapse unary roots | [bplus_tree.h:431](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L431) |
| BPT-16 | supported / static | End cursors refuse key/value/next with named at_end | [bplus_tree.h:469](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L469) |
| BPT-17 | supported / static | Published cursors and key views live with their context | [bplus_tree.h:459](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L459) |
| BPT-18 | supported / static | Supply parents-first node inspection and root-to-target paths exposing keys/fences, references, levels and reserved positions for tests | [bplus_tree.h:650](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L650) |
| BPT-19 | supported / static | lower_bound follows policy order, including descending fixed keys | [bplus_tree.h:308](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L308) |
| BPT-20 | supported / static | Key policies distinguish borrowed lookup probes, insertion inputs, stored representations and returned views | [reference_keys.h:134](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L134) |
| BPT-21 | supported / static | Supply fixed-key and unsigned byte-string policies | [reference_keys.h:110][S0322] |
| BPT-22 | supported / static | Every variable-length key is one immutable key allocation with canonical kind/length metadata | [reference_keys.h:34](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L34) |
| BPT-23 | supported / static | Production ordering calls compare a lookup probe with a stored key through the supplied context | [reference_keys.h:121](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L121) |
| BPT-24 | supported / static | Values use Store HeldValue/held/read semantics: plain data and supported fixed/copied references of the supplied provider | [binding.h:40][S0299] |
| BPT-25 | supported / static | Neither byte-key policy caches an inline prefix in tree nodes | [reference_keys.h:30][S0325] |
| BPT-26 | supported / static | There is no InlineBytes parameter or 32-byte key threshold | [reference_keys.h:110][S0322] |
| BPT-27 | supported / static | Persist reference values in their stored form; return runtime references | [binding.h:405](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L405) |
| BPT-28 | supported / static | Fixed comparators are stateless, constructed afresh, and default to ascending order | [fixed_keys.h:15](../gyldan-bplus-tree/include/gyldan/bplus_tree/fixed_keys.h#L15) |
| BPT-29 | supported / static | Fixed caller keys need no default constructor | [fixed_keys.h:29](../gyldan-bplus-tree/include/gyldan/bplus_tree/fixed_keys.h#L29) |
| BPT-30 | supported / static | Ordinary edits do not copy or rewrite immutable node descriptors | [bplus_tree.h:280](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L280) |
| BPT-31 | supported / static | Splits/merges redistribute references and create the needed structure | [bplus_tree.h:353](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L353) |
| BPT-32 | supported / static | Leaf-entry and branch-child capacities are independent compile-time policies; tests can select tiny odd/even capacities | [bplus_tree.h:29](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L29) |
| BPT-33 | supported / static | The same operation/failure schedule and binding configuration produces deterministic ordered provider calls; no address-based choices | [bplus_tree.h:818](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L818) |
| BPT-34 | supported / static | Byte-key comparisons may follow key references without a prefix gate | [reference_keys.h:52](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L52) |
| BPT-35 | supported / static | Replacement, shifting, splitting, merging and separator reuse do not reintern keys or duplicate their bytes | [bplus_tree.h:720](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L720) |
| BPT-36 | supported / static | Batch related slot updates so shared radix paths are not copied independently per field | [binding.h:249](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L249) |
| BPT-40 | supported / static | Independent trees never share mutable slots or descriptors | [bplus_tree.h:187](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L187) |
| BPT-41 | supported / static | Keys, held keys and values obey base/store admissibility and eight-byte maximum alignment | [bplus_tree.h:16](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L16) |
| BPT-42 | supported / static | A key must fit one allocator object, including its metadata and alignment | [reference_keys.h:36](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L36) |
| BPT-43 | supported / static | Defaults remain 64 leaf entries and 64 branch children | [types.h:29](../gyldan-bplus-tree/include/gyldan/bplus_tree/types.h#L29) |
| BPT-50 | supported / static | Reject null/missing/malformed key targets, wrong kind, length or extent with shared named damage errors before unsafe byte access | [reference_keys.h:16](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L16) |
| BPT-51 | supported / static | Reject out-of-capacity counts, missing occupied bindings, zero-child reachable branches and malformed links | [bplus_tree.h:195](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L195) |
| BPT-52 | supported / static | Reject root-part disagreements and invalid top level/layout | [bplus_tree.h:212](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L212) |
| BPT-60 | supported / static | Export GoogleTest model suites typed over worlds | [model.h:15](../gyldan-bplus-tree/include/gyldan/bplus_tree/testing/model.h#L15) |
| BPT-61 | supported / static | Exported suites require only the declared allocator/binding and world begin/publish/abandon/latest operations, not diagnostics or counters | [model.h:50](../gyldan-bplus-tree/include/gyldan/bplus_tree/testing/model.h#L50) |
| BPT-70 | supported / static | Use one engine with direct/interning and canonical-reference adoption policies | [intern_pool.h:7](../gyldan-bplus-tree/include/gyldan/bplus_tree/intern_pool.h#L7) |
| BPT-71 | supported / static | Interning receives an allocator, open writer, pool root and borrowed process-memory bytes | [intern_pool.h:17](../gyldan-bplus-tree/include/gyldan/bplus_tree/intern_pool.h#L17) |
| BPT-72 | supported / static | The pool stores that reference as its key and value initially | [intern_pool.h:35](../gyldan-bplus-tree/include/gyldan/bplus_tree/intern_pool.h#L35) |
| BPT-73 | supported / static | Both trees accept borrowed byte spans for lookup and lower_bound | [reference_keys.h:111](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L111) |
| BPT-74 | supported / static | Pool and target updates share a domain and operation preparation boundary | [intern_pool.h:45](../gyldan-bplus-tree/include/gyldan/bplus_tree/intern_pool.h#L45) |
| BPT-75 | supported / static | On any preparation failure, both visible trees/roots and earlier successful writer work are unchanged | [binding.h:285](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L285) |
| BPT-76 | supported / static | Publish affected roots and slot state in one transaction | [intern_pool.h:47](../gyldan-bplus-tree/include/gyldan/bplus_tree/intern_pool.h#L47) |
| BPT-77 | supported / static | Pool scope is an allocator/publication domain; reject incompatible canonical handles | [reference_keys.h:83](../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L83) |
| BPT-78 | supported / static | Removing a target entry does not free its interned key | [bplus_tree.h:301](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L301) |
| BPT-79 | supported / static | Query receives complete borrowed keys for field-aware processing | [reference_keys.h:30][S0325] |
| BPT-U-PREPARATION | supported / static | Staged read-your-writes, single writer/session, no-fail installation | [binding.h:269](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L269) |
| BPT-U-BUILD-PORTABILITY | supported / static | Header-only C++23, isolated headers, source rules and installed/multi-TU consumers | [CMakeLists.txt:28](../gyldan-bplus-tree/CMakeLists.txt#L28) |
| BPT-U-CURRENT-MATRIX | unverified / reported | Current-snapshot Debug/Release seven-target and sanitizer qualification | [VALIDATION.md:5][S0296] |
| BPT-U-UUID-INTERNING | deferred / static | UUID-to-model-object directory and reverse identity route | [dev-docs/UUID_INTERNING_FUTURE.md:3][S0297] |
| BPT-U-POOL-RECLAMATION | deferred / static | Pool eviction, reference counting, cross-domain pools and physical reclamation | [DESIGN.md:171][S0009] |
| BPT-U-INLINE-SLOT-PACKING | deferred / static | Pack small metadata directly into radix slot words | [binding.h:40][S0299] |
| BPT-U-OLD-REPRESENTATION | superseded / static | Earlier copied-node/32-byte-prefix/CopyingStore-only representation | [INTERNED_REFERENCE_KEYS.md:65][S0301] |

</details>

### gyldan-grow-list

Snapshot: [7959f31c5a20](https://github.com/owebeeone/gyldan-grow-list/commit/7959f31c5a20dc636c15850ea7dad0b4c05101d8). 43 defined prefixed IDs; 12 additional/local clauses.

43 numbered requirements traced. GROW-2 substitute-binding dependency promise and GROW-61 view-validation boundary are partial; explicit model/damage/byte/compile/borrow/cost acceptance coverage also incomplete. Core immutable append/snapshot/history/failure logic has substantial static evidence, including current production-provider composition. Newest-in-head and direct production-directory binding remain explicit future work. Suggested fixes target main, alpha; no backports proposed.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-grow-list/dev-docs/API.md#L1); [IMMUTABLE_BRANCH_RADIX_SLOTS.md:1](../gyldan-grow-list/dev-docs/IMMUTABLE_BRANCH_RADIX_SLOTS.md#L1); [DESIGN.md:1](../gyldan-grow-list/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| GROW-2 | partial; contract-gap; limits alpha completion claim; confidence high | The selected API offers a substitute Binding and requirement says radix-map is an additional dependency only for the default binding, but the public GrowList header and CMake target require it unconditionally.<br>**Impact:** A custom binding cannot currently consume GrowList/GrowHistory with base/store alone as stated.<br>**Next:** Target main, alpha: Separate common binding vocabulary/headers and default binding acquisition, or explicitly authorize/reconcile a universally required radix dependency. No build was run; include graph establishes current dependency. | [REQUIREMENTS.md:41](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L41); [grow_list.h:13][S0361]; [radix_slots.h:7](../gyldan-grow-list/include/gyldan/grow_list/radix_slots.h#L7); [CMakeLists.txt:9](../gyldan-grow-list/CMakeLists.txt#L9) |
| GROW-61 | partial; contract-gap; limits alpha completion claim; confidence high | The requirement demands damaged/missing index refusal at view creation. The constructor validates head words/domain and loads newest locator, but never opens required root/branch/tail contents; detection occurs when at/partition opens affected objects.<br>**Impact:** Constructing a view or asking length/shape can succeed for a list with a corrupted required branch; named damage is delayed until access. This is a boundary mismatch, not evidence of unsafe indexed access.<br>**Next:** Target main, alpha: Decide and document the intended bounded eager root/tail validation, then implement/test that boundary without an eager full-history walk; retain constant newest cost. | [REQUIREMENTS.md:161](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L161); [grow_list.h:314][S0365]; [grow_list.h:241](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L241); [production_test.cpp:509](../gyldan-grow-list/tests/production_test.cpp#L509) |
| unnumbered:required-random-model-matrix | partial; qualification-gap; limits alpha completion claim; confidence high | Exported list/history model runners implement deterministic subset scenarios, not required randomized multi-transaction, multi-width, abandonment schedules and every retained history cutoff.<br>**Impact:** Snapshot/history logic is exercised but the exact model-based acceptance matrix is incomplete.<br>**Next:** Target main, alpha: Add seeded randomized vector models across widths/transactions and check all retained history and partition boundaries, using existing provider-neutral runners. | [REQUIREMENTS.md:301](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L301); [model.h:30][S0369]; [model.h:81](../gyldan-grow-list/include/gyldan/grow_list/testing/model.h#L81) |
| unnumbered:required-byte-damage-negative-compile-tests, unnumbered:required-borrow-and-counted-search-tests | partial; qualification-gap; limits alpha completion claim; confidence high | Inspected tests omit dedicated canonical head-byte, corrupted head-size/width/length/missing binding, over-alignment compile rejection, borrowed-address identity and counted ordinal/predecessor descent fixtures. Current source contains metadata codecs, validation guards, reference returns and bounded search algorithms. Decreasing-key, explicit exhaustion and full invalid-width/default/equality acceptance cases are also absent; source guards exist.<br>**Impact:** The implementation has static support for these clauses, but explicit required acceptance tests are incomplete; a green local production executable cannot establish every numbered requirement.<br>**Next:** Target main, alpha: Add focused missing acceptance cases; preserve implementation choices where static logic is already sufficient. | [REQUIREMENTS.md:309](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L309); [production_test.cpp:148][S0372]; [production_test.cpp:473](../gyldan-grow-list/tests/production_test.cpp#L473); [production_test.cpp:519](../gyldan-grow-list/tests/production_test.cpp#L519); [model.h:91][S0375] |
| unnumbered:provider-existing-directory-binding | deferred; deferred-feature; no additional alpha gate asserted; confidence high | A mixed inline/reference slot binding directly reusing the production provider directory remains outside standalone RadixSlots. Engine currently supplies a separate default RadixSlots history domain on TableStore.<br>**Impact:** There is additional directory/metadata overhead; generic list correctness and current production composition do not require this optimization.<br>**Next:** Target main, alpha: Coordinate a separately authorized owner binding and compare full allocation/read costs; do not treat dependency/infrastructure work as a prerequisite to current generic contract. | [API.md:24][S0011]; [IMMUTABLE_BRANCH_RADIX_SLOTS.md:99](../gyldan-grow-list/dev-docs/IMMUTABLE_BRANCH_RADIX_SLOTS.md#L99); [gyldan-engine/storage.h:243](../gyldan-engine/include/gyldan/engine/storage.h#L243) |
| unnumbered:production-default-provider-composition | partial; documentation-drift; no additional alpha gate asserted; confidence high | API calls the production object-table/generations provider not yet implemented; current TableStore store-identity and engine composition tests already instantiate these providers. Specialized reuse of their directory is still separate future work.<br>**Impact:** Documentation conflates existence of the provider/composition with absence of an optimized substitute binding.<br>**Next:** Target main, alpha: Update provider-existence/composition statements with exact current references while keeping the single-directory-binding deferral explicit. | [API.md:29](../gyldan-grow-list/dev-docs/API.md#L29); [store_identity_test.cpp:11](../gyldan-grow-list/tests/store_identity_test.cpp#L11); [gyldan-engine/composition_test.cpp:86](../gyldan-engine/tests/composition/composition_test.cpp#L86) |
| unnumbered:newest-inline-head | deferred; optimization; no additional alpha gate asserted; confidence high | Newest inline-in-head cache is explicitly deferred; current head stores a physical locator.<br>**Impact:** No current alpha requirement blocked: newest reads already use constant physical-leaf access. Locator retention and history record-holder allocations are documented costs, not confirmed defects.<br>**Next:** Target main, alpha: Evaluate only if measured workloads justify added head representation and copy cost. | [REQUIREMENTS.md:365](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L365); [API.md:123](../gyldan-grow-list/dev-docs/API.md#L123) |
| unnumbered:superseded-chunk-design | superseded; documentation-drift; no additional alpha gate asserted; confidence high | ChunkShape, doubling chunks and copied-directory sections are explicitly historical and replaced by immutable branches/radix slots. API.md also explicitly selects framework-neutral typed runners.<br>**Impact:** These are superseded design choices, not missing current API features or a reason to require GoogleTest wrappers.<br>**Next:** Target main, alpha: Keep historical labels prominent and trace current behavior to API/selected decision, not old proposed signatures. | [REQUIREMENTS.md:3](../gyldan-grow-list/dev-docs/REQUIREMENTS.md#L3); [DESIGN.md:3][S0384]; [API.md:208](../gyldan-grow-list/dev-docs/API.md#L208) |
| unnumbered:required-facade-negative-tests | partial; qualification-gap; limits alpha completion claim; confidence high | Stored facade implementation delegates validation to Store, but required local negative facade preparation/owner-lifetime cases are absent from inspected tests.<br>**Impact:** The detailed acceptance claim remains unqualified; this does not establish a functional implementation defect or require broader provider changes.<br>**Next:** Target main, alpha: add the focused acceptance fixture or cite exact current existing evidence for each clause. | [DESIGN.md:413](../gyldan-grow-list/dev-docs/DESIGN.md#L413); [production_test.cpp:386][S0387] |

Validation limits:

- Read-only source/test-body audit against recorded main/alpha head. No tests/builds, runtime instrumentation or platform certification performed.
- VALIDATION.md reports17Nov2026 seven-target Debug/Release plus sanitizer using source manifest3562ffef7cf170d05aa511751c23a7ce598fa2862b2e9e1e1a00951e37ffc59e, with uncommitted provider changes; exact current-head equivalence was not established.
- Six-check historical report predates optional current store_identity registration; do not infer its current platform execution from old matrix.
- Framework-neutral exported model runners inspected and consumed externally; no dedicated minimal no-counter store facade compile fixture found, although runner bodies use no checking-only features.
- Static logarithmic/constant-access algorithms and borrow paths are distinguished from missing counted/adversarial acceptance evidence. No speedup or optimum requirement inferred from allocation experiments.
- Production default adapter composition/rollover exists externally, but specialized reuse of owner directory and durable/reclamation/cross-process provider policy remain separate scope.

<details>
<summary>Complete coverage ledger: 55 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| GROW-1 | supported / static | Generic supplied Store and reference types | [grow_list.h:164](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L164) |
| GROW-2 | partial / static | Binding-specific dependency boundary | [grow_list.h:13][S0361] |
| GROW-3 | supported / static | Explicit transaction context | [grow_list.h:448](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L448) |
| GROW-4 | supported / static | Copied head, shared domain and immutable branches | [grow_list.h:22][S0390] |
| GROW-5 | supported / static | Canonical internal words and preserved plain bytes | [grow_list.h:25][S0391] |
| GROW-10 | supported / static | Append-only entries and returned ordinal | [grow_list.h:457][S0392] |
| GROW-11 | supported / static | Published length/snapshot visibility | [grow_list.h:457][S0392] |
| GROW-12 | supported / static | Plain and same-store reference entry domain | [grow_list.h:170][S0393] |
| GROW-13 | supported / static | Length, indexed reads, traversal and newest | [grow_list.h:362](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L362) |
| GROW-14 | supported / static | Constant-access newest entry | [grow_list.h:370][S0395] |
| GROW-15 | supported / static | Logarithmic ordinal lookup | [grow_list.h:340](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L340) |
| GROW-16 | supported / static | Short-list space economy | [grow_list.h:287][S0397] |
| GROW-17 | supported / static | Immutable creation width and single-entry leaves | [grow_list.h:287][S0397] |
| GROW-18 | supported / static | Initialize before counting and respect length | [grow_list.h:548][S0398] |
| GROW-19 | supported / static | Never overwrite published reachable storage | [grow_list.h:557](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L557) |
| GROW-20 | supported / static | Strictly increasing history keys | [grow_history.h:171][S0400] |
| GROW-21 | supported / static | Predecessor, latest and ordered history visits | [grow_history.h:125][S0401] |
| GROW-22 | supported / static | Logarithmic predecessor search | [grow_history.h:125][S0401] |
| GROW-23 | supported / static | Plain totally ordered history key | [grow_history.h:77](../gyldan-grow-list/include/gyldan/grow_list/grow_history.h#L77) |
| GROW-24 | supported / static | Named non-increasing-key refusal and recovery | [grow_history.h:171][S0400] |
| GROW-25 | supported / static | Abandonment restores published key frontier | [grow_history.h:173](../gyldan-grow-list/include/gyldan/grow_list/grow_history.h#L173) |
| GROW-26 | supported / static | Located index/key and borrowed plain value | [grow_history.h:38](../gyldan-grow-list/include/gyldan/grow_list/grow_history.h#L38) |
| GROW-27 | supported / static | History HeldValue payload domain | [grow_history.h:7](../gyldan-grow-list/include/gyldan/grow_list/grow_history.h#L7) |
| GROW-30 | supported / static | One head copy per transaction | [grow_list.h:475](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L475) |
| GROW-31 | supported / static | Deterministic Store operations | [grow_list.h:485](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L485) |
| GROW-32 | supported / static | Independent list storage in shared ID domain | [grow_list.h:287][S0397] |
| GROW-33 | supported / static | Semantic stored-reference payloads including null | [grow_list.h:170][S0393] |
| GROW-34 | supported / static | Reject over-aligned entry/key/value | [grow_list.h:172](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L172) |
| GROW-40 | supported / static | Captured writer-view prefix | [grow_list.h:314][S0365] |
| GROW-41 | supported / static | Transaction-bound views/borrows and rvalue refusal | [grow_list.h:303](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L303) |
| GROW-42 | supported / static | Logarithmic partition point | [grow_list.h:397][S0410] |
| GROW-43 | supported / static | Named captured-length bounds fault | [grow_list.h:370][S0395] |
| GROW-44 | supported / static | Stable published entry addresses | [grow_list.h:270](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L270) |
| GROW-45 | supported / static | Store-native null/absent list refusal | [grow_list.h:314][S0365] |
| GROW-50 | supported / static | Fixed immutable branch geometry/reserved IDs | [grow_list.h:487](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L487) |
| GROW-51 | supported / static | Default width sixteen and no large chunk | [types.h:142](../gyldan-grow-list/include/gyldan/grow_list/types.h#L142) |
| GROW-52 | supported / static | Valid power-of-two width and checked exhaustion | [types.h:133](../gyldan-grow-list/include/gyldan/grow_list/types.h#L133) |
| GROW-53 | supported / static | Width equality and view reporting | [grow_list.h:366](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L366) |
| GROW-54 | supported / static | Typed length membership/next/last/iteration | [types.h:58](../gyldan-grow-list/include/gyldan/grow_list/types.h#L58) |
| GROW-60 | supported / static | Head records schema size and shape | [grow_list.h:22][S0390] |
| GROW-61 | partial / static | View refusal for damaged head/index | [grow_list.h:314][S0365] |
| GROW-70 | supported / static | Exported world-typed list/history model | [model.h:15][S0417] |
| GROW-71 | supported / static | Provider-neutral model dependencies | [model.h:15][S0417] |
| unnumbered:required-random-model-matrix | partial / static | Required randomized multi-transaction list/history vector model and every published boundary | [model.h:30][S0369] |
| unnumbered:required-byte-damage-negative-compile-tests | partial / static | Required endian fixture, exhaustive head/shape/missing-branch damage and compile-time refusal cases | [production_test.cpp:148][S0372] |
| unnumbered:required-borrow-and-counted-search-tests | partial / static | Required physical borrow-address and counted predecessor/ordinal cost evidence | [model.h:91][S0375] |
| unnumbered:failure-atomic-append | supported / static | Preparation failure leaves list/history/other lists unchanged and retryable | [grow_list.h:548][S0398] |
| unnumbered:stored-reference-facade | supported / static | Typed noncopyable stored facade, zero-null, prepared assignment and semantic clone | [grow_list.h:41](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L41) |
| unnumbered:reentrant-owner-domain-guard | supported / static | Refuse append from read callbacks only for same list and store owner | [grow_list.h:180](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L180) |
| unnumbered:read-allocation-freedom | supported / static | Published reads/traversals/partition/history search allocate no scratch containers | [grow_list.h:397][S0410] |
| unnumbered:production-default-provider-composition | supported / static | Run generic list/history on real copying owner/generations with rollover, publication, abandonment and reuse | [gyldan-engine/composition_test.cpp:34](../gyldan-engine/tests/composition/composition_test.cpp#L34) |
| unnumbered:provider-existing-directory-binding | deferred / static | Substitute mixed-slot binding reuses production provider existing directory | [gyldan-engine/storage.h:86](../gyldan-engine/include/gyldan/engine/storage.h#L86) |
| unnumbered:newest-inline-head | deferred / static | Keep newest entries inline in copied head | [grow_list.h:25][S0391] |
| unnumbered:superseded-chunk-design | superseded / static | Old growing chunks, copied directory and chunk-shape interface | [DESIGN.md:3][S0384] |
| unnumbered:required-facade-negative-tests | partial / static | Required invalid-holder/foreign facade preparation tests | [production_test.cpp:386][S0387] |

</details>

### gyldan-object-table

Snapshot: [b7a49e641a1f](https://github.com/owebeeone/gyldan-object-table/commit/b7a49e641a1f24a33d4514dd69182052caa94cda). 34 defined prefixed IDs; 10 additional/local clauses.

33 required TABLE semantics have static support plus applicable exact-source Release evidence; TABLE-41 ID→location memoization remains explicitly deferred. Exhaustive create/remove preparation-failure acceptance is incompletely covered by local tests. New diagnostic address caching is implemented separately, with bounded storage/invalidation/concurrent-reader tests. Current Debug/all-platform/sanitizer and full native consumer qualification are not established by this member evidence alone.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-object-table/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-object-table/dev-docs/API.md#L1); [DESIGN.md:1](../gyldan-object-table/dev-docs/DESIGN.md#L1); [GENERATIONS_INTEGRATION.md:1](../gyldan-object-table/dev-docs/GENERATIONS_INTEGRATION.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| TABLE-41 | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Private ID→location cache explicitly deferred; every copied read still resolves the selected table radix.<br>**Impact:** Repeated reads pay bounded table resolution; the diagnostic address cache does not remove it.<br>**Next:** Implement only as separately authorized optional cache with root/view/invalidation semantics. | [REQUIREMENTS.md:324][S0013]; [table_store.h:437][S0426]; [extended_test.cpp:301](../gyldan-object-table/tests/extended_test.cpp#L301) |
| TABLE-U-FAILURE-SWEEPS | partial; qualification-gap; limits alpha completion claim; confidence high | DESIGN442–448 promises local fail-every-creation sweeps for first-write, create and remove. Inspected local sweeps exercise first-write; copied create/remove have initializer/limit/model coverage but no equivalent adapter allocation-failure sweep.<br>**Impact:** The written exhaustive adapter acceptance for create/remove preparation is incomplete; no implementation failure was demonstrated.<br>**Next:** Add focused provider and ordinary-allocation failure sweeps for create/remove preserving prior writer work, owner root/ID state and old views; or explicitly reconcile acceptance wording through the requirement owner. | [DESIGN.md:442](../gyldan-object-table/dev-docs/DESIGN.md#L442); [extended_test.cpp:220][S0429]; [extended_test.cpp:327](../gyldan-object-table/tests/extended_test.cpp#L327) |
| TABLE-U-CURRENT-PLATFORM-QUALIFICATION | unverified; qualification-gap; no additional alpha gate asserted; confidence high | 11 environment Debug/Release/sanitizer132check result is dated17 November; cache/current suite now 140ObjectTable checks.19 November exact-byte result is local Release only.<br>**Impact:** Current cache/source changes do not inherit fresh cross-platform Debug/sanitizer qualification from the older bundle.<br>**Next:** Refresh declared matrix against the committed snapshot when qualifying it; retain dated reports as historical evidence. | [DESIGN.md:478](../gyldan-object-table/dev-docs/DESIGN.md#L478); [FIX_VALIDATION.md:36][S0432] |
| TABLE-U-NATIVE-INTEGRATION-QUALIFICATION | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Member integration uses heap-backed generations and explicitly sealing_supported=false.<br>**Impact:** Cannot derive full native sealing, crash-durability or cross-process/Engine bundle correctness from this member run alone.<br>**Next:** Use owning Generations/Mapped/Engine/Shared evidence to qualify those boundaries; no member dependency expansion follows from this audit. | [DESIGN.md:476][S0433]; [GENERATIONS_INTEGRATION.md:123](../gyldan-object-table/dev-docs/GENERATIONS_INTEGRATION.md#L123); [API.md:164](../gyldan-object-table/dev-docs/API.md#L164) |
| TABLE-U-RECLAMATION | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Copy/diagnostic/unreachable-preparation reclamation is outside the adapter first build.<br>**Impact:** Old copies and local diagnostic records consume memory for retained domain/table lifetime.<br>**Next:** Design reclamation with retained-view safety if later required; do not remove history to save space. | [REQUIREMENTS.md:305][S0014]; [API.md:116][S0436] |
| TABLE-U-OLD-API | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Explicitly superseded proposed interface/envelope sketches remain in REQUIREMENTS/DESIGN.<br>**Impact:** Readers can incorrectly expect fixed-reference aliases or old get/assign spellings if they ignore selected API.<br>**Next:** Follow current API and keep historical sketches clearly subordinate; no compatibility shim needed for alpha. | [API.md:4][S0437]; [REQUIREMENTS.md:177](../gyldan-object-table/dev-docs/REQUIREMENTS.md#L177) |

Validation limits:

- Read-only audit; no fresh execution.
- SOURCE_BEFORE manifest comparisons found zero differing recorded files in ObjectTable35files, Base44,Store31,Radix35,Generations44,Testing22. Commit IDs advanced after that validation, but exact tested source bytes match snapshot.
- 19 November recorded Release 249native checks include140ObjectTable/integration/source/consumer checks and109Generations. It is not an all-repository/Debug/sanitizer/platform result.
- 17 November69/125/132matrices are correctly dated historical bundles. Heap-backed filesystem build profiles do not establish native filesystem durability; Rosetta is emulation.
- Native mapped sealing/cross-process/durability/complete Engine bundle are consumer boundaries; no missing standalone TABLE implementation inferred from absent member-native qualification.
- One adapter per Base writer and consistent complete state/allocator lifecycle are owner preconditions, not adapter-owned locking/savepoint services. ID-only copied refs cannot distinguish equal numeric IDs in unrelated stores or abandoned/reissued identities.
- Persistent cost formula excludes provider metadata, gaps and process diagnostics; no overall memory/throughput optimum is promised.

<details>
<summary>Complete coverage ledger: 44 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| TABLE-1 | supported / static | It meets the `CopyingStore` definition of gyldan-store, over any `AllocationStore` given as a template parameter, and passes that repository's conformance suite | [table_store.h:14](../gyldan-object-table/include/gyldan/object_table/table_store.h#L14) |
| TABLE-2 | supported / static | It builds and runs, with its tests, on gyldan-store, gyldan-radix-map and gyldan-base alone | [table_store.h:20][S0440] |
| TABLE-3 | supported / static | The reference it supplies holds an object id and nothing else | [reference.h:7](../gyldan-object-table/include/gyldan/object_table/reference.h#L7) |
| TABLE-4 | supported / static | A reference type can be named for a type that is not yet complete, so that an object can hold a stored reference to its own type | [reference.h:6](../gyldan-object-table/include/gyldan/object_table/reference.h#L6) |
| TABLE-5 | supported / static | A reference offers the store's named change of type (STORE-9): the same object id, read as a reference to another type | [reference.h:36](../gyldan-object-table/include/gyldan/object_table/reference.h#L36) |
| TABLE-6 | supported / static | Checking is a compile-time choice of the table, made by a parameter of the table's own, of gyldan-store's `Checking` type (STORE-32) | [table_store.h:50](../gyldan-object-table/include/gyldan/object_table/table_store.h#L50) |
| TABLE-7 | supported / static | Every number the table keeps in its state or beside an object (an object id, a size, a transaction number, an object type) is held in gyldan-base's numbers with a fixed byte order, which is big-endian (BASE-40) | [layout.h:9](../gyldan-object-table/include/gyldan/object_table/detail/layout.h#L9) |
| TABLE-10 | supported / static | Ids are handed out upwards from the first | [table_store.h:474](../gyldan-object-table/include/gyldan/object_table/table_store.h#L474) |
| TABLE-11 | supported / static | The next id to hand out is part of the table's state, kept from one transaction to the next | [table_store.h:64][S0447] |
| TABLE-12 | supported / static | An id handed out only in an abandoned transaction was never handed out: the next transaction starts from the published next id | [model.h:74](../gyldan-object-table/include/gyldan/object_table/testing/model.h#L74) |
| TABLE-20 | supported / static | The table maps an object id to the fixed reference of where that object is in this transaction | [table_store.h:20][S0440] |
| TABLE-21 | supported / static | Every operation on a reference takes the transaction | [table_store.h:435](../gyldan-object-table/include/gyldan/object_table/table_store.h#L435) |
| TABLE-22 | supported / static | The first request to change an object in a transaction makes the copy and changes the table's entry, once | [table_store.h:490](../gyldan-object-table/include/gyldan/object_table/table_store.h#L490) |
| TABLE-23 | supported / static | Each object records the number of the transaction that made its current copy | [table_store.h:494](../gyldan-object-table/include/gyldan/object_table/table_store.h#L494) |
| TABLE-24 | supported / static | Removing an object drops its entry | [table_store.h:541](../gyldan-object-table/include/gyldan/object_table/table_store.h#L541) |
| TABLE-25 | supported / static | Each object records its type and its size | [table_store.h:378](../gyldan-object-table/include/gyldan/object_table/table_store.h#L378) |
| TABLE-26 | supported / static | Creating an object whose initialisation fails hands out no id | [table_store.h:465](../gyldan-object-table/include/gyldan/object_table/table_store.h#L465) |
| TABLE-27 | supported / static | Asking to change an object the open transaction created returns that object itself | [table_store.h:498](../gyldan-object-table/include/gyldan/object_table/table_store.h#L498) |
| TABLE-28 | supported / static | In the transaction that removes an object, reading it or asking to change it is refused with `no_object` from then on | [table_store.h:532](../gyldan-object-table/include/gyldan/object_table/table_store.h#L532) |
| TABLE-29 | supported / static | What a read in a published transaction returns stays valid for as long as that transaction is held | [table_store.h:29](../gyldan-object-table/include/gyldan/object_table/table_store.h#L29) |
| TABLE-30 | supported / static | An entry's location is a fixed reference of the store underneath, and may be anywhere that store puts a fixed object | [table_store.h:18](../gyldan-object-table/include/gyldan/object_table/table_store.h#L18) |
| TABLE-31 | supported / static | A table lives wholly in one store | [table_store.h:135](../gyldan-object-table/include/gyldan/object_table/table_store.h#L135) |
| TABLE-40 | supported / static | A successful read allocates no memory, builds no text and searches no container that grows with the size of the database | [table_store.h:437][S0426] |
| TABLE-41 | deferred / static | A process may keep a private record of where objects are, so that reading the same object again does not walk the table | [table_store.h:437][S0426] |
| TABLE-42 | supported / static | The bytes written to change one small object are bounded and small | [table_store.h:509](../gyldan-object-table/include/gyldan/object_table/table_store.h#L509) |
| TABLE-50 | supported / static | The table's state is its root and the next id | [table_store.h:64][S0447] |
| TABLE-51 | supported / static | One table transaction is made for each open base transaction | [table_store.h:132](../gyldan-object-table/include/gyldan/object_table/table_store.h#L132) |
| TABLE-52 | supported / static | The table's changes are kept only if the owner stores the table transaction's state before the base transaction is published | [table_store.h:263](../gyldan-object-table/include/gyldan/object_table/table_store.h#L263) |
| TABLE-60 | supported / static | Reading, changing or removing through a null reference is refused with `null_reference` (STORE-14) | [reference.h:31](../gyldan-object-table/include/gyldan/object_table/reference.h#L31) |
| TABLE-61 | supported / static | Reading or changing through a reference whose object the transaction does not have is refused with `no_object` (STORE-14) | [table_store.h:438](../gyldan-object-table/include/gyldan/object_table/table_store.h#L438) |
| TABLE-62 | supported / static | A table entry whose target records no type, or no transaction number, is not an object | [table_store.h:353](../gyldan-object-table/include/gyldan/object_table/table_store.h#L353) |
| TABLE-63 | supported / static | When the store underneath refuses to make room, its named refusal of the allocation (STORE-29) reaches the caller as it is | [table_store.h:415](../gyldan-object-table/include/gyldan/object_table/table_store.h#L415) |
| TABLE-70 | supported / static | The test of the table against a model in memory is supplied in a form another repository can run on a store of its own | [model.h:16](../gyldan-object-table/include/gyldan/object_table/testing/model.h#L16) |
| TABLE-71 | supported / static | That test asks nothing of the store underneath beyond gyldan-store's definition and those four calls | [model.h:26](../gyldan-object-table/include/gyldan/object_table/testing/model.h#L26) |
| TABLE-U-FIXED-AND-LAYOUT | supported / static | Fixed/byte forwarding, semantic clone, 4096 alignment and advertised allocation bounds | [layout.h:71](../gyldan-object-table/include/gyldan/object_table/detail/layout.h#L71) |
| TABLE-U-PREFLIGHT | supported / static | All fallible allocation/diagnostic/return-lease work before root/ID installation | [table_store.h:479](../gyldan-object-table/include/gyldan/object_table/table_store.h#L479) |
| TABLE-U-DIAGNOSTIC-CACHE | supported / static | Bounded ephemeral predecessor cache preserves checks/invalidation/concurrent readers | [address_index.h:125](../gyldan-object-table/include/gyldan/object_table/detail/address_index.h#L125) |
| TABLE-U-OWNER-LIFECYCLE | supported / static | Owner exclusion, complete state publication, freeze and whole-abandon rollback | [table_store.h:329](../gyldan-object-table/include/gyldan/object_table/table_store.h#L329) |
| TABLE-U-FAILURE-SWEEPS | partial / static | Adapter-level fail-every-allocation coverage for create and removal preparation | [extended_test.cpp:220][S0429] |
| TABLE-U-CURRENT-RELEASE | supported / current-run | Current-source Release native/ObjectTable integration qualification | [REPORT.md:3 (local evidence)][S0473] |
| TABLE-U-CURRENT-PLATFORM-QUALIFICATION | unverified / reported | Current main Debug, sanitizer and all-supported-toolchain acceptance | [FIX_VALIDATION.md:36][S0432] |
| TABLE-U-NATIVE-INTEGRATION-QUALIFICATION | unverified / reported | Native sealing/durability/cross-process complete Engine root-bundle acceptance | [DESIGN.md:476][S0433] |
| TABLE-U-RECLAMATION | deferred / static | Reclaim copies no retained transaction can reach | [API.md:116][S0436] |
| TABLE-U-OLD-API | superseded / static | Historical proposed aliases, signatures and envelope sketches | [API.md:4][S0437] |

</details>

### gyldan-files

Snapshot: [dba3d968046a](https://github.com/owebeeone/gyldan-files/commit/dba3d968046acad9ffa99ab74ceb2857705de28e). 66 defined prefixed IDs; 11 additional/local clauses.

Core Files behavior has static implementation and reported consumer support, including demonstrated ReFS best-effort functional persistence on current Files source in the recorded earlier assembly. Strict ReFS namespace power-loss durability and latest whole-assembly ReFS qualification remain open. Main-alpha v1 staging compatibility, possible diagnostic-memory contract gap and native acceptance gates remain as separately classified.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-files/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-files/dev-docs/API.md#L1); [STAGED_REPLACEMENT_API.md:1](../gyldan-files/dev-docs/STAGED_REPLACEMENT_API.md#L1); [README.md:43][S0477].

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| FILES-1 | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Only the local OS boundary was audited here; the global negative needs the collated workspace audit.<br>**Impact:** No demonstrated local defect; FILES-1 cannot be certified by this fragment alone.<br>**Next:** Combine other reviewers' production-boundary evidence before assigning a workspace-wide status. | [REQUIREMENTS.md:32](../gyldan-files/dev-docs/REQUIREMENTS.md#L32) |
| FILES-5 | partial; contract-gap; no additional alpha gate asserted; confidence medium | AppendFile is a native public interface; MemoryOperations has no open_append/append_once implementation. Existing ShortAppend test is a minimal scripted stub.<br>**Impact:** New diagnostic-only interface falls outside the literal equivalent-memory promise; does not establish a database file/folder/lock failure.<br>**Next:** On main (alpha), explicitly determine whether FILES-5 includes diagnostic append; if it does, provide a behavioral memory binding and failure controls. | [README.md:43][S0477]; [append_file.h:24](../gyldan-files/include/gyldan/files/append_file.h#L24); [append_test.cpp:8](../gyldan-files/tests/append_test.cpp#L8) |
| FILES-UNNUMBERED-ALPHA-COMPAT | partial; defect; limits alpha completion claim; confidence high | v1 staging-name decoder and test explicitly preserve earlier encoding compatibility although alpha policy forbids it.<br>**Impact:** Unneeded legacy reader and larger reserved namespace; standing workspace policy is unmet.<br>**Next:** On main (alpha), remove earlier-alpha staging compatibility and update owning tests/docs together; no backport target. | [names.h:70](../gyldan-files/include/gyldan/files/names.h#L70); [files_test.cpp:739](../gyldan-files/tests/files_test.cpp#L739); [API.md:263](../gyldan-files/dev-docs/API.md#L263) |
| FILES-UNNUMBERED-SEALED-TAIL | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Sealed-segment tail trimming is explicitly outside first build.<br>**Impact:** Unused tails are retained; no missing generic truncate primitive.<br>**Next:** Keep deferred until separately authorized. | [REQUIREMENTS.md:442](../gyldan-files/dev-docs/REQUIREMENTS.md#L442) |
| FILES-UNNUMBERED-BOOT-QUALIFICATION | unverified; qualification-gap; limits alpha completion claim; confidence high | Same-boot Windows GUID checks exist; restart/hibernate/Fast Startup and future-version behavior remain unqualified.<br>**Impact:** Incorrect boot boundary would affect consumers' recovery trust; no failure demonstrated.<br>**Next:** On main (alpha), qualify supported Windows boot/power-state boundaries and document actual OS versions. | [DESIGN.md:875](../gyldan-files/dev-docs/DESIGN.md#L875) |
| FILES-UNNUMBERED-NATIVE-FAILURE-ACCEPTANCE, FILES-UNNUMBERED-CONCURRENCY-ACCEPTANCE, FILES-UNNUMBERED-HARDWARE-ACCEPTANCE, FILES-UNNUMBERED-WINDOWS10-QUALIFICATION | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Native fallback/failure/resource, combined concurrency/exec, physical durability and actual Windows 10 gates remain open; no fresh suite was run.<br>**Impact:** Functional support is not universal acceptance; these are evidence gaps, not confirmed product failures.<br>**Next:** On main (alpha), qualify these gates on bounded source snapshots without widening dependencies or assuming legacy host aliases are OS evidence. | [VALIDATION.md:192](../gyldan-files/dev-docs/VALIDATION.md#L192); [VALIDATION.md:213](../gyldan-files/dev-docs/VALIDATION.md#L213); [VALIDATION.md:13][S0488] |
| FILES-UNNUMBERED-REFS-STRICT | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Strict local NTFS creation is implemented. ReFS opt-in has demonstrated ordinary persisted reopen/history/rollback behavior on Magenta D:ReFS with current Files/Catalog source and earlier Shared assembly; strict directory crash durability remains unqualified.<br>**Impact:** Default strict creation still refuses ReFS; allow_best_effort functional data persistence passed the recorded runs. Later Shared assembly has not been rerun on ReFS; no physical power-cut certification is claimed.<br>**Next:** Keep functional persistence evidence and strict namespace-crash-durability qualification separate; qualify the latest whole assembly on ReFS when platform validation resumes. | [native_operations.cpp:423][S0489]; [basic_folder.h:480](../gyldan-files/include/gyldan/files/basic_folder.h#L480); [REPORT.txt:13 (local evidence)][S0491]; [REPORT.txt:16 (local evidence)][S0492]; [REPORT.txt:18 (local evidence)][S0493]; [CLEAN.log:4 (local evidence)][S0494]; [FRESH.log:1 (local evidence)][S0495]; [LATEST_SOURCE_MANIFEST.json:1 (local evidence)](/Volumes/projects/limbo/gyld-n-wz/scratch/magenta-cache-profile-20261119/LATEST_SOURCE_MANIFEST.json:1) |
| FILES-3, FILES-4, FILES-25, FILES-26 | unverified; documentation-drift; no additional alpha gate asserted; confidence high | The older Files directory-fix matrix snapshot predates ReFS opt-in/pruning; its raw final.json is absent locally. Additional Magenta/current-Mac evidence now covers these provider sources through installed assemblies, with narrower platform/assembly scope.<br>**Impact:** The older matrix is not exact-head full-platform qualification. Magenta does establish ReFS best-effort functional persistence on matching Files/Catalog source, while current Shared changes retain a whole-assembly ReFS rerun limit.<br>**Next:** On main (alpha), attach commit/hash projections for latest extensions and label current reported scope precisely. | [VALIDATION.md:18](../gyldan-files/dev-docs/VALIDATION.md#L18); [basic_folder.h:444](../gyldan-files/include/gyldan/files/basic_folder.h#L444); [native.inc:100](../gyldan-files/platform/posix/native.inc#L100); [REPORT.txt:13 (local evidence)][S0491]; [REPORT.txt:16 (local evidence)][S0492]; [REPORT.txt:18 (local evidence)][S0493] |
| FILES-UNNUMBERED-APPEND | unverified; documentation-drift; no additional alpha gate asserted; confidence high | DESIGN/API package text still says Files depends only on Base although CMake and README include Log.<br>**Impact:** Dependency instructions can mislead implementers; no runtime defect.<br>**Next:** On main (alpha), reconcile design/package dependency prose with current logging contract. | [DESIGN.md:26](../gyldan-files/dev-docs/DESIGN.md#L26); [CMakeLists.txt:31](../gyldan-files/CMakeLists.txt#L31); [README.md:56](../gyldan-files/README.md#L56); [API.md:640](../gyldan-files/dev-docs/API.md#L640) |
| FILES-25, FILES-26 | partial; documentation-drift; no additional alpha gate asserted; confidence high | The current requirements/source define DirectoryCreationPolicy::allow_best_effort and prepare/finish_best_effort two-pass ReFS creation, but selected API.md still lists only make/open and omits best_effort_refs from NamespaceSyncRoute.<br>**Impact:** Users cannot derive the new opt-in API or unconfirmed-durability reporting fully from the selected API contract. Strict unsupported-policy statements remain accurate for strict ReFS.<br>**Next:** On main (alpha), document the current opt-in API, report route and two-pass caller obligation without presenting best effort as confirmed persistence. | [API.md:111](../gyldan-files/dev-docs/API.md#L111); [API.md:230](../gyldan-files/dev-docs/API.md#L230); [basic_folder.h:396](../gyldan-files/include/gyldan/files/basic_folder.h#L396); [REQUIREMENTS.md:137](../gyldan-files/dev-docs/REQUIREMENTS.md#L137) |

Validation limits:

- Read-only source/test-body audit; no builds, tests, benchmarks or remote operations run. Target main, current alpha; no backports.
- 18 Nov directory-fix report: 2,598 passed/48 expected profile skips, 30 XMLs, snapshot 675da1dc...; both Windows hosts actually Windows 11. Raw linked final.json not present locally, and latest ReFS/pruning commits postdate fix commit e613fff. Treat as reported, not exact current-head qualification.
- Archived provider capsule bfdf2b78... reports Files 67 tests/config across 11 profiles; report explicitly excludes later logging/dependency edits. Earlier 47-test/sanitizer claims have checkpoint scope.
- Local NTFS qualified route is implemented; ReFS strict and remote/unqualified barriers are intentionally refused; ReFS allow_best_effort is not confirmed durable.
- Physical power-cut survival, exhaustive native failures/fallbacks/full-disk/resource allocation and combined fork/exec/multiprocess mapping stress remain unqualified.
- Magenta Windows 11 D:ReFS best-effort functional persistence is demonstrated on the earlier Shared 189dbb1 assembly: both installed arms 80 passed/2 expected skips, six clean runs and fresh-process data/history/rollback/reopen checks. Files dba3d96, Catalog a11564b, Journal and Mapped hashes exactly match current snapshot; Shared changed in four files, so this is not a rerun of the complete current assembly on ReFS. Strict power-loss directory durability remains unsupported; the warning describes that guarantee, not failure to persist in these functional checks.

<details>
<summary>Complete coverage ledger: 77 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| FILES-1 | unverified / static | No other repository that is part of the database makes an | [native.h:1][S0508] |
| FILES-2 | supported / static | It names no idea of the model and no gyldan file format. It | [native.h:1][S0508] |
| FILES-3 | supported / static | What differs between systems is in one source file per system, | [CMakeLists.txt:32][S0509] |
| FILES-4 | supported / static | It works on macOS, Linux and Windows, from the first build. | [CMakeLists.txt:32][S0509] |
| FILES-5 | partial / static | Every interface here except mapping has an implementation in | [memory.h:573][S0510] |
| FILES-6 | supported / static | Taking and releasing locks is safe from several threads at | [files.h:140][S0511] |
| FILES-7 | supported / static | No file, lock or mapping handle is inherited by a program the | [native_operations.cpp:603](../gyldan-files/platform/windows/native_operations.cpp#L603) |
| FILES-8 | supported / static | A failure of the operating system is an I/O error that carries | [files_test.cpp:473][S0513] |
| FILES-9 | supported / static | A file or folder that cannot be looked at, opened, listed or | [files_test.cpp:473][S0513] |
| FILES-10 | supported / static | A file offers: its length; reading bytes at an offset; | [basic_file.h:96][S0514] |
| FILES-11 | supported / static | An append that fails may have written some of its bytes. The | [basic_file.h:96][S0514] |
| FILES-12 | supported / static | Making a file durable means the bytes survive a power loss. | [native_operations.cpp:11][S0515] |
| FILES-13 | supported / static | After a sync has failed, a later sync that succeeds proves | [basic_file.h:147](../gyldan-files/include/gyldan/files/basic_file.h#L147) |
| FILES-14 | supported / static | A file can be identified physically, so that two paths to one | [gyldan-catalog/catalog_test.cpp:376][S0517] |
| FILES-15 | supported / static | Cutting a file to a length greater than its own leaves the | [basic_file.h:96][S0514] |
| FILES-16 | supported / static | Where a file system does not offer the call that reaches the | [native_operations.cpp:11][S0515] |
| FILES-17 | supported / static | Writing bytes at an offset changes only the requested range | [basic_file.h:96][S0514] |
| FILES-18 | supported / static | An already-open file can be marked read-only in the | [basic_file.h:200](../gyldan-files/include/gyldan/files/basic_file.h#L200) |
| FILES-20 | supported / static | A folder offers: listing its entries; opening a file by name; | [basic_folder.h:174][S0519] |
| FILES-21 | supported / static | A new file is created under a temporary name, written, made | [basic_folder.h:174][S0519] |
| FILES-22 | supported / static | Giving the real name does not replace an existing file. If two | [basic_folder.h:174][S0519] |
| FILES-23 | supported / static | A temporary name can never be mistaken for a real one, and | [basic_folder.h:50](../gyldan-files/include/gyldan/files/basic_folder.h#L50) |
| FILES-24 | supported / static | A file's number of names can be read, so that a file with a | [gyldan-catalog/catalog_test.cpp:376][S0517] |
| FILES-25 | supported / reported | A folder can be made, together with every ancestor that is | [REPORT.txt:13 (local evidence)][S0491] |
| FILES-26 | supported / reported | Making a folder that is already there succeeds. It makes | [REPORT.txt:13 (local evidence)][S0491] |
| FILES-27 | supported / static | A creation reports success only once the new name is durable. | [basic_folder.h:174][S0519] |
| FILES-28 | supported / static | On a system that cannot make a folder durable by itself, | [basic_folder.h:174][S0519] |
| FILES-29 | supported / static | Opening a name that is not there is refused by an error of | [files_test.cpp:473][S0513] |
| FILES-30 | supported / static | A lock on a file belongs to the handle that took it. It is | [basic_folder.h:539][S0521] |
| FILES-31 | supported / static | A lock is held alone or shared (FILES-39). While it is held | [basic_folder.h:539][S0521] |
| FILES-32 | supported / static | A process made by `fork` holds none of its parent's locks, and | [posix_fork_test.cpp:7][S0522] |
| FILES-33 | supported / static | Taking a lock never waits. It succeeds or is refused at once | [basic_folder.h:539][S0521] |
| FILES-34 | supported / static | A lock is released when the process holding it ends, however | [basic_folder.h:539][S0521] |
| FILES-35 | supported / static | There is one lock primitive, held alone or shared. Nothing in | [basic_folder.h:539][S0521] |
| FILES-36 | supported / static | Taking a lock makes the lock file if it is not there. A | [basic_folder.h:539][S0521] |
| FILES-37 | supported / static | A lock file carries exactly one lock. Taking and releasing | [basic_folder.h:539][S0521] |
| FILES-38 | supported / static | A lock is refused whatever path the second attempt reaches | [basic_folder.h:539][S0521] |
| FILES-39 | supported / static | A lock can be held shared. Any number of holders, in one | [basic_folder.h:539][S0521] |
| FILES-72 | supported / static | A lock held alone can be made shared in place, by its holder, | [basic_folder.h:539][S0521] |
| FILES-73 | supported / static | A lock is made from one value that names it: the folder and | [basic_folder.h:539][S0521] |
| FILES-40 | supported / static | A file is mapped into memory whole. The mapping covers the | [files.h:95][S0523] |
| FILES-41 | supported / static | A mapping never moves and never changes length. Nothing here | [files.h:95][S0523] |
| FILES-42 | supported / static | A process that has a file mapped sees what any other process | [native_operations.cpp:692](../gyldan-files/platform/windows/native_operations.cpp#L692) |
| FILES-43 | supported / static | A file that will be mapped is made at its full length with | [native_operations.cpp:36](../gyldan-files/platform/linux/native_operations.cpp#L36) |
| FILES-44 | supported / static | A file can be mapped read-only. A write through that mapping | [files.h:191][S0526] |
| FILES-45 | supported / static | A range of addresses can be reserved with no file behind it. | [native_operations.cpp:715](../gyldan-files/platform/windows/native_operations.cpp#L715) |
| FILES-46 | supported / static | A range of a mapping can be made durable. The call returns | [files.h:140][S0511] |
| FILES-47 | supported / static | A whole mapped file can be made durable in one call. | [files.h:140][S0511] |
| FILES-48 | supported / static | A mapping made for reading and writing can be made read-only | [files.h:191][S0526] |
| FILES-49 | supported / static | The length of a file that is mapped is a whole multiple of | [files.h:95][S0523] |
| FILES-70 | supported / static | A mapping can be asked to lie wholly below an address the | [files.h:95][S0523] |
| FILES-71 | supported / static | A test can be told of each range of a mapping as it is made | [files.h:140][S0511] |
| FILES-50 | supported / static | It gives the identity of the current boot of the system: a | [native_operations.cpp:755][S0528] |
| FILES-51 | supported / static | It supplies a source of UUIDs that meets `UuidSource` of | [native_operations.cpp:76][S0095] |
| FILES-52 | supported / static | If the system cannot give the identity of the current boot, | [native_operations.cpp:755][S0528] |
| FILES-53 | supported / static | It gives a value that is the same for the life of a process | [posix_fork_test.cpp:7][S0522] |
| FILES-54 | supported / static | A boot identity is a run of at most 64 bytes that can be | [files.h:273][S0529] |
| FILES-60 | supported / static | A file in memory keeps count of which bytes have been made | [memory.h:573][S0510] |
| FILES-61 | supported / static | A file in memory can be told to fail appends past a given | [memory.h:573][S0510] |
| FILES-62 | supported / static | A folder in memory holds files in memory, with the same rules | [memory.h:277][S0530] |
| FILES-63 | supported / static | A lock in memory is a lock on a file of a folder in memory. | [memory.h:664][S0531] |
| FILES-64 | supported / static | A boot identity, a UUID source and the value of FILES-53 can | [files.h:273][S0529] |
| FILES-65 | supported / static | A folder in memory keeps count of which names have been made | [memory.h:277][S0530] |
| FILES-66 | supported / static | A file in memory can be told to fail being made at a length, | [memory.h:664][S0531] |
| FILES-67 | supported / reported | Folders in memory can be made as FILES-25 and FILES-26 make | [REPORT.txt:13 (local evidence)][S0491] |
| FILES-68 | supported / static | A file in a folder in memory can be given a second name, so | [memory.h:277][S0530] |
| FILES-UNNUMBERED-ALPHA-COMPAT | partial / static | No earlier-alpha compatibility | [names.h:47](../gyldan-files/include/gyldan/files/names.h#L47) |
| FILES-UNNUMBERED-APPEND | supported / static | Diagnostic single-write append and routing | [append_file.h:43](../gyldan-files/include/gyldan/files/append_file.h#L43) |
| FILES-UNNUMBERED-REPLACEMENT | supported / static | Expected-identity atomic staged replacement | [basic_folder.h:241](../gyldan-files/include/gyldan/files/basic_folder.h#L241) |
| FILES-UNNUMBERED-TEMPORARY | supported / static | Unlinked private temporary pins and ownership-safe cleanup | [basic_folder.h:108](../gyldan-files/include/gyldan/files/basic_folder.h#L108) |
| FILES-UNNUMBERED-SEALED-TAIL | deferred / static | Sealed-segment tail truncation | [REQUIREMENTS.md:440][S0015] |
| FILES-UNNUMBERED-BOOT-QUALIFICATION | unverified / static | Windows restart/hibernate/Fast Startup acceptance | [native_operations.cpp:755][S0528] |
| FILES-UNNUMBERED-NATIVE-FAILURE-ACCEPTANCE | unverified / static | Exhaustive native failure/resource/fallback acceptance | [DESIGN.md:820](../gyldan-files/dev-docs/DESIGN.md#L820) |
| FILES-UNNUMBERED-CONCURRENCY-ACCEPTANCE | unverified / static | Concurrent mapped access, fork/exec inheritance acceptance | [files_test.cpp:964](../gyldan-files/tests/files_test.cpp#L964) |
| FILES-UNNUMBERED-HARDWARE-ACCEPTANCE | unverified / static | Physical device power-loss durability acceptance | [DESIGN.md:881](../gyldan-files/dev-docs/DESIGN.md#L881) |
| FILES-UNNUMBERED-WINDOWS10-QUALIFICATION | unverified / static | Actual Windows 10 qualification | [VALIDATION.md:13][S0488] |
| FILES-UNNUMBERED-REFS-STRICT | unverified / reported | ReFS strict directory persistence qualification | [REPORT.txt:13 (local evidence)][S0491] |

</details>

### gyldan-catalog

Snapshot: [a11564beebe5](https://github.com/owebeeone/gyldan-catalog/commit/a11564beebe5a10384d215947d578d27e9991c0d). 55 defined prefixed IDs; 8 additional/local clauses.

All 55 defined CAT behaviors have static implementation support, augmented by actual owner-reader bridges and reported current 83-pass installed native/Python create/open/select/reopen integration. Three future features remain deferred. Prose drifts on working-set root uniqueness, Windows creation and forbidden staging compatibility; full current platform qualification remains narrower than functional support.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-catalog/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-catalog/dev-docs/API.md#L1); [COMMON_HEADER.md:1](../gyldan-catalog/dev-docs/COMMON_HEADER.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| CAT-UNNUMBERED-COPY-PROVENANCE, CAT-UNNUMBERED-MULTIFOLDER, CAT-UNNUMBERED-MULTIPARENT | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Copy provenance, catalog-managed multiple folders and multiple-parent inheritance are explicitly outside first build.<br>**Impact:** These future capabilities are unavailable; single-folder copied databases and zero/one-parent ancestry are current supported behavior.<br>**Next:** Keep separate future proposals; add only with authorized semantics. | [REQUIREMENTS.md:578](../gyldan-catalog/dev-docs/REQUIREMENTS.md#L578) |
| CAT-20, CAT-22, CAT-44 | superseded; documentation-drift; no additional alpha gate asserted; confidence high | COMMON_HEADER.md says roots in different working sets conflict, contradicting current CAT-20 and code/test per-set cardinality.<br>**Impact:** Implementers following wire prose may wrongly reject legitimate candidate/previous working sets.<br>**Next:** On main (alpha), align COMMON_HEADER/API/design prose and misleading test name UnitRootUniquenessIgnoresWorkingSet with current CAT-20. | [COMMON_HEADER.md:97](../gyldan-catalog/dev-docs/COMMON_HEADER.md#L97); [REQUIREMENTS.md:120](../gyldan-catalog/dev-docs/REQUIREMENTS.md#L120); [inventory.h:531](../gyldan-catalog/include/gyldan/catalog/inventory.h#L531); [catalog_test.cpp:555](../gyldan-catalog/tests/catalog_test.cpp#L555) |
| CAT-3, CAT-60 | superseded; documentation-drift; no additional alpha gate asserted; confidence high | VALIDATION.md still says Windows durable recursive creation remains a Files capability limit. Current Files strict local NTFS creation is implemented and qualified separately.<br>**Impact:** Old blanket wording can portray all Windows creation as missing. Local strict NTFS is supported, and ReFS allow_best_effort functional persistence is demonstrated on Magenta with matching provider source and older Shared assembly; strict ReFS directory power-loss guarantee remains unsupported.<br>**Next:** On main (alpha), link latest Files qualification and distinguish strict NTFS, strict ReFS refusal, opt-in ReFS best effort and physical power-cut limits. | [VALIDATION.md:43](../gyldan-catalog/dev-docs/VALIDATION.md#L43); [gyldan-files/VALIDATION.md:42](../gyldan-files/dev-docs/VALIDATION.md#L42); [gyldan-files/native_operations.cpp:423][S0489]; [REPORT.txt:13 (local evidence)][S0491]; [REPORT.txt:16 (local evidence)][S0492]; [REPORT.txt:18 (local evidence)][S0493]; [CLEAN.log:4 (local evidence)][S0494]; [FRESH.log:1 (local evidence)][S0495] |
| CAT-60 | partial; documentation-drift; limits alpha completion claim; confidence high | FILES_INTEGRATION.md explicitly promises v1 staging-form compatibility inherited from Files.<br>**Impact:** Documents a provider legacy reader prohibited by current workspace alpha policy; no separate Catalog compatibility codec exists.<br>**Next:** On main (alpha), remove compatibility prose alongside Files reader/tests after authorized provider fix; no compatibility migration. | [FILES_INTEGRATION.md:51](../gyldan-catalog/dev-docs/FILES_INTEGRATION.md#L51); [AGENTS.md:3](../AGENTS.md#L3) |
| CAT-57 | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Exact logs exclusion is evident in source, but current Catalog package has no dedicated logs test. Archived 53-test capsule predates the logs-reservation commit.<br>**Impact:** Static fulfillment is supported; reported green historical suite does not validate this later clause.<br>**Next:** On main (alpha), cite current consumer logging acceptance or add a focused current Catalog regression when next changing this path. | [names.h:146][S0551]; [catalog.h:141](../gyldan-catalog/include/gyldan/catalog/catalog.h#L141); [VALIDATION.md:31](../gyldan-catalog/dev-docs/VALIDATION.md#L31) |

Validation limits:

- Read-only current source/test-body inspection, no test or build run. Target main alpha, no backports. Both assigned member heads match SNAPSHOT.json.
- 18 Nov report describes 53 Debug/53 Release checks per 11 profiles, 1,166 cases in archived capsule bfdf2b78...; report excludes later logging/dependency changes. Latest CAT-57 reservation and identity pruning commits postdate this baseline.
- Historical 37/46/51/53-test and sanitizer results cover separately named checkpoints; none is exact current-head universal qualification. Raw private provider artifacts not independently rerun here.
- Windows strict NTFS directory creation is current; ReFS strict refusal, ReFS opt-in best effort and physical hardware durability remain provider-scoped limits.
- Actual owner integration is supported: Shared registers Journal/Mapped readers and native Python entry points call real Shared Catalog paths. Existing19 Nov Mac Release report83 passed/3 expected skips includes fresh creation, all selectors, persisted reopen/history/rollback and isolated reader processes; selected member hashes were independently compared and match. No new test was run here.
- Magenta Windows 11 D:ReFS best-effort functional persistence is demonstrated on the earlier Shared 189dbb1 assembly: both installed arms 80 passed/2 expected skips, six clean runs and fresh-process data/history/rollback/reopen checks. Files dba3d96, Catalog a11564b, Journal and Mapped hashes exactly match current snapshot; Shared changed in four files, so this is not a rerun of the complete current assembly on ReFS. Strict power-loss directory durability remains unsupported; the warning describes that guarantee, not failure to persist in these functional checks.

<details>
<summary>Complete coverage ledger: 63 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| CAT-1 | supported / static | It names no idea of the model. | [file_access.h:51][S0554] |
| CAT-2 | supported / static | It can classify and relate every file from the common header | [file_access.h:51][S0554] |
| CAT-3 | supported / reported | It reaches files only through the `Folder` and `File` concepts of | [REPORT.md:6 (local evidence)][S0555] |
| CAT-4 | supported / static | It reports. It does not repair, rebuild or delete a database's | [catalog.h:376][S0556] |
| CAT-5 | supported / static | A file or folder the catalogue cannot open or read is an I/O | [catalog.h:146][S0557] |
| CAT-10 | supported / static | Every file of a gyldan database starts with the same header, | [header.h:8][S0558] |
| CAT-11 | supported / static | The header begins with a fixed part that never changes: | [header.h:8][S0558] |
| CAT-12 | supported / static | A reader refuses a major version it does not know. It accepts a | [header.h:86](../gyldan-catalog/include/gyldan/catalog/header.h#L86) |
| CAT-13 | supported / static | After the fixed part the header carries, for every kind: | [header.h:8][S0558] |
| CAT-14 | supported / static | The kind's own header follows, and is defined by the repository | [header.h:8][S0558] |
| CAT-15 | supported / static | Every number in the header is big-endian, the fixed byte order | [header.h:8][S0558] |
| CAT-16 | supported / reported | A kind reader supplies the CRC-32C checksum recorded for its | [REPORT.md:6 (local evidence)][S0555] |
| CAT-17 | supported / static | The common part also carries the UUID of the unit of the | [header.h:8][S0558] |
| CAT-18 | supported / static | The format fixes a largest length for a header. A header whose | [header.h:8][S0558] |
| CAT-19 | supported / static | A header whose database UUID, file UUID, owning handle UUID or | [header.h:8][S0558] |
| CAT-70 | supported / static | A header's checks are made in one order, and the first that | [header.h:8][S0558] |
| CAT-71 | supported / static | The length of the fixed part with the common part, and the | [header.h:8][S0558] |
| CAT-20 | supported / static | The kinds are: a journal, a segment, and a root file, which | [inventory.h:484][S0560] |
| CAT-21 | supported / static | The direct-parent graph of handles is acyclic. A handle cannot | [inventory.h:416][S0561] |
| CAT-22 | supported / static | Each role says whether it is unique per unit, unique per | [inventory.h:484][S0560] |
| CAT-23 | supported / reported | Each kind's owner supplies a read-only function that interprets | [REPORT.md:6 (local evidence)][S0555] |
| CAT-24 | supported / reported | A kind reader applies its owner's format and validation rules. | [REPORT.md:6 (local evidence)][S0555] |
| CAT-25 | supported / static | A common-header role identifies the journal of the database's | [inventory.h:298][S0562] |
| CAT-26 | supported / static | Every file of one handle carries the same direct-parent list. | [inventory.h:416][S0561] |
| CAT-30 | supported / static | One catalogue object is one folder. It holds no state shared | [catalog.h:55][S0563] |
| CAT-31 | supported / static | A folder can hold several databases. Files are grouped by the | [inventory.h:298][S0562] |
| CAT-32 | supported / static | A file that does not start with the family signature is not | [catalog.h:127][S0564] |
| CAT-33 | supported / static | A file of the family with an unknown kind, or a major version | [catalog.h:127][S0564] |
| CAT-34 | supported / static | Nothing is ever combined across folders. The same UUIDs found in | [catalog.h:55][S0563] |
| CAT-35 | supported / static | The files of a database are exactly the eligible files in one folder | [catalog.h:127][S0564] |
| CAT-36 | supported / static | That folder is named `.gyldan`. | [gyldan-shared/location.h:12](../gyldan-shared/include/gyldan/shared/location.h#L12) |
| CAT-37 | supported / static | A file under a temporary name is not one of a database's files. | [catalog.h:127][S0564] |
| CAT-38 | supported / static | A file that is removed between the listing of the folder and | [catalog.h:146][S0557] |
| CAT-39 | supported / reported | Every database open scans all files in its directory, subject | [REPORT.md:6 (local evidence)][S0555] |
| CAT-40 | supported / static | The control object for a database lists its units and, for each | [inventory.h:142](../gyldan-catalog/include/gyldan/catalog/inventory.h#L142) |
| CAT-41 | supported / static | It states every problem it finds as a fact, each with a named | [inventory.h:416][S0561] |
| CAT-42 | supported / static | The control object says whether the observed set is complete: | [inventory.h:416][S0561] |
| CAT-43 | supported / static | A file of the family that cannot be assigned to a database is | [catalog.h:127][S0564] |
| CAT-44 | supported / static | The catalogue never chooses between two files that claim one | [inventory.h:484][S0560] |
| CAT-50 | supported / static | The root-handle journal has a caller-chosen symbolic stem | [names.h:74][S0567] |
| CAT-51 | supported / static | For entries eligible for header inspection, if a name and a | [catalog.h:127][S0564] |
| CAT-52 | supported / reported | The full header scan is the normal discovery path for every | [REPORT.md:6 (local evidence)][S0555] |
| CAT-53 | supported / static | No name is compared without regard to case, and no name relies | [names.h:74][S0567] |
| CAT-54 | supported / static | Every creator of the same file is given the same name for it: | [names.h:74][S0567] |
| CAT-55 | supported / reported | The stem of the root-handle journal's filename is the symbolic | [REPORT.md:6 (local evidence)][S0555] |
| CAT-56 | supported / static | All newly created files belonging to that database use its | [catalog.h:127][S0564] |
| CAT-57 | supported / static | The name `logs` directly under `.gyldan` is reserved exclusively | [names.h:146][S0551] |
| CAT-60 | supported / reported | A new file of any kind is created through the catalogue. The | [REPORT.md:6 (local evidence)][S0555] |
| CAT-61 | supported / static | The catalogue says, for each unit of a database, which file | [names.h:119][S0568] |
| CAT-62 | supported / reported | A database folder may be copied outside gyldan. The copy keeps | [REPORT.md:6 (local evidence)][S0555] |
| CAT-63 | supported / static | Database entries are named in the selected folder. Opens use | [file_access.h:51][S0554] |
| CAT-64 | supported / static | Once a file has its real name, its common header is never | [catalog.h:376][S0556] |
| CAT-65 | supported / static | What an interrupted creation left is removed only by a holder | [catalog.h:376][S0556] |
| CAT-66 | supported / static | A lock file, once made, is never removed, renamed or replaced | [names.h:119][S0568] |
| CAT-67 | supported / static | The catalogue also says, for each database, which file the lock | [names.h:119][S0568] |
| CAT-UNNUMBERED-COPY-PROVENANCE | deferred / static | Copy remembers family/provenance | [REQUIREMENTS.md:583][S0016] |
| CAT-UNNUMBERED-MULTIFOLDER | deferred / static | Catalog-managed multi-folder databases | [REQUIREMENTS.md:586][S0017] |
| CAT-UNNUMBERED-MULTIPARENT | deferred / static | Multiple-parent handle inheritance | [catalog.h:298](../gyldan-catalog/include/gyldan/catalog/catalog.h#L298) |
| CAT-UNNUMBERED-IMMUTABLE-SCOPE | supported / static | Immutable inventory and catalog scope | [catalog.h:112](../gyldan-catalog/include/gyldan/catalog/catalog.h#L112) |
| CAT-UNNUMBERED-REPLACEMENT | supported / static | Scoped replacement validates complete common identity | [catalog.h:335](../gyldan-catalog/include/gyldan/catalog/catalog.h#L335) |
| CAT-UNNUMBERED-PRIVATE-TEMP | supported / static | Private temporary name wrapper | [catalog.h:321](../gyldan-catalog/include/gyldan/catalog/catalog.h#L321) |
| CAT-UNNUMBERED-STREAM-PROBE | supported / static | Bounded streaming header probe | [header.h:78](../gyldan-catalog/include/gyldan/catalog/header.h#L78) |
| CAT-UNNUMBERED-PROVIDER-INTEGRATION | supported / reported | Actual kind-owner interoperability acceptance | [REPORT.md:6 (local evidence)][S0555] |

</details>

### gyldan-journal

Snapshot: [b441bb7322a9](https://github.com/owebeeone/gyldan-journal/commit/b441bb7322a9dd60b7c967ba415f6adfb19c7382). 59 defined prefixed IDs; 40 additional/local clauses.

59 numbered requirements have static protocol/source support. The test baseline has concrete partial coverage, explicit group-commit/file-splitting/multiple-parent deferrals and current-snapshot/device qualification gaps; no confirmed journal implementation defect was established by this static review.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-journal/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-journal/dev-docs/API.md#L1); [DESIGN.md:1](../gyldan-journal/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| JRN-TEST-01, JRN-TEST-03, JRN-TEST-06, JRN-TEST-08, JRN-TEST-09, JRN-TEST-10, JRN-TEST-23, JRN-TEST-26, JRN-TEST-27 | partial; qualification-gap; limits alpha completion claim; confidence high | The required acceptance suite is broader than the current Journal fixtures. Specific omissions are recorded per test bullet; source has the relevant protocol branches.<br>**Impact:** Named refusals, ancestry propagation, exhaustive commit fault points and interrupted creation/second-lock integration cannot be claimed fully tested from this member.<br>**Next:** Add the missing prescribed cases or provide exact current-snapshot downstream evidence; do not weaken requirements to match the suite. Target: main, alpha; no backport assigned. | [journal_test.cpp:1580](../gyldan-journal/tests/journal_test.cpp#L1580); [journal_test.cpp:920][S0578]; [journal_test.cpp:508][S0579] |
| JRN-DEFER-group-commit | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Shared barriers/group commit is explicitly deferred.<br>**Impact:** Each successful commit pays two ordered durability barriers.<br>**Next:** Keep as separately authorized future work; preserve acknowledged history and barrier ordering. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:590][S0019] |
| JRN-DEFER-multiple-parents | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Multiple-parent handle inheritance is explicitly deferred.<br>**Impact:** First build accepts root or one-parent child ancestry.<br>**Next:** Keep as separately authorized future work; preserve acknowledged history and barrier ordering. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:46][S0020] |
| JRN-DEFER-file-splitting | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Journal rotation/splitting is explicitly deferred.<br>**Impact:** History remains in one appendable file; no rotation or compaction surface.<br>**Next:** Keep as separately authorized future work; preserve acknowledged history and barrier ordering. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:574][S0021] |
| JRN-QUAL-native-durability | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Archived 18 November 68-test matrix is tied to capsule bfdf2b78; report explicitly excludes later logging/dependency edits and device power-cut survival. No audit runs were performed.<br>**Impact:** Current-source universal cross-platform or hardware durability acceptance is unsupported. This does not demonstrate a journal ordering defect or make physical power cuts a new alpha prerequisite.<br>**Next:** Bind qualification to current source/dependency hashes for supported targets; keep Files limitations and device-specific acceptance explicit. Target: main, alpha; no backport assigned. | [VALIDATION.md:30](../gyldan-journal/dev-docs/VALIDATION.md#L30); [VALIDATION.md:43][S0581] |

Validation limits:

- Static read-only audit: no builds, test runs, remote hosts, staging or commits. Heads matched SNAPSHOT.json.
- Existing 68-test Debug/Release x11 matrix is reported for capsule bfdf2b78 and capture 20261117-192820-i3ens2ni; later logging/dependency edits are explicitly excluded. No current-run designation assigned.
- No current provider sanitizer result or native Intel Mac qualification is claimed; Rosetta runs on Apple Silicon. Windows durable recursive-directory creation belongs to Files and remains a reported capability limit.
- Shared policy, logical replay, unknown-outcome decisions and device durability are not proved merely by Journal component tests. Design/validation statements about unassembled integration are historical checkpoint scope, not evidence current Shared is unimplemented.

<details>
<summary>Complete coverage ledger: 99 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| JRN-1 | supported / static | It names no idea of the model | [writer.h:24][S0582] |
| JRN-2 | supported / static | A journal holds only journal information | [writer.h:24][S0582] |
| JRN-3 | supported / static | It is written against the `File` concept of gyldan-files, so every test runs on a file in memory that can be made to fail. | [writer.h:24][S0582] |
| JRN-4 | supported / static | Every number in a journal is big-endian, the fixed byte order of gyldan-base (BASE-40 there): in the headers, in every frame's header and in every chu | [format.h:4][S0583] |
| JRN-5 | supported / static | A journal belongs to one unit of a database: one part that is written independently of the rest, which is one handle | [format.h:61][S0584] |
| JRN-6 | supported / static | No frame at or before the end of a commit that has returned is ever removed or rewritten | [writer.h:277][S0585] |
| JRN-7 | supported / static | A journal's history is kept for good | [writer.h:277][S0585] |
| JRN-8 | supported / static | It supplies the catalogue's journal kind-header reader (CAT-23) | [format.h:61][S0584] |
| JRN-10 | supported / static | A journal file starts with the common header of gyldan-catalog, with the kind `journal`, followed by the journal's own immutable header, then the two  | [format.h:4][S0583] |
| JRN-11 | supported / static | The journal's own header says where this file stands in a chain of journal files: its place in the chain, the number of its first frame, and the UUID  | [format.h:4][S0583] |
| JRN-12 | supported / static | After the headers and end-record slots the file is a sequence of **frames** | [format.h:4][S0583] |
| JRN-13 | supported / static | A frame starts on an eight-byte boundary | [format.h:4][S0583] |
| JRN-14 | supported / static | A payload has a largest size | [format.h:4][S0583] |
| JRN-15 | supported / static | A journal whose header cannot be read is refused, by name, by the reader and by the writer alike, and no transaction is given from it | [format.h:61][S0584] |
| JRN-16 | supported / static | A journal is created through gyldan-catalog, which names the file, writes the common header, and makes the file appear only once its header is complet | [format.h:61][S0584] |
| JRN-17 | supported / static | The journal's own header ends with a checksum of its own, CRC-32C, over every byte of the journal's own header before it | [format.h:4][S0583] |
| JRN-18 | supported / static | The journal's own header also holds the version of the encoding its records are written in, as a number the caller gives when the journal is created | [format.h:4][S0583] |
| JRN-19 | supported / static | The journal carries no cryptographic hash | [writer.h:24][S0582] |
| JRN-20 | supported / static | A frame's payload is a **chunk** | [format.h:4][S0583] |
| JRN-21 | supported / static | A commit chunk carries the number of record chunks its transaction wrote | [format.h:4][S0583] |
| JRN-22 | supported / static | Several transactions can be open at once | [reader.h:154][S0586] |
| JRN-23 | supported / static | A transaction's UUID is supplied by the caller | [reader.h:154][S0586] |
| JRN-24 | supported / static | A sound frame whose chunk is wrong is damage, and reading stops there (JRN-42) | [reader.h:154][S0586] |
| JRN-25 | supported / static | A commit carries a body: bytes supplied by the caller, which the journal does not interpret | [format.h:4][S0583] |
| JRN-26 | supported / static | Keeping transaction UUIDs distinct is the caller's concern | [reader.h:154][S0586] |
| JRN-30 | supported / static | Records are buffered and written as the buffer fills, without waiting for a sync | [writer.h:185][S0587] |
| JRN-31 | supported / static | A commit writes the transaction's last records and its commit chunk after every earlier chunk of the transaction, then syncs the file | [writer.h:277][S0585] |
| JRN-32 | supported / static | A commit returns only after both syncs of JRN-31 have succeeded | [writer.h:277][S0585] |
| JRN-33 | supported / static | A rollback leaves no trace if nothing of the transaction was written, and writes an abort chunk if something was. | [writer.h:185][S0587] |
| JRN-34 | supported / static | After any failed write the writer writes nothing more | [writer.h:277][S0585] |
| JRN-35 | supported / static | After a failed data sync, before any end-slot update for that commit, its outcome is unknown and is reported as such, by its own named error | [writer.h:277][S0585] |
| JRN-36 | supported / static | One writer writes a journal at a time | [writer.h:59][S0588] |
| JRN-37 | supported / static | A transaction that is destroyed with neither a commit nor a rollback is rolled back as JRN-33 describes | [writer.h:185][S0587] |
| JRN-38 | supported / static | After either failed sync the writer has stopped: it refuses every further begin, add and commit until the journal is opened again, whether or not perm | [writer.h:277][S0585] |
| JRN-39 | supported / static | A record, or a commit body, that cannot fit in one payload is refused with a named error before any byte of it is written, and the transaction stays o | [writer.h:185][S0587] |
| JRN-80 | supported / static | A commit ends in exactly one of three ways, and the caller can tell which without reading a text: - it returns: the transaction is durable (JRN-32); - | [writer.h:277][S0585] |
| JRN-81 | supported / static | An append that fails while a record is being added (JRN-30) ends that call with the I/O error of gyldan-files | [writer.h:277][S0585] |
| JRN-40 | supported / static | Reading gives every committed transaction, in the order of the commits, each with its records in the order they were added and with its commit's body. | [reader.h:154][S0586] |
| JRN-41 | supported / static | A transaction with no commit by the end of the journal never happened. | [reader.h:154][S0586] |
| JRN-42 | supported / static | No transaction is ever skipped | [reader.h:154][S0586] |
| JRN-43 | supported / static | Reading says how the journal ends, as one of three named ends: - **clean:** no bytes after the last good frame; - **torn:** a write that did not finis | [reader.h:154][S0586] |
| JRN-44 | supported / static | An incomplete multi-frame write outside the protected durable prefix can be a torn end even when good frames follow a bad one | [reader.h:154][S0586] |
| JRN-45 | supported / static | The outcome of a transaction can be asked of a reader by its UUID: committed, aborted, unfinished, or not known | [reader.h:154][S0586] |
| JRN-46 | supported / static | A frame is **sound** when its marker, its length, its checksum, its reserved bytes and its padding are all as JRN-12 to JRN-14 require | [reader.h:154][S0586] |
| JRN-47 | supported / static | Reading never changes the file | [checkpoint.h:108][S0589] |
| JRN-50 | supported / static | Opening a journal to write, or to read what follows a known point, costs time that does not grow with the length of the journal. | [checkpoint.h:108][S0589] |
| JRN-51 | supported / static | To that end the journal records, durably and in a place that is checked and never simply trusted, where its last commit ended, which transaction that  | [checkpoint.h:108][S0589] |
| JRN-52 | supported / static | The point to resume from is the first frame of the earliest transaction still open | [checkpoint.h:108][S0589] |
| JRN-53 | supported / static | If the end record cannot be trusted, a full scan can establish which transactions remain readable | [checkpoint.h:108][S0589] |
| JRN-54 | supported / static | The end record occupies two reserved slots near the front of the journal, in its own metadata outside the common header | [checkpoint.h:108][S0589] |
| JRN-55 | supported / static | Recovery never truncates bytes that may belong to an acknowledged commit | [checkpoint.h:108][S0589] |
| JRN-60 | supported / static | A position in a journal is a typed value that a caller can keep and later give back, to ask whether the journal runs past it and to read from it | [checkpoint.h:108][S0589] |
| JRN-61 | supported / static | Asking whether a journal runs past a kept position reads no frame | [checkpoint.h:108][S0589] |
| JRN-62 | supported / static | A writer says where the journal's durable commits end, as a position, and which transaction's commit ends there, by its UUID, or that the journal hold | [checkpoint.h:108][S0589] |
| JRN-70 | supported / static | What was found where a torn or damaged end starts, and why a journal is refused, is each a named value that a caller or a test can ask for | [writer.h:59][S0588] |
| JRN-71 | supported / static | A call that the state of a writer or of a transaction does not allow is refused with a state error that names which: a transaction used after its comm | [writer.h:59][S0588] |
| JRN-90 | supported / static | A writer that was opened before a `fork` is unusable in the child | [writer.h:59][S0588] |
| JRN-91 | supported / static | Letting go of such a writer, or of a transaction of it, in the child writes nothing at all: no abort chunk, whatever JRN-37 says of a transaction dest | [writer.h:59][S0588] |
| JRN-92 | supported / static | The source of that value is a collaborator, so a test stands for a fork without making one | [writer.h:59][S0588] |
| JRN-API-open-prepare | supported / static | Opening is bounded; explicit preparation may inspect the whole resume window | [writer.h:109](../gyldan-journal/include/gyldan/journal/writer.h#L109) |
| JRN-API-batch | supported / static | Batch preflight preserves earlier healthy accepted work | [writer.h:205](../gyldan-journal/include/gyldan/journal/writer.h#L205) |
| JRN-API-prefix | supported / static | Historical-prefix scan and discarded outcome history retain ordinary required-prefix validation | [reader.h:559](../gyldan-journal/include/gyldan/journal/reader.h#L559) |
| JRN-API-position-proof | supported / static | Opaque saved boundary and bounded successor verification | [reader.h:333](../gyldan-journal/include/gyldan/journal/reader.h#L333) |
| JRN-API-full-repair | supported / static | Explicit clean full-input proof before slot repair; no truncation | [reader.h:411](../gyldan-journal/include/gyldan/journal/reader.h#L411) |
| JRN-API-suffix-repair | supported / static | Certified-prefix recovery reads only required seed boundary and suffix | [reader.h:470](../gyldan-journal/include/gyldan/journal/reader.h#L470) |
| JRN-API-staging-resume | supported / static | Definite add failure permits fresh writer proof without reviving stopped writer | [writer.h:500](../gyldan-journal/include/gyldan/journal/writer.h#L500) |
| JRN-API-lifetime | supported / static | Caller serializes one writer and keeps borrowed lock/process collaborators alive | [writer.h:30](../gyldan-journal/include/gyldan/journal/writer.h#L30) |
| JRN-SETTLED-one-file-payload | supported / static | First build creates only first chain file; payload limit is 64 MiB | [format.h:316](../gyldan-journal/include/gyldan/journal/format.h#L316) |
| JRN-TEST-01 | partial / static | Common-header handoff: a root with an empty parent list and a unit UUID equal to its logical database UUID; a child with one parent; and distinct file | [journal_test.cpp:1648](../gyldan-journal/tests/journal_test.cpp#L1648) |
| JRN-TEST-02 | supported / static | Round trip: transactions of every size, interleaved, read back exactly, each with its commit's body. Among them a transaction with no records, a commi | [journal_test.cpp:443][S0600] |
| JRN-TEST-03 | partial / static | A power loss at every byte of a multi-frame commit, both syncs and the slot write: acknowledged commits are never lost. A provably unfinished suffix i | [journal_test.cpp:1023][S0601] |
| JRN-TEST-04 | supported / static | A journal cut at every byte, then opened to write: the file is cut back to the end of its last good frame only when that cut is proved safe. Then a ne | [journal_test.cpp:1054](../gyldan-journal/tests/journal_test.cpp#L1054) |
| JRN-TEST-05 | supported / static | Each case of JRN-46: bad bytes at the very end; bad bytes followed by frames of an unfinished commit; bad bytes followed by a whole committed transact | [journal_test.cpp:1084](../gyldan-journal/tests/journal_test.cpp#L1084) |
| JRN-TEST-06 | partial / static | Damage in every part of a frame and of the header, reported by name and position (JRN-70). A frame whose padding or reserved bytes are not zero is not | [journal_test.cpp:1564](../gyldan-journal/tests/journal_test.cpp#L1564) |
| JRN-TEST-07 | supported / static | The version of the records' encoding given at creation is given back by a reader and by a writer, whatever number it is (JRN-18). | [journal_test.cpp:443][S0600] |
| JRN-TEST-08 | partial / static | Each case of JRN-24, in journals built frame by frame so that every frame is sound and only the chunks are wrong. | [journal_test.cpp:1523](../gyldan-journal/tests/journal_test.cpp#L1523) |
| JRN-TEST-09 | partial / static | Each case of JRN-15 refused by name, by the reader and by the writer, with no transaction given. A file cut inside its header is one of them. | [journal_test.cpp:1671](../gyldan-journal/tests/journal_test.cpp#L1671) |
| JRN-TEST-10 | partial / static | A failed append, slot write, first sync and second sync at every point of a commit: each reports unknown outcome and stops the writer. Only a failed d | [journal_test.cpp:920][S0578] |
| JRN-TEST-11 | supported / static | A failed append while a record is added: the call fails with the I/O error, and no later reading gives that transaction as committed (JRN-81). | [journal_test.cpp:1001](../gyldan-journal/tests/journal_test.cpp#L1001) |
| JRN-TEST-12 | supported / static | After any run of commits, rollbacks, failed commits and openings to write, every transaction whose commit returned is still read, in order (JRN-6, JRN | [journal_test.cpp:1023][S0601] |
| JRN-TEST-13 | supported / static | A transaction dropped while open: an abort is read if anything of it was written, nothing if not, and nothing is written on a stopped writer (JRN-37). | [journal_test.cpp:488](../gyldan-journal/tests/journal_test.cpp#L488) |
| JRN-TEST-14 | supported / static | A record and a commit body too large for one payload, each refused by name with nothing written (JRN-39). | [journal_test.cpp:1124](../gyldan-journal/tests/journal_test.cpp#L1124) |
| JRN-TEST-15 | supported / static | Each case of JRN-71 refused by name. | [journal_test.cpp:443][S0600] |
| JRN-TEST-16 | supported / static | A UUID used again after its transaction ended (JRN-26). | [journal_test.cpp:443][S0600] |
| JRN-TEST-17 | supported / static | Opening a long journal reads a bounded number of bytes (JRN-50), counted on the file in memory. | [journal_test.cpp:1276](../gyldan-journal/tests/journal_test.cpp#L1276) |
| JRN-TEST-18 | supported / static | Corrupt or remove either end slot and both, including the newest slot after a successful commit. Full scanning never silently converts a lost protecte | [journal_test.cpp:545](../gyldan-journal/tests/journal_test.cpp#L545) |
| JRN-TEST-19 | supported / static | A valid end record pointing past EOF or to a damaged final commit reports damage; opening does not fall back to an older record and truncate it. | [journal_test.cpp:828](../gyldan-journal/tests/journal_test.cpp#L828) |
| JRN-TEST-20 | supported / static | Record operation order: data sync succeeds before the new slot is written; the slot sync succeeds before commit returns. Recovery restores a slot only | [journal_test.cpp:1334](../gyldan-journal/tests/journal_test.cpp#L1334) |
| JRN-TEST-21 | supported / static | End-record updates alternate between the two slots of JRN-54. A partial write changes neither the other slot nor any frame, and the sequence number an | [journal_test.cpp:1486](../gyldan-journal/tests/journal_test.cpp#L1486) |
| JRN-TEST-22 | supported / static | The outcome of a transaction asked of a reader of the whole journal and of one opened from a later position (JRN-45). | [journal_test.cpp:443][S0600] |
| JRN-TEST-23 | partial / static | A kept position asked about on a journal that ends there, one that runs past it and one that is shorter (JRN-61). | [journal_test.cpp:508][S0579] |
| JRN-TEST-24 | supported / static | A writer says where the durable commits end and which transaction's commit ends there: on a journal with no commit, after each commit, and when a long | [journal_test.cpp:1280](../gyldan-journal/tests/journal_test.cpp#L1280) |
| JRN-TEST-25 | supported / static | A fork, stood for by a process source that changes its value: every call on the writer and on an open transaction is refused by name, and destroying b | [journal_test.cpp:1144](../gyldan-journal/tests/journal_test.cpp#L1144) |
| JRN-TEST-26 | partial / static | A journal made through the catalogue: a creation interrupted at each point leaves no journal that is listed (JRN-16). | [journal_test.cpp:151](../gyldan-journal/tests/journal_test.cpp#L151) |
| JRN-TEST-27 | partial / static | A second writer refused: a second attempt to take the unit's lock fails with `LockBusy`, so no second writer is made (JRN-36). | [journal_test.cpp:1621](../gyldan-journal/tests/journal_test.cpp#L1621) |
| JRN-DEFER-group-commit | deferred / static | Shared barriers/group commit | [REQUIREMENTS.md:590][S0019] |
| JRN-DEFER-multiple-parents | deferred / static | Multiple-parent handle inheritance | [REQUIREMENTS.md:46][S0020] |
| JRN-DEFER-file-splitting | deferred / static | Journal rotation/splitting | [REQUIREMENTS.md:574][S0021] |
| JRN-QUAL-native-durability | unverified / static | Native platform/device durability acceptance | [VALIDATION.md:43][S0581] |

</details>

### gyldan-mapped

Snapshot: [dba14d8c1f2e](https://github.com/owebeeone/gyldan-mapped/commit/dba14d8c1f2ef0e2cff2a780483de8d45323b7a3). 69 defined prefixed IDs; 49 additional/local clauses.

69 numbered definitions inventoried: current source implements modern head/lineage/readiness, certificates, private frozen replay and physical target/control repair. Explicit deferrals and substantial prescribed test gaps remain; literal MAP-2 rerun coverage and reported MSVC19.33 Release creator-race/Pi qualification are incomplete. Confirmed root alpha-policy conflict: retained v1 segment reader. Old sealed-restart-missing text is documentation drift, not current implementation truth.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-mapped/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-mapped/dev-docs/API.md#L1); [ROOT_FORMAT_V2.md:1](../gyldan-mapped/dev-docs/ROOT_FORMAT_V2.md#L1); [SEALED_REPLAY.md:1](../gyldan-mapped/dev-docs/SEALED_REPLAY.md#L1); [DESIGN.md:1](../gyldan-mapped/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| MAP-2, MAP-TEST-01 | partial; qualification-gap; limits alpha completion claim; confidence high | Mapped reruns the exported 3-case GenerationModel, 4-case ProviderModel and AllocationConformance in both policies. It does not rerun every standalone Generations test; the primary requirement says every test, while DESIGN narrows the table to exported tests.<br>**Impact:** Literal MAP-2 acceptance coverage is incomplete; unsupported confidence can hide provider-specific failures in standalone pointer, descriptor, checkpoint and store-lifetime cases.<br>**Next:** Make applicable standalone tests provider-parametric and run on mapped worlds; justify genuinely heap-only tests against the authoritative requirement. Target: main, alpha; no backport assigned. | [mapped_test.cpp:867][S0238]; [gyldan-generations/generation_test.cpp:79][S0287]; [gyldan-generations/checkpoint_test.cpp:141](../gyldan-generations/tests/checkpoint_test.cpp#L141) |
| MAP-4, MAP-35 | unverified; qualification-gap; limits alpha completion claim; confidence high | Latest reported 83-check matrix leaves MSVC19.33 Release concurrent creation failing on NTFS/ReFS, reproduced on pre-fix Mapped; Pi Debug source consumer timed out and Pi Release produced no result. Archived all-profile 81-check capsule predates these changes.<br>**Impact:** Cross-platform works/exactly-one-creator acceptance is unresolved on those supported profiles. Report confirms failed validation, not a source-local race root cause.<br>**Next:** Investigate exact creation-case failure separately from seal synchronization and finish source-bound supported-target qualification. Target: main, alpha; no backport assigned. | [VALIDATION.md:20](../gyldan-mapped/dev-docs/VALIDATION.md#L20); [VALIDATION.md:28](../gyldan-mapped/dev-docs/VALIDATION.md#L28); [process_main.cpp:140][S0627] |
| MAP-TEST-02, MAP-TEST-03, MAP-TEST-04, MAP-TEST-05, MAP-TEST-06, MAP-TEST-08, MAP-TEST-11, MAP-TEST-15, MAP-TEST-16, MAP-TEST-20, MAP-TEST-21, MAP-TEST-22, MAP-TEST-23, MAP-TEST-25, MAP-TEST-26, MAP-TEST-27, MAP-TEST-28, MAP-TEST-29, MAP-TEST-30, MAP-TEST-31, MAP-TEST-33 | partial; qualification-gap; limits alpha completion claim; confidence high | The primary Tests required list includes more cases than the current mapped fixture bodies. Each omitted/partial subcase is retained in the corresponding inventory entry.<br>**Impact:** Partial native/provider acceptance remains for creator/attachment concurrency, full refusal/ancestry/restart cases, permissions, fault points and destructive reconstruction. No absent test alone is treated as an absent implementation.<br>**Next:** Close missing member checks and link exact current-snapshot Catalog/Shared tests for downstream-owned scenarios; do not assert blanket acceptance from suite pass counts. Target: main, alpha; no backport assigned. | [process_main.cpp:241](../gyldan-mapped/tests/process_main.cpp#L241); [mapped_test.cpp:751][S0629]; [failure_test.cpp:255][S0630] |
| MAP-91 | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Sealed-segment EOF trimming is outside first-build scope.<br>**Impact:** All first-build files retain full configured capacity.<br>**Next:** Retain as independently authorized future work; do not promote it into this alpha deliverable. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:305][S0022] |
| MAP-DEFER-oversized-variable | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Oversized allocations and variable-size retained reuse is outside first-build scope.<br>**Impact:** Objects larger than configured usable capacity are refused; callers configure capacity.<br>**Next:** Retain as independently authorized future work; do not promote it into this alpha deliverable. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:783][S0023] |
| MAP-DEFER-size-tuning | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Replay/restart-derived segment-size tuning is outside first-build scope.<br>**Impact:** Configured parameter is available; no automatic optimum/latency target is promised.<br>**Next:** Retain as independently authorized future work; do not promote it into this alpha deliverable. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:786][S0024] |
| MAP-DEFER-background-integrity | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Background sealed checksum sweeping is outside first-build scope.<br>**Impact:** Integrity CRC remains required at first use after restart.<br>**Next:** Retain as independently authorized future work; do not promote it into this alpha deliverable. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:791][S0025] |
| MAP-DEFER-multiple-parents | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Multiple-parent handle inheritance is outside first-build scope.<br>**Impact:** First build supports root/one-parent child; no inheritance precedence.<br>**Next:** Retain as independently authorized future work; do not promote it into this alpha deliverable. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:793][S0026] |
| MAP-DEFER-reclamation | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Space reclamation is outside first-build scope.<br>**Impact:** Retained segment/history storage is not reclaimed.<br>**Next:** Retain as independently authorized future work; do not promote it into this alpha deliverable. Target: main, alpha; no backport assigned. | [REQUIREMENTS.md:757][S0027] |
| MAP-DEFER-runtime-ABI | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Shared registry ABI for independently loaded runtimes is outside first-build scope.<br>**Impact:** A normally linked process shares the registry; independent runtime copies need separate embedding support.<br>**Next:** Retain as independently authorized future work; do not promote it into this alpha deliverable. Target: main, alpha; no backport assigned. | [API.md:175][S0028] |
| MAP-POLICY-alpha-compatibility | partial; defect; limits alpha completion claim; confidence high | Mapped retains the earlier v1 data-segment reader and registers it alongside v2; API and sealed replay docs explicitly say v1 remains readable. This conflicts with the root no-earlier-alpha-compatibility policy.<br>**Impact:** Extra legacy format surface is retained without current authorization and older segments provide no restart certificate. This is a policy conformance defect, not evidence corrupt segments are accepted.<br>**Next:** Remove older-alpha reader/encoder/acceptance paths and update current callers, tests and format documentation together under the established policy. Target: main, alpha; no backport assigned. | [segment_header.h:97][S0631]; [segment_header.h:205](../gyldan-mapped/include/gyldan/mapped/segment_header.h#L205); [checkpoint_certificate_test.cpp:233](../gyldan-mapped/tests/checkpoint_certificate_test.cpp#L233); [API.md:167](../gyldan-mapped/dev-docs/API.md#L167) |
| MAP-DOC-sealed-replay-status | superseded; documentation-drift; no additional alpha gate asserted; confidence high | ROOT_FORMAT_V2.md still says adoption/exact repair remain required work; the proposal also distinguishes root-v2-only checkpoint from later work. Current SEALED_REPLAY.md and source implement the mechanisms. Requirements open decisions also still point to one-tier/mixed-table decisions that MAP-53/current provider integration settle.<br>**Impact:** Readers may incorrectly report SHR/MAP provider mechanisms missing, or treat settled provider seams as authorization for redesign. Shared assembled acceptance still needs its own evidence.<br>**Next:** Label old statements by checkpoint and cross-link the current implementation/evidence; preserve distinction from complete Shared/hardware qualification. Target: main, alpha; no backport assigned. | [ROOT_FORMAT_V2.md:163](../gyldan-mapped/dev-docs/ROOT_FORMAT_V2.md#L163); [REQUIREMENTS.md:804](../gyldan-mapped/dev-docs/REQUIREMENTS.md#L804); [frozen_replay.h:491][S0637]; [physical_recovery.h:154][S0638] |
| MAP-QUAL-power-loss | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Native functional and simulated-crash tests do not establish actual controller/device power-cut survival; archived 81-check provider matrix is source-capsule-specific and not current sanitizer evidence.<br>**Impact:** Do not infer hardware durability or whole-current-workspace matrix success. Files Windows recursive-directory capability limit remains external and explicit.<br>**Next:** Keep device/Files qualifications explicit; qualify the requested supported source/targets when separately authorized. Target: main, alpha; no backport assigned. | [VALIDATION.md:63](../gyldan-mapped/dev-docs/VALIDATION.md#L63); [VALIDATION.md:76][S0640] |

Validation limits:

- Static read-only audit only; no product/dependency changes, builds, executions, remote hosts or commits. Both heads match SNAPSHOT.json.
- Latest reported 83-check seal regression source capsule 491f1034 has passing MSVC19.44/WSL/macOS configurations, incomplete MSVC19.33 Release and Pi results. No new full pass is inferred from the older all-profile 81-check bfdf2b78 matrix.
- No current provider sanitizer result, physical power-cut result or native Intel hardware result is claimed. Rosetta is Apple Silicon translation; Mac filesystem type not asserted by archived profiles.
- Mapped mechanisms do not alone prove Shared source admission, replay scheduling, active-set choice, retained-file exclusion or complete journal-only reconstruction. Those consumers/dependencies are reference-only.
- Native persistent object behavior is tested for selected Base/Store-compatible layouts; no universal ISO C++ arbitrary-class persistence proof. Registry memory usage and independent-runtime ABI are documented design/embedding limits, not unmet measured performance requirements.

<details>
<summary>Complete coverage ledger: 118 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| MAP-1 | supported / static | It names no idea of the model. | [segment_files.h:14][S0641] |
| MAP-2 | partial / static | It meets the `WritableSpace` and `DatabaseSpace` concepts of gyldan-generations, and says what it knows of a segment in the form that repository gives | [segment_files.h:25](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L25) |
| MAP-3 | supported / static | It makes no operating-system call of its own | [segment_files.h:14][S0641] |
| MAP-4 | unverified / static | It works on macOS, Linux and Windows. | [processes.cmake:25](../gyldan-mapped/tests/processes.cmake#L25) |
| MAP-5 | supported / static | One open can be used by any number of threads at once | [segment_files.h:363][S0644] |
| MAP-6 | supported / static | It takes no lock | [segment_files.h:14][S0641] |
| MAP-7 | supported / static | It supplies the catalogue's kind-header readers for segment and root files (CAT-23) | [segment_header.h:45][S0645] |
| MAP-8 | supported / static | Every root and segment file carries the catalogue's logical database UUID, its own file UUID, its owning handle/unit UUID and the list of that handle' | [segment_files.h:171][S0646] |
| MAP-10 | supported / static | A segment is one file | [segment_header.h:45][S0645] |
| MAP-11 | supported / static | The segment's own header holds its number, its tier, its original capacity, a checksum of those three (MAP-87), and its seal. | [segment_header.h:45][S0645] |
| MAP-12 | supported / static | A segment's file is made whole at its original capacity, with its storage allocated (FILES-43 of gyldan-files) | [segment_files.h:506][S0647] |
| MAP-13 | supported / static | A segment's number, tier and original capacity are fixed for its life | [segment_files.h:506][S0647] |
| MAP-14 | supported / static | Segment numbers belong to one segment space (MAP-53) in one open of a database | [segment_files.h:363][S0644] |
| MAP-15 | supported / static | Opening a handle/unit maps every existing segment in that handle's selected working set before exposing the usable handle | [segment_files.h:363][S0644] |
| MAP-16 | supported / static | Segment files are created through gyldan-catalog, so a segment never exists under its name half written | [segment_files.h:171][S0646] |
| MAP-80 | supported / static | Every segment of a unit uses its configured size in the first build | [segment_files.h:506][S0647] |
| MAP-81 | supported / static | A segment's size is one that gyldan-generations allows (GEN-102 there): a whole number of its size units, at least one, and no more than the largest o | [segment_files.h:506][S0647] |
| MAP-88 | supported / static | The size unit of gyldan-generations is a whole number of the mapping units of gyldan-files (FILES-49 there), so every size a segment may have can be m | [segment_files.h:506][S0647] |
| MAP-89 | supported / static | A segment is mapped at an address that is a multiple of the address table's slice size (MAP-17), and the addresses from its physical mapped end up to  | [segment_files.h:506][S0647] |
| MAP-82 | supported / static | Before a segment file is mapped, its original capacity is validated against MAP-80/81 and physical length must equal that full configured capacity, wh | [segment_files.h:506][S0647] |
| MAP-83 | supported / static | When segment creation fails and cleanup succeeds, the open is unchanged, the number stays free, and no created file or leftover remains | [segment_files.h:506][S0647] |
| MAP-84 | supported / static | Leftovers of segment creations that were interrupted are removed by the holder of the writer's lock of the unit the segments belong to, when gyldan-sh | [segment_files.h:506][S0647] |
| MAP-85 | supported / static | An open can say whether it has mapped a given segment, without mapping it | [segment_files.h:363][S0644] |
| MAP-17 | supported / static | It supplies the table gyldan-generations uses to find the segment file that holds a given address (GEN-13 and GEN-18 there) | [address_table.h:20][S0648] |
| MAP-18 | supported / static | Mapping a segment enters its whole range in the table, and only once the segment is fully set up, so a lookup never finds a segment that is half made | [segment_files.h:363][S0644] |
| MAP-19 | supported / static | The table itself is address space reserved through gyldan-files and uses physical memory only for the slices that hold segments | [address_table.h:20][S0648] |
| MAP-20 | supported / static | The next segment's file is made before it is needed, so that no commit waits for a file to be made | [segment_files.h:506][S0647] |
| MAP-21 | supported / static | Durable sealing uses this order while the segment's mapping remains read-only: 1 | [segment_files.h:1313][S0649] |
| MAP-22 | supported / static | The seal record is in the header at the front of the file | [segment_header.h:45][S0645] |
| MAP-23 | supported / static | The seal record holds a mark that the segment is sealed, the length of its contents, a CRC-32C checksum of its contents, the number of MAP-29, and a s | [segment_header.h:45][S0645] |
| MAP-24 | supported / static | A seal record that fails its own checksum means the segment is not sealed | [segment_header.h:45][S0645] |
| MAP-25 | supported / static | A sealed segment is mapped read-only by every process, including the writer | [segment_files.h:1313][S0649] |
| MAP-26 | supported / static | Sealing does not hold up commits | [segment_files.h:1313][S0649] |
| MAP-27 | supported / static | A segment is sealed only when gyldan-generations asks for it, which is when a transaction is published: every segment that lies wholly below the segme | [segment_files.h:1313][S0649] |
| MAP-28 | supported / static | A transaction that is abandoned, by a rollback or by the death of its writer, leaves its segments unsealed and their files in place | [segment_files.h:1313][S0649] |
| MAP-29 | supported / static | A seal record also holds the number of the published transaction that sealed the segment: the number of the generation whose publication sealed it | [segment_files.h:1313][S0649] |
| MAP-86 | supported / static | No open keeps a writable mapping of a sealed segment for long | [segment_files.h:1313][S0649] |
| MAP-90 | supported / static | After the seal's final sync succeeds, the provider asks gyldan-files to make that same physical file read-only in the filesystem | [segment_files.h:1313][S0649] |
| MAP-91 | deferred / static | **Deferred:** sealed-segment EOF trimming is not part of the first build; every segment retains its configured full length for life | [REQUIREMENTS.md:305][S0022] |
| MAP-30 | supported / static | The word that names the current generation of a unit is kept in a file that is never sealed, and is mapped by every process that opens the unit. | [segment_files.h:1482][S0650] |
| MAP-31 | supported / static | That file also records what the mapped state depends on being true: the boot of the system it was last written in, and whether it has been replaced | [segment_files.h:1482][S0650] |
| MAP-32 | supported / static | No file records a byte order, and none is refused for one | [segment_header.h:45][S0645] |
| MAP-33 | supported / static | That file is the unit's root file | [segment_files.h:171][S0646] |
| MAP-34 | supported / static | A root file is created with the first generation already published and with no boot recorded, and appears under its name only when that is so | [segment_files.h:171][S0646] |
| MAP-35 | unverified / static | Creating a unit's files is a call made by the holder of the unit's writer's lock (MAP-6; SHR-69 of gyldan-shared) | [segment_files.h:171][S0646] |
| MAP-36 | supported / static | A root file that is damaged, is of another kind, or is of a format this code does not know is refused by name (MAP-70), as a segment is. | [segment_files.h:171][S0646] |
| MAP-37 | supported / static | An affected unit is unavailable for ordinary current reads and new transactions while its working state is being rebuilt | [segment_files.h:1482][S0650] |
| MAP-87 | supported / static | gyldan-mapped protects its two kinds' own headers itself: the common header's checksum does not cover them (CAT-14 of gyldan-catalog) | [segment_header.h:45][S0645] |
| MAP-92 | supported / static | Root transaction heads alternate in the first two absolute 4 KiB blocks, preserving Catalog's immutable common bytes | [root_codec.h:224](../gyldan-mapped/include/gyldan/mapped/root_codec.h#L224) |
| MAP-93 | supported / static | Replacement persists validated monotone incarnation, exact predecessor identity, activation intent and exact successor evidence in independently prote | [segment_files.h:1714](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1714) |
| MAP-94 | supported / static | Public typed root inspection revalidates a Catalog observation's physical identity, immutable common bytes and root format and exposes the actual allo | [segment_header.h:258](../gyldan-mapped/include/gyldan/mapped/segment_header.h#L258) |
| MAP-95 | supported / static | Catch-up of an already-active incarnation gates ordinary current captures while applying privately and prepares a final nonthrowing readiness release  | [segment_files.h:1625](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1625) |
| MAP-40 | supported / static | Segment files are not made durable at each commit | [segment_files.h:1482][S0650] |
| MAP-41 | supported / static | A sealed segment is trusted by its seal: after a restart of the system it is used as it is if its contents match the checksum in its seal record | [segment_files.h:1482][S0650] |
| MAP-42 | supported / static | The source of the current boot is a collaborator, so a test can simulate a restart. | [segment_files.h:1482][S0650] |
| MAP-43 | supported / static | When a unit's files are replaced by a rebuild, the unit's old root file is marked as replaced first | [segment_files.h:1482][S0650] |
| MAP-44 | supported / static | The current boot is recorded by the holder of the unit's writer's lock, before the store that makes a generation visible, whenever the boot recorded d | [segment_files.h:1482][S0650] |
| MAP-45 | supported / static | The replaced mark is written and read atomically, and is never cleared: files once replaced are never trusted again | [segment_files.h:1482][S0650] |
| MAP-46 | supported / static | Everything gyldan-mapped keeps is derived | [segment_files.h:14][S0641] |
| MAP-50 | supported / static | Each segment records its tier | [segment_header.h:45][S0645] |
| MAP-51 | supported / static | Segments of several tiers can be open together in one open of a database. | [segment_files.h:171][S0646] |
| MAP-52 | supported / static | Each unit of a database, which is one part that is written independently with a writer's lock of its own (CAT-17 of gyldan-catalog), has its own root  | [segment_files.h:171][S0646] |
| MAP-53 | supported / static | One segment space holds one independently published unit/tier, with its own segment-number series, publication word and allocation mark | [segment_files.h:171][S0646] |
| MAP-60 | supported / static | A process that only reads maps every segment file read-only. | [segment_files.h:1482][S0650] |
| MAP-61 | supported / static | A read-only open writes nothing: not to a segment file, not to a root file, and no boot record or replaced mark | [segment_files.h:1482][S0650] |
| MAP-62 | supported / static | An open made while a rebuild is putting new files in the place of a unit's old ones maps files of one set only | [segment_files.h:1482][S0650] |
| MAP-63 | supported / static | Closing an open, or letting go of it in any other way, writes nothing to any file and changes nothing that is shared | [segment_files.h:1482][S0650] |
| MAP-70 | supported / static | Each way a database or a segment can be refused has a name: missing; already there; not a segment; a segment of another kind; a format this code does  | [segment_files.h:254][S0655] |
| MAP-71 | supported / static | A file that cannot be looked at, opened or mapped because the system failed, for want of permission or of address space, say, is reported as the I/O e | [segment_files.h:254][S0655] |
| MAP-TEST-01 | partial / static | Every test of gyldan-generations, on segment files. | [mapped_test.cpp:867][S0238] |
| MAP-TEST-02 | partial / static | Segment files stay at configured full capacity through creation, abort, reuse, sealing and reopen. Refuse every short or oversized physical file befor | [mapped_test.cpp:576][S0656] |
| MAP-TEST-03 | partial / static | Pause after publication but before another open receives an exact seal extent. Its validated full-length provisional view retains snapshot checks and  | [mapped_test.cpp:677][S0657] |
| MAP-TEST-04 | partial / static | Creating and opening again: a new unit has its first generation published and no boot recorded (MAP-34). Opening maps all existing segments of that se | [mapped_test.cpp:541][S0658] |
| MAP-TEST-05 | partial / static | A file that the system will not open is reported as an I/O error, not as a refusal (MAP-71). | [failure_test.cpp:288][S0245] |
| MAP-TEST-06 | partial / static | Sizes: each size MAP-81 refuses, and a number that is taken, each refused with gyldan-generations' reason and with the number still free after a refus | [mapped_test.cpp:623](../gyldan-mapped/tests/mapped_test.cpp#L623) |
| MAP-TEST-07 | supported / static | A segment unmapped and mapped again at another address: a runtime pointer kept across it still names the same object, as the test of GEN-28 of gyldan- | [mapped_test.cpp:635][S0242] |
| MAP-TEST-08 | partial / static | A full disk, simulated by making the file's creation fail: the error comes from making the segment, and nothing is left (MAP-12, MAP-83). | [failure_test.cpp:255][S0630] |
| MAP-TEST-09 | supported / static | A segment creation that fails at the step that gives the file its name: the open is unchanged, the error is an I/O error, no file or leftover remains  | [failure_test.cpp:255][S0630] |
| MAP-TEST-10 | supported / static | Fail cleanup after the original create failure. Preserve both causes and report known paths/identities and namespace uncertainty. Exercise a valid com | [failure_test.cpp:269](../gyldan-mapped/tests/failure_test.cpp#L269) |
| MAP-TEST-11 | partial / static | Leftovers: making a segment removes no planted leftover and no planted file whose name is nearly a leftover's (MAP-84). | [mapped_test.cpp:576][S0656] |
| MAP-TEST-12 | supported / static | One database opened twice in one process: two mappings of the same bytes, at different addresses (MAP-14). | [mapped_test.cpp:541][S0658] |
| MAP-TEST-13 | supported / static | Two units of one database: each has its own root file, the same segment number names a different file in each, a writer of each publishes while the ot | [mapped_test.cpp:693][S0661] |
| MAP-TEST-14 | supported / static | The address table answers for the first and the last byte of a segment's range, not for the byte after it, and answers "none" for an address outside e | [mapped_test.cpp:635][S0242] |
| MAP-TEST-15 | partial / static | Threads of one process creating the same unit's files at once, for many rounds: one wins each round and no leftover remains. Lookups run beside segmen | [process_main.cpp:140][S0627] |
| MAP-TEST-16 | partial / static | Real processes: - readers in other processes following a writer, each generation whole; - a writer killed at every point of a commit, and what the nex | [process_main.cpp:185](../gyldan-mapped/tests/process_main.cpp#L185) |
| MAP-TEST-17 | supported / static | Sealing: a power loss simulated at each step of MAP-21 leaves an unsealed segment or a complete valid seal, never a seal trusted over undurable body b | [mapped_test.cpp:479](../gyldan-mapped/tests/mapped_test.cpp#L479) |
| MAP-TEST-18 | supported / static | The seal worker flushes the immutable body through its read-only mapping, writes only the kind seal through the file handle, syncs that handle and the | [failure_test.cpp:311](../gyldan-mapped/tests/failure_test.cpp#L311) |
| MAP-TEST-19 | supported / static | Sealing happens only at publication: a transaction that rolls into a new segment and is then rewound or abandoned seals nothing (MAP-27). A seal recor | [mapped_test.cpp:576][S0656] |
| MAP-TEST-20 | partial / static | A segment that one process has mapped for writing and another seals: after the first is asked to look for seals, its mapping is read-only at the same  | [mapped_test.cpp:677][S0657] |
| MAP-TEST-21 | partial / static | Change or copy filesystem permissions independently of bytes. Read-only files with damaged or absent seals still fail normal trust checks; writable fi | [mapped_test.cpp:751][S0629] |
| MAP-TEST-22 | partial / static | The kinds' own headers: a segment whose number, tier or size is damaged is refused as damaged though its common header checks; a boot record that fail | [mapped_test.cpp:392](../gyldan-mapped/tests/mapped_test.cpp#L392) |
| MAP-TEST-23 | partial / static | After one process opens a handle, another grows it with a new segment. Direct stored and runtime pointer access in the first process maps that target  | [failure_test.cpp:288][S0245] |
| MAP-TEST-24 | supported / static | After a restart, opening maps the existing selected set without verifying every body. An unverified mapped body has no usable address registration; fi | [mapped_test.cpp:751][S0629] |
| MAP-TEST-25 | partial / static | Fail initial handle mapping after some segments were admitted; expose no usable partial handle, release only its newly owned mappings/registrations an | [failure_test.cpp:255][S0630] |
| MAP-TEST-26 | partial / static | A simulated restart: the state is reported as not trusted, and so is a root file with no boot recorded (MAP-41). The boot is recorded before a generat | [mapped_test.cpp:48](../gyldan-mapped/tests/mapped_test.cpp#L48) |
| MAP-TEST-27 | partial / static | A rebuild under a reader: the reader is told the files were replaced. A segment that goes missing or changes after the mark is refused as replaced, fi | [mapped_test.cpp:609](../gyldan-mapped/tests/mapped_test.cpp#L609) |
| MAP-TEST-28 | partial / static | Mark a unit rebuilding before replay, pause at every intermediate replay publication, and attempt read-only open, a current read and a transaction sta | [mapped_test.cpp:229][S0668] |
| MAP-TEST-29 | partial / static | Root and child creation copy the same direct-parent list into every root and segment header, including precreated and replacement files. Accept a root | [mapped_test.cpp:693][S0661] |
| MAP-TEST-30 | partial / static | A read-only open of a unit whose files are sound, missing, damaged, not trusted and replaced in turn: each is reported by its name, and no byte of any | [mapped_test.cpp:797][S0669] |
| MAP-TEST-31 | partial / static | Opens made again and again while another process replaces a unit's files: each is refused as replaced or rebuilding, reports the state as not trusted, | [mapped_test.cpp:229][S0668] |
| MAP-TEST-32 | supported / static | Closing an open changes no byte of any file (MAP-63). | [mapped_test.cpp:797][S0669] |
| MAP-TEST-33 | partial / static | A unit's segment files and root file deleted: the unit's files are created again, and nothing asks for anything the deleted files held (MAP-46). | [physical_recovery_test.cpp:165](../gyldan-mapped/tests/physical_recovery_test.cpp#L165) |
| MAP-TEST-34 | supported / static | A write through a read-only mapping faults. | [mapped_test.cpp:670](../gyldan-mapped/tests/mapped_test.cpp#L670) |
| MAP-API-capacity-admission | supported / static | Explicit complete allocation plan before application; named shortage retry | [segment_files.h:1011](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1011) |
| MAP-API-certificates | supported / static | Owner-bound origin/certificate format and metadata-only inspection | [segment_certificate.h:1](../gyldan-mapped/include/gyldan/mapped/segment_certificate.h#L1) |
| MAP-API-frozen-restart-repair | supported / static | Private boundary replay and isolated target replacement | [frozen_replay.h:491][S0637] |
| MAP-API-physical-control | supported / static | Same-set physical control retirement/installation preserves logical lineage | [physical_recovery.h:154][S0638] |
| MAP-API-object-lifetime | supported / static | Persistent objects obey Base/Store/layout restrictions | [process_main.cpp:29](../gyldan-mapped/tests/process_main.cpp#L29) |
| MAP-API-authority-retention | supported / static | Owner dispatches worker and retains captured backing across reconstruction | [segment_files.h:1599](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1599) |
| MAP-DEFER-oversized-variable | deferred / static | Oversized allocations and variable-size retained reuse | [REQUIREMENTS.md:783][S0023] |
| MAP-DEFER-size-tuning | deferred / static | Replay/restart-derived segment-size tuning | [REQUIREMENTS.md:786][S0024] |
| MAP-DEFER-background-integrity | deferred / static | Background sealed checksum sweeping | [REQUIREMENTS.md:791][S0025] |
| MAP-DEFER-multiple-parents | deferred / static | Multiple-parent handle inheritance | [REQUIREMENTS.md:793][S0026] |
| MAP-DEFER-reclamation | deferred / static | Space reclamation | [REQUIREMENTS.md:757][S0027] |
| MAP-DEFER-runtime-ABI | deferred / static | Shared registry ABI for independently loaded runtimes | [API.md:175][S0028] |
| MAP-POLICY-alpha-compatibility | partial / static | No earlier-alpha legacy readers | [segment_header.h:97][S0631] |
| MAP-DOC-sealed-replay-status | superseded / static | Root-v2 document says required sealed adoption/repair remains future work | [frozen_replay.h:491][S0637] |
| MAP-QUAL-power-loss | unverified / static | Physical power-loss and exact current-snapshot qualification | [VALIDATION.md:76][S0640] |

</details>

### gyldan-core

Snapshot: [9382a1642227](https://github.com/owebeeone/gyldan-core/commit/9382a164222777badd9b8cc618332f8c4fd4d435). 131 defined prefixed IDs; 17 additional/local clauses.

131 defined IDs inventoried. Foundation, shared Query AST, generated canonical owning codec, provider/history/cursor facades and concrete provider registrations exist. Findings distinguish pending base/derived order defect, incomplete portable conformance, narrow literal model/number-boundary drift, conflicting no-key/store-absence contracts, open global ordering and explicit future features. Supported means static source/test-body evidence, not blanket current certification.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-core/dev-docs/REQUIREMENTS.md#L1); [PROVIDER_API.md:1](../gyldan-core/dev-docs/PROVIDER_API.md#L1); [HISTORY_API.md:1](../gyldan-core/dev-docs/HISTORY_API.md#L1); [RECORD_ENCODING.md:1](../gyldan-core/dev-docs/RECORD_ENCODING.md#L1); [QUERY_BINDING_API.md:1](../gyldan-core/dev-docs/QUERY_BINDING_API.md#L1); [STAGING_IO_RECOVERY.md:1](../gyldan-core/dev-docs/STAGING_IO_RECOVERY.md#L1); [FOUNDATION_API.md:1](../gyldan-core/dev-docs/FOUNDATION_API.md#L1); [DESIGN.md:1](../gyldan-core/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| CORE-70, CORE-72, UNNUMBERED-tests-required-conformance | partial; qualification-gap; limits alpha completion claim; confidence high | The reusable suite has one removal merge and narrow query/schema cases. It omits mandatory portable cases for each CORE-100..109 merge behavior/refusal, two-level recorded historical bases, nested query refusals/default/ranges, full multiple-parent/conflict/default schema rules, and reopened queries/ancestry/merge/creation order. New CORE-147/148 operations are not exercised there. Backend-specific tests cover many behaviors, but do not complete this package-owned reusable suite. The cycle assertion uses key self rather than target UUID text and accepts any ValueError; invalid-key rejection can satisfy it without testing a cycle.<br>**Impact:** Passing all 16 reusable cases does not establish every promised first-build rule on a new provider; acceptance coverage is incomplete, rather than all omitted features being absent.<br>**Next:** Extend reusable coverage to the explicit checklist and require Memory/Shared executions; add capability worlds for provider faults Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1024](../gyldan-core/dev-docs/REQUIREMENTS.md#L1024); [suite.h:304](../gyldan-core/include/gyldan/core/conformance/suite.h#L304); [suite.h:324](../gyldan-core/include/gyldan/core/conformance/suite.h#L324); [suite.h:391][S0687] |
| CORE-121 | partial; defect; limits alpha completion claim; confidence high | ModelView::instances_of starts with exact_instances(base), which already includes pending base creations, then appends exact_instances for derived concepts. An uncommitted base instance therefore precedes a committed derived instance. Pending matches are grouped by concept rather than transaction call order. Query capture preserves this enumeration.<br>**Impact:** Base-concept listings during transactions violate the explicit pending-after-committed rule independently of unresolved cross-handle global ordering.<br>**Next:** Collect committed matches before pending matches and add a mixed base/derived pending-order regression Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:437](../gyldan-core/dev-docs/REQUIREMENTS.md#L437); [gyldan-engine/model_view.h:306][S0689]; [gyldan-engine/query.h:284](../gyldan-engine/include/gyldan/engine/query.h#L284) |
| CORE-54 | unverified; contract-gap; limits alpha completion claim; confidence high | Core says no-key orders first and listed keys include entries holding values. ENG-113 expressly excludes scalar no-key slots, and ModelView::keys filters them. The Core suite only tests keyed entries.<br>**Impact:** Normative documents disagree on whether keys() enumerates a scalar slot; keyed-entry ordering itself is supported.<br>**Next:** Reconcile Core and Engine scalar enumeration contracts before claiming full CORE-54 acceptance Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:511](../gyldan-core/dev-docs/REQUIREMENTS.md#L511); [gyldan-engine/REQUIREMENTS.md:651](../gyldan-engine/dev-docs/REQUIREMENTS.md#L651); [gyldan-engine/model_view.h:241](../gyldan-engine/include/gyldan/engine/model_view.h#L241) |
| CORE-111 | unverified; contract-gap; limits alpha completion claim; confidence high | CORE-111 requires key error before a store property was set. The public surface has only optional try_get_store and no raising get_store; the conformance body expressly expects absence on the earlier fixed view.<br>**Impact:** Requirements and executable acceptance specify incompatible historical store-absence behavior.<br>**Next:** Set and align the missing historical store-value contract across requirements, API and suite Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:627](../gyldan-core/dev-docs/REQUIREMENTS.md#L627); [handle.h:274](../gyldan-core/include/gyldan/core/handle.h#L274); [suite.h:239](../gyldan-core/include/gyldan/core/conformance/suite.h#L239) |
| CORE-109, UNNUMBERED-open-decision-10 | unverified; contract-gap; limits alpha completion claim; confidence high | CORE-109 promises placement by first creation rather than commit order, while decision 10 questions whether it stands. The merge planner preserves child own_creations ordering; destination ModelLayout::create allocates fresh local ordinals during application, so merged older child instances do not insert before already-present later parent creations.<br>**Impact:** Relative child closure order/replay stability exists; CORE-109 remains an unresolved current contract and limits an unqualified completion claim. Its stronger global first-creation promise cannot be marked achieved; no global-order implementation authorized before decision 10 resolved.<br>**Next:** Resolve decision 10 and align the authoritative current contract with its acceptance criteria; no global-order implementation authorized before decision 10 resolved. No redesign is mandated by this audit. Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:367](../gyldan-core/dev-docs/REQUIREMENTS.md#L367); [REQUIREMENTS.md:1214][S0698]; [gyldan-engine/merge.h:281](../gyldan-engine/include/gyldan/engine/merge.h#L281); [gyldan-engine/model_layout.h:259][S0700]; [gyldan-engine/merge_test.cpp:283](../gyldan-engine/tests/merge_test.cpp#L283) |
| CORE-2 | partial; contract-gap; limits alpha completion claim; confidence high | The pure-virtual facade has no backend dependency, but public Core ValueFault::invalid_segment_size and its diagnostic name a segment. CORE-2 explicitly prohibits storage ideas including segments.<br>**Impact:** Narrow model-interface boundary drift; no functional database failure demonstrated.<br>**Next:** Reconcile ownership of backend-opening faults with model-only public interface rule Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:83](../gyldan-core/dev-docs/REQUIREMENTS.md#L83); [errors.h:31](../gyldan-core/include/gyldan/core/errors.h#L31); [errors.h:123](../gyldan-core/include/gyldan/core/errors.h#L123) |
| CORE-17 | partial; contract-gap; limits alpha completion claim; confidence high | ChangeNumberCodec::from_external delegates to equally public NumericCodec::from_external<ChangeNumber>; the foundation test uses both. CORE-17 literally requires one named function and no other integer construction entry.<br>**Impact:** The type-safe named boundary works, but the unique-function contract is stronger than the delivered API; no truncation/runtime failure shown.<br>**Next:** Choose the authoritative unique-boundary or generic-codec contract and align them Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:215](../gyldan-core/dev-docs/REQUIREMENTS.md#L215); [numbers.h:125](../gyldan-core/include/gyldan/core/numbers.h#L125); [numbers.h:153](../gyldan-core/include/gyldan/core/numbers.h#L153); [foundation_test.cpp:380](../gyldan-core/tests/foundation_test.cpp#L380) |
| CORE-43, CORE-44, CORE-45, CORE-46 | superseded; contract-gap; no additional alpha gate asserted; confidence high | These four IDs explicitly moved semantics to Query QRY-10..13; Core delegates AST/evaluator and retains provider conformance obligations.<br>**Impact:** Not missing Core implementations.<br>**Next:** Keep cross-links and count IDs as superseded Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:471](../gyldan-core/dev-docs/REQUIREMENTS.md#L471); [condition.h:17][S0710] |
| UNNUMBERED-deferred-multiple-handles | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Multiple-parent handle inheritance is explicitly deferred.<br>**Impact:** Optional future feature; not an alpha prerequisite.<br>**Next:** Keep this out of current-alpha prerequisites; design/qualify in separately authorized future work Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1154][S0029] |
| UNNUMBERED-deferred-query-indexes | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Index-backed query execution and optional concept-instance index is explicitly deferred.<br>**Impact:** Optional future feature; not an alpha prerequisite.<br>**Next:** Keep this out of current-alpha prerequisites; design/qualify in separately authorized future work Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1160][S0030] |
| UNNUMBERED-deferred-historical-indexed-query | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Historical query policy once indexes execute queries is explicitly deferred.<br>**Impact:** Optional future feature; not an alpha prerequisite.<br>**Next:** Keep this out of current-alpha prerequisites; design/qualify in separately authorized future work Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1169][S0031] |
| UNNUMBERED-open-decision-2 | unverified; documentation-drift; no additional alpha gate asserted; confidence high | Current requirements leave this policy open; current source/tests already embody a choice.<br>**Impact:** Policy-dependent acceptance cannot be concluded; no broader policy is invented as an alpha prerequisite.<br>**Next:** Record the authoritative policy and align documents/tests without treating discovery as authorization for redesign Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1182](../gyldan-core/dev-docs/REQUIREMENTS.md#L1182); [gyldan-engine/schema_test.cpp:160][S0712]; [DESIGN.md:140](../gyldan-core/dev-docs/DESIGN.md#L140) |
| UNNUMBERED-open-decision-3 | unverified; documentation-drift; no additional alpha gate asserted; confidence high | Current requirements leave this policy open; current source/tests already embody a choice.<br>**Impact:** Policy-dependent acceptance cannot be concluded; no broader policy is invented as an alpha prerequisite.<br>**Next:** Record the authoritative policy and align documents/tests without treating discovery as authorization for redesign Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1187](../gyldan-core/dev-docs/REQUIREMENTS.md#L1187); [gyldan-engine/merge_test.cpp:340][S0715] |
| UNNUMBERED-open-decision-4 | unverified; documentation-drift; no additional alpha gate asserted; confidence high | Current requirements leave this policy open; current source/tests already embody a choice.<br>**Impact:** Policy-dependent acceptance cannot be concluded; no broader policy is invented as an alpha prerequisite.<br>**Next:** Record the authoritative policy and align documents/tests without treating discovery as authorization for redesign Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1191](../gyldan-core/dev-docs/REQUIREMENTS.md#L1191); [gyldan-engine/merge_test.cpp:340][S0715] |
| UNNUMBERED-open-decision-7 | unverified; contract-gap; no additional alpha gate asserted; confidence high | Current requirements leave this policy open.<br>**Impact:** Policy-dependent acceptance cannot be concluded; no broader policy is invented as an alpha prerequisite.<br>**Next:** Record the authoritative policy and align documents/tests without treating discovery as authorization for redesign Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1203][S0717] |
| UNNUMBERED-open-decision-11 | unverified; contract-gap; no additional alpha gate asserted; confidence high | Current requirements leave this policy open; current source/tests already embody a choice.<br>**Impact:** Policy-dependent acceptance cannot be concluded; no broader policy is invented as an alpha prerequisite.<br>**Next:** Record the authoritative policy and align documents/tests without treating discovery as authorization for redesign Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1223](../gyldan-core/dev-docs/REQUIREMENTS.md#L1223); [gyldan-engine/database.h:165][S0719] |
| UNNUMBERED-open-decision-12 | unverified; documentation-drift; no additional alpha gate asserted; confidence high | Current requirements leave this policy open; current source/tests already embody a choice.<br>**Impact:** Policy-dependent acceptance cannot be concluded; no broader policy is invented as an alpha prerequisite.<br>**Next:** Record the authoritative policy and align documents/tests without treating discovery as authorization for redesign Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1228](../gyldan-core/dev-docs/REQUIREMENTS.md#L1228); [gyldan-engine/schema.h:455][S0721]; [gyldan-engine/schema_test.cpp:199](../gyldan-engine/tests/schema_test.cpp#L199) |
| UNNUMBERED-instance-deletion | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Deletion has no public operation and is explicitly out of current Core scope.<br>**Impact:** Optional future model feature.<br>**Next:** Retain separate future design work Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1130][S0032] |
| UNNUMBERED-open-decision-9 | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Requirements ask whether to expose changed properties, while provider API/facade already expose changed_properties(LayerChange).<br>**Impact:** Readers can misclassify delivered functionality as still absent/undecided.<br>**Next:** Update decision record to delivered API and link provider qualification Target: main, alpha; no backport target assigned. | [REQUIREMENTS.md:1212](../gyldan-core/dev-docs/REQUIREMENTS.md#L1212); [PROVIDER_API.md:154](../gyldan-core/dev-docs/PROVIDER_API.md#L154); [handle.h:320][S0725] |
| UNNUMBERED-native-invalid-text-policy | unverified; contract-gap; no additional alpha gate asserted; confidence high | Arbitrary native text bytes are preserved, but cross-language invalid-UTF-8 conversion/order policy is explicitly unsettled.<br>**Impact:** No demonstrated valid-text defect; only invalid-Unicode cross-language behavior lacks acceptance rules.<br>**Next:** Set cross-language policy before claiming invalid-native-text roundtrips in every binding Target: main, alpha; no backport target assigned. | [FOUNDATION_API.md:47](../gyldan-core/dev-docs/FOUNDATION_API.md#L47); [DESIGN.md:95](../gyldan-core/dev-docs/DESIGN.md#L95) |
| UNNUMBERED-validation-current-snapshot | unverified; qualification-gap; no additional alpha gate asserted; confidence high | The 30-, 40- and 50-check matrices cover distinct 17 November source snapshots; later 53 local Debug checks cover another slice. None is automatically a current full-snapshot matrix. This audit did not compare old archived manifests byte-for-byte or rerun suites.<br>**Impact:** Historical platform breadth supports specified old slices, not universal qualification of subsequent history/capture/validator/binding integration.<br>**Next:** Keep exact source/run limits and capture a current-source package/provider matrix before claiming full current certification Target: main, alpha; no backport target assigned. | [VALIDATION.md:43](../gyldan-core/dev-docs/VALIDATION.md#L43); [QUERY_BINDING_VALIDATION.md:41](../gyldan-core/dev-docs/QUERY_BINDING_VALIDATION.md#L41); [PACKAGE_VALIDATION.md:43][S0730]; [IMPLEMENTATION_STATUS.md:7](../gyldan-core/dev-docs/IMPLEMENTATION_STATUS.md#L7) |
| CORE-70, CORE-71, CORE-72 | partial; documentation-drift; no additional alpha gate asserted; confidence high | PACKAGE_VALIDATION still says 14 cases and Engine/Memory have no executable provider. IMPLEMENTATION_STATUS says Engine/Memory implementation/binding remains in progress and owners must instantiate the suite; current Memory/Shared sources contain concrete registrations. Foundation/binding reports are historical slices, not current absence claims.<br>**Impact:** Stale progress conclusions can be mistaken for missing providers; concrete registration does not cure portable coverage gaps.<br>**Next:** Label historical checkpoints and update current implementation links/counts without rewriting prior results Target: main, alpha; no backport target assigned. | [PACKAGE_VALIDATION.md:50](../gyldan-core/dev-docs/PACKAGE_VALIDATION.md#L50); [IMPLEMENTATION_STATUS.md:22](../gyldan-core/dev-docs/IMPLEMENTATION_STATUS.md#L22); [gyldan-memory/conformance_test.cpp:23](../gyldan-memory/tests/conformance_test.cpp#L23); [gyldan-shared/conformance_test.cpp:110](../gyldan-shared/tests/conformance_test.cpp#L110) |

Validation limits:

- Read-only static audit; no builds/suites/fixes/host operations. Target main, alpha; no earlier-alpha backward compatibility requirement.
- Core head matched SNAPSHOT.json. Static source/test-body support is not fresh runtime or universal platform qualification.
- Historical Core reports name different SHA-256 snapshots; earlier 750 CTest executions do not establish all current changes.
- Portable suite completeness is separate from existence of providers/backend-specific tests.
- Explicit open/future policies were retained without promoting optional indexing, deletion, stronger threading or global ordering into new prerequisites.

<details>
<summary>Complete coverage ledger: 148 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| CORE-1 | supported / static | The database's interface is abstract. A caller holds a storage | [handle.h:29][S0736] |
| CORE-2 | partial / static | It names no idea of storage: no segment, generation, file or | [handle.h:29][S0736] |
| CORE-3 | supported / static | Instances are named by UUID and properties by name, in every | [handle.h:29][S0736] |
| CORE-4 | supported / static | Every read made through one fixed handle sees one state of the | [gyldan-engine/model_view.h:197][S0737] |
| CORE-5 | supported / static | A handle that is not fixed and has no transaction open reads | [gyldan-engine/model_view.h:197][S0737] |
| CORE-6 | supported / static | Asking for a value that is not there has a form that returns | [gyldan-engine/model_view.h:197][S0737] |
| CORE-9 | supported / static | The read that returns "no value" does so only for an instance | [gyldan-engine/model_view.h:197][S0737] |
| CORE-7 | supported / static | A value can be read together with its definition's `required` | [gyldan-engine/model_view.h:197][S0737] |
| CORE-8 | supported / static | A read and a condition see the stored value only. A | [gyldan-engine/model_view.h:197][S0737] |
| CORE-19 | supported / static | A read names one property of one instance. The interface has | [handle.h:29][S0736] |
| CORE-139 | supported / static | A storage opened before a `fork` is unusable in the child | [gyldan-engine/database.h:1281][S0738] |
| CORE-10 | supported / static | Starting a transaction takes the handle's writer's lock until | [gyldan-engine/database.h:954][S0739] |
| CORE-14 | supported / static | One transaction is open at a time on a handle. Transactions on | [gyldan-engine/database.h:954][S0739] |
| CORE-15 | supported / static | A read through a handle with a transaction open returns what | [gyldan-engine/database.h:954][S0739] |
| CORE-16 | supported / static | A write with no transaction open, a commit or a rollback with | [gyldan-engine/database.h:954][S0739] |
| CORE-11 | supported / static | A commit returns the new change number, a number of the | [gyldan-engine/database.h:954][S0739] |
| CORE-12 | supported / static | A rollback leaves the database as if the transaction had not | [gyldan-engine/database.h:954][S0739] |
| CORE-13 | supported / static | After a commit I/O failure or an unknown commit outcome, the | [gyldan-engine/database.h:1191][S0740] |
| CORE-140 | supported / static | A transaction is on one handle and is recorded by that | [gyldan-engine/database.h:1191][S0740] |
| CORE-141 | supported / static | After reopening the same database instance, a caller can | [gyldan-engine/database.h:1191][S0740] |
| CORE-142 | supported / static | Retrying after a confirmed non-commit starts a new | [gyldan-engine/database.h:1191][S0740] |
| CORE-143 | supported / static | A commit I/O failure or unknown commit outcome leaves existing | [gyldan-engine/database.h:1191][S0740] |
| CORE-149 | supported / static | An I/O failure while staging a record, when the provider can | [gyldan-engine/database.h:1191][S0740] |
| CORE-17 | partial / static | A change number crosses to and from an unsigned 64-bit integer | [numbers.h:123](../gyldan-core/include/gyldan/core/numbers.h#L123) |
| CORE-18 | supported / static | A change asked of a database that was opened to read only is | [gyldan-engine/database.h:954][S0739] |
| CORE-130 | supported / static | Each handle numbers its own changes, in the order they | [identities.h:12][S0742] |
| CORE-131 | supported / static | A view takes, when it starts, the change number of every | [identities.h:12][S0742] |
| CORE-132 | supported / static | Every change records its base: the change number of every | [identities.h:12][S0742] |
| CORE-133 | supported / static | A handle fixed at one of its own changes reads its own layer | [identities.h:12][S0742] |
| CORE-134 | supported / static | A read through a view looks for a property layer by layer, | [identities.h:12][S0742] |
| CORE-135 | supported / static | A version that a view takes never pairs a change with a state | [identities.h:12][S0742] |
| CORE-136 | supported / static | A merge is one new change in the parent's layer, under the | [identities.h:12][S0742] |
| CORE-137 | supported / static | A version gives its pairs, each a handle's UUID and a change | [identities.h:12][S0742] |
| CORE-138 | supported / static | A change is named by its handle's UUID and its number in | [identities.h:12][S0742] |
| CORE-20 | supported / static | A storage gives a root handle by name | [gyldan-engine/database.h:1281][S0738] |
| CORE-24 | supported / static | A database has exactly one root handle. The first call that | [gyldan-engine/database.h:1281][S0738] |
| CORE-21 | supported / static | A handle gives a child handle in a named mode, and lists its | [gyldan-engine/database.h:1281][S0738] |
| CORE-25 | supported / static | Each handle has a UUID, given when it is made, that stays the | [gyldan-engine/database.h:1281][S0738] |
| CORE-144 | supported / static | A logical database has one stored UUID, shared by all its | [gyldan-engine/database.h:1281][S0738] |
| CORE-145 | supported / static | A handle state being rebuilt is not available for a new | [gyldan-engine/database.h:1281][S0738] |
| CORE-29 | supported / static | A handle also has a label a person can read. The root's label | [gyldan-engine/database.h:1281][S0738] |
| CORE-26 | supported / static | A child reads each property it has not itself written from its | [gyldan-engine/model_view.h:197][S0737] |
| CORE-28 | supported / static | Two handles compare equal exactly when they are the same | [gyldan-engine/database.h:1281][S0738] |
| CORE-23 | supported / static | Closing a handle stops writes through it. Reads stay valid | [gyldan-engine/database.h:1281][S0738] |
| CORE-27 | supported / static | Closing a handle with a transaction open is refused with a | [gyldan-engine/database.h:1281][S0738] |
| CORE-22 | supported / static | A child's values are copied to its parent by a merge: either | [gyldan-engine/merge.h:244][S0743] |
| CORE-100 | supported / static | For each selected property a merge copies the value the child | [gyldan-engine/merge.h:244][S0743] |
| CORE-101 | supported / static | A merge skips each selected property whose value the parent | [gyldan-engine/merge.h:244][S0743] |
| CORE-102 | supported / static | A merge of everything selects every property the child itself | [gyldan-engine/merge.h:244][S0743] |
| CORE-103 | supported / static | A merge carries removals: a selected property with no value | [gyldan-engine/merge.h:244][S0743] |
| CORE-104 | supported / static | A merge creates in the parent each instance the parent cannot | [gyldan-engine/merge.h:244][S0743] |
| CORE-105 | supported / static | Of an instance created because it owns a merged value, only | [gyldan-engine/merge.h:244][S0743] |
| CORE-106 | supported / static | A merge overwrites the parent's value with the child's even | [gyldan-engine/merge.h:244][S0743] |
| CORE-107 | supported / static | A merge is refused with a state error on a root handle, on a | [gyldan-engine/merge.h:244][S0743] |
| CORE-108 | supported / static | A merge goes to the child's own parent and no further | [gyldan-engine/merge.h:244][S0743] |
| CORE-109 | unverified / static | Instances a merge creates in the parent take their place in | [gyldan-engine/merge.h:244][S0743] |
| CORE-30 | supported / static | A handle gives: the version it reads at; itself fixed at a | [history.h:9][S0744] |
| CORE-31 | supported / static | Fixing a handle at a change its layer does not have is | [gyldan-engine/model_view.h:197][S0737] |
| CORE-32 | supported / static | A fixed handle refuses every write, transaction and merge with | [gyldan-engine/model_view.h:197][S0737] |
| CORE-33 | supported / static | An instance is not visible in a state before its creation: a | [gyldan-engine/model_view.h:197][S0737] |
| CORE-34 | supported / static | The history calls answer for the changes the handle can see: | [history.h:9][S0744] |
| CORE-35 | supported / static | The last change of an instance that a merge created in the | [history.h:9][S0744] |
| CORE-36 | supported / static | The changes that touched a set of properties are given each | [history.h:9][S0744] |
| CORE-37 | supported / static | Where the changes that touched an instance lie in more than | [history.h:9][S0744] |
| CORE-147 | supported / static | `previous_transaction` and `next_transaction` navigate only | [history.h:9][S0744] |
| CORE-148 | supported / static | `instance_history` and `property_history` capture one committed | [history.h:9][S0744] |
| CORE-40 | supported / static | A handle gives every instance of a concept, each once, | [condition.h:17][S0710] |
| CORE-121 | partial / static | A listing through a handle with a transaction open yields the | [condition.h:17][S0710] |
| CORE-41 | supported / static | A handle finds the instances of a concept for which a | [condition.h:17][S0710] |
| CORE-42 | supported / static | A query reads through the handle as any other read does. It | [condition.h:17][S0710] |
| CORE-122 | supported / static | A listing and a query yield results carrying each instance's | [condition.h:17][S0710] |
| CORE-146 | supported / static | Query execution belongs to the database provider. A cursor | [condition.h:17][S0710] |
| CORE-43 | superseded / static | Moved to | [condition.h:17][S0710] |
| CORE-44 | superseded / static | Moved to | [condition.h:17][S0710] |
| CORE-45 | superseded / static | Moved to | [condition.h:17][S0710] |
| CORE-46 | superseded / static | Moved to | [condition.h:17][S0710] |
| CORE-47 | supported / static | A query is refused as a whole with a value error, before any | [condition.h:17][S0710] |
| CORE-49 | supported / static | Making a look at one entry with no key is refused with a value | [condition.h:83](../gyldan-core/include/gyldan/core/condition.h#L83) |
| CORE-48 | supported / static | A cursor yields the instances that matched in the state the | [condition.h:17][S0710] |
| CORE-120 | supported / static | The shared gyldan-query condition tree can be read by an | [condition.h:17][S0710] |
| CORE-50 | supported / static | The value and key types are defined here, once. An integer and | [value.h:57][S0746] |
| CORE-55 | supported / static | Two stored values are equal only if both type and content | [value.h:57][S0746] |
| CORE-51 | supported / static | An integer key has one form whatever its size | [value.h:57][S0746] |
| CORE-52 | supported / static | A float key of negative zero is the key zero. NaN is not a key | [value.h:57][S0746] |
| CORE-54 | unverified / static | Keys order as: no key, then booleans with false first, then | [gyldan-engine/model_view.h:197][S0737] |
| CORE-56 | supported / static | A key tells a caller which kind it is and gives its content. A | [value.h:57][S0746] |
| CORE-57 | supported / static | A list is a property keyed by position, with no stored length | [gyldan-engine/model_view.h:197][S0737] |
| CORE-58 | supported / static | A property's name is not empty. A call that names a property | [gyldan-engine/model_view.h:197][S0737] |
| CORE-59 | supported / static | Removing a value that the handle does not see is refused with | [gyldan-engine/model_view.h:197][S0737] |
| CORE-53 | supported / static | Errors are of three kinds, each with a named reason: something | [value.h:57][S0746] |
| CORE-80 | supported / static | A concept can extend any number of concepts. Extension is | [gyldan-engine/schema.h:334][S0747] |
| CORE-81 | supported / static | A concept gains a parent by a write of one entry of its | [gyldan-engine/schema.h:334][S0747] |
| CORE-82 | supported / static | A write that would make a concept extend itself, directly or | [gyldan-engine/schema.h:334][S0747] |
| CORE-85 | supported / static | A concept gains or loses a property by a write or a removal of | [gyldan-engine/schema.h:334][S0747] |
| CORE-83 | supported / static | Within the properties a concept has, its own and inherited, | [gyldan-engine/schema.h:334][S0747] |
| CORE-84 | supported / static | Which concepts a concept extends, and which properties it | [gyldan-engine/schema.h:334][S0747] |
| CORE-86 | supported / static | A concept has a name that is not empty and that no other | [gyldan-engine/schema.h:334][S0747] |
| CORE-87 | supported / static | A write to a property definition is refused with a value error | [gyldan-engine/schema.h:334][S0747] |
| CORE-98 | supported / static | A write is checked when the call is made, against the | [gyldan-engine/schema.h:334][S0747] |
| CORE-88 | supported / static | A property declared `unknown` accepts a value of any concrete | [gyldan-engine/schema.h:334][S0747] |
| CORE-89 | supported / static | A reference property accepts a null reference. It refuses a | [gyldan-engine/schema.h:334][S0747] |
| CORE-96 | supported / static | Reading a value does not depend on the property still being | [gyldan-engine/model_view.h:197][S0737] |
| CORE-90 | supported / static | Creating an instance is refused with a value error if the | [gyldan-engine/schema.h:334][S0747] |
| CORE-91 | supported / static | An instance can be created together with initial property | [gyldan-engine/schema.h:334][S0747] |
| CORE-95 | supported / static | A call that takes a concept raises a value error for an | [gyldan-engine/schema.h:334][S0747] |
| CORE-97 | supported / static | A handle gives the name of a concept. It refuses with a value | [gyldan-engine/schema.h:334][S0747] |
| CORE-92 | supported / static | The built-in concepts and each built-in property definition | [value.h:57][S0746] |
| CORE-93 | supported / static | A new database already holds, before any transaction a caller | [value.h:57][S0746] |
| CORE-94 | supported / static | Each property type has one fixed text name, which is the value | [value.h:57][S0746] |
| CORE-110 | supported / static | A store property is written only in a transaction and is | [gyldan-engine/model_view.h:185][S0748] |
| CORE-111 | unverified / static | A store property is kept with history like any value: a fixed | [gyldan-engine/model_view.h:185][S0748] |
| CORE-112 | supported / static | A store property is visible only through the handle it was | [gyldan-engine/model_view.h:185][S0748] |
| CORE-113 | supported / static | A store property has no definition, so its value is checked | [gyldan-engine/model_view.h:185][S0748] |
| CORE-60 | supported / static | It defines the records a database writes to its journal and | [records.taut.py:3][S0749] |
| CORE-64 | supported / static | Each record carries: | [records.taut.py:3][S0749] |
| CORE-67 | supported / static | The record that makes a handle holds the handle's UUID, and | [records.taut.py:3][S0749] |
| CORE-61 | supported / static | A commit carries its change number, if it has one (CORE-65), | [records.taut.py:3][S0749] |
| CORE-65 | supported / static | Making a root, making a child and closing a handle take no | [records.taut.py:3][S0749] |
| CORE-66 | supported / static | A merge is recorded as one unit, with the parent's records: a | [records.taut.py:3][S0749] |
| CORE-68 | supported / static | A write's record is made when the call is made. A call that is | [records.taut.py:3][S0749] |
| CORE-78 | supported / static | A transaction whose commit finds that nothing changed ends as | [records.taut.py:3][S0749] |
| CORE-74 | supported / static | Each recorded unit, which is a transaction, a merge or a call | [records.taut.py:3][S0749] |
| CORE-77 | supported / static | Where a database keeps records, they begin, after the record | [records.taut.py:3][S0749] |
| CORE-75 | supported / static | Records and commits are defined in one schema of `taut`, a | [records.taut.py:3][S0749] |
| CORE-76 | supported / static | A value in a record carries no separate mark of its type. Its | [records.taut.py:3][S0749] |
| CORE-62 | supported / static | The encoding is the same on every machine and has a version | [records.taut.py:3][S0749] |
| CORE-63 | supported / static | Records hold values as the model defines them. Nothing derived | [records.taut.py:3][S0749] |
| CORE-69 | supported / static | Bytes that are not a record or a commit are refused with the | [records.taut.py:3][S0749] |
| CORE-70 | partial / static | It supplies a conformance suite: tests of the model's rules, | [suite.h:13][S0750] |
| CORE-72 | partial / static | The suite takes from each implementation a way to make a new | [suite.h:13][S0750] |
| CORE-71 | supported / static | The suite includes a long random run, checked at every step | [suite.h:13][S0750] |
| UNNUMBERED-tests-required-foundation | supported / static | Standalone value/key/record/version/condition acceptance | [foundation_test.cpp:120](../gyldan-core/tests/foundation_test.cpp#L120) |
| UNNUMBERED-tests-required-conformance | partial / static | Minimum reusable provider checklist | [suite.h:391][S0687] |
| UNNUMBERED-deferred-multiple-handles | deferred / static | Multiple-parent handle inheritance | [REQUIREMENTS.md:1154][S0029] |
| UNNUMBERED-deferred-query-indexes | deferred / static | Index-backed query execution and optional concept-instance index | [REQUIREMENTS.md:1160][S0030] |
| UNNUMBERED-deferred-historical-indexed-query | deferred / static | Historical query policy once indexes execute queries | [REQUIREMENTS.md:1169][S0031] |
| UNNUMBERED-open-decision-2 | unverified / static | Attachment key versus definition name | [gyldan-engine/schema_test.cpp:160][S0712] |
| UNNUMBERED-open-decision-3 | unverified / static | Definition added by child to existing parent concept during merge | [gyldan-engine/merge_test.cpp:340][S0715] |
| UNNUMBERED-open-decision-4 | unverified / static | Destination validation of merge effects | [gyldan-engine/merge_test.cpp:340][S0715] |
| UNNUMBERED-open-decision-7 | unverified / static | Threading beyond fixed-view read minimum | [REQUIREMENTS.md:1203][S0717] |
| UNNUMBERED-open-decision-10 | unverified / static | Cross-layer listing/query/merge creation order | [REQUIREMENTS.md:1214][S0698] |
| UNNUMBERED-open-decision-11 | unverified / static | Additional causal constraints for arbitrary Version requests | [gyldan-engine/database.h:165][S0719] |
| UNNUMBERED-open-decision-12 | unverified / static | Reference target concept enforcement policy | [gyldan-engine/schema.h:455][S0721] |
| UNNUMBERED-instance-deletion | deferred / static | Instance deletion and its history | [REQUIREMENTS.md:1130][S0032] |
| UNNUMBERED-open-decision-9 | superseded / static | Expose selectors touched by a publication | [handle.h:320][S0725] |
| UNNUMBERED-provider-capture-inspection-additions | supported / static | Visible/committed snapshot, revision identity, closure, changed-properties and ancestor capture | [gyldan-engine/database.h:1310](../gyldan-engine/include/gyldan/engine/database.h#L1310) |
| UNNUMBERED-native-invalid-text-policy | unverified / static | Cross-language invalid UTF-8 conversion/ordering | [key.h:158](../gyldan-core/include/gyldan/core/key.h#L158) |
| UNNUMBERED-validation-current-snapshot | unverified / static | Full current Core snapshot platform/provider qualification | [PACKAGE_VALIDATION.md:43][S0730] |

</details>

### gyldan-engine

Snapshot: [1c647d1a228f](https://github.com/owebeeone/gyldan-engine/commit/1c647d1a228ff3fe582c8c241d988c3057e0636d). 107 defined prefixed IDs; 12 additional/local clauses.

Target main, alpha. Static source supports substantial model/failure/replay/provider behavior. Explicit deferrals, one listing-order defect, absent reusable combined oracle, alpha compatibility violation, unresolved requirement wording and concrete acceptance gaps prevent an all-met claim.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-engine/dev-docs/REQUIREMENTS.md#L1); [ENGINE_MEMORY_DECISIONS.md:1](../gyldan-engine/dev-docs/ENGINE_MEMORY_DECISIONS.md#L1); [PROVIDER_CAPABILITIES.md:1](../gyldan-engine/dev-docs/PROVIDER_CAPABILITIES.md#L1); [DESIGN.md:1](../gyldan-engine/dev-docs/DESIGN.md#L1); [CHILD_ADOPTION_METADATA.md:1](../gyldan-engine/dev-docs/CHILD_ADOPTION_METADATA.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| ENG-2 | unverified; documentation-drift; no additional alpha gate asserted; confidence high | The normative single-traits interface has drifted: current BasicDatabase takes Factory and separate open-time Uuids/Journal/guard, while the interface sketch remains proposed.<br>**Impact:** Injection works; alternate-provider users cannot treat the one-traits wording as implemented API.<br>**Next:** Reconcile the requirement with the accepted public assembly API; do not restructure working providers solely to match a proposed spelling. | [database.h:58][S0759]; [README.md:7](../gyldan-engine/README.md#L7) |
| ENG-44 | partial; defect; limits alpha completion claim; confidence high | ModelView::instances_of calls exact_instances(base), including pending base creations, before appending committed derived-concept instances. exact_instances appends pending per concept.<br>**Impact:** A base listing during a transaction can place a new base instance before an existing derived instance, and pending entries across concepts do not preserve global call order.<br>**Next:** Add cross-concept committed/pending ordering regression and align listing implementation with the governing requirement; also reconcile narrower per-concept wording in design/plan. | [REQUIREMENTS.md:237](../gyldan-engine/dev-docs/REQUIREMENTS.md#L237); [model_view.h:306][S0689]; [model_view.h:319](../gyldan-engine/include/gyldan/engine/model_view.h#L319) |
| ENG-72 | unverified; qualification-gap; limits alpha completion claim; confidence medium | The cost test demonstrates no reads in prepare, but the commit also calls apply, whose Layout::write calls intern_uuid/intern_name again.<br>**Impact:** The broad no-repeat-lookup cost guarantee is not demonstrated by the current counted check; this is not a measured speed defect.<br>**Next:** Clarify resolution scope and count the complete commit path against that contract before deciding whether implementation work is necessary. | [transaction.h:580][S0763]; [model_layout.h:323](../gyldan-engine/include/gyldan/engine/model_layout.h#L323); [transaction_test.cpp:467](../gyldan-engine/tests/transaction_test.cpp#L467) |
| ENG-111 | unverified; contract-gap; limits alpha completion claim; confidence medium | Database-wide uniqueness for IDs in unopened units remains open decision 1. Session::next only checks owner drawn IDs; create_instance draws once and Transaction::create rejects a visible collision rather than drawing again.<br>**Impact:** Heap same-owner draws are protected; reopened/lazily loaded provider owners with reset deterministic sources are not covered by a settled all-unit/source handshake.<br>**Next:** Settle source/assembly collision responsibility and add reset-source/visible/unopened-sibling tests; do not infer a random-source collision defect. | [REQUIREMENTS.md:1134](../gyldan-engine/dev-docs/REQUIREMENTS.md#L1134); [database.h:617][S0767]; [database.h:1470](../gyldan-engine/include/gyldan/engine/database.h#L1470); [transaction.h:429](../gyldan-engine/include/gyldan/engine/transaction.h#L429) |
| ENG-112 | unverified; contract-gap; no additional alpha gate asserted; confidence high | Implementation preserves pending call order and assigns physical CreationNumber only in ModelLayout::create during apply. No separate permanently consumed rollback presentation place was identified.<br>**Impact:** Committed order is supported, but the unobservable rolled-back-place clause cannot be certified literally and conflicts with persistent determinism if read as a stored ordinal.<br>**Next:** Reconcile logical-place representation/observability without journalling rolled-back effects or creating persistent holes. | [REQUIREMENTS.md:644](../gyldan-engine/dev-docs/REQUIREMENTS.md#L644); [ENGINE_MEMORY_IMPLEMENTATION_PLAN.md:56](../gyldan-engine/dev-docs/ENGINE_MEMORY_IMPLEMENTATION_PLAN.md#L56); [model_layout.h:259][S0700]; [model_view.h:119](../gyldan-engine/include/gyldan/engine/model_view.h#L119) |
| ENG-140 | partial; defect; limits alpha completion claim; confidence high | The repository includes/instantiates dependency-owned structure model tests, but exports no Engine typed-world combined random workload.<br>**Impact:** Another provider cannot run the specified combined Engine structure oracle simply by supplying its store world.<br>**Next:** Export the reusable combined suite and run it over heap/native worlds; preserve individual dependency model reuse. | [model_suites_test.cpp:162][S0773]; [composition_test.cpp:264](../gyldan-engine/tests/composition/composition_test.cpp#L264) |
| ENG-51, ENG-52 | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Schema migrations and migration evaluation are explicitly later.<br>**Impact:** Existing values are not retrospectively scanned or converted on schema edits.<br>**Next:** Schedule migration semantics separately; not a current-alpha blocker. | [REQUIREMENTS.md:1092](../gyldan-engine/dev-docs/REQUIREMENTS.md#L1092) |
| ENG-62, ENG-63 | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Query indexes and index rebuild are explicitly later; scan evaluation is the accepted first build.<br>**Impact:** Queries scan the concept candidates; indexing cost benefits remain future work.<br>**Next:** Keep as deferred roadmap work; do not make an undecided instance index an alpha gate. | [REQUIREMENTS.md:1100](../gyldan-engine/dev-docs/REQUIREMENTS.md#L1100) |
| ENG-61, ENG-64, ENG-66, ENG-68 | superseded; documentation-drift; no additional alpha gate asserted; confidence high | These IDs explicitly moved to Query QRY-15/QRY-10/QRY-11+14/QRY-13.<br>**Impact:** They must not be counted as separate missing Engine implementations.<br>**Next:** Maintain cross-references; audit actual Query definitions in Query. | [REQUIREMENTS.md:365][S0777] |
| ENG-U-alpha-format-policy | partial; defect; limits alpha completion claim; confidence high | The current metadata decoder accepts older alpha v1 descriptors, preserves v1 rewrites and upgrades on adoption; dedicated legacy tests preserve this behavior.<br>**Impact:** This is an explicit earlier-alpha reader/upgrade path prohibited by the workspace release compatibility policy.<br>**Next:** Remove earlier-alpha compatibility in a separately authorized fix targeting main/alpha, updating current format, callers, fixtures and documentation together. | [unit_metadata.h:85][S0778]; [unit_metadata.h:342](../gyldan-engine/include/gyldan/engine/unit_metadata.h#L342); [CHILD_ADOPTION_METADATA.md:31](../gyldan-engine/dev-docs/CHILD_ADOPTION_METADATA.md#L31); [unit_metadata_test.cpp:492](../gyldan-engine/tests/unit_metadata_test.cpp#L492) |
| ENG-21, ENG-U-random-replay-bytes | unverified; qualification-gap; limits alpha completion claim; confidence high | No complete raw-store byte oracle for the required long mixed-layer random replay run was identified. Existing equality checks inspect logical/indexed rows and scripted examples.<br>**Impact:** Deterministic shared apply is present, but canonical complete stored bytes and all retained versions under random layers/merges remain unqualified.<br>**Next:** Add independent seeded cross-layer trace and compare raw canonical allocations/roots under identical options/marks, including aborts/rollover; run after authorization. | [REQUIREMENTS.md:862](../gyldan-engine/dev-docs/REQUIREMENTS.md#L862); [transaction_test.cpp:293][S0783]; [database_test.cpp:221](../gyldan-engine/tests/database_test.cpp#L221) |
| ENG-U-failure-matrix | unverified; qualification-gap; limits alpha completion claim; confidence high | Current owner tests cover known staging rollback and confirmed completion diagnostic, but do not exercise a JournalResult::unknown or commit-phase I/O-refused transition with the full retained-read/recovery-reuse matrix.<br>**Impact:** ENG-32/37/38 have source support; the strongest required failure combinations are not established by current Engine/Memory test bodies.<br>**Next:** Add controlled commit-phase unknown/definite-I/O cuts and test all-unit refusal, unread state, candidate allocation reuse and authority release. | [REQUIREMENTS.md:876](../gyldan-engine/dev-docs/REQUIREMENTS.md#L876); [database_test.cpp:875](../gyldan-engine/tests/database_test.cpp#L875); [database.h:715][S0787] |
| ENG-U-rebuild-interleaving | unverified; qualification-gap; limits alpha completion claim; confidence high | The rebuild barrier implementation and a blocked handle-opening example exist, but the specified paused intermediate-replay/current-read/transaction-start schedule was not identified.<br>**Impact:** No demonstrated exposure defect; interleaving acceptance coverage is incomplete.<br>**Next:** Add staged fake-owner interleaving test covering final local change and old immutable views. | [REQUIREMENTS.md:899](../gyldan-engine/dev-docs/REQUIREMENTS.md#L899); [database_test.cpp:1093](../gyldan-engine/tests/database_test.cpp#L1093); [database.h:137][S0790] |
| ENG-U-cost-counting | unverified; qualification-gap; limits alpha completion claim; confidence medium | Targeted write-preparation and foreign-publication refresh counters exist; no complete required counter matrix was identified for newest scalar across long slot history, one-property vs many-property instances and all full-commit lookups.<br>**Impact:** Structural point-read/pending-trie choices support cost claims but do not replace the specified measured source-call bounds.<br>**Next:** Add missing dimension-separated provider-count acceptance cases, avoiding uncontracted wall-clock targets. | [REQUIREMENTS.md:1055](../gyldan-engine/dev-docs/REQUIREMENTS.md#L1055); [transaction_test.cpp:394][S0792]; [database_test.cpp:1275](../gyldan-engine/tests/database_test.cpp#L1275) |
| ENG-U-deferred-larger-segments | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Automatic larger segments/sealed-tail trimming remains explicitly deferred.<br>**Impact:** Future capability; current configured-segment, single-parent Generations route remains required and implemented.<br>**Next:** Keep separate from current-alpha acceptance. | [REQUIREMENTS.md:1078][S0037] |
| ENG-U-deferred-multiple-parents | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Multiple-parent handle read/query/merge semantics remains explicitly deferred.<br>**Impact:** Future capability; current configured-segment, single-parent Generations route remains required and implemented.<br>**Next:** Keep separate from current-alpha acceptance. | [REQUIREMENTS.md:1088][S0038] |
| ENG-U-deferred-plain-store | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Direct plain Store execution and plain/test-store Engine worlds remains explicitly deferred.<br>**Impact:** Future capability; current configured-segment, single-parent Generations route remains required and implemented.<br>**Next:** Keep separate from current-alpha acceptance. | [REQUIREMENTS.md:1113][S0039] |
| ENG-88 | partial; documentation-drift; no additional alpha gate asserted; confidence high | The list-shaped direct-parent metadata clause is implemented in Core lifecycle records but not Engine runtime/stored descriptors, which use a singular optional parent. First-build single-parent behavior remains correct and multiple-parent support remains deferred.<br>**Impact:** The explicit future-facing representation promise is unmet; no current single-parent read/merge failure or silently truncated multi-parent record is established.<br>**Next:** Reconcile the explicit representation contract or deliberately implement list metadata in a separately authorized main/alpha change; do not treat multi-parent feature support as an alpha prerequisite. | [REQUIREMENTS.md:530](../gyldan-engine/dev-docs/REQUIREMENTS.md#L530); [unit_metadata.h:56][S0795]; [database.h:88](../gyldan-engine/include/gyldan/engine/database.h#L88) |

Validation limits:

- Static read-only review; no builds, tests, benchmarks or remote hosts run.
- 17-Nov Engine/Memory 1,360-case GCI matrix pins Engine 091ffe24 and Memory 1f6d7da0, not current heads; compiler/filesystem coverage and Rosetta limits remain historical evidence.
- CHILD_ADOPTION_METADATA reports later focused MSVC/WSL checks but explicitly says full final-source platform/filesystem matrix remains outstanding.
- 19-Nov scratch perf validation SOURCE_BEFORE/AFTER contains current Engine 1c647d1a and Memory d5316f0. Its 249 native checks qualify Generations/ObjectTable and 83 installed SharedPy tests qualify that consumer route, not a full current Engine/Memory suite or Debug/platform matrix.

<details>
<summary>Complete coverage ledger: 119 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| ENG-1 | supported / static | Nothing it uses reaches a file. It can be built and fully tested | [database.h:58][S0759] |
| ENG-2 | unverified / static | It takes its collaborators as one traits parameter: the store, | [database.h:58][S0759] |
| ENG-3 | supported / static | It takes no lock. It is told when it is the writer of a handle, | [database.h:58][S0759] |
| ENG-4 | supported / static | It reads no clock and uses no randomness of its own. | [database.h:58][S0759] |
| ENG-5 | supported / static | Once told it is the writer, it decides from the newest published | [database.h:123][S0797] |
| ENG-6 | supported / static | Every number it writes into the store is big-endian, as | [value_codec.h:16][S0798] |
| ENG-10 | supported / static | Reading published states: pure functions over one published | [model_view.h:195][S0799] |
| ENG-11 | supported / static | Building a transaction: the open transaction's own state, | [transaction.h:296][S0800] |
| ENG-12 | supported / static | Applying a change: taking a published state and the records | [transaction.h:296][S0800] |
| ENG-13 | supported / static | Everything committed is in the store. Open transactions, | [database.h:123][S0797] |
| ENG-14 | supported / static | What it reads from the store is checked as it is read. Bytes | [value_codec.h:16][S0798] |
| ENG-15 | supported / static | The objects of its trees, lists and maps that change by copy | [storage.h:516][S0801] |
| ENG-20 | supported / static | A commit applies the records its transaction made, with the | [transaction.h:296][S0800] |
| ENG-21 | unverified / static | Applying the same records to the same starting state gives the | [transaction.h:580][S0763] |
| ENG-22 | supported / static | Building may pass what it already found to applying, as hints | [transaction.h:296][S0800] |
| ENG-23 | supported / static | A write that would change nothing is found at commit, after its | [transaction.h:296][S0800] |
| ENG-24 | supported / static | A transaction that changes nothing publishes nothing. It takes | [transaction.h:296][S0800] |
| ENG-25 | supported / static | A write changes nothing exactly when the slot's last value in | [transaction.h:296][S0800] |
| ENG-26 | supported / static | A transaction that changes nothing leaves no committed record | [transaction.h:296][S0800] |
| ENG-27 | supported / static | An open transaction holds only what it changed: for each slot | [transaction.h:296][S0800] |
| ENG-28 | supported / static | The records the engine makes name an instance and a handle by | [transaction.h:296][S0800] |
| ENG-30 | supported / static | A change is made durable after its new state is fully built and | [storage.h:516][S0801] |
| ENG-31 | supported / static | If making it durable fails, the state is not published. | [storage.h:516][S0801] |
| ENG-32 | supported / static | If the outcome of making it durable is not known, the engine | [database.h:715][S0787] |
| ENG-33 | supported / static | Each published state of a unit records where the unit's journal | [storage.h:516][S0801] |
| ENG-34 | supported / static | A change that cannot be built, or whose commit is known not to | [database.h:715][S0787] |
| ENG-35 | supported / static | Making the root handle, making a child and closing a handle are | [database.h:1664][S0802] |
| ENG-36 | supported / static | Each published state also records an identity for its own | [storage.h:516][S0801] |
| ENG-37 | supported / static | The journal tells the engine one of three things about a change | [database.h:715][S0787] |
| ENG-38 | supported / static | On the failure transition of ENG-32, existing handles and | [database.h:715][S0787] |
| ENG-39 | supported / static | While the assembly rebuilds a handle's current working state, | [database.h:715][S0787] |
| ENG-40 | supported / static | A property of an instance, with its key, is one slot. In | [model_view.h:195][S0799] |
| ENG-41 | supported / static | Slots are found through an ordered table keyed by instance, | [model_view.h:195][S0799] |
| ENG-42 | supported / static | Each handle that is written independently is a tier of its own | [model_view.h:195][S0799] |
| ENG-43 | supported / static | Names and UUIDs that recur are held once and referred to by | [model_view.h:195][S0799] |
| ENG-44 | partial / static | The order in which instances were created is kept, for each | [model_view.h:195][S0799] |
| ENG-45 | supported / static | A child is one of two kinds, and they differ in what a view of | [model_view.h:195][S0799] |
| ENG-46 | supported / static | Store properties are kept for each handle in a table of their | [model_view.h:195][S0799] |
| ENG-47 | supported / static | A removal is an entry of its own in the slot's history | [model_view.h:195][S0799] |
| ENG-48 | supported / static | A read resolves one slot. It reads that slot's history, in the | [model_view.h:195][S0799] |
| ENG-130 | supported / static | Each handle that is written numbers its own changes, | [database.h:123][S0797] |
| ENG-131 | supported / static | A view takes, when it starts, the change number of every | [database.h:123][S0797] |
| ENG-132 | supported / static | Every change records its base: the change number of every | [database.h:123][S0797] |
| ENG-133 | supported / static | A handle fixed at a change of its own layer reads each parent | [database.h:123][S0797] |
| ENG-50 | supported / static | A write is checked against the schema as the handle sees it: the | [transaction.h:296][S0800] |
| ENG-51 | deferred / static | *Later.* A change to a concept's definition is compared with the | [REQUIREMENTS.md:315][S0033] |
| ENG-52 | deferred / static | *Later.* A record that lacks a migration its reading schema | [REQUIREMENTS.md:321][S0034] |
| ENG-53 | supported / static | The schema a write is checked against includes every concept, | [transaction.h:296][S0800] |
| ENG-54 | supported / static | A property's definition is looked for in the instance's concept | [transaction.h:296][S0800] |
| ENG-55 | supported / static | A reference that is written names an instance the handle can | [schema.h:420][S0803] |
| ENG-56 | supported / static | The engine applies neither `default` nor `required` (CORE-8). | [transaction.h:296][S0800] |
| ENG-57 | supported / static | Engine evaluates a property's value-only `validator` rule | [schema.h:420][S0803] |
| ENG-60 | supported / static | A listing of a concept's instances yields each once. It | [model_view.h:195][S0799] |
| ENG-61 | superseded / static | Moved to | [REQUIREMENTS.md:365][S0777] |
| ENG-62 | deferred / static | *Later.* An index on a property of a concept is a derived | [REQUIREMENTS.md:368][S0035] |
| ENG-63 | deferred / static | *Later.* An index can be dropped and built again from the state | [REQUIREMENTS.md:372][S0036] |
| ENG-64 | superseded / static | Moved to | [REQUIREMENTS.md:375](../gyldan-engine/dev-docs/REQUIREMENTS.md#L375) |
| ENG-65 | supported / static | A query is checked before it reads any instance (CORE-47). It is | [query.h:261][S0805] |
| ENG-66 | superseded / static | Moved to | [REQUIREMENTS.md:384](../gyldan-engine/dev-docs/REQUIREMENTS.md#L384) |
| ENG-67 | supported / static | The instances a listing or a query yields are those that matched | [query.h:261][S0805] |
| ENG-68 | superseded / static | Moved to | [REQUIREMENTS.md:390](../gyldan-engine/dev-docs/REQUIREMENTS.md#L390) |
| ENG-69 | supported / static | The C++ listing/query API supplies results from which the | [query.h:261][S0805] |
| ENG-70 | supported / static | The cost of reading a value's newest state does not grow with | [model_view.h:195][S0799] |
| ENG-71 | supported / static | The cost of a write does not grow with the number of writes | [transaction.h:296][S0800] |
| ENG-72 | unverified / static | A commit does not look up again what its writes already found. | [transaction.h:296][S0800] |
| ENG-73 | supported / static | The writer holds its handle's lock for the whole of a | [transaction.h:296][S0800] |
| ENG-74 | supported / static | A read of a value that is not there, of an instance the handle | [model_view.h:195][S0799] |
| ENG-75 | supported / static | One transaction is open at a time on a handle (CORE-14). Several | [transaction.h:296][S0800] |
| ENG-76 | supported / static | Every read in an open transaction that is not of the | [transaction.h:296][S0800] |
| ENG-77 | supported / static | A read through the handle that holds an open transaction returns | [transaction.h:296][S0800] |
| ENG-78 | supported / static | Each of these is refused with a state error (CORE-16, CORE-32): | [transaction.h:296][S0800] |
| ENG-79 | supported / static | A write that is refused leaves the open transaction exactly as | [transaction.h:296][S0800] |
| ENG-80 | supported / static | Making the root handle of an empty database creates the built-in | [database.h:1664][S0802] |
| ENG-81 | supported / static | The first request for the root handle makes it and fixes its | [database.h:123][S0797] |
| ENG-82 | supported / static | A child handle's label (CORE-29) is its parent's label, a dot, | [database.h:1664][S0802] |
| ENG-83 | supported / static | Fixing a handle at a change its own layer does not have is | [database.h:123][S0797] |
| ENG-84 | supported / static | Closing a handle is refused with a state error while it has a | [database.h:123][S0797] |
| ENG-85 | supported / static | Making a child is refused with a state error when the parent is | [database.h:123][S0797] |
| ENG-86 | supported / static | A handle sees an instance only if the handle's own unit created | [model_view.h:195][S0799] |
| ENG-87 | supported / static | A handle's UUID (CORE-25) is given to the engine by whoever | [database.h:123][S0797] |
| ENG-88 | partial / static | A handle's direct parents are represented as a list in runtime | [unit_metadata.h:56][S0795] |
| ENG-90 | supported / static | A merge reads the child and the parent, each in one published | [merge.h:150][S0808] |
| ENG-91 | supported / static | A merge creates in the parent every instance it needs that the | [merge.h:150][S0808] |
| ENG-92 | supported / static | A merge leaves the child unchanged. | [merge.h:150][S0808] |
| ENG-93 | supported / static | A merge is refused with a state error for a root handle, a | [merge.h:150][S0808] |
| ENG-94 | supported / static | A merge that would change nothing takes no change number, | [merge.h:150][S0808] |
| ENG-95 | supported / static | A merge is given to the parent's journal as a change of its own | [merge.h:150][S0808] |
| ENG-100 | supported / static | A concept may extend several concepts (CORE-80). Each parent is | [schema.h:420][S0803] |
| ENG-101 | supported / static | A write to `extends` is refused with a value error if its value | [schema.h:420][S0803] |
| ENG-102 | supported / static | A write to an entry of a concept's `properties` is refused with | [schema.h:420][S0803] |
| ENG-103 | supported / static | A concept's ancestors are met in one order: the concept first, | [schema.h:420][S0803] |
| ENG-104 | supported / static | A concept's name is not empty and is not the name of another | [schema.h:420][S0803] |
| ENG-105 | supported / static | A write to a property of a property definition is refused with | [schema.h:420][S0803] |
| ENG-106 | supported / static | The schema is data. A concept, a property definition and the | [schema.h:420][S0803] |
| ENG-110 | supported / static | Creating an instance is refused with a value error if the | [transaction.h:296][S0800] |
| ENG-111 | unverified / static | A new instance is never given a UUID that already names | [database.h:617][S0767] |
| ENG-112 | unverified / static | An instance takes its place in its handle's creation order | [transaction.h:296][S0800] |
| ENG-113 | supported / static | Listing the keys of a property gives every key that holds a | [model_view.h:195][S0799] |
| ENG-114 | supported / static | A value read back is the value written, with its type: text of | [value_codec.h:16][S0798] |
| ENG-115 | supported / static | Reading a value together with its definition (CORE-7) reads | [database.h:1500](../gyldan-engine/include/gyldan/engine/database.h#L1500) |
| ENG-116 | supported / static | A value too large for the store to hold is refused with a | [storage.h:219](../gyldan-engine/include/gyldan/engine/storage.h#L219) |
| ENG-117 | supported / static | A key is nothing, a position, an integer of any size, text, a | [value_codec.h:16][S0798] |
| ENG-118 | supported / static | A list is a property keyed by position (CORE-57). The engine | [model_view.h:195][S0799] |
| ENG-120 | supported / static | For each handle the engine keeps, for each instance, the | [database_history.h:1][S0811] |
| ENG-121 | supported / static | The history calls answer from committed changes only. They | [database_history.h:1][S0811] |
| ENG-122 | supported / static | The changes that touched any of a set of slots are given each | [database_history.h:1][S0811] |
| ENG-140 | partial / static | The random run of all the structures the engine uses, | [model_suites_test.cpp:162][S0773] |
| ENG-U-alpha-format-policy | partial / static | Current-alpha stored formats have no earlier-alpha legacy readers | [unit_metadata.h:85][S0778] |
| ENG-U-random-replay-bytes | unverified / static | Long mixed-layer random commit/replay compares complete canonical stored bytes | [transaction_test.cpp:293][S0783] |
| ENG-U-failure-matrix | unverified / static | Commit-I/O and unknown outcomes retain every required unread logical view and release capabilities | [database.h:715][S0787] |
| ENG-U-rebuild-interleaving | unverified / static | Pause intermediate replay; current reads and transactions remain gated until final publication | [database.h:137][S0790] |
| ENG-U-cost-counting | unverified / static | Count newest-history, one-property and repeated-write costs across growing independent dimensions | [transaction_test.cpp:394][S0792] |
| ENG-U-publication-boundary | supported / static | All fallible candidate/owner preparation precedes durability and visibility | [storage.h:516][S0801] |
| ENG-U-staging-failure-policy | supported / static | Known-noncommit staging I/O is unit-local rollback-only with one end acknowledgement and same-session repair | [database.h:802](../gyldan-engine/include/gyldan/engine/database.h#L802) |
| ENG-U-admission-lazy-dependencies | supported / static | Trusted root adoption and selected child loading avoid unrelated sibling model I/O | [database.h:315](../gyldan-engine/include/gyldan/engine/database.h#L315) |
| ENG-U-source-rules | supported / static | Syntax-aware source checks include disabled platform branches | [EngineTesting.cmake:23](../gyldan-engine/cmake/EngineTesting.cmake#L23) |
| ENG-U-deferred-larger-segments | deferred / static | Automatic larger segments/sealed-tail trimming | [REQUIREMENTS.md:1078][S0037] |
| ENG-U-deferred-multiple-parents | deferred / static | Multiple-parent handle read/query/merge semantics | [REQUIREMENTS.md:1088][S0038] |
| ENG-U-deferred-plain-store | deferred / static | Direct plain Store execution and plain/test-store Engine worlds | [REQUIREMENTS.md:1113][S0039] |

</details>

### gyldan-memory

Snapshot: [d5316f0a7c3c](https://github.com/owebeeone/gyldan-memory/commit/d5316f0a7c3c406a60120c17a429f861abebc704). 16 defined prefixed IDs; 8 additional/local clauses.

Target main, alpha. Small heap/service wrapper delegates model semantics to current Engine, supports explicit capture/replay and fresh sessions, and wires process guarding. Historical matrix and current consumer validation do not fill missing random layered replay, actual threaded-reader or final-holder resource acceptance. Logical UUID wording needs reconciliation; optional plain store/larger segments/file journals remain explicitly deferred.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-memory/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-memory/dev-docs/DESIGN.md#L1); [README.md:1](../gyldan-memory/README.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| MEM-16 | partial; documentation-drift; no additional alpha gate asserted; confidence high | MEM-16 says two databases never report the same UUID, but explicit deterministic construction and replay intentionally preserve chosen logical UUIDs across independent owners. Runtime DatabaseIdentity correctly distinguishes them.<br>**Impact:** Literal UUID uniqueness is untrue for supported replay/fixture routes; there is no demonstrated owner-mixing defect.<br>**Next:** Reconcile MEM-16 with the explicit logical UUID/runtime owner identity policy; do not add a global collision registry. | [memory.h:39][S0818]; [database_test.cpp:229](../gyldan-memory/tests/database_test.cpp#L229); [DESIGN.md:571](../gyldan-memory/dev-docs/DESIGN.md#L571) |
| MEM-U-random-layered-replay | unverified; qualification-gap; limits alpha completion claim; confidence high | Required random multi-handle capture/replay at every version is not present; existing scripted replay and root-only random map oracle cover narrower cases.<br>**Impact:** MEM-6/7 logical route is supported, but this acceptance workload remains unmet.<br>**Next:** Add reproducible mixed-layer source trace with both child modes, simultaneous unit transactions, merges and retained every-version comparison. | [REQUIREMENTS.md:208](../gyldan-memory/dev-docs/REQUIREMENTS.md#L208); [database_test.cpp:139][S0822]; [gyldan-core/suite.h:353][S0823] |
| MEM-U-threaded-fixed-readers | unverified; qualification-gap; limits alpha completion claim; confidence high | No std::thread/async reader-vs-commit stress test was identified in current Memory/Engine owner test bodies or the registered Core suite.<br>**Impact:** Immutable storage supports MEM-10 statically; actual concurrent publication/read behavior and coherent ancestry stress are unqualified.<br>**Next:** Add long-run fixed-reader/concurrent-writer acceptance with complete snapshot checks and parent/child publication schedules. | [REQUIREMENTS.md:220](../gyldan-memory/dev-docs/REQUIREMENTS.md#L220); [database_test.cpp:139][S0822]; [CMakeLists.txt:1](../gyldan-memory/tests/CMakeLists.txt#L1) |
| MEM-U-last-holder-cleanup | unverified; qualification-gap; limits alpha completion claim; confidence medium | RAII ownership is visible, and session-close/writer-release behavior is tested, but last database-holder/segment/source/sink destruction instrumentation was not identified.<br>**Impact:** No confirmed leak; final ownership acceptance remains unverified.<br>**Next:** Instrument final holder release and confirm all owned resources are destroyed after retained results/owners disappear. | [REQUIREMENTS.md:221](../gyldan-memory/dev-docs/REQUIREMENTS.md#L221); [database_test.cpp:281][S0827]; [DESIGN.md:414](../gyldan-memory/dev-docs/DESIGN.md#L414) |
| MEM-U-source-callback-locking | unverified; contract-gap; no additional alpha gate asserted; confidence medium | Generic Engine source invocation is under native sources mutex, while Memory design forbids that lock across a Python source callback. Actual binding callback/GIL use is consumer-owned.<br>**Impact:** Potential lock-order integration problem, not a demonstrated deadlock in supplied Memory sources.<br>**Next:** Reconcile provider/source/GIL ownership with Python binding owner and test the supported callback route before treating any infrastructure change as prerequisite. | [DESIGN.md:75](../gyldan-memory/dev-docs/DESIGN.md#L75); [gyldan-engine/database.h:617][S0767] |
| MEM-U-deferred-plain-store | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Direct plain Store backend remains deferred.<br>**Impact:** Future feature; no current-alpha omission implied.<br>**Next:** Schedule separately if wanted; file persistence belongs to Shared. | [REQUIREMENTS.md:252][S0040] |
| MEM-U-deferred-larger-segments | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Automatic larger segments for one oversized allocation remains deferred.<br>**Impact:** Future feature; no current-alpha omission implied.<br>**Next:** Schedule separately if wanted; file persistence belongs to Shared. | [REQUIREMENTS.md:254][S0041] |
| MEM-U-deferred-file-journal | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Saving/loading an in-memory database via journal files remains deferred.<br>**Impact:** Future feature; no current-alpha omission implied.<br>**Next:** Schedule separately if wanted; file persistence belongs to Shared. | [REQUIREMENTS.md:257][S0042] |

Validation limits:

- Static read-only review; no builds, tests, benchmarks or remote hosts run.
- 17-Nov Engine/Memory 1,360-case GCI matrix pins Engine 091ffe24 and Memory 1f6d7da0, not current heads; compiler/filesystem coverage and Rosetta limits remain historical evidence.
- CHILD_ADOPTION_METADATA reports later focused MSVC/WSL checks but explicitly says full final-source platform/filesystem matrix remains outstanding.
- 19-Nov scratch perf validation SOURCE_BEFORE/AFTER contains current Engine 1c647d1a and Memory d5316f0. Its 249 native checks qualify Generations/ObjectTable and 83 installed SharedPy tests qualify that consumer route, not a full current Engine/Memory suite or Debug/platform matrix.
- MEM-2 forbidden dependency graph and supplied OS adapter bodies inspected; no new linked-symbol/instrumented syscall run.
- MEM-1 invokes all 16 currently registered Core cases, but Core requirement-to-suite completeness is a separate audit; a green registered suite does not establish every Memory acceptance bullet.

<details>
<summary>Complete coverage ledger: 24 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| MEM-1 | supported / static | It implements the abstract interface of gyldan-core and passes | [conformance_test.cpp:8](../gyldan-memory/tests/conformance_test.cpp#L8) |
| MEM-2 | supported / static | Nothing it uses reaches a file. Making a database opens no file, | [CMakeLists.txt:29][S0831] |
| MEM-3 | supported / static | It is the engine of gyldan-engine, unchanged, on the heap | [services.h:123](../gyldan-memory/include/gyldan/memory/services.h#L123) |
| MEM-4 | supported / static | Making an empty database is cheap enough to do once per test. | [memory.h:39][S0818] |
| MEM-5 | supported / static | A database is gone when its last holder lets go of it: the last | [memory.h:33](../gyldan-memory/include/gyldan/memory/memory.h#L33) |
| MEM-6 | supported / static | By default it writes no journal. It can be given journals to | [memory.h:67](../gyldan-memory/include/gyldan/memory/memory.h#L67) |
| MEM-7 | supported / static | It can be made from what such journals were given: the records | [memory.h:47](../gyldan-memory/include/gyldan/memory/memory.h#L47) |
| MEM-8 | supported / static | Its source of UUIDs is a parameter. With the counting source of | [services.h:66](../gyldan-memory/include/gyldan/memory/services.h#L66) |
| MEM-9 | supported / static | One writer at a time on a handle is enforced within the process, | [gyldan-engine/database.h:877](../gyldan-engine/include/gyldan/engine/database.h#L877) |
| MEM-10 | supported / static | Reads through a handle fixed at a change may be made from other | [gyldan-engine/model_view.h:142](../gyldan-engine/include/gyldan/engine/model_view.h#L142) |
| MEM-11 | supported / static | A storage can be closed while its database is still held, and a | [database_test.cpp:281][S0827] |
| MEM-12 | supported / static | More than one storage can be open over one database at once, | [gyldan-engine/database_test.cpp:191](../gyldan-engine/tests/database_test.cpp#L191) |
| MEM-13 | supported / static | Making a database with a segment size that no segment may have | [services.h:17](../gyldan-memory/include/gyldan/memory/services.h#L17) |
| MEM-14 | supported / static | A storage made before a `fork` is unusable in the child | [memory.h:20](../gyldan-memory/include/gyldan/memory/memory.h#L20) |
| MEM-15 | supported / static | Any number of databases in memory can exist in one process at | [services_test.cpp:84](../gyldan-memory/tests/services_test.cpp#L84) |
| MEM-16 | partial / static | A database in memory has a UUID of its own, given when it is | [memory.h:39][S0818] |
| MEM-U-random-layered-replay | unverified / static | Random multi-handle concurrent-transaction/merge capture replay at every version | [gyldan-core/suite.h:353][S0823] |
| MEM-U-threaded-fixed-readers | unverified / static | Other-thread fixed readers during a long commit run | [database_test.cpp:139][S0822] |
| MEM-U-last-holder-cleanup | unverified / static | Last owner/session/value release destroys heap segments and registry | [database_test.cpp:281][S0827] |
| MEM-U-source-callback-locking | unverified / static | UUID source service does not hold native blocking mutex while Python callback waits for GIL | [gyldan-engine/database.h:617][S0767] |
| MEM-U-deferred-plain-store | deferred / static | Direct plain Store backend | [REQUIREMENTS.md:252][S0040] |
| MEM-U-deferred-larger-segments | deferred / static | Automatic larger segments for one oversized allocation | [REQUIREMENTS.md:254][S0041] |
| MEM-U-deferred-file-journal | deferred / static | Saving/loading an in-memory database via journal files | [REQUIREMENTS.md:257][S0042] |
| MEM-U-platform-source-rules | supported / static | All platform implementations included in static source checks | [CMakeLists.txt:29][S0831] |

</details>

### gyldan-shared

Snapshot: [2dc70b0a4b76](https://github.com/owebeeone/gyldan-shared/commit/2dc70b0a4b76aeeaf4a582cbcbe98e72f6cdfc89). 86 defined prefixed IDs; 86 additional/local clauses.

Current main alpha has an implemented native Shared/Engine bridge, durable journal integration, lazy units, retained stale views, seeded sealed-prefix restart and exact target repair. One confirmed implementation shortfall is SHR-84 general leftover administration. Required acceptance remains incomplete for exhaustive durable-byte crash sweeps, full canonical random byte comparison, ENG-140 native store-model worlds, several composed counter/attachment/diagnostic matrices and wider real-process scenarios. Four explicit future storage features remain deferred. Current platform acceptance must not be inferred from archived E; source-matching 19-Nov installed SharedPy results give narrower current Release evidence. Current retained-reader optimization also supersedes older resource wording.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-shared/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-shared/dev-docs/API.md#L1); [IMPLEMENTATION_DECISIONS.md:1](../gyldan-shared/dev-docs/IMPLEMENTATION_DECISIONS.md#L1); [DESIGN.md:1](../gyldan-shared/dev-docs/DESIGN.md#L1); [README.md:1](../gyldan-shared/README.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| SHR-84, TEST@1041 | partial; defect; limits alpha completion claim; confidence high | General proved-leftover cleanup is not implemented on healthy writable open or first lock acquisition. Existing deletion is limited to unrecognized derived candidates discovered during a rebuild; no prepared-empty-child-journal cleanup path was found.<br>**Impact:** Interrupted preparations and eligible obsolete derived files can accumulate and continue adding to mandatory directory scans; normative alpha cleanup requirement is unmet.<br>**Next:** Target main, alpha: implement proof-based post-success/first-acquisition administration and exact safety tests; coordinate Files/Catalog only if a small feasibility check proves the existing route insufficient. | [native_open.h:830][S0848]; [native_open.h:978](../gyldan-shared/include/gyldan/shared/native_open.h#L978); [native_open.h:1603](../gyldan-shared/include/gyldan/shared/native_open.h#L1603); [REQUIREMENTS.md:696](../gyldan-shared/dev-docs/REQUIREMENTS.md#L696) |
| TEST@881, TEST@884, TEST@886, TEST@898, TEST@939, TEST@971, TEST@974, TEST@982, TEST@1014, TEST@1059 | partial; qualification-gap; limits alpha completion claim; confidence high | Required every-write/every-sync long-run crash sweep, every recovery/rebuild/creation step, post-recovery follow-on invariant, each-unit commit sync and complete refusal/name durability matrix are not present as the prescribed complete sweeps. Heap power-loss test materializes one durable image after one commit/rollback; replacement protocol test uses eight logical mock cuts. Native tests cover selected actual boundaries.<br>**Impact:** Strong focused tests support ordering and recovery, but the explicitly mandated exhaustive acceptance coverage remains incomplete; no arbitrary-cut or device power-loss certification follows.<br>**Next:** Target main, alpha: add instrumented MemoryFolder/heap crash enumeration and journal/name invariants, then run the required suite; preserve the focused tests. | [REQUIREMENTS.md:881](../gyldan-shared/dev-docs/REQUIREMENTS.md#L881); [heap_space_test.cpp:194](../gyldan-shared/tests/heap_space_test.cpp#L194); [recovery_test.cpp:566](../gyldan-shared/tests/recovery_test.cpp#L566); [unit_files_test.cpp:113](../gyldan-shared/tests/unit_files_test.cpp#L113) |
| TEST@904 | unverified; qualification-gap; limits alpha completion claim; confidence high | No long-random-run comparison of all live versus journal-only replay segment capacities and used extents/padding was found. Current native sealed repair tests compare exact target/retained file bytes for a short four-update workload; full journal-only rebuild test compares logical state and unchanged journal.<br>**Impact:** SHR-45 deterministic replay has architectural and sampled byte evidence, but its explicit canonical whole-working-copy random acceptance test remains unverified.<br>**Next:** Target main, alpha: supply the canonical used-extent/capacity/padding comparison over a long random native/heap run; do not require boot/control metadata bytes to match. | [REQUIREMENTS.md:904](../gyldan-shared/dev-docs/REQUIREMENTS.md#L904); [native_open_test.cpp:260](../gyldan-shared/tests/native_open_test.cpp#L260); [native_open_test.cpp:640](../gyldan-shared/tests/native_open_test.cpp#L640) |
| TEST@888, TEST@919, TEST@955 | partial; qualification-gap; limits alpha completion claim; confidence high | Mapped/gate components and one public map failure are tested, but Shared lacks the full composed every-initial-attachment, later-growth checked/unchecked I/O+checksum retry matrix and all specified paused seal/capture/replacement interleavings.<br>**Impact:** Actual eager mapping and dynamic attachment are delegated to implemented Mapped provider; missing composed tests leave error propagation, attempt-only cleanup and stable fixed captures insufficiently qualified at Shared boundary.<br>**Next:** Target main, alpha: add composed Shared fault tests and trace relevant existing Mapped/SharedPy cases before duplicating provider tests. | [REQUIREMENTS.md:955](../gyldan-shared/dev-docs/REQUIREMENTS.md#L955); [public_api_test.cpp:457](../gyldan-shared/tests/public_api_test.cpp#L457); [native_capture_race_test.cpp:180](../gyldan-shared/tests/native_capture_race_test.cpp#L180); [seal_executor_test.cpp:110](../gyldan-shared/tests/seal_executor_test.cpp#L110) |
| TEST@917, TEST@928 | partial; qualification-gap; limits alpha completion claim; confidence high | Borrowed-proof tests and fail-open scan tests support single authority/fresh inventory, but the required per-change lock counters and directory/common/kind-header byte counters across all selectors/trusted/cached opens are absent.<br>**Impact:** The functional path is present; the explicit measurable cost/exclusion acceptance proof is incomplete.<br>**Next:** Target main, alpha: instrument the existing collaborators and add operation/byte count assertions at the requested public paths. | [authority_test.cpp:159](../gyldan-shared/tests/authority_test.cpp#L159); [discovery_test.cpp:98](../gyldan-shared/tests/discovery_test.cpp#L98) |
| TEST@941, TEST@1024, TEST@1028 | partial; qualification-gap; limits alpha completion claim; confidence high | Discovery tests cover multiple selectors, damaged child, duplicate physical identities and readonly aliases; they do not enumerate every specified Catalog problem, ancestry disagreement/creation-history case and complete retained-damaged-listing/stem propagation matrix.<br>**Impact:** No new defect is asserted; complete contract-to-case acceptance trace is missing for broad diagnostic clauses.<br>**Next:** Target main, alpha: inventory existing provider cases and add only missing composed Shared cases with exact expected reasons and no-mutation checks. | [discovery_test.cpp:137](../gyldan-shared/tests/discovery_test.cpp#L137); [discovery_test.cpp:171](../gyldan-shared/tests/discovery_test.cpp#L171); [native_replay_plan_test.cpp:660](../gyldan-shared/tests/native_replay_plan_test.cpp#L660) |
| TEST@1081 | missing; qualification-gap; limits alpha completion claim; confidence high | The required Engine-store world running each B+Tree/GrowList/RadixMap/ObjectTable model test plus combined random structures over Shared mapped storage, both single-process and separate writer/readers at independent addresses, is not registered or implemented in this member. Core conformance is a different suite.<br>**Impact:** Explicit required store integration acceptance remains absent even though Core/native model conformance passes.<br>**Next:** Target main, alpha: instantiate the exported Engine store-world suites against actual Shared mapped provider and add separate-address process world using existing supported APIs. | [REQUIREMENTS.md:1081](../gyldan-shared/dev-docs/REQUIREMENTS.md#L1081); [CMakeLists.txt:30][S0869]; [CMakeLists.txt:1](../gyldan-shared/tests/conformance/CMakeLists.txt#L1) |
| TEST@1088, TEST@1090, TEST@1091, TEST@1093, TEST@1097, TEST@1101, TEST@1102, TEST@1104, TEST@1109, TEST@1113, TEST@1114, TEST@1118, TEST@1119, TEST@1122 | partial; qualification-gap; limits alpha completion claim; confidence high | Native subprocess coverage consists of holder/probe/verify, POSIX fork and three abrupt commit exits. Mandated random writer/creation kills; killed catch-up/rebuild; already-open-reader recovery; simultaneous independent commits; existing-session child discover/rescan races; repeated read/rebuild captures and reader-kill/idle-open stress are absent or only represented by same-process/component tests.<br>**Impact:** Process isolation, contention and named commit crash recovery are supported; required wider process acceptance is incomplete.<br>**Next:** Target main, alpha: extend process harness with deterministic handshakes and bounded randomized cuts for the missing required scenarios; do not infer them from green Core conformance. | [native_process_test.py:73][S0871]; [native_process_test.cpp:71](../gyldan-shared/tests/native_process_test.cpp#L71); [native_process_test.cpp:142](../gyldan-shared/tests/native_process_test.cpp#L142) |
| SHR-103, DEFERRED.snapshot-file, DEFERRED.multiple-parent, DEFERRED.oversized-object | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Snapshot-file acceleration, multiple-parent inheritance, oversized-object/larger-segment creation and sealed EOF truncation are expressly outside first build.<br>**Impact:** Current fixed-capacity/root-or-one-parent/full-journal design does not provide these future features; none is an alpha blocker.<br>**Next:** Keep explicit future backlog. Target a separately authorized post-alpha feature release; do not add earlier-alpha compatibility mechanisms. | [REQUIREMENTS.md:423][S0043]; [REQUIREMENTS.md:1146](../gyldan-shared/dev-docs/REQUIREMENTS.md#L1146) |
| SUPERSEDED.direct-baseline, SUPERSEDED.staging-poison, DRIFT.read-backing-future | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Accepted later bootstrap/staging decisions explicitly override older prose; retained-view resource text has additionally fallen behind current shared-reader implementation.<br>**Impact:** Following old snippets could misstate current baseline/after-staging behavior or report an already implemented memory improvement as future; current tested source uses the later contracts.<br>**Next:** Target main, alpha documentation: reconcile old rows/resource notes with accepted decisions/current code; do not implement compatibility behavior for old alpha states. | [IMPLEMENTATION_DECISIONS.md:31](../gyldan-shared/dev-docs/IMPLEMENTATION_DECISIONS.md#L31); [DESIGN.md:489][S0876]; [IMPLEMENTATION_DECISIONS.md:230](../gyldan-shared/dev-docs/IMPLEMENTATION_DECISIONS.md#L230); [native_store_test.cpp:163](../gyldan-shared/tests/native_store_test.cpp#L163) |
| QUALIFICATION.current-platforms | unverified; qualification-gap; limits alpha completion claim; confidence high | Archived E functional native matrix (7ffc53f1..., 24 JUnit/1104 tests) is source-qualified and predates later changes. Current Shared head/files exactly match 19-Nov perf validation SOURCE_AFTER, but that run records native Generations/ObjectTable checks and installed SharedPy 83 pass/3 expected skips, not a fresh standalone full Shared Debug/Release/platform matrix.<br>**Impact:** Cannot claim current Shared snapshot is fully requalified across platforms or devices from archived E or 249 unrelated native checks. Physical device power-cut acceptance is separately not claimed.<br>**Next:** Target main, alpha qualification: run current Shared required profiles with exact source manifests and distinguish functional crash faults, NTFS creation capability and physical device qualification. No product/dependency widening is justified by this audit. | [Validation.md:265](../gyldan-shared/dev-docs/Validation.md#L265); [Validation.md:271](../gyldan-shared/dev-docs/Validation.md#L271) |
| CONTRACT.logging-file-scope | unverified; contract-gap; no additional alpha gate asserted; confidence high | Opt-in diagnostic output creates/appends a log through Files directly, including logging before native admission. Literal universal Catalog-file/refused-open/read-only purity clauses do not state whether diagnostic files are excluded.<br>**Impact:** The storage path can satisfy its file and reader invariants while explicit logging writes additional diagnostic bytes. The intended scope is ambiguous; this is not evidence of database-state corruption.<br>**Next:** Target main, alpha documentation: clarify whether user-enabled diagnostic files and output are excluded from SHR-3/17/50, tracing the exception to accepted logging behavior. No unsolicited storage/logger redesign. | [REQUIREMENTS.md:41](../gyldan-shared/dev-docs/REQUIREMENTS.md#L41); [REQUIREMENTS.md:170](../gyldan-shared/dev-docs/REQUIREMENTS.md#L170); [REQUIREMENTS.md:446](../gyldan-shared/dev-docs/REQUIREMENTS.md#L446); [logging.h:135][S0884]; [database.h:229][S0885] |
| DEFERRED.replay-cursor-optimization | deferred; optimization; no additional alpha gate asserted; confidence high | NativeReplayPlan load_next rescans its captured input for the consumed ordinal, with a prior duplicate-identity scan. API explicitly documents quadratic initial replay and a future Journal-owned cursor.<br>**Impact:** Long journal-only replay can do increasing scan work, while memory is bounded and healthy/checkpoint paths retain their independent contract. No measured speed target is violated by this observation.<br>**Next:** Separate authorized future performance work: verify an existing Journal iterator/cursor route before proposing provider changes; preserve fixed EOF and dependency proofs. No benchmark or implementation change in this audit. | [native_replay_plan.h:415][S0886]; [API.md:438][S0047] |

Validation limits:

- Static read-only inspection; no test/build/profile/benchmark/remote action run. Native factory, source selection, recovery plans, staged activation, certified restart/repair and existing test bodies inspected. Supported means implementation/test support, not universal proof.
- E archived capsule 7ffc53f1f9a3066492e9cdb301e34d27cdfeb4add3616b86b93668e57e291a86: reported 24 XML/1104 Shared tests, 88 provider XML/5918 tests. Not current-run and not later logging/performance/dependency source qualification. Rosetta is not Intel hardware; Pi ext4/Btrfs reused verified XFS binaries; no physical power-cut acceptance claimed.
- 19-Nov perf SOURCE_AFTER records this exact Shared head and all recorded Shared file hashes match current files. Installed SharedPy regression 83 passed/3 expected skips is evidence of composed current Release consumption, not every native Shared suite or current Debug/cross-platform acceptance. Root report snapshot predates current root documentation head.
- Local NTFS fresh recursive creation has separately reported post-E evidence; strict ReFS/unqualified routes are explicit capability refusals, with an optional best-effort route tested using injected completion. Do not label NTFS creation or current native factory unimplemented.
- No substantive product source change/head drift found during this review. Required-test gaps are acceptance gaps; they are not automatically missing production features. No earlier-alpha compatibility is required.

<details>
<summary>Complete coverage ledger: 172 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| SHR-1 | supported / static | It implements the abstract interface of gyldan-core and passes | [conformance_test.cpp:102][S0887] |
| SHR-2 | supported / static | It is the engine of gyldan-engine, unchanged, on the segment | [database.h:58][S0888] |
| SHR-3 | supported / static | Every file it touches is found, created and named through | [discovery.h:17](../gyldan-shared/include/gyldan/shared/discovery.h#L17) |
| SHR-4 | supported / static | The segment space is a collaborator that a test replaces. In | [heap_working_set.h:189][S0890] |
| SHR-5 | supported / static | On a segment space in ordinary memory, a rebuild is made in a | [heap_working_set.h:189][S0890] |
| SHR-6 | supported / static | What it asks of a segment space is stated once, here, as a | [traits.h:10](../gyldan-shared/include/gyldan/shared/traits.h#L10) |
| SHR-7 | supported / static | A program creates, opens and lists databases on disk by giving a | [database.h:291][S0892] |
| SHR-8 | supported / static | The journals are the authority. Nothing in a working copy is | [native_open.h:1458][S0893] |
| SHR-9 | supported / static | For tests, a collaborator is called at each named point of a | [unit_files.h:65][S0894] |
| SHR-10 | supported / static | A database is created at a place the caller names and opened | [discovery.h:296][S0895] |
| SHR-98 | supported / static | Creating a database takes its symbolic stem and gives it to | [discovery.h:296][S0895] |
| SHR-11 | supported / static | Every database open first asks the catalogue to scan all files | [discovery.h:296][S0895] |
| SHR-12 | supported / static | A database can be opened to read and write, or to read only. | [database.h:291][S0892] |
| SHR-13 | supported / static | Opening always pays for the directory inventory of SHR-11, | [discovery.h:296][S0895] |
| SHR-14 | supported / static | Creating a database, interrupted at any instant, leaves either | [unit_files.h:30][S0896] |
| SHR-15 | supported / static | An open that runs while another process is creating the same | [unit_files.h:30][S0896] |
| SHR-16 | supported / static | Listing a folder, or trying to open one that holds no database, | [location.h:30][S0897] |
| SHR-17 | supported / static | An open that is refused leaves the folder as it found it: no | [native_open.h:1506](../gyldan-shared/include/gyldan/shared/native_open.h#L1506) |
| SHR-18 | supported / static | If the identity of the current boot cannot be read, creating a | [location.h:30][S0897] |
| SHR-19 | supported / static | Creating a database makes the `.gyldan` folder, with every | [database.h:135][S0899] |
| SHR-97 | supported / static | A configured segment size that no segment may have, given to | [location.h:16][S0900] |
| SHR-20 | supported / static | One process writes a unit at a time (SHR-60). The writer's lock | [authority.h:255][S0901] |
| SHR-21 | supported / static | A transaction that cannot take the lock is refused at once, with | [authority.h:255][S0901] |
| SHR-22 | supported / static | When a writer takes a unit's lock it checks whether the unit's | [native_open.h:830][S0848] |
| SHR-23 | supported / static | If the journal does hold more, the writer applies what is | [native_open.h:830][S0848] |
| SHR-24 | supported / static | A change made outside a transaction (making the root, making a | [native_factory.h:378][S0902] |
| SHR-25 | supported / static | Two opens of one database in the same process exclude each | [authority.h:255][S0901] |
| SHR-26 | supported / static | A change refused because one of its locks is held leaves no | [authority.h:255][S0901] |
| SHR-27 | supported / static | An open to read and write does not fail because a writer in | [native_open.h:760](../gyldan-shared/include/gyldan/shared/native_open.h#L760) |
| SHR-28 | supported / static | A rebuild replaces a unit's working copy only while it holds | [native_open.h:1469](../gyldan-shared/include/gyldan/shared/native_open.h#L1469) |
| SHR-29 | supported / static | A unit's writer's lock is taken once, by gyldan-shared: the | [native_factory.h:378][S0902] |
| SHR-96 | supported / static | Each time it takes a unit's writer's lock, and before it | [native_store.h:288][S0905] |
| SHR-30 | supported / static | A commit returns only when its record is durable in the journal. | [journal_adapter.h:300][S0906] |
| SHR-31 | supported / static | The record is made durable after the new state is fully built | [journal_adapter.h:300][S0906] |
| SHR-32 | supported / static | If the outcome of a commit is not known, the storage refuses | [session.h:63][S0907] |
| SHR-100 | supported / static | A commit that fails with an I/O error, or whose outcome is | [session.h:63][S0907] |
| SHR-99 | supported / static | An opened storage implements gyldan-core's read-only | [outcome.h:81][S0908] |
| SHR-33 | supported / static | Before the first commit after a create or an open returns, the | [unit_files.h:64][S0909] |
| SHR-34 | supported / static | The boot of the system is recorded in a unit's working copy by | [unit_files.h:64][S0909] |
| SHR-40 | supported / static | Whatever state the working copy is in, an open to read and | [native_open.h:730][S0910] |
| SHR-41 | supported / static | A writer killed at any instant leaves a database that opens to | [native_open.h:730][S0910] |
| SHR-42 | supported / static | If the working copy is sound and only behind, the missing | [native_open.h:730][S0910] |
| SHR-43 | supported / static | If the working copy is not to be trusted, or is missing or | [native_open.h:730][S0910] |
| SHR-102 | supported / static | Before rebuilding an affected unit's state, shared makes | [native_open.h:1013][S0911] |
| SHR-44 | supported / static | A rebuild interrupted at any instant leaves a database that | [native_open.h:730][S0910] |
| SHR-45 | supported / static | A working copy made by replaying the journal, at the same | [native_open.h:1578][S0912] |
| SHR-46 | supported / static | Opening says, for each unit it opens, which of these it did: | [storage.h:137](../gyldan-shared/include/gyldan/shared/storage.h#L137) |
| SHR-47 | supported / static | After a restart of the system, a unit's sealed segments are | [native_open.h:1104][S0914] |
| SHR-48 | supported / static | A sealed segment found damaged is made again alone, at its | [native_open.h:1104][S0914] |
| SHR-103 | deferred / static | Deferred. Sealed-segment EOF truncation is outside the first | [REQUIREMENTS.md:423][S0043] |
| SHR-49 | supported / static | Before a working copy is brought up to date or rebuilt from a | [recovery.h:180][S0915] |
| SHR-90 | supported / static | Replaying a journal applies every transaction that has a | [native_replay.h:148][S0916] |
| SHR-91 | supported / static | Replay decides nothing for itself. It applies each record | [native_replay.h:148][S0916] |
| SHR-50 | supported / static | A process that only reads takes no lock, writes nothing shared | [native_open.h:746][S0917] |
| SHR-51 | supported / static | A reader sees a change as soon as it is published. So does an | [native_open.h:746][S0917] |
| SHR-52 | supported / static | Each read sees one published state of each unit it reads | [native_open.h:746][S0917] |
| SHR-53 | supported / static | A reader whose files have been replaced by a rebuild is told so, | [native_open.h:746][S0917] |
| SHR-54 | supported / static | A reader that ends, however it ends, leaves nothing behind that | [native_open.h:746][S0917] |
| SHR-55 | supported / static | A read-only open never rebuilds a working copy and never brings | [native_open.h:746][S0917] |
| SHR-56 | supported / static | A read-only open reads journal header metadata for the | [native_open.h:746][S0917] |
| SHR-57 | supported / static | Every change asked of a database opened to read only (starting | [native_open.h:746][S0917] |
| SHR-58 | supported / static | A read through a handle fixed before the files were replaced | [native_open.h:746][S0917] |
| SHR-59 | supported / static | A read-only open that meets a rebuild in progress, or files | [native_open.h:746][S0917] |
| SHR-60 | supported / static | Each handle that is written independently is a unit of its own. | [native_factory.h:531][S0918] |
| SHR-101 | supported / static | Shared supplies the same immutable logical ancestry to | [native_factory.h:108][S0919] |
| SHR-61 | supported / static | A unit recovers and rebuilds on its own. A handle nobody is | [native_open.h:1485](../gyldan-shared/include/gyldan/shared/native_open.h#L1485) |
| SHR-62 | supported / static | Writers in different units can commit at the same time, in | [authority.h:255][S0901] |
| SHR-63 | supported / static | A merge of a child into its parent takes both units' locks, | [native_factory.h:378][S0902] |
| SHR-64 | supported / static | Making a child is a change in the parent's journal, which names | [native_factory.h:531][S0918] |
| SHR-65 | supported / static | Opening a database opens the root's unit. A child's unit is | [native_factory.h:132][S0921] |
| SHR-66 | supported / static | A child made by one process is listed, read and written by | [native_open.h:692](../gyldan-shared/include/gyldan/shared/native_open.h#L692) |
| SHR-67 | supported / static | A child's journal exists and is durable, under a durable name, | [unit_files.h:30][S0896] |
| SHR-68 | supported / static | Each unit numbers its own changes, independently of every other | [native_factory.h:531][S0918] |
| SHR-69 | supported / static | The files that bring a unit into being, its journal and the | [unit_files.h:30][S0896] |
| SHR-70 | supported / static | Nothing is written to a journal about segments, and nothing in a | [database.h:58][S0888] |
| SHR-71 | supported / static | Root creation is an unnumbered lifecycle operation. It is | [native_open_test.cpp:226][S0923] |
| SHR-72 | supported / static | History is kept for good. gyldan-shared never deletes, cuts | [journal_adapter.h:372][S0924] |
| SHR-73 | supported / static | The version of the record encoding (CORE-62 of gyldan-core) is | [journal_adapter.h:363][S0925] |
| SHR-74 | supported / static | It supplies the journal the engine writes to (`ChangeJournal` | [journal_adapter.h:257](../gyldan-shared/include/gyldan/shared/journal_adapter.h#L257) |
| SHR-75 | supported / static | It tells the engine one of three things about a change it was | [journal_adapter.h:300][S0906] |
| SHR-80 | supported / static | For each problem the catalogue reports, opening does one of | [discovery.h:345][S0927] |
| SHR-81 | supported / static | A journal that reads whole but holds a record that cannot be | [native_replay.h:18][S0928] |
| SHR-82 | supported / static | A working copy is brought up to date from a journal only if the | [recovery.h:141][S0929] |
| SHR-83 | supported / static | If one unit's journal depends on a change of another unit (the | [recovery.h:141][S0929] |
| SHR-84 | partial / static | What an interrupted creation or an interrupted rebuild left for | [native_open.h:830][S0848] |
| SHR-95 | supported / static | A storage opened before a `fork` is unusable in the child. It | [session.h:27][S0930] |
| TEST@880 | supported / static | The conformance suite of gyldan-core. | [conformance_test.cpp:102][S0887] |
| TEST@881 | partial / static | SHR-40 and SHR-41: a power loss simulated at every write and every sync of a | [native_open.h:730][S0910] |
| TEST@884 | partial / static | SHR-42: the bringing up to date of a working copy interrupted at every | [native_open.h:730][S0910] |
| TEST@886 | partial / static | SHR-43 and SHR-44: a rebuild interrupted at every step. No lock file is | [native_open.h:730][S0910] |
| TEST@888 | partial / static | SHR-28 and SHR-102: pause before replay, after intermediate candidate | [native_open.h:1013][S0911] |
| TEST@898 | partial / static | After each recovery and each rebuild in these tests: a further commit | [native_open.h:730][S0910] |
| TEST@901 | supported / static | SHR-8: every file of a working copy removed, then an open to read and | [native_open.h:1458][S0893] |
| TEST@904 | unverified / static | SHR-45: for a long random run, the segments made by replaying the journal | [native_open.h:1578][S0912] |
| TEST@908 | supported / static | SHR-47 and SHR-48: after a simulated restart the sealed segments are not | [native_open.h:1104][S0914] |
| TEST@912 | supported / static | SHR-34: the boot is recorded before a state is visible when it differs, | [unit_files.h:64][S0909] |
| TEST@915 | supported / static | SHR-22: a count showing that a transaction start reads no record of a | [native_open.h:830][S0848] |
| TEST@917 | partial / static | SHR-29: a count showing that each change takes each unit's lock once, and | [native_factory.h:378][S0902] |
| TEST@919 | partial / static | SHR-96: publish a rollover while delaying the seal worker before its | [native_store.h:288][S0905] |
| TEST@928 | partial / static | SHR-11 and SHR-13: count directory entries and common/kind-header bytes | [discovery.h:296][S0895] |
| TEST@939 | partial / static | SHR-14: a creation interrupted at every step. The folder then lists no | [unit_files.h:30][S0896] |
| TEST@941 | partial / static | SHR-10 and SHR-98: no database, one database with many child journals, | [discovery.h:296][S0895] |
| TEST@950 | supported / static | SHR-19: a create at a place whose folders do not exist makes them, durably; | [database.h:135][S0899] |
| TEST@952 | supported / static | SHR-97: an allocation too large for the unit's configured segment size | [location.h:16][S0900] |
| TEST@955 | partial / static | SHR-7 and SHR-65: opening a handle maps all existing segments in its | [native_factory.h:132][S0921] |
| TEST@971 | partial / static | SHR-33: a creation interrupted before its names are durable, then an open. | [unit_files.h:64][S0909] |
| TEST@974 | partial / static | SHR-16 and SHR-17: after every refused open in these tests, the folder's | [location.h:30][S0897] |
| TEST@978 | supported / static | SHR-18: a boot source that cannot say its boot. A create makes nothing, and | [location.h:30][S0897] |
| TEST@980 | supported / static | SHR-49: a journal whose sync fails stops an open before anything is applied | [recovery.h:180][S0915] |
| TEST@982 | partial / static | SHR-32: the sync of a commit failed in each unit in turn. Nothing is | [session.h:63][S0907] |
| TEST@987 | supported / static | SHR-100: after commit I/O failure or unknown outcome, retained objects and | [session.h:63][S0907] |
| TEST@999 | supported / static | SHR-99: after reopening the same location, look up committed numbered | [outcome.h:81][S0908] |
| TEST@1011 | supported / static | SHR-75: each answer the journal can give for a change reaches the engine | [journal_adapter.h:300][S0906] |
| TEST@1014 | partial / static | SHR-72: across all of these tests, no journal is ever shorter than its | [journal_adapter.h:372][S0924] |
| TEST@1016 | supported / static | SHR-73: a journal whose record encoding is of an unknown version is | [journal_adapter.h:363][S0925] |
| TEST@1018 | supported / static | SHR-90 and SHR-91: a journal holding committed, aborted and unfinished | [native_replay.h:148][S0916] |
| TEST@1022 | supported / static | SHR-71: the first transaction that touches an instance in the root's | [native_open_test.cpp:226][S0923] |
| TEST@1024 | partial / static | SHR-80: each problem the catalogue reports, set up, with the outcome SHR-80 | [discovery.h:345][S0927] |
| TEST@1028 | partial / static | SHR-101: a root with an empty parent list, including one whose handle | [native_factory.h:108][S0919] |
| TEST@1034 | supported / static | SHR-81 to SHR-83: a journal with a record that cannot be applied; a journal | [native_replay.h:18][S0928] |
| TEST@1041 | partial / static | SHR-84: leftovers of an interrupted creation and of an interrupted rebuild | [native_open.h:830][S0848] |
| TEST@1046 | supported / static | SHR-55 and SHR-56: a read-only open of a working copy that is missing, | [native_open.h:746][S0917] |
| TEST@1050 | supported / static | SHR-57: each change asked of a read-only database is refused with the state | [native_open.h:746][S0917] |
| TEST@1052 | supported / static | SHR-58: a fixed handle held while the working copy is marked as replaced | [native_open.h:746][S0917] |
| TEST@1055 | supported / static | SHR-25 and SHR-26: two opens in one process take turns, the second refused | [authority.h:255][S0901] |
| TEST@1059 | partial / static | SHR-9: each named point is reached, in order, in a commit, a change outside | [unit_files.h:65][S0894] |
| TEST@1062 | supported / static | SHR-95: with the process source changed to stand for a fork while a | [session.h:27][S0930] |
| TEST@1067 | supported / static | a child of each mode, whose changes are found only in its own journal and | [native_open.h:730][S0910] |
| TEST@1069 | supported / static | parent and child opened again to the same state, and both written again; | [native_open.h:730][S0910] |
| TEST@1070 | supported / static | one unit brought up to date, and one rebuilt, without the other; | [native_open.h:730][S0910] |
| TEST@1071 | supported / static | a child's journal missing or damaged refuses that child and not its | [native_open.h:730][S0910] |
| TEST@1073 | supported / static | a merge refused when either lock is held; | [native_open.h:730][S0910] |
| TEST@1074 | supported / static | a journal that no committed record names is passed over; | [native_open.h:730][S0910] |
| TEST@1075 | supported / static | a parent and a child committed in turn: each numbers its own changes | [native_open.h:730][S0910] |
| TEST@1078 | supported / static | a read through a child while its parent commits sees one state of each | [native_open.h:730][S0910] |
| TEST@1081 | missing / static | The tests gyldan-engine supplies for any store (ENG-140 there), which are | [CMakeLists.txt:30][S0869] |
| TEST@1088 | partial / static | a writer killed outright at each named point of a commit (SHR-9), and at | [native_process_test.py:73][S0871] |
| TEST@1090 | missing / static | a creation killed at random instants (SHR-14); | [native_process_test.py:73][S0871] |
| TEST@1091 | missing / static | an open killed while it brings a working copy up to date and while it | [native_process_test.py:73][S0871] |
| TEST@1093 | partial / static | several writers taking turns, and one refused while another holds the | [native_process_test.py:73][S0871] |
| TEST@1095 | supported / static | an open to read and write made while another process holds the lock: it | [native_process_test.py:73][S0871] |
| TEST@1097 | partial / static | a writer killed after its commit is durable and before it is published: | [native_process_test.py:73][S0871] |
| TEST@1101 | partial / static | two processes committing in different units at the same time (SHR-62); | [native_process_test.py:73][S0871] |
| TEST@1102 | missing / static | a child made by one process, then listed and written by another that was | [native_process_test.py:73][S0871] |
| TEST@1104 | missing / static | a child lookup missing from the opening inventory, and a required file | [native_process_test.py:73][S0871] |
| TEST@1109 | partial / static | a rescan finding a required file of a live session missing or finding | [native_process_test.py:73][S0871] |
| TEST@1113 | missing / static | readers in other processes following a writer, each read whole; | [native_process_test.py:73][S0871] |
| TEST@1114 | missing / static | readers reading as fast as they can while a writer commits: each lock can | [native_process_test.py:73][S0871] |
| TEST@1118 | missing / static | a rebuild under a reader, which is told the files were replaced; | [native_process_test.py:73][S0871] |
| TEST@1119 | missing / static | a reader opening again and again while another process rebuilds, refused | [native_process_test.py:73][S0871] |
| TEST@1122 | partial / static | a rebuild needed while another process holds the unit's lock, and one | [native_process_test.py:73][S0871] |
| TEST@1126 | supported / static | a process forked with a storage open and a transaction open on it: the | [native_process_test.py:73][S0871] |
| TEST@1130 | supported / static | the calls that take a path: a database created with a symbolic stem, | [native_process_test.py:73][S0871] |
| TEST@1134 | supported / static | a restart of the system simulated by a different boot identity. | [native_process_test.py:73][S0871] |
| DEFERRED.snapshot-file | deferred / static | Optional standalone working-state snapshot to shorten rebuild while preserving complete journal | [REQUIREMENTS.md:1151][S0044] |
| DEFERRED.multiple-parent | deferred / static | Multiple-parent handle inheritance; first build root/one-parent only | [REQUIREMENTS.md:1155][S0045] |
| DEFERRED.oversized-object | deferred / static | Dedicated larger segments/oversized objects beyond fixed unit capacity | [REQUIREMENTS.md:1158][S0046] |
| API.package | supported / static | C++23 gyldan::shared target, installed headers/package and source/installed consumers | [CMakeLists.txt:35](../gyldan-shared/CMakeLists.txt#L35) |
| API.compound-errors | supported / static | Public aliases preserve compound Files/Catalog failure payloads | [storage.h:16](../gyldan-shared/include/gyldan/shared/storage.h#L16) |
| DECISION.staging-retry | supported / static | Known-uncommitted staging I/O rolls back logical view and permits next same-session transaction | [journal_adapter.h:404](../gyldan-shared/include/gyldan/shared/journal_adapter.h#L404) |
| API.bounded-replay-memory | supported / static | One owning next plan per journal, fixed EOF and bounded saved-boundary checkpoint path | [native_replay_plan.h:65](../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L65) |
| API.background-sealing | supported / static | Per-publication tickets, separate authority, retry diagnostics, no commit outcome change | [seal_executor.h:96](../gyldan-shared/include/gyldan/shared/seal_executor.h#L96) |
| API.publication-return | supported / static | Fallible preparation before durability and committed visibility preserved after return-path error | [native_store.h:489](../gyldan-shared/include/gyldan/shared/native_store.h#L489) |
| README.logging-routing | supported / static | Explicit per-database enable/default/custom path, append delivery, identity/category settings and independent diagnostics | [logging.h:129](../gyldan-shared/include/gyldan/shared/logging.h#L129) |
| README.recovery-logging | supported / static | Injected Sources logging starts after root selection and errors retain native behavior | [database.h:229][S0885] |
| OUT-OF-SCOPE | supported / static | No model reimplementation, private journal/common-header formats, segment reclamation or cross-machine sharing | [database.h:58][S0888] |
| SUPERSEDED.direct-baseline | superseded / static | Earlier direct unjournalled baseline is replaced by ordinary root bootstrap change 1 | [native_open_test.cpp:235](../gyldan-shared/tests/native_open_test.cpp#L235) |
| SUPERSEDED.staging-poison | superseded / static | Older DESIGN append-failure poison/reopen table replaced by exact staging-proof same-session retry | [DESIGN.md:489][S0876] |
| DRIFT.read-backing-future | superseded / static | Decision ledger describes shared read backing as future despite current implementation | [native_store.h:105](../gyldan-shared/include/gyldan/shared/native_store.h#L105) |
| QUALIFICATION.current-platforms | unverified / static | Current native Shared snapshot platform acceptance | [CMakeLists.txt:1](../gyldan-shared/tests/CMakeLists.txt#L1) |
| CONTRACT.logging-file-scope | unverified / static | Scope of storage-file, refused-open and read-only purity rules when opt-in diagnostics are enabled | [logging.h:135][S0884] |
| DEFERRED.replay-cursor-optimization | deferred / static | Journal-owned pull cursor to improve quadratic initial replay baseline | [native_replay_plan.h:415][S0886] |

</details>

### gyldan-core-py

Snapshot: [45dc1bc1c217](https://github.com/owebeeone/gyldan-core-py/commit/45dc1bc1c2175719519e6949dcab51a27e6efdcc). 45 defined prefixed IDs; 6 additional/local clauses.

45 PYC definitions plus unnumbered contracts/deferrals reviewed. Broad static implementation evidence, with optional-validator wording conflict and incomplete reusable provider-fault acceptance. Target main, alpha; no fixes.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-core-py/dev-docs/DESIGN.md#L1); [CATALOG_AND_HISTORY_API.md:1](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#L1); [OBJECT_LAYER_API.md:1](../gyldan-core-py/dev-docs/OBJECT_LAYER_API.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| PYC-1 | partial; contract-gap; limits alpha completion claim; confidence high | PYC-1 says imports nothing outside the standard library; optional validator authoring/provider helpers now import native-backed Validator.<br>**Impact:** The root runtime path remains lightweight, but validation module users need a separate native package.<br>**Next:** Reconcile requirement/README with intended optional validation boundary; preserve standalone root import. | [validation.py:3](../gyldan-core-py/src/gyldan_core/validation.py#L3); [_property_validator.py:15][S0946]; [pyproject.toml:14](../gyldan-core-py/pyproject.toml#L14) |
| PYC-7 | partial; qualification-gap; limits alpha completion claim; confidence high | Reusable cases do not supply required PYC-37/38/39/41 outcome, stale recovery or paused-rebuild cases. Staging notification behavior is tested in the object-layer fault adapter, outside this suite.<br>**Impact:** A green current Model/Layer/Query/Catalog suite is not every-rule conformance.<br>**Next:** Add explicit provider capability/fault fixtures and shared acceptance; retain real filesystem evidence with its provider. | [REQUIREMENTS.md:596](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L596); [cases.py:47](../gyldan-core-py/src/gyldan_core/conformance/cases.py#L47); [catalog_cases.py:17](../gyldan-core-py/src/gyldan_core/conformance/catalog_cases.py#L17); [gyldan-test-py/test_reference.py:107](../gyldan-test-py/tests/test_reference.py#L107) |
| PYC-DEFER-FIELD-VALIDATORS | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Only value-only property rules are integrated.<br>**Impact:** Cross-field rules need a later feature.<br>**Next:** Retain limitation; schedule separately. | [_property_validator.py:30](../gyldan-core-py/src/gyldan_core/_property_validator.py#L30) |
| PYC-DEFER-DIRECT-UUID | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Dedicated UUID accessor is not delivered; Version carries UUIDs.<br>**Impact:** No current feature blocked.<br>**Next:** Decide later if needed. | [DESIGN.md:70][S0049] |
| PYC-BOUNDARY-NATIVE-BYTES | unverified; contract-gap; no additional alpha gate asserted; confidence high | Python str and arbitrary native model bytes lack a settled conversion policy.<br>**Impact:** Pure-reference tests do not certify lossless native-byte interoperability.<br>**Next:** Specify/test model-byte conversion separately from filesystem path transport. | [DESIGN.md:401][S0953] |

Validation limits:

- No builds/tests run. Per-item supported statuses are source/test-body assessments, not universal execution proof.
- 17 Nov GCI results predate 18–19 Nov CorePy Query/Validator changes. Current installed SharedPy Release 83 pass/3 expected skips exercises current CorePy/Python but not all package suites or native Memory.
- No scanner, durability, recovery, rebuild or interprocess implementation belongs in this contract-only package.

<details>
<summary>Complete coverage ledger: 51 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| PYC-1 | partial / static | It is pure Python and imports nothing outside the standard | [pyproject.toml:5][S0954] |
| PYC-2 | supported / static | It contains no store. A store is a class elsewhere that | [pyproject.toml:5][S0954] |
| PYC-3 | supported / static | It states the same model as gyldan-core. Where the two differ in | [CATALOG_AND_HISTORY_API.md:142](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#L142) |
| PYC-4 | supported / static | Instances and handles are named by text ids. A UUID is its text | [values.py:41][S0956] |
| PYC-5 | supported / static | A value travels with its property type, so that a number that is | [values.py:41][S0956] |
| PYC-6 | supported / static | A Python `int` of any size is accepted wherever an integer is. | [values.py:41][S0956] |
| PYC-7 | partial / static | It supplies the conformance tests: each states one rule of the | [cases.py:258][S0957] |
| PYC-8 | supported / static | The suite includes a long random run, checked at every step | [cases.py:258][S0957] |
| PYC-32 | supported / static | The random run also runs a random condition tree after every step, through a live or | [cases.py:258][S0957] |
| PYC-9 | supported / static | The errors an implementation raises are classes defined here, so | [errors.py:10][S0958] |
| PYC-10 | supported / static | A read of a value that is not there has a form that returns a | [catalog.py:66][S0959] |
| PYC-12 | supported / static | Its tests are written for `pytest`. | [pyproject.toml:5][S0954] |
| PYC-13 | supported / static | It is installed as `gyldan-core-py` and imported as | [pyproject.toml:5][S0954] |
| PYC-11 | supported / static | How a database is opened, created and chosen from a folder that | [catalog.py:66][S0959] |
| PYC-19 | supported / static | A value carries a concrete type and is a single value. | [values.py:41][S0956] |
| PYC-20 | supported / static | For each property type the interface states the Python type a | [values.py:41][S0956] |
| PYC-16 | supported / static | A key is `None`, an `int` of any size, a `str`, a `bool` or a | [values.py:41][S0956] |
| PYC-17 | supported / static | `PropertyKey` and `PropertyValue` compare and hash by kind as | [values.py:41][S0956] |
| PYC-18 | supported / static | The ids of the built-in concepts are the text of the UUIDs | [values.py:41][S0956] |
| PYC-14 | supported / static | A read of a single value that is not there applies the | [interfaces.py:102][S0960] |
| PYC-15 | supported / static | A read of a keyed entry that is not there always raises the | [interfaces.py:102][S0960] |
| PYC-30 | supported / static | A property name that is not valid text, such as `None`, a | [interfaces.py:102][S0960] |
| PYC-31 | supported / static | `get_concept_instance` raises the not-there error for an | [interfaces.py:102][S0960] |
| PYC-21 | supported / static | `define_property` creates a definition and attaches it to the | [interfaces.py:102][S0960] |
| PYC-22 | supported / static | `use_property` attaches a definition that is already there to | [interfaces.py:102][S0960] |
| PYC-24 | supported / static | `get_property_definitions` and `get_property_definition` answer | [interfaces.py:102][S0960] |
| PYC-25 | supported / static | A default that is an explicit null is different from no | [interfaces.py:102][S0960] |
| PYC-23 | supported / static | A builder builds one instance of the concept it was got from, | [interfaces.py:102][S0960] |
| PYC-33 | supported / static | A change number is an `int` and belongs to one handle: each | [values.py:41][S0956] |
| PYC-34 | supported / static | `get_version` returns the handle's version, a `Version`: one | [values.py:41][S0956] |
| PYC-35 | supported / static | `at` takes a `Version`, or an `int` that is a change number of | [values.py:41][S0956] |
| PYC-36 | supported / static | `last_change_number` returns a `LayerChange` in an explicitly | [interfaces.py:227][S0961] |
| PYC-40 | supported / static | Lineage is an ordered list of direct parent UUIDs. Roots have | [interfaces.py:227][S0961] |
| PYC-26 | supported / static | `previous` returns the instance as of the last earlier change | [interfaces.py:227][S0961] |
| PYC-27 | supported / static | `at` works on a handle that is already fixed, for any change | [interfaces.py:227][S0961] |
| PYC-28 | supported / static | `iterator` yields the handle and then each of its descendants, | [interfaces.py:227][S0961] |
| PYC-42 | supported / static | The interface provides concept-instance listing, condition-tree | [interfaces.py:27][S0962] |
| PYC-37 | supported / static | A storage answers the outcome of one transaction attempt by | [errors.py:10][S0958] |
| PYC-38 | supported / static | A retry is a new transaction attempt with a fresh transaction | [errors.py:10][S0958] |
| PYC-39 | supported / static | A commit I/O failure, including an unknown commit outcome, | [errors.py:10][S0958] |
| PYC-45 | supported / static | A proven noncommitted staging append failure follows CORE-149: | [errors.py:10][S0958] |
| PYC-41 | supported / static | While a unit is being rebuilt, its affected current state is | [errors.py:10][S0958] |
| PYC-29 | supported / static | There are six error classes, each with a named reason: not | [errors.py:10][S0958] |
| PYC-43 | supported / static | The public contract now includes keyed enumeration/removal, | [interfaces.py:27][S0962] |
| PYC-44 | supported / static | `gyldan_core.query` owns the one Python query algebra mirroring | [query.py:32](../gyldan-core-py/src/gyldan_core/query.py#L32) |
| PYC-UNNUMBERED-VALIDATORS | supported / static | Value-only rules install/type/default/write checks | [_property_validator.py:15][S0946] |
| PYC-DEFER-FIELD-VALIDATORS | deferred / static | Cross-field application rules excluded from first integration | [OBJECT_LAYER_API.md:52][S0048] |
| PYC-UNNUMBERED-CATALOG-LIFETIME | supported / static | Portable names, independent sessions, serialized handle use and distinct close scopes | [catalog.py:16](../gyldan-core-py/src/gyldan_core/catalog.py#L16) |
| PYC-UNNUMBERED-LOGGING | supported / static | Optional capability without backend/worker import | [interfaces.py:271](../gyldan-core-py/src/gyldan_core/interfaces.py#L271) |
| PYC-DEFER-DIRECT-UUID | deferred / static | Dedicated direct handle UUID accessor remains undecided | [DESIGN.md:70][S0049] |
| PYC-BOUNDARY-NATIVE-BYTES | unverified / static | Native non-UTF-8 model text conversion unresolved | [DESIGN.md:401][S0953] |

</details>

### gyldan-test-py

Snapshot: [520b2d2a3249](https://github.com/owebeeone/gyldan-test-py/commit/520b2d2a3249d855e1194199634e5252bad22f69). 25 defined prefixed IDs; 3 additional/local clauses.

25 TPY definitions reviewed. Readable memory/reference semantics have substantial source/test evidence; stale multi-unit cleanup and logical selector order have static defects. Full native differential qualification remains unverified. Target main, alpha.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-test-py/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-test-py/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| TPY-2, TPY-19 | partial; defect; limits alpha completion claim; confidence high | With two active handles in one session, injected commit OSError on one makes both stale, releases only that unit guard, and stale close skips the other active transaction.<br>**Impact:** Fresh peer sessions can remain WriterBusy on the other unit. This concerns the advertised private I/O seam, not natural memory durability.<br>**Next:** Release all writer capabilities on session staleness while preserving retained transaction overlays; add a two-unit fault case. | [storage.py:450](../gyldan-test-py/src/gyldan_testing/storage.py#L450); [storage.py:67](../gyldan-test-py/src/gyldan_testing/storage.py#L67); [test_reference.py:600](../gyldan-test-py/tests/test_reference.py#L600) |
| TPY-ACCEPT-NATIVE-DIFFERENTIAL | unverified; qualification-gap; limits alpha completion claim; confidence high | Independent reference oracles and Shared native Query cases exist, but complete same-ID native Memory/reference differential qualification is not established.<br>**Impact:** Full provider parity is not proved.<br>**Next:** Complete native Memory ID seam and differential matrix without adding persistence to TestPy. | [gyldan-python/REQUIREMENTS.md:846](../gyldan-python/dev-docs/REQUIREMENTS.md#L846); [gyldan-shared-py/test_core_provider.py:25][S0972] |
| TPY-DESIGN-LOGICAL-SELECTOR-ORDER | partial; defect; limits alpha completion claim; confidence high | Selected merge sorts keys by repr rather than CORE-54 tagged order.<br>**Impact:** Dependency-created destination instance/listing order can differ from specified processing order; self-replay remains deterministic.<br>**Next:** Sort selectors by QueryKey and compare dependency creation order. | [merge.py:65][S0973] |
| TPY-DOC-DEPENDENCIES | partial; documentation-drift; no additional alpha gate asserted; confidence high | Design repeatedly claims no external/native runtime dependency after TPY-1 explicitly authorizes Validator primitives.<br>**Impact:** Installation/qualification assumptions can use stale dependency-free baseline.<br>**Next:** Update design and validation scope; do not remove authorized Validator integration. | [DESIGN.md:29](../gyldan-test-py/dev-docs/DESIGN.md#L29); [pyproject.toml:10](../gyldan-test-py/pyproject.toml#L10) |

Validation limits:

- No execution. VALIDATION.md last changed at 5181e286ea60ddec534a67541315923c5304ec1f (17 Nov), before 18–19 Nov listing-order/Validator/protected-schema changes. Its 169/168 counts do not certify current source.
- Current SharedPy83 is not a TestPy package suite run.
- No persistence, natural I/O commit, rebuild, disk discovery or interprocess sharing is required here; MemoryCatalog refusals are API seams.

<details>
<summary>Complete coverage ledger: 28 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| TPY-1 | supported / static | Its own implementation is pure Python. Installing from wheels | [pyproject.toml:5][S0976] |
| TPY-2 | partial / static | It implements every abstract class of gyldan-core-py and passes | [storage.py:168][S0977] |
| TPY-17 | supported / static | It adds no public function or method to a store, a handle or an | [pyproject.toml:5][S0976] |
| TPY-3 | supported / static | It keeps everything in memory and is gone with the process. | [pyproject.toml:5][S0976] |
| TPY-4 | supported / static | It is written to be read. Where a simple way and a fast way give | [pyproject.toml:5][S0976] |
| TPY-5 | supported / static | It keeps the whole history: a value at any earlier change can be | [storage.py:168][S0977] |
| TPY-25 | supported / static | Each handle numbers its own changes, and a view takes the | [storage.py:168][S0977] |
| TPY-6 | supported / static | It supports child handles of both modes and merges. | [storage.py:168][S0977] |
| TPY-7 | supported / static | There is one store here, not two that differ in how they index | [pyproject.toml:5][S0976] |
| TPY-8 | supported / static | Given the same calls and the same source of ids, it gives the | [state.py:70][S0978] |
| TPY-9 | supported / static | It raises the error classes of gyldan-core-py, and raises them in | [storage.py:8](../gyldan-test-py/src/gyldan_testing/storage.py#L8) |
| TPY-10 | supported / static | It is not shipped as part of a product. It is a dependency of | [pyproject.toml:5][S0976] |
| TPY-11 | supported / static | Its own tests are written for `pytest`. | [pyproject.toml:5][S0976] |
| TPY-12 | supported / static | It is installed as `gyldan-test-py` and imported as | [pyproject.toml:5][S0976] |
| TPY-13 | supported / static | A concept's name, its properties and the concepts it extends, | [schema.py:109][S0980] |
| TPY-14 | supported / static | It follows extension between concepts as gyldan-core states it: | [schema.py:109][S0980] |
| TPY-24 | supported / static | `define_property`, `use_property`, a builder and a read that | [schema.py:109][S0980] |
| TPY-15 | supported / static | It holds a list or a map as a keyed property of single values, | [state.py:147](../gyldan-test-py/src/gyldan_testing/state.py#L147) |
| TPY-16 | supported / static | A child reads through to its parent one property at a time. A | [storage.py:168][S0977] |
| TPY-18 | supported / static | An id is the text of a UUID, taken from the source of ids. The | [state.py:70][S0978] |
| TPY-19 | partial / static | It implements each call added to the interface of | [storage.py:168][S0977] |
| TPY-20 | supported / static | It supplies a catalogue in memory that stands for a folder of | [catalog.py:26][S0982] |
| TPY-21 | supported / static | The catalogue in memory holds any number of databases, each with | [catalog.py:26][S0982] |
| TPY-22 | supported / static | A test can put the catalogue in memory into each state a real | [catalog.py:26][S0982] |
| TPY-23 | supported / static | A database opened twice from one catalogue in memory is one | [catalog.py:26][S0982] |
| TPY-ACCEPT-NATIVE-DIFFERENTIAL | unverified / static | Same-ID native/reference full result/error trace qualification | [test_reference.py:56](../gyldan-test-py/tests/test_reference.py#L56) |
| TPY-DESIGN-LOGICAL-SELECTOR-ORDER | partial / static | Selected merge sets use shared logical key ordering | [merge.py:65][S0973] |
| TPY-DOC-DEPENDENCIES | partial / static | Design current dependency boundary | [schema.py:28](../gyldan-test-py/src/gyldan_testing/schema.py#L28) |

</details>

### gyldan-python

Snapshot: [2913988df6a6](https://github.com/owebeeone/gyldan-python/commit/2913988df6a62c2537c04971dd6468327fc20981). 107 defined prefixed IDs; 6 additional/local clauses.

107 PY definitions plus unnumbered contracts reviewed. Generated objects/queries/folders/transaction/cache path has substantial static and reported reference/native Shared evidence. Remaining broad native Memory/test/lifecycle/path/equality/configuration/declaration gaps are explicit; nine migration IDs deferred. Target main, alpha.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-python/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-python/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| PY-30, PY-31, PY-32, PY-33, PY-34, PY-35, PY-36, PY-101, PY-102 | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Migration recording/conversion/check/declarative/atomic-run subsystem is explicitly Later.<br>**Impact:** No gyldan.migrations module is delivered; current alpha object path does not require it.<br>**Next:** Schedule separately. | [REQUIREMENTS.md:607][S0050]; [REQUIREMENTS.md:984](../gyldan-python/dev-docs/REQUIREMENTS.md#L984) |
| PY-1, PY-4, PY-13, PY-105 | partial; qualification-gap; limits alpha completion claim; confidence high | Native Shared bridge exists, but no native Memory provider and full both-backend conformance. Shared intentionally excludes PYC-40 multiple-parent support.<br>**Impact:** Full native Python baseline cannot be called complete.<br>**Next:** Assign native Memory route and reconcile current Python/native lineage contract. | [REQUIREMENTS.md:34](../gyldan-python/dev-docs/REQUIREMENTS.md#L34); [gyldan-shared-py/REQUIREMENTS.md:3][S0989]; [gyldan-shared-py/test_core_provider.py:25][S0972] |
| PY-66 | missing; defect; limits alpha completion claim; confidence high | Native Memory deterministic ID-source injection/comparison route is absent.<br>**Impact:** Required exact native/reference trace comparison cannot run.<br>**Next:** Implement native Memory test ID source through existing public Memory route. | [REQUIREMENTS.md:264](../gyldan-python/dev-docs/REQUIREMENTS.md#L264); [gyldan-shared-py/REQUIREMENTS.md:3][S0989] |
| PY-5 | missing; defect; limits alpha completion claim; confidence high | Shared Python session/handle exposes no four-state per-unit opening outcome reporting.<br>**Impact:** Applications cannot inspect as-found/update/rebuild/as-published outcomes.<br>**Next:** Specify/expose provider opening outcomes without a second recovery algorithm. | [REQUIREMENTS.md:67](../gyldan-python/dev-docs/REQUIREMENTS.md#L67); [gyldan-shared-py/provider.py:71][S0992] |
| PY-9, PY-17, PY-50 | partial; defect; limits alpha completion claim; confidence high | Fresh Catalog.open and close work, but storage reopen/folder recipe APIs are absent.<br>**Impact:** Same-object reopening/mode/root-name/path recipe requirements remain incomplete.<br>**Next:** Reconcile exact lifecycle signatures and implement required reusable opening recipe. | [gyldan-shared-py/provider.py:71][S0992]; [REQUIREMENTS.md:224](../gyldan-python/dev-docs/REQUIREMENTS.md#L224) |
| PY-58, PY-59 | partial; defect; limits alpha completion claim; confidence high | Empty text path raises ValueError; non-UTF-8 Unix filesystem paths use UTF-8 s conversion instead of lossless os.fsencode transport.<br>**Impact:** Wrong exception class for empty paths; surrogateescaped locations can fail as UnicodeEncodeError.<br>**Next:** Use filesystem-byte preserving conversion and required OSError path classifications. | [gyldan-shared-py/provider.py:181](../gyldan-shared-py/src/gyldan_shared/provider.py#L181); [gyldan-shared-py/provider.py:203](../gyldan-shared-py/src/gyldan_shared/provider.py#L203); [gyldan-shared-py/module.cpp:607][S0996] |
| PY-60 | partial; defect; limits alpha completion claim; confidence high | Malformed lookup IDs raise NotAcceptable rather than PY-60 NotThere; both native and TestPy agree with each other on the wrong class.<br>**Impact:** Callers using absence handlers receive ValueError instead.<br>**Next:** Normalize lookup-specific malformed identities to NotThere; retain construction/source validation rules. | [gyldan-shared-py/core_provider.py:276][S0997]; [gyldan-core-py/values.py:51](../gyldan-core-py/src/gyldan_core/values.py#L51); [gyldan-test-py/storage.py:327](../gyldan-test-py/src/gyldan_testing/storage.py#L327) |
| PY-64 | partial; defect; limits alpha completion claim; confidence high | NativeInstance has no same-instance/same-handle equality/hash override; each lookup constructs another identity-equality facade.<br>**Impact:** Equivalent native instances compare unequal and remain duplicate set members.<br>**Next:** Implement consistent semantic equality/hash and readable handle/instance repr. | [gyldan-shared-py/core_provider.py:276][S0997]; [gyldan-shared-py/core_provider.py:468](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L468) |
| PY-65 | partial; defect; limits alpha completion claim; confidence high | Creation accepts segment_size, but writable Shared open does not.<br>**Impact:** Later segment creation cannot use the required caller setting.<br>**Next:** Forward writable-open option via public Shared route; preserve read-only behavior. | [gyldan-shared-py/provider.py:161](../gyldan-shared-py/src/gyldan_shared/provider.py#L161); [gyldan-shared-py/provider.py:197][S1002] |
| PY-57 | missing; defect; limits alpha completion claim; confidence high | Boot source and named commit/rebuild Watch forwarding are absent from Python native test surface.<br>**Impact:** Python cannot run exact-point provider-controlled kill/rebuild acceptance.<br>**Next:** Add authorized test-only forwarding through public Shared sources/watch APIs. | [gyldan-shared-py/module.cpp:627](../gyldan-shared-py/native/module.cpp#L627); [gyldan-shared-py/module.cpp:1056](../gyldan-shared-py/native/module.cpp#L1056) |
| PY-15 | partial; contract-gap; limits alpha completion claim; confidence high | Requirements say native and object layers are in one gyldan package; current supported native provider is a separate gyldan_shared plugin. Migrations module is deferred.<br>**Impact:** Public installation/import contract no longer matches requirement text, despite working cross-package ObjectHandle integration.<br>**Next:** Record approved provider packaging architecture and reconcile PY-15 without restoring a stale missing-bridge claim. | [REQUIREMENTS.md:120](../gyldan-python/dev-docs/REQUIREMENTS.md#L120); [REQUIREMENTS.md:976](../gyldan-python/dev-docs/REQUIREMENTS.md#L976); [__init__.py:1][S1007]; [gyldan-shared-py/README.md:3](../gyldan-shared-py/README.md#L3) |
| PY-20 | partial; qualification-gap; limits alpha completion claim; confidence high | Object facade uses public CorePy and works with Shared, but the required entire object suite twice is not established; native Memory is absent.<br>**Impact:** Native integration cases and Shared83 do not certify all current object tests over both providers.<br>**Next:** Parameterize/run full agreed object acceptance over native providers; retain honest supported capability distinctions. | [conftest.py:1](../gyldan-python/tests/conftest.py#L1); [gyldan-shared-py/test_core_provider.py:270](../gyldan-shared-py/tests/test_core_provider.py#L270); [REQUIREMENTS.md:910](../gyldan-python/dev-docs/REQUIREMENTS.md#L910) |
| PY-26 | partial; defect; limits alpha completion claim; confidence high | ObjectHandle.define supports scalar annotations and checks existing field types; it does not keep Python declarations and concept definitions synchronized both ways.<br>**Impact:** Richer annotation/decorator and two-way schema synchronization unavailable.<br>**Next:** Specify and implement remaining class-declaration synchronization or explicitly defer it with authorization. | [objects.py:271][S1012]; [IMPLEMENTATION.md:99](../gyldan-python/dev-docs/IMPLEMENTATION.md#L99) |
| PY-82 | partial; defect; limits alpha completion claim; confidence high | Assigning None to a nonreference NULL-typed scalar stores a present typed null; PY-82 and design say None removes any nonreference value.<br>**Impact:** exists()/missing() and stored absence differ from advertised assignment semantics.<br>**Next:** Resolve null-typed object assignment policy and add existence/removal regression; preserve explicit low-level typed null. | [objects.py:182](../gyldan-python/src/gyldan/objects.py#L182); [DESIGN.md:346](../gyldan-python/dev-docs/DESIGN.md#L346) |
| PY-51, PY-52, PY-67, PY-68 | unverified; qualification-gap; limits alpha completion claim; confidence high | Broad closed-during-conversion, fork cleanup, seeded killed-writer and concurrent-call/GIL safety matrix is not established by current Python reports or selected native suite.<br>**Impact:** Static locking/GIL release is present, but complete lifecycle/process/thread acceptance remains unqualified.<br>**Next:** Complete targeted native lifetime/fork/seeded process/concurrency acceptance under an explicit allowed-call policy. | [gyldan-shared-py/model_bridge.h:127](../gyldan-shared-py/native/model_bridge.h#L127); [gyldan-shared-py/module.cpp:607][S0996]; [REQUIREMENTS.md:897](../gyldan-python/dev-docs/REQUIREMENTS.md#L897); [REQUIREMENTS.md:1043][S1018] |
| PY-DEFER-EXTRA-OBJECT-FUNCTIONS | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Object-specific handle/history introspection helpers explicitly deferred.<br>**Impact:** Callers use low-level handle APIs for history.<br>**Next:** Schedule only when needed. | [REQUIREMENTS.md:992][S0059] |
| PY-DEFER-UNRELATED-CALLS | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Only unspecified calls beyond current ABC/addenda remain deferred.<br>**Impact:** No permission to defer current queries, readings, snapshots or catalogue APIs.<br>**Next:** Keep deferral tied to genuinely unspecified calls. | [REQUIREMENTS.md:985][S0060] |
| PY-DOC-NATIVE-LINEAGE | partial; documentation-drift; no additional alpha gate asserted; confidence high | Python README/implementation/design still describe absent native bridge and unresolved history after Shared bridge and explicit layer contract shipped. ObjectHandle supports CorePy multi-parent forwarding while native Shared deliberately refuses it.<br>**Impact:** Readers can mistake a working native object path for missing implementation, or assume capability agreement.<br>**Next:** Update documentation and explicitly reconcile Python-required vs native-unsupported multiple-parent scope. | [README.md:25](../gyldan-python/README.md#L25); [IMPLEMENTATION.md:113](../gyldan-python/dev-docs/IMPLEMENTATION.md#L113); [objects.py:260][S1021]; [gyldan-shared-py/test_core_provider.py:38](../gyldan-shared-py/tests/test_core_provider.py#L38) |
| PY-OPEN-POLICIES | unverified; contract-gap; no additional alpha gate asserted; confidence high | Implementation chooses old-object definition_changed refusal, separate at views, same-database rebinding, default-or-None, cycle-safe folders and in-process generation; authoritative requirements retain those open choices. Stored references after target-schema narrowing and complete thread policy remain unsettled.<br>**Impact:** These choices are not additional missing features by themselves; callers lack one settled cross-provider policy for all cases.<br>**Next:** Record approved current choices and provider agreement; do not promote optional persistent code caches/folder paths into alpha prerequisites. | [IMPLEMENTATION.md:104][S1023]; [REQUIREMENTS.md:1029](../gyldan-python/dev-docs/REQUIREMENTS.md#L1029); [REQUIREMENTS.md:1043][S1018] |
| PY-ACCEPT-NATIVE-FAULTS | unverified; qualification-gap; limits alpha completion claim; confidence high | Typed staging mapping, retained-state source and adapter tests exist, but actual native Python UnitFiles append, stopped-writer reuse, unknown outcome and paused-rebuild object acceptance are not established.<br>**Impact:** PY-106/107/108 cannot be universally certified by reference faults or Shared83; this is validation scope, not an assertion their implementations are absent.<br>**Next:** Inject real provider faults through the authorized seams and qualify current native binding/caches/recovery outcomes. | [STAGING_ROLLBACK_VALIDATION.md:71](../gyldan-python/dev-docs/STAGING_ROLLBACK_VALIDATION.md#L71); [gyldan-shared-py/VALIDATION.md:162](../gyldan-shared-py/dev-docs/VALIDATION.md#L162) |
| PY-4, PY-104 | partial; defect; limits alpha completion claim; confidence high | Conflicting catalogue selectors are rejected by plain ValueError before native selection rather than DatabaseRefused with a named reason.<br>**Impact:** The shared common refusal contract is lost for this opening path.<br>**Next:** Preserve DatabaseRefused(reason=conflicting_selectors) across the common catalogue facade. | [gyldan-shared-py/provider.py:168][S1027]; [gyldan-core-py/catalog.py:75](../gyldan-core-py/src/gyldan_core/catalog.py#L75); [REQUIREMENTS.md:841](../gyldan-python/dev-docs/REQUIREMENTS.md#L841) |
| PY-10 | partial; contract-gap; limits alpha completion claim; confidence high | Native Shared Python session performs its own stored-PID fork detection although PY-10 assigns this exclusively to memory/shared providers and says native module adds no test.<br>**Impact:** Refusal behavior is useful and implemented, but fork ownership boundary differs from authoritative Python contract; this is not a claim of child writes.<br>**Next:** Reconcile authorized fork guard ownership and keep disposal/no-parent-lock guarantees explicit. | [gyldan-shared-py/provider.py:74](../gyldan-shared-py/src/gyldan_shared/provider.py#L74); [gyldan-shared-py/provider.py:90](../gyldan-shared-py/src/gyldan_shared/provider.py#L90); [REQUIREMENTS.md:110](../gyldan-python/dev-docs/REQUIREMENTS.md#L110) |

Validation limits:

- No execution/fixes in this audit.
- 17 Nov VALIDATION169 and STAGING_ROLLBACK183 reports are historical: latest staging report commit b261893808709e390b2831f42a213a3e42465b61, current head 2913988 changes flush/reversion/reference behavior and tests on 18–19 Nov.
- Current installed SharedPy Release 83 passed/3 expected skips uses current source; this is useful native integration evidence, not complete CorePy/TestPy/Python suites, native Memory, Debug or all-platform current-source acceptance.
- Current Shared native bridge source/selected test evidence was inspected and coordinated with SharedPy reviewer. Earlier pure-only/native-not-built prose is historical drift, not current absence proof.
- Migration features and extra object helpers are explicitly deferred. Native multiple parents remain unsupported under CORE-144 despite current PYC-40 reference support; contract reconciliation is required.

<details>
<summary>Complete coverage ledger: 113 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| PY-1 | partial / static | It implements every abstract class of gyldan-core-py and passes | [gyldan-shared-py/provider.py:71][S0992] |
| PY-2 | supported / static | It is written against the abstract interface of gyldan-core, and | [gyldan-shared-py/provider.py:71][S0992] |
| PY-100 | supported / static | Neither the native module nor the object layer makes, encodes | [objects.py:1](../gyldan-python/src/gyldan/objects.py#L1) |
| PY-3 | supported / static | It adds no meaning of its own. Each Python call is one call, or a | [gyldan-shared-py/provider.py:71][S0992] |
| PY-4 | partial / static | A database is made in memory, created in a folder, or opened from | [gyldan-shared-py/provider.py:71][S0992] |
| PY-5 | missing / static | Opening says what it did, in the four terms of gyldan-shared | [gyldan-shared-py/provider.py:71][S0992] |
| PY-6 | supported / static | Every error of gyldan-core, gyldan-memory and gyldan-shared | [gyldan-shared-py/provider.py:71][S0992] |
| PY-104 | partial / static | A database that gyldan-shared refuses to make or open as asked | [gyldan-shared-py/provider.py:71][S0992] |
| PY-7 | supported / static | Turning a C++ error into a Python one is registered so that it | [gyldan-shared-py/provider.py:71][S0992] |
| PY-8 | supported / static | A read of a value that is not there goes through a call that | [gyldan-shared-py/provider.py:71][S0992] |
| PY-9 | partial / static | A storage can be closed and opened again. Using a closed storage | [gyldan-shared-py/provider.py:71][S0992] |
| PY-10 | partial / static | A storage opened before a `fork` is unusable in the child, | [gyldan-shared-py/provider.py:71][S0992] |
| PY-11 | supported / static | Calls that may wait, such as a commit on files, release the | [gyldan-shared-py/provider.py:71][S0992] |
| PY-13 | partial / static | The native module is built and tested on macOS, Linux and | [gyldan-shared-py/provider.py:71][S0992] |
| PY-14 | supported / static | Its tests are written for `pytest`. | [gyldan-shared-py/provider.py:71][S0992] |
| PY-15 | partial / static | It is installed as `gyldan-python` and imported as `gyldan`, | [__init__.py:1][S1007] |
| PY-12 | supported / static | Values cross the boundary without loss: a Python `int` of any | [gyldan-shared-py/provider.py:71][S0992] |
| PY-16 | supported / static | A read that falls back on a property's default, or refuses | [gyldan-shared-py/provider.py:71][S0992] |
| PY-53 | supported / static | `define_property` makes a property definition and attaches it to | [gyldan-shared-py/provider.py:71][S0992] |
| PY-54 | supported / static | `use_property` attaches an existing property definition to the | [gyldan-shared-py/provider.py:71][S0992] |
| PY-55 | supported / static | A builder makes one instance, with the name and the values it | [gyldan-shared-py/provider.py:71][S0992] |
| PY-56 | supported / static | `get_property` of a property that has no value follows PYC-14. | [gyldan-shared-py/provider.py:71][S0992] |
| PY-60 | partial / static | An instance id that is not the text of a UUID names an instance | [gyldan-shared-py/provider.py:71][S0992] |
| PY-103 | supported / static | A change number that a call gives or takes is a number of that | [objects.py:67][S1034] |
| PY-61 | supported / static | An integer that does not fit 64 bits, given with the type | [gyldan-shared-py/provider.py:71][S0992] |
| PY-62 | supported / static | An argument of the wrong form is refused as not acceptable before | [gyldan-shared-py/provider.py:71][S0992] |
| PY-63 | supported / static | Asking a storage for its root handle again gives the same Python | [gyldan-shared-py/provider.py:71][S0992] |
| PY-64 | partial / static | Two instance objects are equal when they are the same instance | [gyldan-shared-py/provider.py:71][S0992] |
| PY-17 | partial / static | A folder given as a relative path is resolved against the working | [gyldan-shared-py/provider.py:71][S0992] |
| PY-58 | partial / static | An empty text path is refused as an operating-system error | [gyldan-shared-py/provider.py:71][S0992] |
| PY-59 | partial / static | A path that is not valid UTF-8, as `os.fsencode` gives it, | [gyldan-shared-py/provider.py:71][S0992] |
| PY-18 | supported / static | A failure of the operating system, such as a folder or a file | [gyldan-shared-py/provider.py:71][S0992] |
| PY-65 | partial / static | The segment size can be given wherever a storage that may make | [gyldan-shared-py/provider.py:71][S0992] |
| PY-19 | supported / static | Closing a storage releases every handle made from it, children | [gyldan-shared-py/provider.py:71][S0992] |
| PY-50 | partial / static | After reopening, a storage is open as it was first opened, to | [gyldan-shared-py/provider.py:71][S0992] |
| PY-51 | unverified / static | A storage closed by Python code that a call runs while it | [gyldan-shared-py/provider.py:71][S0992] |
| PY-52 | unverified / static | In a child made by `fork`, letting go of a storage opened before | [gyldan-shared-py/provider.py:71][S0992] |
| PY-105 | partial / static | One process can have several storages open at once: databases | [gyldan-shared-py/provider.py:71][S0992] |
| PY-68 | unverified / static | Calls made from several threads at once never corrupt a database | [gyldan-shared-py/provider.py:71][S0992] |
| PY-57 | missing / static | For its tests the native module lets a Python test set the boot | [gyldan-shared-py/provider.py:71][S0992] |
| PY-66 | missing / static | For a test the native module can be given the source of its ids, | [gyldan-shared-py/provider.py:71][S0992] |
| PY-67 | unverified / static | A test that depends on random timing takes it from a seed that is | [gyldan-shared-py/provider.py:71][S0992] |
| PY-20 | partial / static | It is written against gyldan-core-py and nothing below it. It | [objects.py:67][S1034] |
| PY-21 | supported / static | For a concept it gives a Python class, generated from the | [objects.py:67][S1034] |
| PY-22 | supported / static | The classes are generated with the released `yidl` package. | [generation.py:135][S1035] |
| PY-23 | supported / static | A class is generated once for a definition and kept. Reading an | [objects.py:67][S1034] |
| PY-24 | supported / static | Reading an attribute that holds a single value costs at most one | [objects.py:67][S1034] |
| PY-97 | supported / static | The object layer caches property values; the store does not. An | [objects.py:67][S1034] |
| PY-25 | supported / static | A concept that extends another gives a class that extends the | [objects.py:67][S1034] |
| PY-26 | partial / static | A concept can be made by writing a Python class, and the two | [objects.py:271][S1012] |
| PY-27 | supported / static | A query is written against a generated class. The query has a | [query.py:59][S1036] |
| PY-37 | supported / static | A condition is built from terms: with `==`, `!=`, `<`, `<=`, `>` | [query.py:59][S1036] |
| PY-38 | supported / static | Every mistake is raised while the condition is built, before | [query.py:59][S1036] |
| PY-39 | supported / static | A query runs when it is iterated, and yields objects of the | [query.py:59][S1036] |
| PY-40 | supported / static | A query run inside a transaction sees what the transaction's | [query.py:59][S1036] |
| PY-41 | supported / static | The condition reaches the store as a condition tree and the | [query.py:59][S1036] |
| PY-42 | supported / static | A term and a condition have no truth value and cannot be tested | [query.py:59][S1036] |
| PY-43 | supported / static | Building a condition also refuses `None` as a value, and the | [query.py:59][S1036] |
| PY-44 | supported / static | Each comparison and named test applies to stated shapes and types | [query.py:59][S1036] |
| PY-45 | supported / static | `!=` is exactly the negation of `==`, and so holds for an | [query.py:59][S1036] |
| PY-46 | supported / static | A query on a class yields the instances of its concept and of | [query.py:59][S1036] |
| PY-96 | supported / static | A query yields its objects in the order the store gives the | [query.py:59][S1036] |
| PY-28 | supported / static | Folders are ordinary concepts supplied here: an instance can be | [folders.py:29][S1037] |
| PY-47 | supported / static | A folder holds its entries by their ids and does not own them: | [folders.py:29][S1037] |
| PY-48 | supported / static | Only an instance whose concept extends the folder-entry concept | [folders.py:29][S1037] |
| PY-49 | supported / static | Installing folders makes the folder and folder-entry concepts | [folders.py:29][S1037] |
| PY-72 | supported / static | A concept and a property definition are themselves objects of | [objects.py:67][S1034] |
| PY-73 | supported / static | A property definition may carry a Python name, used as the | [objects.py:67][S1034] |
| PY-79 | supported / static | Within one object handle an instance has one object: looking it | [objects.py:67][S1034] |
| PY-80 | supported / static | A class given by an object handle belongs to that handle alone | [objects.py:67][S1034] |
| PY-90 | supported / static | What is generated for a concept depends only on what its | [objects.py:67][S1034] |
| PY-81 | supported / static | A committed change to a concept's definition gives a new class, | [objects.py:67][S1034] |
| PY-98 | supported / static | While a transaction is open on an object handle, the class the | [objects.py:67][S1034] |
| PY-88 | supported / static | An object from a handle fixed at an earlier change is read-only: | [objects.py:67][S1034] |
| PY-87 | supported / static | Asking for the class of a concept whose definition cannot be a | [generation.py:19](../gyldan-python/src/gyldan/generation.py#L19) |
| PY-91 | supported / static | A generated class has no public attribute or method other than | [objects.py:67][S1034] |
| PY-92 | supported / static | What is generated for a storage is kept no longer than the | [objects.py:67][S1034] |
| PY-95 | supported / static | An object whose storage has been closed refuses every read and | [objects.py:67][S1034] |
| PY-94 | supported / static | Whatever is kept in the repository that was produced from the | [generation.py:135][S1035] |
| PY-29 | supported / static | An attribute is assigned only inside a transaction of the | [objects.py:149][S1039] |
| PY-70 | supported / static | One transaction is open at a time on an object handle; a second | [objects.py:149][S1039] |
| PY-71 | supported / static | A transaction block gives a value that, once the block has | [objects.py:149][S1039] |
| PY-106 | supported / static | The storage exposes gyldan-core-py's per-handle transaction | [gyldan-shared-py/provider.py:71][S0992] |
| PY-107 | supported / static | After commit I/O failure or an unknown commit outcome, existing | [gyldan-shared-py/provider.py:71][S0992] |
| PY-108 | supported / static | A proven noncommitted staging append failure (CORE-149/PYC-45) | [objects.py:149][S1039] |
| PY-89 | supported / static | When a block ends with a body exception, or its commit is | [objects.py:149][S1039] |
| PY-86 | supported / static | `create` takes the concept by name or as its object, and the | [objects.py:149][S1039] |
| PY-82 | partial / static | An attribute whose property has no value reads as the property's | [objects.py:149][S1039] |
| PY-83 | supported / static | At commit an object writes only the properties, and only the | [objects.py:149][S1039] |
| PY-84 | supported / static | Whether a value differs is judged as gyldan-core judges the | [objects.py:149][S1039] |
| PY-85 | supported / static | A value assigned to an attribute is stored with the type its | [objects.py:149][S1039] |
| PY-93 | supported / static | An attribute whose property is of unknown type, with a single | [objects.py:149][S1039] |
| PY-74 | supported / static | A property with many entries is one attribute. Outside a | [objects.py:149][S1039] |
| PY-75 | supported / static | A list is keyed by position: its entry *i* is stored under | [objects.py:149][S1039] |
| PY-99 | supported / static | Map attributes follow gyldan-query's tagged key mechanism. | [objects.py:149][S1039] |
| PY-76 | supported / static | A reference property reads as the object of its target, found | [objects.py:149][S1039] |
| PY-77 | supported / static | An assignment to a reference is checked before it is kept: the | [objects.py:149][S1039] |
| PY-78 | supported / static | `current(obj)` gives a read-only view of an object's committed | [objects.py:149][S1039] |
| PY-30 | deferred / static | A change to a concept's definition is made inside a block that | [REQUIREMENTS.md:607][S0050] |
| PY-31 | deferred / static | A migration is a function from an instance as the old definition | [REQUIREMENTS.md:609][S0051] |
| PY-32 | deferred / static | A database refuses a change to a definition that comes with no | [REQUIREMENTS.md:612][S0052] |
| PY-33 | deferred / static | An instance written under an older definition is read through | [REQUIREMENTS.md:614][S0053] |
| PY-34 | deferred / static | A migration can be checked against the instances that exist | [REQUIREMENTS.md:617][S0054] |
| PY-35 | deferred / static | When a concept's definition changes, the new definition is | [REQUIREMENTS.md:619][S0055] |
| PY-36 | deferred / static | A migration can be declared by one call on the class that says, | [REQUIREMENTS.md:623][S0056] |
| PY-101 | deferred / static | A migration never changes a committed value. A | [REQUIREMENTS.md:627][S0057] |
| PY-102 | deferred / static | Migration code runs inside a transaction it did not | [REQUIREMENTS.md:631][S0058] |
| PY-DEFER-EXTRA-OBJECT-FUNCTIONS | deferred / static | Additional handle/view/history helper functions on objects | [REQUIREMENTS.md:992][S0059] |
| PY-DEFER-UNRELATED-CALLS | deferred / static | Calls beyond current promoted interface | [REQUIREMENTS.md:985][S0060] |
| PY-DOC-NATIVE-LINEAGE | partial / static | Native-absent and single-parent object-layer statements drift | [objects.py:260][S1021] |
| PY-OPEN-POLICIES | unverified / static | Open decisions 1,2,4,6,7,8,9,10 and migration expression choice | [IMPLEMENTATION.md:104][S1023] |
| PY-ACCEPT-NATIVE-FAULTS | unverified / static | Real append/uncertain-commit/rebuild recovery acceptance | [test_staging_rollback.py:22](../gyldan-python/tests/test_staging_rollback.py#L22) |
| PY-UNNUMBERED-LOGGING | supported / static | Facade forwards optional logging to selected provider | [logging.py:1](../gyldan-python/src/gyldan/logging.py#L1) |

</details>

### gyldan-radix-map

Snapshot: [ae2b9844c190](https://github.com/owebeeone/gyldan-radix-map/commit/ae2b9844c1902ce0f1b2c7d71319f1fdb49291f0). 29 defined prefixed IDs; 10 additional/local clauses.

29 numbered requirements traced. Main radix behavior has substantial current static source/test support; one documented compiler-domain limitation and incomplete explicit acceptance cases remain. Optional look-aside implemented; broader representation/replay experiments deferred. Historical provider-absence text needs reconciliation. All suggested fixes target main, alpha; no backports proposed.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-radix-map/dev-docs/REQUIREMENTS.md#L1); [API.md:1](../gyldan-radix-map/dev-docs/API.md#L1); [DESIGN.md:1](../gyldan-radix-map/dev-docs/DESIGN.md#L1); [LOOK_ASIDE_EXPERIMENT.md:1](../gyldan-radix-map/dev-docs/LOOK_ASIDE_EXPERIMENT.md#L1); [OPTIMIZATION_AND_REPLAY.md:1](../gyldan-radix-map/dev-docs/OPTIMIZATION_AND_REPLAY.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| RADIX-11 | partial; qualification-gap; limits alpha completion claim; confidence high | The documented GCC 14 std::bit_cast limitation prevents the fully admissible PlainValue subset whose copy and move constructors are both deleted. Ordinary plain values and references remain covered; this is not a missing map feature on Clang/MSVC.<br>**Impact:** The broad value-domain promise cannot be read as universal support on every previously tested compiler.<br>**Next:** Target main, alpha: Retain explicit compiler qualification and track the toolchain capability; verify or implement a lawful alternative before claiming the entire PlainValue domain on affected GCC. | [VALIDATION.md:69](../gyldan-radix-map/dev-docs/VALIDATION.md#L69); [CMakeLists.txt:7](../gyldan-radix-map/tests/CMakeLists.txt#L7); [immovable_test.cpp:8](../gyldan-radix-map/tests/immovable_test.cpp#L8) |
| unnumbered:required-failure-and-retained-empty-tests | partial; qualification-gap; limits alpha completion claim; confidence high | Explicit acceptance cases for creation failure with reference-valued leaves and reinsertion after deleting every entry are not present in the inspected local test bodies.<br>**Impact:** Failure guarantees have strong existing subset coverage, but the exact required matrix is incomplete.<br>**Next:** Target main, alpha: Add the missing focused cases without changing algorithms solely to satisfy a test name. | [DESIGN.md:350](../gyldan-radix-map/dev-docs/DESIGN.md#L350); [radix_test.cpp:393](../gyldan-radix-map/tests/radix_test.cpp#L393); [model.h:184][S1052] |
| unnumbered:provider-rollover-integration | partial; documentation-drift; no additional alpha gate asserted; confidence high | Local API/validation still describe generations rollover integration as awaiting an unimplemented provider, while current generations and engine sources contain downstream/composition fixtures.<br>**Impact:** Readers can mistake historical qualification limits for absent integration. These fixtures do not prove every exact copy-count/forced-mid-preparation acceptance clause.<br>**Next:** Target main, alpha: Update local qualification statements to point to exact current external fixtures/revisions and retain any unproved detailed clauses. | [VALIDATION.md:94](../gyldan-radix-map/dev-docs/VALIDATION.md#L94); [DESIGN.md:413](../gyldan-radix-map/dev-docs/DESIGN.md#L413); [gyldan-generations/radix_binding.cpp:24][S1055]; [gyldan-engine/composition_test.cpp:282][S1056] |
| unnumbered:future-compact-adaptive-nodes, unnumbered:future-path-compression-and-pruning, unnumbered:future-bplus-base-overlay, unnumbered:future-representative-replay-evaluation | deferred; optimization; no additional alpha gate asserted; confidence high | The optimization roadmap intentionally leaves adaptive packing, compressed/pruned paths, B-plus base/overlay and full replay evaluation as future experiments. Narrower widths and reference look-aside exist, with default width64 deliberately retained.<br>**Impact:** No current alpha behavior is blocked; no universal space/latency optimum or replay budget has been established.<br>**Next:** Target main, alpha: Evaluate independently when representative workloads and a budget justify it; keep optional candidates out of the first-build acceptance gate. | [OPTIMIZATION_AND_REPLAY.md:3][S0061]; [LOOK_ASIDE_EXPERIMENT.md:93](../gyldan-radix-map/dev-docs/LOOK_ASIDE_EXPERIMENT.md#L93) |
| unnumbered:superseded-allocation-order | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Earlier bottom-up/parameterless sketches are explicitly superseded by selected API decisions.<br>**Impact:** These older sketches must not be counted as missing current features.<br>**Next:** Target main, alpha: Use API.md for current contracts; retain clearly labelled rationale only. | [API.md:3](../gyldan-radix-map/dev-docs/API.md#L3); [API.md:116][S1059] |
| unnumbered:exact-rollover-copy-qualification | unverified; qualification-gap; limits alpha completion claim; confidence medium | Current downstream integration covers snapshot/rollover/rollback subsets but the explicitly described same-leaf exact-copy rollover fixture is not established by inspected bodies.<br>**Impact:** The detailed acceptance claim remains unqualified; this does not establish a functional implementation defect or require broader provider changes.<br>**Next:** Target main, alpha: add the focused acceptance fixture or cite exact current existing evidence for each clause. | [DESIGN.md:401](../gyldan-radix-map/dev-docs/DESIGN.md#L401); [gyldan-generations/radix_binding.cpp:24][S1055]; [gyldan-engine/composition_test.cpp:282][S1056] |

Validation limits:

- Read-only source/test-body audit of snapshot main/alpha; no builds, suites, profiling, remote operations or product changes.
- All supported findings are static evidence unless explicitly reported. VALIDATION.md is historical16Nov2026 GCI with manifest2b56bbe9961b2f961c86307b2f0729a30a6230d4c96925077debfcf5cc05549a; it is not a rerun or established exact-current-head platform certification.
- Later Grow validation17Nov2026 reports radix regression matrix, still a captured working-source bundle; current look-aside additions19Nov are not covered by the16Nov44-check count.
- Downstream generations/engine fixtures were inspected for integration evidence; exact per-leaf copy count across forced rollover and every mid-preparation rollover are not demonstrated by the cited bodies.
- Optional replay/performance docs contain single-run/prototype limits and no adopted absolute latency/throughput/memory threshold. No extra performance requirement inferred.

<details>
<summary>Complete coverage ledger: 39 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| RADIX-1 | supported / static | AllocationStore template boundary | [radix_map.h:41][S1061] |
| RADIX-2 | supported / static | Standalone base/store build | [radix_map.h:41][S1061] |
| RADIX-3 | supported / static | Explicit transaction per operation | [radix_map.h:422][S1062] |
| RADIX-4 | supported / static | Caller-owned returned root | [radix_map.h:422][S1062] |
| RADIX-5 | supported / static | Logical emptiness, height and exact root equality | [radix_map.h:67](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L67) |
| RADIX-6 | supported / static | Zero-null persistent root | [radix_map.h:95](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L95) |
| RADIX-7 | supported / static | Canonical internal numeric bytes | [nodes.h:31](../gyldan-radix-map/include/gyldan/radix_map/detail/nodes.h#L31) |
| RADIX-10 | supported / static | Complete typed unsigned-key domain | [radix_map.h:530](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L530) |
| RADIX-11 | partial / static | Plain/reference values and independent presence | [nodes.h:58](../gyldan-radix-map/include/gyldan/radix_map/detail/nodes.h#L58) |
| RADIX-12 | supported / static | Find, set, remove and ordered visitation | [radix_map.h:422][S1062] |
| RADIX-13 | supported / static | Published snapshot visibility | [radix_map.h:422][S1062] |
| RADIX-14 | supported / static | Semantic stored-reference payloads | [radix_map.h:622][S1068] |
| RADIX-15 | supported / static | Reject alignment above eight bytes | [nodes.h:61](../gyldan-radix-map/include/gyldan/radix_map/detail/nodes.h#L61) |
| RADIX-16 | supported / static | Absent removal has no mutation/allocation | [radix_map.h:494](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L494) |
| RADIX-17 | supported / static | Minimal growth height retained after removals | [radix_map.h:679](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L679) |
| RADIX-18 | supported / static | Typed levels and named bounds faults | [types.h:88](../gyldan-radix-map/include/gyldan/radix_map/types.h#L88) |
| RADIX-20 | supported / static | Copy selected paths and share others | [radix_map.h:622][S1068] |
| RADIX-21 | supported / static | Reuse own nodes using creation stamp | [radix_map.h:622][S1068] |
| RADIX-22 | supported / static | One copy per touched old node per transaction | [radix_map.h:622][S1068] |
| RADIX-23 | supported / static | Single mutable root caller precondition | [radix_map.h:156](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L156) |
| RADIX-24 | supported / static | Independent maps from published root | [radix_map.h:627](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L627) |
| RADIX-25 | supported / static | Equal root for no-copy/no-growth mutation | [radix_map.h:656][S1075] |
| RADIX-30 | supported / static | One digit-indexed read per level | [radix_map.h:437](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L437) |
| RADIX-31 | supported / static | Configurable node width | [types.h:32](../gyldan-radix-map/include/gyldan/radix_map/types.h#L32) |
| RADIX-32 | supported / static | Deterministic Store operations | [radix_map.h:656][S1075] |
| RADIX-40 | supported / static | Validate node kind/level/schema before access | [radix_map.h:571](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L571) |
| RADIX-41 | supported / static | Validate persistent root height/top | [radix_map.h:110](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L110) |
| RADIX-50 | supported / static | Exported world-typed model suite | [model.h:47][S1080] |
| RADIX-51 | supported / static | Provider-neutral model dependencies | [model.h:47][S1080] |
| unnumbered:API-batch-and-locators | supported / static | Atomic batch preparation/abandon/commit, single-use guards, prepared root fields and physical leaf locators | [radix_map.h:161](../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L161) |
| unnumbered:required-failure-and-retained-empty-tests | partial / static | Required full failure matrix and insertion after complete removal | [model.h:184][S1052] |
| unnumbered:provider-rollover-integration | supported / static | Own-node mutation, publication and abandonment across provider rollover | [gyldan-generations/radix_binding.cpp:24][S1055] |
| unnumbered:look-aside-contract | supported / static | Optional reference directory delta/folds preserve snapshots, deletion/null and failure atomicity | [look_aside_map.h:76](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L76) |
| unnumbered:future-compact-adaptive-nodes | deferred / static | Packed/adaptive compact nodes | [OPTIMIZATION_AND_REPLAY.md:3][S0061] |
| unnumbered:future-path-compression-and-pruning | deferred / static | Path compression and empty-subtree pruning | [OPTIMIZATION_AND_REPLAY.md:55][S0062] |
| unnumbered:future-bplus-base-overlay | deferred / static | B-plus base/radix overlay or replacement backend | [OPTIMIZATION_AND_REPLAY.md:89][S0063] |
| unnumbered:future-representative-replay-evaluation | deferred / static | Full representative logical replay and agreed memory/latency adoption budget | [OPTIMIZATION_AND_REPLAY.md:113][S0064] |
| unnumbered:superseded-allocation-order | superseded / static | Older bottom-up preparation and parameterless logical emptiness sketches | [API.md:116][S1059] |
| unnumbered:exact-rollover-copy-qualification | unverified / static | Exact same-leaf/no-second-copy rollover acceptance | [gyldan-generations/radix_binding.cpp:24][S1055] |

</details>

### gyldan-testing

Snapshot: [2c98b28de072](https://github.com/owebeeone/gyldan-testing/commit/2c98b28de072dd72bd621d706ff4df9fe2055704). 35 defined prefixed IDs; 2 additional/local clauses.

Main/alpha: all 35 formal IDs accounted for: eight supported, three partial and 24 missing. File/process requirements remain baseline gaps; allocation is supported and stronger source-check acceptance lacks full evidence.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-testing/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:3](../gyldan-testing/dev-docs/DESIGN.md#L3); [README.md:3](../gyldan-testing/README.md#L3).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| TEST-20, TEST-21, TEST-22, TEST-23, TEST-24, TEST-25 | missing; defect; limits alpha completion claim; confidence high | Six baseline folder/file requirements have no implementation despite being described as planned. DESIGN:532 says no TEST requirement is deferred.<br>**Impact:** No shared RAII folder uniqueness/cleanup or corruption/truncate/replacement helpers.<br>**Next:** Target main/alpha: implement independent folder/file slice and acceptance cases, or obtain an explicit requirement-scope decision. | [REQUIREMENTS.md:58](../gyldan-testing/dev-docs/REQUIREMENTS.md#L58); [README.md:51][S1087]; [DESIGN.md:528][S1088] |
| TEST-30, TEST-31, TEST-32, TEST-33, TEST-34, TEST-35, TEST-36, TEST-37, TEST-38, TEST-39, TEST-42, TEST-50, TEST-51, TEST-52, TEST-53, TEST-54, TEST-55, TEST-56 | missing; defect; limits alpha completion claim; confidence high | Process lifecycle, helper discovery, merged output/report parsing and gates are absent. These are missing baseline implementations, despite planning language.<br>**Impact:** Shared timeout/kill/reap/forced endings, inherited environment, bounded output waits, race gates and fork-inside-helper tests remain unavailable.<br>**Next:** Target main/alpha: complete process/platform helpers and required deterministic/native tests; consumer-specific harnesses do not implement this public shared support API. | [REQUIREMENTS.md:80][S1089]; [REQUIREMENTS.md:137][S1090]; [VALIDATION.md:36][S1091]; [DESIGN.md:528][S1088] |
| TEST-6, TEST-40, TEST-41 | partial; defect; limits alpha completion claim; confidence high | TEST-6/40/41 retain their implemented GoogleTest, portable header-only first slice and base-only dependency boundary. Their required isolated-helper fallback and own inline native platform operations remain absent.<br>**Impact:** Generic world/refusal/allocation support is usable, but full fatal-operation isolation, cross-platform helper behavior and test-only native adapters are incomplete.<br>**Next:** Target main/alpha: complete process/platform helpers and required deterministic/native tests; consumer-specific harnesses do not implement this public shared support API. | [REQUIREMENTS.md:80][S1089]; [REQUIREMENTS.md:137][S1090]; [VALIDATION.md:36][S1091]; [DESIGN.md:528][S1088] |
| unnumbered:source-checks | partial; qualification-gap; no additional alpha gate asserted; confidence high | Shared checker is lexical, uses limited path/extension inventory and does not implement the design acceptance model for syntax/parser errors and all owner source roots.<br>**Impact:** A passing SourceRules result is not proof of full standing-rule coverage; no current runtime or actual unbraced-source defect inferred.<br>**Next:** Target main/alpha tooling follow-up: reconcile accepted checker scope, expand owned inventory/negative fixtures and test syntax-aware feasibility before a dependency change. | [check_source_rules.py:1](../gyldan-testing/checks/check_source_rules.py#L1); [check_source_rules.py:7][S1093]; [README.md:51][S1087] |

Validation limits:

- No tests/builds run. Historical 16-Nov reports cover ten checks with manifests 5d2663f8… and 88c54910…; equality to current 2c98b28 was not established.
- Current support_test.cpp includes later cross-thread allocator regression bodies; old totals do not certify current source. Historical seven-profile Debug/Release and Clang ASan/UBSan reports qualify their named snapshots only.
- TEST-1/3 conventions extend across consumers; this local audit establishes the mechanism, not workspace adoption. Planned language conflicts with explicit no-deferral completion wording.

<details>
<summary>Complete coverage ledger: 37 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| TEST-1 | supported / static | GoogleTest framework | [CMakeLists.txt:37][S1094] |
| TEST-2 | supported / static | Named typed worlds | [worlds.h:38](../gyldan-testing/include/gyldan/testing/worlds.h#L38) |
| TEST-3 | supported / static | Single world declaration | [support_test.cpp:22](../gyldan-testing/tests/support_test.cpp#L22) |
| TEST-4 | supported / static | Named individual test discovery | [CMakeLists.txt:9](../gyldan-testing/tests/CMakeLists.txt#L9) |
| TEST-5 | supported / static | Header-only support | [CMakeLists.txt:37][S1094] |
| TEST-6 | partial / static | Fatal death-test/helper route | [CMakeLists.txt:43][S1098] |
| TEST-10 | supported / static | Named reason extraction | [reason.h:11](../gyldan-testing/include/gyldan/testing/reason.h#L11) |
| TEST-11 | supported / static | Successful expected refusal fails check | [support_test.cpp:68](../gyldan-testing/tests/support_test.cpp#L68) |
| TEST-12 | supported / static | Accessor-based error/reason deduction | [support_test.cpp:52](../gyldan-testing/tests/support_test.cpp#L52) |
| TEST-20 | missing / static | A temporary folder is made with a unique name and removes itself, with everything in it, when the test ends, whether the test passed or not | [README.md:51][S1087] |
| TEST-21 | missing / static | A helper changes bytes of a file in place, so that a test can damage a header, a checksum or the middle of a record and check that the damage is refused | [README.md:51][S1087] |
| TEST-22 | missing / static | A helper truncates a file to a given length, for a write that was cut short | [README.md:51][S1087] |
| TEST-23 | missing / static | A helper writes a file with given bytes, replacing any file of that name, for placing a file that is not gyldan's or that is garbage | [README.md:51][S1087] |
| TEST-24 | missing / static | A temporary folder's path is unique among the folders of its own process and among all test processes running at the same time | [README.md:51][S1087] |
| TEST-25 | missing / static | A temporary folder exists and is empty when it is handed to the test: anything an earlier run left at its path is removed first | [README.md:51][S1087] |
| TEST-30 | missing / static | A test can start a helper program as a separate process, pass it arguments, wait for it and read its exit status | [README.md:51][S1087] |
| TEST-31 | missing / static | A helper process is started by spawning, never by forking the test process | [README.md:51][S1087] |
| TEST-32 | missing / static | A test can kill a helper process outright, with no chance for it to clean up, and can tell that this is how it ended | [README.md:51][S1087] |
| TEST-33 | missing / static | Two processes can be made to start a step at the same moment, so that a race between them is exercised | [README.md:51][S1087] |
| TEST-34 | missing / static | A helper program that is still running when its test ends is killed | [README.md:51][S1087] |
| TEST-35 | missing / static | A test finds its helper programs without knowing where the build put them | [README.md:51][S1087] |
| TEST-36 | missing / static | A helper process is started with the environment of the test process | [README.md:51][S1087] |
| TEST-37 | missing / static | A helper program that cannot be found or started fails the test, with an error that names the program and the system's reason | [README.md:51][S1087] |
| TEST-38 | missing / static | Every wait on a helper process has a time limit, with a default of 20 seconds | [README.md:51][S1087] |
| TEST-39 | missing / static | A test can ask whether a helper process has ended, and how, without waiting for it | [README.md:51][S1087] |
| TEST-42 | missing / static | A test that needs a process made by `fork` has a helper program make it, and the helper reports for the parent and for the child in the lines of TEST-52 | [README.md:51][S1087] |
| TEST-50 | missing / static | Everything a helper process writes to its standard output and its standard error is captured, together and in order | [README.md:51][S1087] |
| TEST-51 | missing / static | A test can wait until a helper process has reported that it reached a named point, which the helper does by printing a given line | [README.md:51][S1087] |
| TEST-52 | missing / static | A helper program reports to its test in lines of text on its standard output: a word, a space, and the rest of the line, in which a number is written as `name=number` | [README.md:51][S1087] |
| TEST-53 | missing / static | It supplies the reading of those lines: the lines that start with a given word, without the word, and the number of a given name in a line | [README.md:51][S1087] |
| TEST-54 | missing / static | A test ends a helper process in one way only: the outright kill of TEST-32 | [README.md:51][S1087] |
| TEST-55 | missing / static | The ending of a helper process says whether it exited, and then with which exit code, was killed outright, or was ended by the system for a fault | [README.md:51][S1087] |
| TEST-56 | missing / static | Each failure of this group and of TEST-37 and TEST-38 is one error with a named reason: a helper that cannot be started, a time limit passed, a helper that ended before the line awaited, and a number that is not in a line | [README.md:51][S1087] |
| TEST-40 | partial / static | Three OS families and selected inline platform adapters | [CMakeLists.txt:43][S1098] |
| TEST-41 | partial / static | Own test-only OS operations; no Files dependency | [CMakeLists.txt:43][S1098] |
| unnumbered:allocation | supported / static | Fault injection and allocating-thread live bytes | [allocation.h:32](../gyldan-testing/include/gyldan/testing/allocation.h#L32) |
| unnumbered:source-checks | partial / static | Full standing-rule source-check acceptance | [check_source_rules.py:7][S1093] |

</details>

### gyldan-gci

Snapshot: [89999dfdf67e](https://github.com/owebeeone/gyldan-gci/commit/89999dfdf67e0b67a54b8608a50126a5a9fbebe6). 0 defined prefixed IDs; 15 additional/local clauses.

Main/alpha development runner: 11 primary unnumbered clauses and four extension groups have concrete source/test-body support. No mandatory feature gap established; qualification remains static plus historical reports.

Primary contracts: [REQUIREMENTS.md:3](../gyldan-gci/dev-docs/REQUIREMENTS.md#L3); [README.md:29](../gyldan-gci/README.md#L29); [DESIGN.md:3](../gyldan-gci/dev-docs/DESIGN.md#L3).

No requirement exception was established in this review scope.

Validation limits:

- No tests, builds, probes or remote work run. Current tests contain 37 test_ functions; VALIDATION:6 reports eight at the 16-Nov checkpoint, with no current-HEAD mapping.
- Reported four-controller/seven-platform smoke matrices establish runner behavior on their source, not this HEAD or product implementation suites. Native Intel Mac/CI-image parity expressly unqualified at VALIDATION:59–63.
- Minimum Python 3.9 source compatibility is supported statically; no current minimum-interpreter installation run established.

<details>
<summary>Complete coverage ledger: 15 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| unnumbered:requirements:L3 | supported / static | Installable Python 3.9+ argparse CLI | [pyproject.toml:10](../gyldan-gci/pyproject.toml#L10) |
| unnumbered:requirements:L4 | supported / static | Platform selection, parallel/sequential and bounded jobs | [cli.py:334](../gyldan-gci/src/gyldan_gci/cli.py#L334) |
| unnumbered:requirements:L6 | supported / static | Windows/Linux/macOS controllers | [cli.py:250](../gyldan-gci/src/gyldan_gci/cli.py#L250) |
| unnumbered:requirements:L7 | supported / static | Private config and normal SSH login/key verification | [cli.py:326](../gyldan-gci/src/gyldan_gci/cli.py#L326) |
| unnumbered:requirements:L9 | supported / static | Explicit platform/toolchain; actual CMake verification | [cli.py:194](../gyldan-gci/src/gyldan_gci/cli.py#L194) |
| unnumbered:requirements:L12 | supported / static | Working/untracked source and protected host workspaces | [cli.py:53](../gyldan-gci/src/gyldan_gci/cli.py#L53) |
| unnumbered:requirements:L14 | supported / static | One verified snapshot, incremental isolated locked caches | [cli.py:422](../gyldan-gci/src/gyldan_gci/cli.py#L422) |
| unnumbered:requirements:L16 | supported / static | Preset configure/build/CTest/install and actual toolchain results | [worker.py:614](../gyldan-gci/src/gyldan_gci/worker.py#L614) |
| unnumbered:requirements:L18 | supported / static | Independent concurrent results and local log/JSON aggregate | [cli.py:291](../gyldan-gci/src/gyldan_gci/cli.py#L291) |
| unnumbered:requirements:L20 | supported / static | Probe distinct from successful C++ test | [worker.py:544](../gyldan-gci/src/gyldan_gci/worker.py#L544) |
| unnumbered:requirements:L21 | supported / static | Consumer tests project-owned | [worker.py:634](../gyldan-gci/src/gyldan_gci/worker.py#L634) |
| unnumbered:collections | supported / static | Explicit dependency and side-by-side repository collections | [cli.py:105](../gyldan-gci/src/gyldan_gci/cli.py#L105) |
| unnumbered:filesystem-fixtures | supported / static | Checked test filesystems/external build and tool caches | [worker.py:115](../gyldan-gci/src/gyldan_gci/worker.py#L115) |
| unnumbered:path-integrity | supported / static | Reject traversal/symlink/path aliasing and recover owned interrupted cache paths | [worker.py:131](../gyldan-gci/src/gyldan_gci/worker.py#L131) |
| unnumbered:nonempty-presets | supported / static | Test runs cannot succeed with empty presets | [cli.py:368](../gyldan-gci/src/gyldan_gci/cli.py#L368) |

</details>

### gyldan-query

Snapshot: [cdff25088122](https://github.com/owebeeone/gyldan-query/commit/cdff250881224b08d22f42c036470508484fb6b8). 17 defined prefixed IDs; 2 additional/local clauses.

main/alpha: all 17 IDs inventoried. Shared AST, keyed evaluator, traversal, index ranking and suggestion exist. QRY-20 broad cost coverage is partial relative to concrete full-domain narrowing; safe fallback preserves answers. Physical policies are explicitly remaining optimization work; stale keyed-not-done prose is separate.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-query/dev-docs/REQUIREMENTS.md#L1); [CORE_INTEGRATION_API.md:1](../gyldan-query/dev-docs/CORE_INTEGRATION_API.md#L1); [DESIGN.md:1](../gyldan-query/dev-docs/DESIGN.md#L1).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| QRY-20 | partial; contract-gap; no additional alpha gate asserted; confidence high | The original requirement promises equality/range index narrowing generally; the implemented binding API explicitly limits default narrowing to standalone single values and treats concrete full-domain policies as optimization work. Configured Core values/keyed predicates scan all owners of a complete index before exact residual checks.<br>**Impact:** Correctness is preserved, but an index on a model property does not establish the general cost reduction promised by the broad QRY-20 wording.<br>**Next:** For main/alpha, reconcile the intended first-build QRY-20 domain with the implemented API; if full-domain narrowing is required now, implement concrete interval policies as separately scoped work. | [REQUIREMENTS.md:97](../gyldan-query/dev-docs/REQUIREMENTS.md#L97); [plan.h:45][S1125]; [CORE_INTEGRATION_API.md:84](../gyldan-query/dev-docs/CORE_INTEGRATION_API.md#L84) |
| DESIGN.md §Implemented integration and remaining work | deferred; optimization; no additional alpha gate asserted; confidence high | Additional physical interval policies, statistics, nondecoding traversal and planning budgets are expressly remaining optimization work.<br>**Impact:** Full/keyed predicates can be expensive; no result loss is demonstrated.<br>**Next:** Track as optional future work on main/alpha; do not make infrastructure or a new encoding a prerequisite without feasibility evidence. | [DESIGN.md:154][S0065] |
| QRY-14 | superseded; documentation-drift; no additional alpha gate asserted; confidence high | DESIGN coverage table still marks keyed-entry semantics Not yet done, while its own later integration section and current evaluator/tests implement them.<br>**Impact:** Readers may falsely classify the keyed evaluator as absent.<br>**Next:** Update the coverage table for main/alpha; retain the separate physical narrowing limitation. | [DESIGN.md:137](../gyldan-query/dev-docs/DESIGN.md#L137); [evaluate.h:79][S1128]; [binding_test.cpp:74](../gyldan-query/tests/binding_test.cpp#L74) |
| QRY-13 | unverified; contract-gap; no additional alpha gate asserted; confidence high | An unbounded range has no bound type, but the normative sentence speaks of another type than the bounds. Open decision 1 documents the probe choice as every ordered kind.<br>**Impact:** Acceptance interpretation for the no-bound case depends on the documented probe choice, not an unambiguous normative sentence.<br>**Next:** Settle the wording on main/alpha without changing observed ordered-kind semantics unless requested. | [REQUIREMENTS.md:83](../gyldan-query/dev-docs/REQUIREMENTS.md#L83); [REQUIREMENTS.md:246](../gyldan-query/dev-docs/REQUIREMENTS.md#L246) |

Validation limits:

- Read-only static inspection; no new tests/builds.
- 17 Nov VALIDATION reports snapshot 912950813f2d,39/39 per configuration over seven Debug/Release environments plus sanitizer; this does not freshly certify current workspace.
- Current 40 tracked files match 19 Nov SOURCE_AFTER hashes. Query standalone suite was not part of the latest 249 native/83 Python regression; its inclusion as dependency is not a suite rerun.

<details>
<summary>Complete coverage ledger: 19 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| QRY-1 | supported / static | Header-only, Base/Key Encoding dependency boundary | [CMakeLists.txt:39](../gyldan-query/CMakeLists.txt#L39) |
| QRY-2 | supported / static | One configurable Query AST shared directly with Core/Engine | [condition.h:151](../gyldan-query/include/gyldan/query/condition.h#L151) |
| QRY-3 | supported / static | Planner/executor generic over ordered index | [index.h:21][S1134] |
| QRY-10 | supported / static | Exact mixed numeric predicates and typed remaining equality | [evaluate.h:13](../gyldan-query/include/gyldan/query/evaluate.h#L13) |
| QRY-11 | supported / static | Absence, negation and no defaults | [evaluate.h:74](../gyldan-query/include/gyldan/query/evaluate.h#L74) |
| QRY-12 | supported / static | Empty all-of true, any-of false | [evaluate.h:89](../gyldan-query/include/gyldan/query/evaluate.h#L89) |
| QRY-13 | supported / static | Ordered range classes and excluded null/reference/NaN | [evaluate.h:27](../gyldan-query/include/gyldan/query/evaluate.h#L27) |
| QRY-14 | supported / static | Any-entry and selected-entry semantics | [evaluate.h:79][S1128] |
| QRY-15 | supported / static | Answers agree with direct evaluation | [executor.h:134](../gyldan-query/include/gyldan/query/executor.h#L134) |
| QRY-20 | partial / static | Index equality/range narrowing | [plan.h:45][S1125] |
| QRY-21 | supported / static | Field directions, absent parts and owner suffix | [index_spec.h:50](../gyldan-query/include/gyldan/query/index_spec.h#L50) |
| QRY-22 | supported / static | Exact or safely labelled superset plans | [plan.h:69](../gyldan-query/include/gyldan/query/plan.h#L69) |
| QRY-23 | supported / static | Monotonic skip traversal, once per entry | [executor.h:97](../gyldan-query/include/gyldan/query/executor.h#L97) |
| QRY-24 | supported / static | Index cursor operations and optional stepping | [index.h:21][S1134] |
| QRY-25 | supported / static | Deterministic index choice | [query_planner.h:41](../gyldan-query/include/gyldan/query/query_planner.h#L41) |
| QRY-26 | supported / static | Propose properties by test category and first appearance | [index_spec.h:100](../gyldan-query/include/gyldan/query/index_spec.h#L100) |
| QRY-30 | supported / static | Named whole-condition structural refusals before reads | [condition.h:81](../gyldan-query/include/gyldan/query/condition.h#L81) |
| CORE_INTEGRATION_API.md §Planning and complete candidate universes | supported / static | Sparse coverage, safe fallback and owner deduplication | [plan.h:71](../gyldan-query/include/gyldan/query/plan.h#L71) |
| DESIGN.md §Implemented integration and remaining work | deferred / static | Concrete full-value/keyed interval policies, statistics, nondecoding scans and planner budgets | [DESIGN.md:154][S0065] |

</details>

### gyldan-log

Snapshot: [c9c56fc51959](https://github.com/owebeeone/gyldan-log/commit/c9c56fc5195970f11542808db2db362634244773). 0 defined prefixed IDs; 14 additional/local clauses.

Main/alpha generic logger contracts have concrete source/test support; no confirmed runtime feature defect found. Formal baseline/source-check qualification gaps and stale Python-binding prose remain; initial exclusions stay optional.

Primary contracts: [API_USAGE_SKETCH.md:14][S1147]; [DESIGN.md:3][S1148]; [GYLDAN_INTEGRATION.md:3][S1149].

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| scope:requirements-baseline | unverified; contract-gap; no additional alpha gate asserted; confidence high | No complete formal acceptance baseline; own behavior lives in usage/design prose.<br>**Impact:** Cannot infer exhaustive requirement completion from green suites or this prose inventory.<br>**Next:** Target main/alpha documentation follow-up: consolidate owner-accepted acceptance clauses/exclusions; formal numbering optional. | [API_USAGE_SKETCH.md:14][S1147]; [DESIGN.md:3][S1148] |
| unnumbered:python-absent-claim | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Engineering docs retain absent Core model/object layer binding claims despite current native CoreHandle implementation.<br>**Impact:** Readers can wrongly infer native generated objects unavailable; no runtime binding defect.<br>**Next:** Target main/alpha: update current-state guidance and retain historical qualification boundaries. | [GYLDAN_INTEGRATION.md:3][S1149]; [DESIGN.md:64](../gyldan-log/dev-docs/DESIGN.md#L64); [gyldan-shared-py/provider.py:120][S1151]; [gyldan-docs/library.md:8](../gyldan-docs/docs/tutorials/library.md#L8) |
| unnumbered:startup-fallback, unnumbered:rotation-blocking | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Startup fallback, rotation and blocking overflow expressly excluded/separate decisions.<br>**Impact:** Pre-root failures lack selected database log; no rotation/backpressure mode. Optional future functionality.<br>**Next:** No present prerequisite; design/authorize separately if requested. | [GYLDAN_INTEGRATION.md:175][S0067]; [GYLDAN_INTEGRATION.md:183][S0066]; [API_USAGE_SKETCH.md:324](../gyldan-log/dev-docs/API_USAGE_SKETCH.md#L324) |
| unnumbered:source-checks | partial; qualification-gap; no additional alpha gate asserted; confidence high | Local source rule test only scans conditional directives in public headers.<br>**Impact:** Does not establish control-flow bracing or test-source coverage; no logger behavior defect inferred.<br>**Next:** Target main/alpha tooling follow-up: appropriate owned inventory/body checks and negative fixtures; do not claim workspace migration from local pass. | [check_source_rules.cmake:1](../gyldan-log/tests/check_source_rules.cmake#L1) |

Validation limits:

- No primary formal requirements baseline exists. Its absence is a scope/contract-gap finding, not an invented product feature requirement in the inventory.
- Static audit; no tests/builds. Inspected implementation/runtime/compile fixture bodies.
- 17-Nov reports name 650538d20e02, a7b444d53384 and 7b07fa62be6e; not established equal to current c9c56fc. New route-rebinding regression bodies exceed historical 30-check local count.
- Focused seven-profile Debug/Release integration does not rerun full Shared/provider suites. VALIDATION:36–43 records unresolved broader native-open recovery failure; assess with Shared owner rather than infer logger cause.
- ASan/UBSan reported, no TSan requirement; GCC elimination probe expressly owner-accepted at VALIDATION:132–135. No performance/power-loss requirement. Native integration belongs to Files/Mapped/Shared/Shared Py.

<details>
<summary>Complete coverage ledger: 14 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| unnumbered:header-only | supported / static | Header-only C++23/threads, explicit runtime, no global | [CMakeLists.txt:23](../gyldan-log/CMakeLists.txt#L23) |
| unnumbered:gates | supported / static | Constant severity, ordinary guards, typechecked disabled code and lazy payload | [macros.h:12][S1156] |
| unnumbered:metadata | supported / static | Producer/source metadata and shared atomic category thresholds | [record.h:89](../gyldan-log/include/gyldan/log/detail/record.h#L89) |
| unnumbered:owned-capture | supported / static | Owned typed snapshots/custom policies/immutable retention; worker rendering | [capture.h:25](../gyldan-log/include/gyldan/log/capture.h#L25) |
| unnumbered:context | supported / static | Pinned lazy producer context; composition/name validation | [context.h:21](../gyldan-log/include/gyldan/log/context.h#L21) |
| unnumbered:route-pinning | supported / static | Pin per-call route/category/descriptions outside configuration lock | [channel.h:28](../gyldan-log/include/gyldan/log/channel.h#L28) |
| unnumbered:queue | supported / static | Sync/background delivery, accounted-byte dropping queue and serialized reporting | [runtime.h:104](../gyldan-log/include/gyldan/log/runtime.h#L104) |
| unnumbered:reporters | supported / static | Text/JSON escaping and separate fields; fanout attempts every reporter | [reporters.h:18](../gyldan-log/include/gyldan/log/reporters.h#L18) |
| unnumbered:failure-shutdown | supported / static | Retain diagnostic failures without escape; close/drain/join/flush and disable surviving handles | [macros.h:27](../gyldan-log/include/gyldan/log/macros.h#L27) |
| unnumbered:native-append | supported / static | Database default/custom destination, root basename/identities, one native append and short-write evidence | [gyldan-shared/logging.h:55](../gyldan-shared/include/gyldan/shared/logging.h#L55) |
| unnumbered:python-absent-claim | superseded / static | Earlier absent Core Py/object-model binding claim | [gyldan-shared-py/provider.py:120][S1151] |
| unnumbered:startup-fallback | deferred / static | Pre-root-selection/process-startup fallback destination | [GYLDAN_INTEGRATION.md:183][S0066] |
| unnumbered:rotation-blocking | deferred / static | Rotation and blocking overflow mode | [GYLDAN_INTEGRATION.md:175][S0067] |
| unnumbered:source-checks | partial / static | Standing source-rule check coverage | [macros.h:12][S1156] |

</details>

### gyldan-shared-py

Snapshot: [74028b0d8ee6](https://github.com/owebeeone/gyldan-shared-py/commit/74028b0d8ee6265f737e07d2aa41af7b6b197b09). 0 defined prefixed IDs; 17 additional/local clauses.

main/alpha: 14 local clauses traced to shipped native file-backed provider, current CorePy ABC bridge and installed native tests. Broad PY native goals are audited under gyldan-python and still have narrower API gaps; this bridge is implemented. Multiple-parent and extra runtime/durability qualifications remain explicitly outside current support. ReFS strict default and opt-in best effort must be distinguished.

Primary contracts: [REQUIREMENTS.md:1](../gyldan-shared-py/dev-docs/REQUIREMENTS.md#L1); [DESIGN.md:1](../gyldan-shared-py/dev-docs/DESIGN.md#L1); [README.md:1](../gyldan-shared-py/README.md#L1); [gyldan-core-py/interfaces.py:89](../gyldan-core-py/src/gyldan_core/interfaces.py#L89).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| REQUIREMENTS.md clause 10: multiple-parent inheritance | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Native Shared intentionally supports one parent and refuses an explicit extra-parent list.<br>**Impact:** Reference-provider multiple-parent tests do not establish native support.<br>**Next:** Keep current single-parent limits explicit; extend only when CORE-144 scope changes. | [test_core_provider.py:25][S0972]; [core_provider.h:1002][S1169] |
| REQUIREMENTS.md clause 14: additional qualifications | deferred; qualification-gap; no additional alpha gate asserted; confidence high | Subinterpreter/free-threaded, remote Windows storage and actual power-cut durability remain unqualified; ReFS best-effort directory persistence is expressly unconfirmed.<br>**Impact:** Functional conformance and successful flush calls do not certify those environments.<br>**Next:** Qualify only if a new support claim is required; no infrastructure change is necessary for this audit. | [REQUIREMENTS.md:48][S0069]; [WINDOWS_CREATION_VALIDATION.md:185](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md#L185); [WINDOWS_CREATION_VALIDATION.md:272](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md#L272) |
| REQUIREMENTS.md clause 9, REQUIREMENTS.md clause 13 | unverified; qualification-gap; no additional alpha gate asserted; confidence high | The complete 18 Nov GCI provider baseline and later targeted creation matrices are source-frozen older collections. Latest 19 Nov actual installed regression is local Release, 83 passed/3 expected skips, not a fresh all-platform/all-package rerun.<br>**Impact:** Current source tests support the implemented bridge; cross-platform results must not be silently promoted to the complete current dependency snapshot.<br>**Next:** Use the current local report and named historical matrices separately; schedule new qualification only when release policy requires it. | [VALIDATION.md:29][S1172]; [WINDOWS_CREATION_VALIDATION.md:250](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md#L250); [REPORT.md:3 (local evidence)][S0473] |
| README.md creation capability paragraph | partial; documentation-drift; no additional alpha gate asserted; confidence high | README says ReFS routes still refuse fresh creation without immediately qualifying that statement as the strict default; current API and later report support opt-in local ReFS best effort with warning.<br>**Impact:** A reader may miss a shipped explicit option or misread its durability guarantee.<br>**Next:** For main/alpha clarify strict-default refusal and link the opt-in warning contract; do not claim strict ReFS durability. | [README.md:31](../gyldan-shared-py/README.md#L31); [provider.py:197][S1002]; [WINDOWS_CREATION_VALIDATION.md:216](../gyldan-shared-py/dev-docs/WINDOWS_CREATION_VALIDATION.md#L216) |
| VALIDATION.md earlier scripting bridge limit, CORE_PY_PROVIDER_HANDOFF.md initial pending jobs | superseded; documentation-drift; no additional alpha gate asserted; confidence high | Earlier checkpoint bridge-not-complete and pending-job statements are historical, explicitly superseded by completed provider qualification and current code.<br>**Impact:** These sections cannot be used to claim the native CorePy bridge is absent or still awaiting those old jobs.<br>**Next:** Retain checkpoint context and cite the completion sections; no bridge implementation fix is implied. | [VALIDATION.md:197](../gyldan-shared-py/dev-docs/VALIDATION.md#L197); [VALIDATION.md:22](../gyldan-shared-py/dev-docs/VALIDATION.md#L22); [CORE_PY_PROVIDER_HANDOFF.md:130](../gyldan-shared-py/dev-docs/CORE_PY_PROVIDER_HANDOFF.md#L130) |

Validation limits:

- No fresh tests/builds in this audit. 44 current tracked files match 19 Nov SOURCE_AFTER capture.
- 19 Nov latest actual installed current-source regression reports 83 passed,3 expected skips, Release, 11 workers; two skips are opt-in performance and one ReFS-only warning suppression. It is not the entire CorePy/TestPy/Python repository suite.
- 18 Nov full provider GCI baseline: 2,024 passes,16 expected historical creation skips,30 configurations; source collection 8d74f959… (Pi fda49587…). Later NTFS creation 448 passes; later opt-in ReFS targeted suite 878 passes,22 expected skips, source 3c4a7800…. Later Engine/Python changes do not inherit those matrices.
- Observed legacy win10 profiles were Windows 11 build 26200; MSVC 19.33 CPython 3.14.0rc3 qualification is not Windows 10 or final 3.14 qualification. Mac x86 runs under Rosetta.
- No actual UnitFiles append fault injection, subinterpreter/free-threaded or physical power-cut certification follows from these provider results.

<details>
<summary>Complete coverage ledger: 17 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| REQUIREMENTS.md clause 1 | supported / static | Separate native file-backed plugin | [pyproject.toml:5](../gyldan-shared-py/pyproject.toml#L5) |
| REQUIREMENTS.md clause 2 | supported / static | Native catalog/create/open and selectors | [provider.py:168][S1027] |
| REQUIREMENTS.md clause 3 | supported / static | Explicit C++ session/control ownership | [module.cpp:509](../gyldan-shared-py/native/module.cpp#L509) |
| REQUIREMENTS.md clause 4 | supported / static | Default/custom log directories and append | [_logging.py:57](../gyldan-shared-py/src/gyldan_shared/_logging.py#L57) |
| REQUIREMENTS.md clause 5 | supported / static | Python-only logging environment policy | [_logging.py:27](../gyldan-shared-py/src/gyldan_shared/_logging.py#L27) |
| REQUIREMENTS.md clause 6 | supported / static | Native worker, owned captures and GIL release | [module.cpp:22](../gyldan-shared-py/native/module.cpp#L22) |
| REQUIREMENTS.md clause 7 | supported / static | Drain/join, re-enable and terminal cleanup | [_logging.py:104](../gyldan-shared-py/src/gyldan_shared/_logging.py#L104) |
| REQUIREMENTS.md clause 8 | supported / static | Preserve native I/O/capability errors without emulation | [module.cpp:365](../gyldan-shared-py/native/module.cpp#L365) |
| REQUIREMENTS.md clause 9 | supported / reported | Installable wheels and configured GCI environments | [VALIDATION.md:20](../gyldan-shared-py/dev-docs/VALIDATION.md#L20) |
| REQUIREMENTS.md clause 10 | supported / static | Implement current CorePy storage/model/query/reading/history contracts | [provider.py:71][S0992] |
| REQUIREMENTS.md clause 11 | supported / static | Documented native CLI, transactions and historical reads | [cli.py:88](../gyldan-shared-py/src/gyldan_shared/cli.py#L88) |
| REQUIREMENTS.md clause 12 | supported / static | Generated object classes, typed collections, queries and folders | [core_provider.py:114](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L114) |
| REQUIREMENTS.md clause 13 | supported / static | Reusable model/query/current single-parent conformance on real Shared | [test_core_provider.py:21](../gyldan-shared-py/tests/test_core_provider.py#L21) |
| REQUIREMENTS.md clause 14 | supported / static | Source-qualified claims; explicit runtime/power-cut limits | [VALIDATION.md:29][S1172] |
| README.md §Opt-in performance measurement | supported / static | Two opt-in 1000-record measurement cases, no speed gate | [test_performance.py:17](../gyldan-shared-py/tests/test_performance.py#L17) |
| REQUIREMENTS.md clause 10: multiple-parent inheritance | deferred / static | Multiple-parent native extension | [core_provider.h:1002][S1169] |
| REQUIREMENTS.md clause 14: additional qualifications | deferred / static | Free-threaded/subinterpreter and physical power-cut claims | [DESIGN.md:96](../gyldan-shared-py/dev-docs/DESIGN.md#L96) |

</details>

### gyldan-docs

Snapshot: [72921348ff51](https://github.com/owebeeone/gyldan-docs/commit/72921348ff519687cb7ed526a282e24cbc727d3e). 0 defined prefixed IDs; 11 additional/local clauses.

Main/alpha docs support standalone build/provenance/reference and explicit-provider examples. Current authoring gap: invalid-input tutorials and object-layer rollback. Complete formal baseline/responsive evidence unverified. Unpublished hosting/stable edition are explicit deferrals.

Primary contracts: [README.md:3][S0070]; [documentation.md:3](../gyldan-docs/docs/contributing/documentation.md#L3); [publishing.md:3](../gyldan-docs/docs/publishing.md#L3); [edition.md:3][S1194].

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
| scope:requirements-baseline | unverified; contract-gap; no additional alpha gate asserted; confidence high | No primary formal acceptance inventory; contracts are spread across README/contribution/publishing pages.<br>**Impact:** Cannot claim all product requirements from site build or imported owner requirements.<br>**Next:** Target main/alpha documentation follow-up: consolidate owner-accepted scope; imported owner IDs stay with their repositories. | [README.md:3][S0070]; [documentation.md:24](../gyldan-docs/docs/contributing/documentation.md#L24) |
| unnumbered:tutorial-negative-cases | partial; documentation-drift; limits alpha completion claim; confidence high | Schema/data tutorials do not all follow own rollback/invalid-input guideline. Deliberately raising ValueError is cancellation, not invalid model input.<br>**Impact:** Validation refusal/unchanged-state recovery is absent from Library/native tutorials; object-layer also lacks rollback.<br>**Next:** Target main/alpha: add small invalid schema/value/reference refusal with unchanged-state assertion; add object-layer rollback or explicitly narrow accepted tutorial guideline. | [documentation.md:46](../gyldan-docs/docs/contributing/documentation.md#L46); [library.md:130](../gyldan-docs/docs/tutorials/library.md#L130); [native-library.md:63](../gyldan-docs/docs/tutorials/native-library.md#L63); [object-layer.md:38](../gyldan-docs/docs/tutorials/object-layer.md#L38); [test_examples.py:11](../gyldan-docs/tests/test_examples.py#L11) |
| unnumbered:responsive-review | unverified; qualification-gap; no additional alpha gate asserted; confidence high | Preview report lacks explicit narrow/wide viewport and code readability qualification.<br>**Impact:** Before-publication acceptance evidence missing, not a demonstrated layout defect; no runtime effect.<br>**Next:** Before separately authorized publishing, record narrow/wide/code-block/navigation/search review. | [documentation.md:68][S1201]; [VALIDATION.md:17](../gyldan-docs/VALIDATION.md#L17) |
| unnumbered:unpublished-hosting | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Reported private-plan Pages refusal followed by explicit owner choice to keep site unpublished.<br>**Impact:** No live public site claimed; external hosting/owner decision, not docs-build or runtime defect.<br>**Next:** Keep unpublished until new explicit hosting decision and eligible account; build artifacts remain available. | [publishing.md:54](../gyldan-docs/docs/publishing.md#L54); [pages.yml:34](../gyldan-docs/.github/workflows/pages.yml#L34) |
| unnumbered:stable-edition | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Current edition deliberately pins development inputs; stable archive is future release work.<br>**Impact:** No stable release-coordinated archive yet; none promised for current alpha.<br>**Next:** At actual stable release, coordinate manifest/output and example qualification. | [edition.md:3][S1194]; [edition.md:40](../gyldan-docs/docs/edition.md#L40) |

Validation limits:

- No primary formal requirements baseline exists. Its absence is a scope/contract-gap finding, not an invented product feature requirement in the inventory.
- No tests/builds/browser sessions run; inspected tooling/test/example bodies only.
- 18-Nov VALIDATION:3–21 reports twelve regressions; current source has fifteen test_ methods after refresh-recovery additions. Historical results do not certify this HEAD.
- source-manifest.json:5–31 intentionally pins older owner revisions; this is selected edition provenance, not a claim to mirror all newest workspace source. No vendor implementation was audited as live code or its requirement IDs counted here.
- Automated examples parse fences/three scripts; installed Windows/WSL execution is separate reported evidence. No fresh native matrix, physical power-loss/backup proof or responsive review.
- No live hosting/account probe; historical refusal/owner choice used as recorded evidence only.

<details>
<summary>Complete coverage ledger: 11 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| unnumbered:standalone-build | supported / static | Standalone strict site, reference/link/fragment/asset/search checking | [build.py:14](../gyldan-docs/tools/build.py#L14) |
| unnumbered:provenance | supported / static | Selected committed owner inputs preserve repository/revision/path/hash; explicit refresh | [sync_sources.py:59](../gyldan-docs/tools/sync_sources.py#L59) |
| unnumbered:refresh-safety | supported / static | Refresh preserves prior bundle/local edits on failure | [sync_sources.py:206](../gyldan-docs/tools/sync_sources.py#L206) |
| unnumbered:generated-references | supported / static | Pinned generated API/CLI reference freshness | [generate_reference.py:22](../gyldan-docs/tools/generate_reference.py#L22) |
| unnumbered:explicit-providers | supported / static | Real explicit providers, generated classes, UUID/change acknowledgments and close/reopen | [library.py:104](../gyldan-docs/examples/library.py#L104) |
| unnumbered:executed-examples | supported / reported | Examples exercised against recorded installed environment | [VALIDATION.md:24](../gyldan-docs/VALIDATION.md#L24) |
| unnumbered:tutorial-negative-cases | partial / static | Schema/data tutorials include rollback and invalid input | [library.py:67](../gyldan-docs/examples/library.py#L67) |
| unnumbered:responsive-review | unverified / static | Narrow/wide/code-block visual review before publication | [documentation.md:68][S1201] |
| unnumbered:qualified-maturity | supported / static | Exact snapshot/capability limits; no power-loss/backup/migration overclaims | [status.md:3](../gyldan-docs/docs/releases/status.md#L3) |
| unnumbered:unpublished-hosting | deferred / static | Private source and gated future public publishing | [README.md:3][S0070] |
| unnumbered:stable-edition | deferred / static | Stable release-coordinated manifest/output | [publishing.md:75][S0071] |

</details>

### gyldan-validator

Snapshot: [0577b5941aea](https://github.com/owebeeone/gyldan-validator/commit/0577b5941aeae1c2a3831fef681b932e54f19267). 0 defined prefixed IDs; 10 additional/local clauses.

main/alpha: standalone typed AST/codec, exact comparisons, tri-state evaluation, bounded RE2 and pinned identifiers are supported by current code and shared fixtures. No formal requirement ID baseline exists. General schema cross-field integration is explicitly deferred; value-only property-validator integration is already shipped elsewhere.

Primary contracts: [README.md:1](../gyldan-validator/README.md#L1); [VALIDATOR_SYNTAX.md:1](../gyldan-validator/dev-docs/VALIDATOR_SYNTAX.md#L1); [validator.h:27](../gyldan-validator/include/gyldan/validator/validator.h#L27).

| Requirement / scope | Status, classification and alpha claim | Observation, impact and next action | Evidence |
|---|---|---|---|
|  | unverified; contract-gap; no additional alpha gate asserted; confidence high | No formal REQUIREMENTS.md, requirement IDs or standalone VALIDATION.md baseline is present. README/spec define observable contracts, but the spec still labels API/rule set proposed and mixes standalone behavior with consumer integration.<br>**Impact:** A numerical all-requirements-met assertion is not defensible for this repository; anchor inventory is an audit aid, not invented official IDs.<br>**Next:** For main/alpha establish an approved standalone/integration acceptance baseline and record revision-qualified validation; keep consumer-owned requirements distinct. | [README.md:3](../gyldan-validator/README.md#L3); [VALIDATOR_SYNTAX.md:3](../gyldan-validator/dev-docs/VALIDATOR_SYNTAX.md#L3); [README.md:7](../gyldan-validator/README.md#L7) |
| VALIDATOR_SYNTAX.md §Cross-field validation and publication | deferred; deferred-feature; no additional alpha gate asserted; confidence high | Standalone cross-field operand callbacks are implemented; schema-level scheduling, final pending-view commit enforcement, activation of tightened/rebound validators and overlay parent-advance semantics are explicitly gated. Current Engine/CorePy rejects field references.<br>**Impact:** Applications cannot install general cross-field validators through the schema API; callback unit conformance does not provide atomic commit/merge/replay integration.<br>**Next:** Define activation and parent-advance policy before separately implementing the proposed integration on main/alpha. | [VALIDATOR_SYNTAX.md:196](../gyldan-validator/dev-docs/VALIDATOR_SYNTAX.md#L196); [VALIDATOR_SYNTAX.md:218][S0072]; [gyldan-engine/REQUIREMENTS.md:355](../gyldan-engine/dev-docs/REQUIREMENTS.md#L355); [gyldan-engine/schema.h:261](../gyldan-engine/include/gyldan/engine/schema.h#L261) |
| VALIDATOR_SYNTAX.md §Proposed Python expression API | superseded; documentation-drift; no additional alpha gate asserted; confidence high | The spec calls define_property validator support future integration; current SharedPy and CorePy expose and enforce the value-only validator keyword. General cross-field integration remains deferred.<br>**Impact:** Without distinguishing value-only and cross-field support, readers can understate shipped functionality.<br>**Next:** Update alpha spec status to distinguish implemented value-only support from gated cross-field API. | [VALIDATOR_SYNTAX.md:30](../gyldan-validator/dev-docs/VALIDATOR_SYNTAX.md#L30); [gyldan-shared-py/core_provider.py:509](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L509); [gyldan-core-py/_property_validator.py:39](../gyldan-core-py/src/gyldan_core/_property_validator.py#L39) |

Validation limits:

- Read-only source/test inspection, no standalone Validator suite executed in this audit.
- 26 current tracked files match 19 Nov SOURCE_AFTER hashes; latest workflow built/installed Validator wheel for SharedPy 83-pass regression, not a claim that ValidatorCppConformance/ValidatorPythonConformance/InstalledConsumer ran.
- README describes Debug/Release/ASan/UBSan workflows; absent standalone revision-qualified results, workflow existence is static evidence only.
- Standalone cross-field callback fixtures do not qualify consumer commit/merge/replay scheduling; formal baseline is missing.

<details>
<summary>Complete coverage ledger: 10 entries</summary>

| Requirement / anchor | Status / evidence level | Reviewed scope | Evidence pointer |
|---|---|---|---|
| README.md §Ownership and packaging | supported / static | Standalone C++23/Python rule tree, codec, evaluation and packaging | [validator.h:80](../gyldan-validator/include/gyldan/validator/validator.h#L80) |
| VALIDATOR_SYNTAX.md §Proposed Python expression API | supported / static | Immutable inspectable builders, operators, captured membership and truth guard | [__init__.py:136](../gyldan-validator/python/gyldan_validator/__init__.py#L136) |
| VALIDATOR_SYNTAX.md §Passing the tree to Gyldan | supported / static | Standalone field binding, dependency enumeration and install type checking | [__init__.py:269](../gyldan-validator/python/gyldan_validator/__init__.py#L269) |
| VALIDATOR_SYNTAX.md §Stored JSON | supported / static | Strict tagged tree and typed lossless literal codec | [validator.cpp:451](../gyldan-validator/src/validator.cpp#L451) |
| VALIDATOR_SYNTAX.md §First set of rules: comparisons | supported / static | Exact numbers, code-point text order, distinct booleans/remaining typed kinds | [validator.cpp:247](../gyldan-validator/src/validator.cpp#L247) |
| VALIDATOR_SYNTAX.md §First set of rules: installation and tri-state | supported / static | Whole-tree install refusal, indeterminate missing/dynamic/unordered and composition | [validator.cpp:345](../gyldan-validator/src/validator.cpp#L345) |
| VALIDATOR_SYNTAX.md §Regex dialect and limits | supported / static | Pinned RE2 UTF-8 full match, excluded byte matcher and resource budgets | [primitives.cpp:35](../gyldan-validator/src/primitives.cpp#L35) |
| VALIDATOR_SYNTAX.md §Identifier rules for record names | supported / static | Pinned Unicode15.1/Python3.13 identifier/NFKC profile | [primitives.cpp:81](../gyldan-validator/src/primitives.cpp#L81) |
| VALIDATOR_SYNTAX.md §Cross-field validation and publication | deferred / static | General schema cross-field final-view scheduling/publication | [gyldan-engine/schema.h:258](../gyldan-engine/include/gyldan/engine/schema.h#L258) |
| VALIDATOR_SYNTAX.md §Acceptance cases | supported / static | Shared typed-tree fixtures and names via installed Shared | [validator_test.cpp:75](../gyldan-validator/tests/validator_test.cpp#L75) |

</details>

## Snapshot and audit integrity

The root snapshot is `d1d6c7f43e10b93c41493e4e3b38322c6114ea31`. Member commits are listed in each section. Initial GWZ status was clean. All product sources were reference-only; reviewers wrote only scratch evidence fragments, and the collator wrote this document. The exact definition-ID sets, duplicate IDs, exception mappings, evidence-file existence and cited line bounds were checked mechanically. The three major lifecycle/ordering/cleanup findings received an independent second review. No claim of formal verification or exhaustive bug discovery is made.

The completion check confirmed that the root and all 27 member heads still match the audited snapshot, and GWZ reports only this new root document. No member source or managed workspace metadata changed. After future fixes, update the specific requirement and acceptance records using their new evidence; do not roll old green matrices forward merely by editing this summary. Proposed remediation still requires its own authorized implementation scope. This audit itself authorizes no code changes.

<!-- Shared source references -->
[S0001]: ../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#L104
[S0002]: ../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#L328
[S0003]: ../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#L338
[S0004]: ../gyldan-key-encoding/dev-docs/REQUIREMENTS.md#L340
[S0005]: ../gyldan-store/dev-docs/REQUIREMENTS.md#L377
[S0006]: ../gyldan-generations/dev-docs/REQUIREMENTS.md#L1002
[S0007]: ../gyldan-generations/dev-docs/REQUIREMENTS.md#L1038
[S0008]: ../gyldan-bplus-tree/dev-docs/REQUIREMENTS.md#L180
[S0009]: ../gyldan-bplus-tree/dev-docs/DESIGN.md#L171
[S0010]: ../gyldan-bplus-tree/dev-docs/VALIDATION.md#L84
[S0011]: ../gyldan-grow-list/dev-docs/API.md#L24
[S0013]: ../gyldan-object-table/dev-docs/REQUIREMENTS.md#L324
[S0014]: ../gyldan-object-table/dev-docs/REQUIREMENTS.md#L305
[S0015]: ../gyldan-files/dev-docs/REQUIREMENTS.md#L440
[S0016]: ../gyldan-catalog/dev-docs/REQUIREMENTS.md#L583
[S0017]: ../gyldan-catalog/dev-docs/REQUIREMENTS.md#L586
[S0019]: ../gyldan-journal/dev-docs/REQUIREMENTS.md#L590
[S0020]: ../gyldan-journal/dev-docs/REQUIREMENTS.md#L46
[S0021]: ../gyldan-journal/dev-docs/REQUIREMENTS.md#L574
[S0022]: ../gyldan-mapped/dev-docs/REQUIREMENTS.md#L305
[S0023]: ../gyldan-mapped/dev-docs/REQUIREMENTS.md#L783
[S0024]: ../gyldan-mapped/dev-docs/REQUIREMENTS.md#L786
[S0025]: ../gyldan-mapped/dev-docs/REQUIREMENTS.md#L791
[S0026]: ../gyldan-mapped/dev-docs/REQUIREMENTS.md#L793
[S0027]: ../gyldan-mapped/dev-docs/REQUIREMENTS.md#L757
[S0028]: ../gyldan-mapped/dev-docs/API.md#L175
[S0029]: ../gyldan-core/dev-docs/REQUIREMENTS.md#L1154
[S0030]: ../gyldan-core/dev-docs/REQUIREMENTS.md#L1160
[S0031]: ../gyldan-core/dev-docs/REQUIREMENTS.md#L1169
[S0032]: ../gyldan-core/dev-docs/REQUIREMENTS.md#L1130
[S0033]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L315
[S0034]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L321
[S0035]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L368
[S0036]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L372
[S0037]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L1078
[S0038]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L1088
[S0039]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L1113
[S0040]: ../gyldan-memory/dev-docs/REQUIREMENTS.md#L252
[S0041]: ../gyldan-memory/dev-docs/REQUIREMENTS.md#L254
[S0042]: ../gyldan-memory/dev-docs/REQUIREMENTS.md#L257
[S0043]: ../gyldan-shared/dev-docs/REQUIREMENTS.md#L423
[S0044]: ../gyldan-shared/dev-docs/REQUIREMENTS.md#L1151
[S0045]: ../gyldan-shared/dev-docs/REQUIREMENTS.md#L1155
[S0046]: ../gyldan-shared/dev-docs/REQUIREMENTS.md#L1158
[S0047]: ../gyldan-shared/dev-docs/API.md#L438
[S0048]: ../gyldan-core-py/dev-docs/OBJECT_LAYER_API.md#L52
[S0049]: ../gyldan-core-py/dev-docs/DESIGN.md#L70
[S0050]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L607
[S0051]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L609
[S0052]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L612
[S0053]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L614
[S0054]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L617
[S0055]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L619
[S0056]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L623
[S0057]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L627
[S0058]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L631
[S0059]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L992
[S0060]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L985
[S0061]: ../gyldan-radix-map/dev-docs/OPTIMIZATION_AND_REPLAY.md#L3
[S0062]: ../gyldan-radix-map/dev-docs/OPTIMIZATION_AND_REPLAY.md#L55
[S0063]: ../gyldan-radix-map/dev-docs/OPTIMIZATION_AND_REPLAY.md#L89
[S0064]: ../gyldan-radix-map/dev-docs/OPTIMIZATION_AND_REPLAY.md#L113
[S0065]: ../gyldan-query/dev-docs/DESIGN.md#L154
[S0066]: ../gyldan-log/dev-docs/GYLDAN_INTEGRATION.md#L183
[S0067]: ../gyldan-log/dev-docs/GYLDAN_INTEGRATION.md#L175
[S0069]: ../gyldan-shared-py/dev-docs/REQUIREMENTS.md#L48
[S0070]: ../gyldan-docs/README.md#L3
[S0071]: ../gyldan-docs/docs/publishing.md#L75
[S0072]: ../gyldan-validator/dev-docs/VALIDATOR_SYNTAX.md#L218
[S0076]: ../gyldan-base/include/gyldan/base/store_object.h#L25
[S0080]: ../gyldan-base/include/gyldan/base/fixed.h#L204
[S0085]: ../gyldan-base/tests/check_source_rules.cmake#L33
[S0088]: ../gyldan-base/CMakeLists.txt#L24
[S0089]: ../gyldan-base/include/gyldan/base/uuid.h#L60
[S0090]: ../gyldan-base/include/gyldan/base/number.h#L41
[S0091]: ../gyldan-base/include/gyldan/base/byte_quantity.h#L44
[S0094]: ../gyldan-base/include/gyldan/base/uuid_source.h#L21
[S0095]: ../gyldan-files/platform/linux/native_operations.cpp#L76
[S0096]: ../gyldan-base/include/gyldan/base/bytes.h#L19
[S0099]: ../gyldan-base/include/gyldan/base/fixed.h#L56
[S0100]: ../gyldan-base/include/gyldan/base/wire.h#L53
[S0104]: ../gyldan-base/include/gyldan/base/error.h#L17
[S0123]: ../gyldan-bigint/tests/check_source_rules.cmake#L18
[S0125]: ../gyldan-bigint/include/gyldan/bigint/detail/value.h#L226
[S0126]: ../gyldan-bigint/include/gyldan/bigint/bigint.h#L41
[S0129]: ../gyldan-bigint/include/gyldan/bigint/detail/magnitude.h#L52
[S0149]: ../gyldan-key-encoding/dev-docs/VALIDATION.md#L69
[S0151]: ../gyldan-key-encoding/tests/codec_test.cpp#L204
[S0153]: ../gyldan-key-encoding/tests/codec_test.cpp#L480
[S0155]: ../gyldan-key-encoding/include/gyldan/key_encoding/detail/format.h#L70
[S0156]: ../gyldan-key-encoding/include/gyldan/key_encoding/compare.h#L10
[S0157]: ../gyldan-key-encoding/include/gyldan/key_encoding/detail/format.h#L92
[S0158]: ../gyldan-key-encoding/include/gyldan/key_encoding/compare.h#L24
[S0159]: ../gyldan-key-encoding/include/gyldan/key_encoding/writer.h#L9
[S0161]: ../gyldan-key-encoding/include/gyldan/key_encoding/writer.h#L96
[S0164]: ../gyldan-key-encoding/include/gyldan/key_encoding/bounds.h#L10
[S0165]: ../gyldan-key-encoding/include/gyldan/key_encoding/detail/format.h#L101
[S0168]: ../gyldan-key-encoding/tests/codec_test.cpp#L160
[S0187]: ../gyldan-store/tests/store_test.cpp#L321
[S0190]: ../gyldan-store/dev-docs/VALIDATION.md#L8
[S0191]: ../gyldan-store/dev-docs/VALIDATION.md#L46
[S0193]: ../gyldan-store/include/gyldan/store/concepts.h#L7
[S0194]: ../gyldan-store/include/gyldan/store/reference.h#L42
[S0195]: ../gyldan-store/include/gyldan/store/plain_store.h#L453
[S0198]: ../gyldan-store/include/gyldan/store/plain_store.h#L78
[S0199]: ../gyldan-store/include/gyldan/store/plain_store.h#L468
[S0200]: ../gyldan-store/include/gyldan/store/plain_store.h#L493
[S0201]: ../gyldan-store/include/gyldan/store/plain_store.h#L514
[S0202]: ../gyldan-store/include/gyldan/store/plain_store.h#L747
[S0205]: ../gyldan-store/include/gyldan/store/plain_store.h#L417
[S0208]: ../gyldan-store/include/gyldan/store/reference.h#L345
[S0210]: ../gyldan-store/include/gyldan/store/plain_store.h#L353
[S0211]: ../gyldan-store/include/gyldan/store/plain_store.h#L134
[S0227]: ../gyldan-generations/include/gyldan/generations/heap_segments.h#L109
[S0233]: ../gyldan-generations/include/gyldan/generations/store.h#L78
[S0238]: ../gyldan-mapped/tests/mapped_test.cpp#L867
[S0242]: ../gyldan-mapped/tests/mapped_test.cpp#L635
[S0244]: ../gyldan-generations/tests/generation_test.cpp#L247
[S0245]: ../gyldan-mapped/tests/failure_test.cpp#L288
[S0247]: ../gyldan-generations/dev-docs/DESIGN.md#L5
[S0252]: ../gyldan-generations/dev-docs/DESIGN.md#L158
[S0254]: ../gyldan-generations/include/gyldan/generations/segment_space.h#L108
[S0255]: ../gyldan-generations/include/gyldan/generations/store.h#L306
[S0256]: ../gyldan-generations/include/gyldan/generations/segment_pointer.h#L36
[S0257]: ../gyldan-generations/include/gyldan/generations/heap_segments.h#L140
[S0259]: ../gyldan-generations/include/gyldan/generations/segment_pointer.h#L53
[S0260]: ../gyldan-generations/include/gyldan/generations/segment_pointer.h#L76
[S0261]: ../gyldan-generations/include/gyldan/generations/segment_pointer.h#L148
[S0262]: ../gyldan-generations/include/gyldan/generations/segment_pointer.h#L101
[S0263]: ../gyldan-generations/include/gyldan/generations/allocation.h#L68
[S0264]: ../gyldan-generations/include/gyldan/generations/allocation.h#L146
[S0265]: ../gyldan-generations/include/gyldan/generations/allocation.h#L62
[S0268]: ../gyldan-generations/include/gyldan/generations/writer.h#L234
[S0269]: ../gyldan-generations/include/gyldan/generations/descriptor.h#L21
[S0270]: ../gyldan-generations/include/gyldan/generations/heap_segments.h#L183
[S0271]: ../gyldan-generations/include/gyldan/generations/writer.h#L35
[S0272]: ../gyldan-generations/include/gyldan/generations/generation.h#L55
[S0273]: ../gyldan-generations/include/gyldan/generations/generation.h#L178
[S0275]: ../gyldan-generations/include/gyldan/generations/writer.h#L336
[S0276]: ../gyldan-generations/include/gyldan/generations/writer.h#L204
[S0277]: ../gyldan-generations/include/gyldan/generations/segment_pointer.h#L230
[S0279]: ../gyldan-generations/include/gyldan/generations/types.h#L209
[S0282]: ../gyldan-generations/include/gyldan/generations/heap_segments.h#L31
[S0287]: ../gyldan-generations/tests/generation_test.cpp#L79
[S0296]: ../gyldan-bplus-tree/dev-docs/VALIDATION.md#L5
[S0297]: ../dev-docs/UUID_INTERNING_FUTURE.md#L3
[S0299]: ../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L40
[S0301]: ../gyldan-bplus-tree/dev-docs/INTERNED_REFERENCE_KEYS.md#L65
[S0322]: ../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L110
[S0325]: ../gyldan-bplus-tree/include/gyldan/bplus_tree/reference_keys.h#L30
[S0361]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L13
[S0365]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L314
[S0369]: ../gyldan-grow-list/include/gyldan/grow_list/testing/model.h#L30
[S0372]: ../gyldan-grow-list/tests/production_test.cpp#L148
[S0375]: ../gyldan-grow-list/include/gyldan/grow_list/testing/model.h#L91
[S0384]: ../gyldan-grow-list/dev-docs/DESIGN.md#L3
[S0387]: ../gyldan-grow-list/tests/production_test.cpp#L386
[S0390]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L22
[S0391]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L25
[S0392]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L457
[S0393]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L170
[S0395]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L370
[S0397]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L287
[S0398]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L548
[S0400]: ../gyldan-grow-list/include/gyldan/grow_list/grow_history.h#L171
[S0401]: ../gyldan-grow-list/include/gyldan/grow_list/grow_history.h#L125
[S0410]: ../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L397
[S0417]: ../gyldan-grow-list/include/gyldan/grow_list/testing/model.h#L15
[S0426]: ../gyldan-object-table/include/gyldan/object_table/table_store.h#L437
[S0429]: ../gyldan-object-table/tests/extended_test.cpp#L220
[S0432]: ../gyldan-object-table/dev-docs/FIX_VALIDATION.md#L36
[S0433]: ../gyldan-object-table/dev-docs/DESIGN.md#L476
[S0436]: ../gyldan-object-table/dev-docs/API.md#L116
[S0437]: ../gyldan-object-table/dev-docs/API.md#L4
[S0440]: ../gyldan-object-table/include/gyldan/object_table/table_store.h#L20
[S0447]: ../gyldan-object-table/include/gyldan/object_table/table_store.h#L64
[S0473]: /Volumes/projects/limbo/gyld-n-wz/scratch/perf-implementation-20261119/validation/REPORT.md:3
[S0477]: ../gyldan-files/README.md#L43
[S0488]: ../gyldan-files/dev-docs/VALIDATION.md#L13
[S0489]: ../gyldan-files/platform/windows/native_operations.cpp#L423
[S0491]: /Volumes/projects/limbo/gyld-n-wz/scratch/magenta-cache-profile-20261119/REPORT.txt:13
[S0492]: /Volumes/projects/limbo/gyld-n-wz/scratch/magenta-cache-profile-20261119/REPORT.txt:16
[S0493]: /Volumes/projects/limbo/gyld-n-wz/scratch/magenta-cache-profile-20261119/REPORT.txt:18
[S0494]: /Volumes/projects/limbo/gyld-n-wz/scratch/magenta-cache-profile-20261119/results/installed-on/CLEAN.log:4
[S0495]: /Volumes/projects/limbo/gyld-n-wz/scratch/magenta-cache-profile-20261119/results/installed-on/FRESH.log:1
[S0508]: ../gyldan-files/include/gyldan/files/detail/native.h#L1
[S0509]: ../gyldan-files/CMakeLists.txt#L32
[S0510]: ../gyldan-files/include/gyldan/files/memory.h#L573
[S0511]: ../gyldan-files/include/gyldan/files/files.h#L140
[S0513]: ../gyldan-files/tests/files_test.cpp#L473
[S0514]: ../gyldan-files/include/gyldan/files/basic_file.h#L96
[S0515]: ../gyldan-files/platform/macos/native_operations.cpp#L11
[S0517]: ../gyldan-catalog/tests/catalog_test.cpp#L376
[S0519]: ../gyldan-files/include/gyldan/files/basic_folder.h#L174
[S0521]: ../gyldan-files/include/gyldan/files/basic_folder.h#L539
[S0522]: ../gyldan-files/tests/posix_fork_test.cpp#L7
[S0523]: ../gyldan-files/include/gyldan/files/files.h#L95
[S0526]: ../gyldan-files/include/gyldan/files/files.h#L191
[S0528]: ../gyldan-files/platform/windows/native_operations.cpp#L755
[S0529]: ../gyldan-files/include/gyldan/files/files.h#L273
[S0530]: ../gyldan-files/include/gyldan/files/memory.h#L277
[S0531]: ../gyldan-files/include/gyldan/files/memory.h#L664
[S0551]: ../gyldan-catalog/include/gyldan/catalog/names.h#L146
[S0554]: ../gyldan-catalog/include/gyldan/catalog/file_access.h#L51
[S0555]: /Volumes/projects/limbo/gyld-n-wz/scratch/perf-implementation-20261119/validation/REPORT.md:6
[S0556]: ../gyldan-catalog/include/gyldan/catalog/catalog.h#L376
[S0557]: ../gyldan-catalog/include/gyldan/catalog/catalog.h#L146
[S0558]: ../gyldan-catalog/include/gyldan/catalog/header.h#L8
[S0560]: ../gyldan-catalog/include/gyldan/catalog/inventory.h#L484
[S0561]: ../gyldan-catalog/include/gyldan/catalog/inventory.h#L416
[S0562]: ../gyldan-catalog/include/gyldan/catalog/inventory.h#L298
[S0563]: ../gyldan-catalog/include/gyldan/catalog/catalog.h#L55
[S0564]: ../gyldan-catalog/include/gyldan/catalog/catalog.h#L127
[S0567]: ../gyldan-catalog/include/gyldan/catalog/names.h#L74
[S0568]: ../gyldan-catalog/include/gyldan/catalog/names.h#L119
[S0578]: ../gyldan-journal/tests/journal_test.cpp#L920
[S0579]: ../gyldan-journal/tests/journal_test.cpp#L508
[S0581]: ../gyldan-journal/dev-docs/VALIDATION.md#L43
[S0582]: ../gyldan-journal/include/gyldan/journal/writer.h#L24
[S0583]: ../gyldan-journal/include/gyldan/journal/format.h#L4
[S0584]: ../gyldan-journal/include/gyldan/journal/format.h#L61
[S0585]: ../gyldan-journal/include/gyldan/journal/writer.h#L277
[S0586]: ../gyldan-journal/include/gyldan/journal/reader.h#L154
[S0587]: ../gyldan-journal/include/gyldan/journal/writer.h#L185
[S0588]: ../gyldan-journal/include/gyldan/journal/writer.h#L59
[S0589]: ../gyldan-journal/include/gyldan/journal/checkpoint.h#L108
[S0600]: ../gyldan-journal/tests/journal_test.cpp#L443
[S0601]: ../gyldan-journal/tests/journal_test.cpp#L1023
[S0627]: ../gyldan-mapped/tests/process_main.cpp#L140
[S0629]: ../gyldan-mapped/tests/mapped_test.cpp#L751
[S0630]: ../gyldan-mapped/tests/failure_test.cpp#L255
[S0631]: ../gyldan-mapped/include/gyldan/mapped/segment_header.h#L97
[S0637]: ../gyldan-mapped/include/gyldan/mapped/frozen_replay.h#L491
[S0638]: ../gyldan-mapped/include/gyldan/mapped/physical_recovery.h#L154
[S0640]: ../gyldan-mapped/dev-docs/VALIDATION.md#L76
[S0641]: ../gyldan-mapped/include/gyldan/mapped/segment_files.h#L14
[S0644]: ../gyldan-mapped/include/gyldan/mapped/segment_files.h#L363
[S0645]: ../gyldan-mapped/include/gyldan/mapped/segment_header.h#L45
[S0646]: ../gyldan-mapped/include/gyldan/mapped/segment_files.h#L171
[S0647]: ../gyldan-mapped/include/gyldan/mapped/segment_files.h#L506
[S0648]: ../gyldan-mapped/include/gyldan/mapped/address_table.h#L20
[S0649]: ../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1313
[S0650]: ../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1482
[S0655]: ../gyldan-mapped/include/gyldan/mapped/segment_files.h#L254
[S0656]: ../gyldan-mapped/tests/mapped_test.cpp#L576
[S0657]: ../gyldan-mapped/tests/mapped_test.cpp#L677
[S0658]: ../gyldan-mapped/tests/mapped_test.cpp#L541
[S0661]: ../gyldan-mapped/tests/mapped_test.cpp#L693
[S0668]: ../gyldan-mapped/tests/mapped_test.cpp#L229
[S0669]: ../gyldan-mapped/tests/mapped_test.cpp#L797
[S0687]: ../gyldan-core/include/gyldan/core/conformance/suite.h#L391
[S0689]: ../gyldan-engine/include/gyldan/engine/model_view.h#L306
[S0698]: ../gyldan-core/dev-docs/REQUIREMENTS.md#L1214
[S0700]: ../gyldan-engine/include/gyldan/engine/model_layout.h#L259
[S0710]: ../gyldan-core/include/gyldan/core/condition.h#L17
[S0712]: ../gyldan-engine/tests/schema_test.cpp#L160
[S0715]: ../gyldan-engine/tests/merge_test.cpp#L340
[S0717]: ../gyldan-core/dev-docs/REQUIREMENTS.md#L1203
[S0719]: ../gyldan-engine/include/gyldan/engine/database.h#L165
[S0721]: ../gyldan-engine/include/gyldan/engine/schema.h#L455
[S0725]: ../gyldan-core/include/gyldan/core/handle.h#L320
[S0730]: ../gyldan-core/dev-docs/PACKAGE_VALIDATION.md#L43
[S0736]: ../gyldan-core/include/gyldan/core/handle.h#L29
[S0737]: ../gyldan-engine/include/gyldan/engine/model_view.h#L197
[S0738]: ../gyldan-engine/include/gyldan/engine/database.h#L1281
[S0739]: ../gyldan-engine/include/gyldan/engine/database.h#L954
[S0740]: ../gyldan-engine/include/gyldan/engine/database.h#L1191
[S0742]: ../gyldan-core/include/gyldan/core/identities.h#L12
[S0743]: ../gyldan-engine/include/gyldan/engine/merge.h#L244
[S0744]: ../gyldan-core/include/gyldan/core/history.h#L9
[S0746]: ../gyldan-core/include/gyldan/core/value.h#L57
[S0747]: ../gyldan-engine/include/gyldan/engine/schema.h#L334
[S0748]: ../gyldan-engine/include/gyldan/engine/model_view.h#L185
[S0749]: ../gyldan-core/schema/records.taut.py#L3
[S0750]: ../gyldan-core/include/gyldan/core/conformance/suite.h#L13
[S0759]: ../gyldan-engine/include/gyldan/engine/database.h#L58
[S0763]: ../gyldan-engine/include/gyldan/engine/transaction.h#L580
[S0767]: ../gyldan-engine/include/gyldan/engine/database.h#L617
[S0773]: ../gyldan-engine/tests/composition/model_suites_test.cpp#L162
[S0777]: ../gyldan-engine/dev-docs/REQUIREMENTS.md#L365
[S0778]: ../gyldan-engine/include/gyldan/engine/unit_metadata.h#L85
[S0783]: ../gyldan-engine/tests/transaction_test.cpp#L293
[S0787]: ../gyldan-engine/include/gyldan/engine/database.h#L715
[S0790]: ../gyldan-engine/include/gyldan/engine/database.h#L137
[S0792]: ../gyldan-engine/tests/transaction_test.cpp#L394
[S0795]: ../gyldan-engine/include/gyldan/engine/unit_metadata.h#L56
[S0797]: ../gyldan-engine/include/gyldan/engine/database.h#L123
[S0798]: ../gyldan-engine/include/gyldan/engine/value_codec.h#L16
[S0799]: ../gyldan-engine/include/gyldan/engine/model_view.h#L195
[S0800]: ../gyldan-engine/include/gyldan/engine/transaction.h#L296
[S0801]: ../gyldan-engine/include/gyldan/engine/storage.h#L516
[S0802]: ../gyldan-engine/include/gyldan/engine/database.h#L1664
[S0803]: ../gyldan-engine/include/gyldan/engine/schema.h#L420
[S0805]: ../gyldan-engine/include/gyldan/engine/query.h#L261
[S0808]: ../gyldan-engine/include/gyldan/engine/merge.h#L150
[S0811]: ../gyldan-engine/include/gyldan/engine/database_history.h#L1
[S0818]: ../gyldan-memory/include/gyldan/memory/memory.h#L39
[S0822]: ../gyldan-memory/tests/database_test.cpp#L139
[S0823]: ../gyldan-core/include/gyldan/core/conformance/suite.h#L353
[S0827]: ../gyldan-memory/tests/database_test.cpp#L281
[S0831]: ../gyldan-memory/CMakeLists.txt#L29
[S0848]: ../gyldan-shared/include/gyldan/shared/native_open.h#L830
[S0869]: ../gyldan-shared/tests/CMakeLists.txt#L30
[S0871]: ../gyldan-shared/tests/native_process_test.py#L73
[S0876]: ../gyldan-shared/dev-docs/DESIGN.md#L489
[S0884]: ../gyldan-shared/include/gyldan/shared/logging.h#L135
[S0885]: ../gyldan-shared/include/gyldan/shared/database.h#L229
[S0886]: ../gyldan-shared/include/gyldan/shared/native_replay_plan.h#L415
[S0887]: ../gyldan-shared/tests/conformance_test.cpp#L102
[S0888]: ../gyldan-shared/include/gyldan/shared/database.h#L58
[S0890]: ../gyldan-shared/tests/support/heap_working_set.h#L189
[S0892]: ../gyldan-shared/include/gyldan/shared/database.h#L291
[S0893]: ../gyldan-shared/include/gyldan/shared/native_open.h#L1458
[S0894]: ../gyldan-shared/include/gyldan/shared/unit_files.h#L65
[S0895]: ../gyldan-shared/include/gyldan/shared/discovery.h#L296
[S0896]: ../gyldan-shared/include/gyldan/shared/unit_files.h#L30
[S0897]: ../gyldan-shared/include/gyldan/shared/location.h#L30
[S0899]: ../gyldan-shared/include/gyldan/shared/database.h#L135
[S0900]: ../gyldan-shared/include/gyldan/shared/location.h#L16
[S0901]: ../gyldan-shared/include/gyldan/shared/authority.h#L255
[S0902]: ../gyldan-shared/include/gyldan/shared/native_factory.h#L378
[S0905]: ../gyldan-shared/include/gyldan/shared/native_store.h#L288
[S0906]: ../gyldan-shared/include/gyldan/shared/journal_adapter.h#L300
[S0907]: ../gyldan-shared/include/gyldan/shared/session.h#L63
[S0908]: ../gyldan-shared/include/gyldan/shared/outcome.h#L81
[S0909]: ../gyldan-shared/include/gyldan/shared/unit_files.h#L64
[S0910]: ../gyldan-shared/include/gyldan/shared/native_open.h#L730
[S0911]: ../gyldan-shared/include/gyldan/shared/native_open.h#L1013
[S0912]: ../gyldan-shared/include/gyldan/shared/native_open.h#L1578
[S0914]: ../gyldan-shared/include/gyldan/shared/native_open.h#L1104
[S0915]: ../gyldan-shared/include/gyldan/shared/recovery.h#L180
[S0916]: ../gyldan-shared/include/gyldan/shared/native_replay.h#L148
[S0917]: ../gyldan-shared/include/gyldan/shared/native_open.h#L746
[S0918]: ../gyldan-shared/include/gyldan/shared/native_factory.h#L531
[S0919]: ../gyldan-shared/include/gyldan/shared/native_factory.h#L108
[S0921]: ../gyldan-shared/include/gyldan/shared/native_factory.h#L132
[S0923]: ../gyldan-shared/tests/native_open_test.cpp#L226
[S0924]: ../gyldan-shared/include/gyldan/shared/journal_adapter.h#L372
[S0925]: ../gyldan-shared/include/gyldan/shared/journal_adapter.h#L363
[S0927]: ../gyldan-shared/include/gyldan/shared/discovery.h#L345
[S0928]: ../gyldan-shared/include/gyldan/shared/native_replay.h#L18
[S0929]: ../gyldan-shared/include/gyldan/shared/recovery.h#L141
[S0930]: ../gyldan-shared/include/gyldan/shared/session.h#L27
[S0946]: ../gyldan-core-py/src/gyldan_core/_property_validator.py#L15
[S0953]: ../gyldan-core-py/dev-docs/DESIGN.md#L401
[S0954]: ../gyldan-core-py/pyproject.toml#L5
[S0956]: ../gyldan-core-py/src/gyldan_core/values.py#L41
[S0957]: ../gyldan-core-py/src/gyldan_core/conformance/cases.py#L258
[S0958]: ../gyldan-core-py/src/gyldan_core/errors.py#L10
[S0959]: ../gyldan-core-py/src/gyldan_core/catalog.py#L66
[S0960]: ../gyldan-core-py/src/gyldan_core/interfaces.py#L102
[S0961]: ../gyldan-core-py/src/gyldan_core/interfaces.py#L227
[S0962]: ../gyldan-core-py/src/gyldan_core/interfaces.py#L27
[S0972]: ../gyldan-shared-py/tests/test_core_provider.py#L25
[S0973]: ../gyldan-test-py/src/gyldan_testing/merge.py#L65
[S0976]: ../gyldan-test-py/pyproject.toml#L5
[S0977]: ../gyldan-test-py/src/gyldan_testing/storage.py#L168
[S0978]: ../gyldan-test-py/src/gyldan_testing/state.py#L70
[S0980]: ../gyldan-test-py/src/gyldan_testing/schema.py#L109
[S0982]: ../gyldan-test-py/src/gyldan_testing/catalog.py#L26
[S0989]: ../gyldan-shared-py/dev-docs/REQUIREMENTS.md#L3
[S0992]: ../gyldan-shared-py/src/gyldan_shared/provider.py#L71
[S0996]: ../gyldan-shared-py/native/module.cpp#L607
[S0997]: ../gyldan-shared-py/src/gyldan_shared/core_provider.py#L276
[S1002]: ../gyldan-shared-py/src/gyldan_shared/provider.py#L197
[S1007]: ../gyldan-python/src/gyldan/__init__.py#L1
[S1012]: ../gyldan-python/src/gyldan/objects.py#L271
[S1018]: ../gyldan-python/dev-docs/REQUIREMENTS.md#L1043
[S1021]: ../gyldan-python/src/gyldan/objects.py#L260
[S1023]: ../gyldan-python/dev-docs/IMPLEMENTATION.md#L104
[S1027]: ../gyldan-shared-py/src/gyldan_shared/provider.py#L168
[S1034]: ../gyldan-python/src/gyldan/objects.py#L67
[S1035]: ../gyldan-python/src/gyldan/generation.py#L135
[S1036]: ../gyldan-python/src/gyldan/query.py#L59
[S1037]: ../gyldan-python/src/gyldan/folders.py#L29
[S1039]: ../gyldan-python/src/gyldan/objects.py#L149
[S1052]: ../gyldan-radix-map/include/gyldan/radix_map/testing/model.h#L184
[S1055]: ../gyldan-generations/tests/radix_binding.cpp#L24
[S1056]: ../gyldan-engine/tests/composition/composition_test.cpp#L282
[S1059]: ../gyldan-radix-map/dev-docs/API.md#L116
[S1061]: ../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L41
[S1062]: ../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L422
[S1068]: ../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L622
[S1075]: ../gyldan-radix-map/include/gyldan/radix_map/radix_map.h#L656
[S1080]: ../gyldan-radix-map/include/gyldan/radix_map/testing/model.h#L47
[S1087]: ../gyldan-testing/README.md#L51
[S1088]: ../gyldan-testing/dev-docs/DESIGN.md#L528
[S1089]: ../gyldan-testing/dev-docs/REQUIREMENTS.md#L80
[S1090]: ../gyldan-testing/dev-docs/REQUIREMENTS.md#L137
[S1091]: ../gyldan-testing/dev-docs/VALIDATION.md#L36
[S1093]: ../gyldan-testing/checks/check_source_rules.py#L7
[S1094]: ../gyldan-testing/CMakeLists.txt#L37
[S1098]: ../gyldan-testing/CMakeLists.txt#L43
[S1125]: ../gyldan-query/include/gyldan/query/plan.h#L45
[S1128]: ../gyldan-query/include/gyldan/query/evaluate.h#L79
[S1134]: ../gyldan-query/include/gyldan/query/index.h#L21
[S1147]: ../gyldan-log/dev-docs/API_USAGE_SKETCH.md#L14
[S1148]: ../gyldan-log/dev-docs/DESIGN.md#L3
[S1149]: ../gyldan-log/dev-docs/GYLDAN_INTEGRATION.md#L3
[S1151]: ../gyldan-shared-py/src/gyldan_shared/provider.py#L120
[S1156]: ../gyldan-log/include/gyldan/log/macros.h#L12
[S1169]: ../gyldan-shared-py/native/core_provider.h#L1002
[S1172]: ../gyldan-shared-py/dev-docs/VALIDATION.md#L29
[S1194]: ../gyldan-docs/docs/edition.md#L3
[S1201]: ../gyldan-docs/docs/contributing/documentation.md#L68
