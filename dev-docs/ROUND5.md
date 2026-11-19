# Round Five adversarial review

19 November 2026. Reviewed workspace `02b9456ef9be08f5bdf66345316077b4c5baae35`
on `main`. All 27 member checkouts matched its [lockfile](../gwz.conf/gwz.lock.yml)
at entry and exit. Two independent reviewers sampled public and internal
paths across all 27 members in parallel. The workspace review also traced
Shared's healthy admission path. Build, test and runtime verification were
outside this round. Fixes target **alpha on `main`**.

**Initial verdict: NO-GO.** The baseline had five P2 findings. Source inspection found that the Round
Four fixes address all 12 original reproductions. Two additional admission
paths leave R4-002 open, and a warm GCI cache still has a snapshot-fidelity gap.

The [remediation and verification](ROUND5-RemPlan.md#remediation-and-verification)
records the corrections and the DABEEST Debug results for these findings.

## Findings in priority order

| ID | Priority | Area | Finding |
| --- | --- | --- | --- |
| R5-001 | P2 | Shared | When an admitted dependency journal disappears after inventory, the raw Files error bypasses session retirement. Reopens R4-002. |
| R5-002 | P2 | Shared | Healthy child admission ignores a different physical identity for an admitted ancestor journal already present in the scan. Reopens R4-002. |
| R5-003 | P2 | Test Python | A string written under a temporary schema can commit after the original numeric definition is restored. The Engine fix holds and exposes a reference-provider mismatch. |
| R5-004 | P2 | Shared Python | `use_property` attaches an incomplete definition that the Python contract requires it to refuse. |
| R5-005 | P2 | GCI | A warm case-insensitive cache can report the new snapshot while preserving the old spelling of a renamed directory. |
| R5-006 | P3 | Workspace docs | The published Round Four summary describes its fixes as local and uncommitted. The top-level overview still describes Shared as awaiting implementation and counts 23 members. |

### R5-001 · Shared skips retirement when an observed journal vanishes

During child catch-up, the inventory and prefix read can succeed and a later
writable reopen of an admitted dependency can raise `files::NotFound`.
The physical comparison never runs. The exception bypasses the Shared
admission marker, so Engine leaves the session and its other writer and open
leases active. SHR-66 requires a named storage refusal and retirement once
the loss is confirmed. Use the checked reopen path for both target and
dependency journals, apply the stated rescan rule, and propagate a unit- and
file-specific `journal_missing` for confirmed absence. Extend the existing
reopen fault fixture with absence and assert retained reads, stale write
refusals and lease release. [Checked reopen](../gyldan-shared/include/gyldan/shared/native_open.h#L259)
· [Catch-up](../gyldan-shared/include/gyldan/shared/native_open.h#L883)
· [Engine retirement](../gyldan-engine/include/gyldan/engine/database.h#L759)
· [SHR-66](../gyldan-shared/dev-docs/REQUIREMENTS.md#L555)

### R5-002 · Healthy child admission discards the scanned ancestor identity

Keep an admitted root and child in one live session and use a fault fixture
to replace the root journal with a distinct physical copy carrying the same
UUID. Leave the child's journal and mapped checkpoint current. The child's
fresh scan observes the replacement in its journal chain. The working-set
binding retains only the child's journal, and the native factory checks only
that journal against the admitted child. The healthy path returns before
replay lookup, which is where the new dependency identity check lives. The
child can start a transaction while the session retains write authority.
Compare already-admitted ancestors with the identities observed by the
existing scan before returning from healthy admission. The regression can
reuse the replacement fixture with a current child and verify no replay
scanning is needed to retire the session. [Inventory](../gyldan-shared/include/gyldan/shared/unit_catalog.h#L39)
· [Binding](../gyldan-shared/include/gyldan/shared/working_set_mapped.h#L229)
· [Selected-unit identity check](../gyldan-shared/include/gyldan/shared/native_factory.h#L155)
· [Healthy return and replay lookup](../gyldan-shared/include/gyldan/shared/native_open.h#L829)

### R5-003 · Test Python misses final-schema validation at commit

Revise a numeric property to string, write a string, and restore the numeric
definition in the same transaction. Test Python removes the restored schema
edit from the effective effects, checks topology, then publishes the string.
Engine refuses the same transaction before publication. Revalidate surviving
value writes against the final pending view when a schema edit could have
governed them, including a restored edit. Add a shared provider regression
that requires refusal, an unchanged publication and a usable fresh writer.
[Test Python commit](../gyldan-test-py/src/gyldan_testing/storage.py#L470)
· [Topology versus assignment](../gyldan-test-py/src/gyldan_testing/schema.py#L207)
· [Engine preparation](../gyldan-engine/include/gyldan/engine/transaction.h#L526)

### R5-004 · Shared Python attaches an incomplete existing definition

A caller can create a detached `property` with a name and type and omit
`required`. Native `use_property` reads the name and stages the attachment.
Engine defaults the missing field to optional, while PYC-22 requires refusal.
Test Python checks the raw definition and refuses it. Validate the definition
kind and required metadata in the native Python attachment path before staging.
The regression should catch the refusal, commit surrounding valid work and
verify the binding is absent. [PYC-22](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L137)
· [Native attachment](../gyldan-shared-py/native/core_provider.h#L830)
· [Engine metadata default](../gyldan-engine/include/gyldan/engine/schema.h#L167)

### R5-005 · Warm GCI cache preserves old directory spelling

Update a warm case-insensitive worker from `include/Widget/a.h` to
`include/widget/a.h`. Incoming staging verifies the new path. Live verification
opens the old directory through its alias and retains the same directory
identity during stale-file removal. The new file is installed through the
alias and the manifest claims the new spelling, while directory enumeration
and directory-based installation still see `Widget`. Correct the spelling
through an owned recoverable rename or refuse before publishing the manifest.
Compare enumerated paths on cold and warm workers in the regression.
[Live verification](../gyldan-gci/src/gyldan_gci/worker.py#L207)
· [Refresh and publication](../gyldan-gci/src/gyldan_gci/worker.py#L300)

### R5-006 · Published status and workspace overview are stale

The committed Round Four summary reports that all fixes are local and
uncommitted. The current lock pins the published member revisions. The
top-level overview still calls Shared an upcoming implementation and lists
23 members, while the lock holds 27 and Shared has a native entry point.
Update the status text and member list against the published checkout, with
qualification limits recorded alongside implemented capabilities.
[Round Four summary](ROUND4-SUMMARY.md#L3) · [Top-level overview](../README.md#L48)
· [Locked members](../gwz.conf/gwz.lock.yml)

## Round Four disposition

| ID | Result on the reviewed source |
| --- | --- |
| R4-001 | Engine rejects the surviving incompatible value before publication, even when schema changes are reverted. Test Python parity remains open under R5-003. |
| R4-002 | Original root and child loss and both dependency replacement timings route to retirement. R5-001 and R5-002 cover additional admission paths. |
| R4-003 | Definition creation and attachment share one journal batch and pending-state admission. R5-004 affects the separate existing-definition operation. |
| R4-004 | Exclusive staging and live probes reject simultaneous aliases. Interrupted probes have recorded ownership and are cleaned on retry. R5-005 covers a warm rename with one spelling per snapshot. |
| R4-005 | Installation follows successful tests in every selected environment for that preset. |
| R4-006 | Value-limits links the Engine dependency target, including Validator. |
| R4-007 | Channel and Runtime keep the selected category, destination and composed owner through argument evaluation. |
| R4-008 | Shared Python preserves the mandatory built-in name rule when the revision supplies its equivalent. |
| R4-009 | The actual build and cache destinations use effective mount checks. |
| R4-010 | Radix and look-aside batches install one prepared write for each changed field. |
| R4-011 | Look-aside validates writer liveness before exposing a prepared root. |
| R4-012 | The docs separate the CTest timeout from wheel preparation. |

The Shared derived-repair fallback, Files fork policy and opt-in B+ Tree
coverage remain previously recorded follow-ups.

- [Code-axis review and per-repo evidence](ROUND5-ReviewCode.md)
- [State-axis review and per-repo evidence](ROUND5-ReviewState.md)
