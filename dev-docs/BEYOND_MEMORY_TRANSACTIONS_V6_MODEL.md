# Ordinary v6 transactions on a captured model

Target main, next alpha, proposed RC3. No backport. Review draft.

The requested milestone joins three tracks after aligning durability with
the native commit hook. Keep v5 optimization stopped. Use the approved
[implementation plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md)
and [interfaces](BEYOND_MEMORY_TRANSACTIONS_INTERFACES.md) with the
following refinement. Review Engine and Shared against workspace 7617757.
Other members are reference only.

## Durability and session

The private writer completes fallible storage preparation before invoking
the synchronous journal hook once. The hook records the journal result.
Refusal or uncertainty unwinds storage publication. The owner keeps the
publication and its result to distinguish failure before the hook, a
confirmed terminal followed by storage failure, and failure after
visibility. Successful storage publication precedes no-fail installation.
Recovery uses an already synchronized input and writes no new terminal.

WriteSession admits scratch before staging the opening and captures the
position and preceding attempt after journal preparation. A recovered
terminal can advance that position even when the prior slot write failed.
The session owner holds exclusive unit authority, supplies an up-to-date
base, abandons poisoned work and reconciles uncertain outcomes before reuse.
An ordinary no-op requires rollback without advancing the change number.

## Track A. Live changes

Use the admitted workspace for pending point reads, speculative calls,
creation lookup and final classification. Keep captured roots immutable.
Handle data creations, scalar assignments and removals and ordinary store
writes on a fixed schema. Preserve equal local rewrites when another effect
wins. Give physical application the same deterministic order for live and
replay, including creation rank. Reject operations requiring other planners.

## Track B. Physical preparation

Use the existing checkpoint and a private shadow of its active tail to
measure the repeatable projection including finalization. Prepare segment
capacity under the writer lease, apply once on the real writer and compare
layout before durability. Avoid the per-operation retry log, intern memo
and rollover prefix retries on this path. Keep ordinary small workloads
in memory for scratch under the configured allowance.

## Track C. Publication and recovery

Validate the ordinary change against the captured base. Project effects,
history, frontier and publication anchor directly into the writer. Check
the physical scan at a fixed end before the sync barrier. Recover one
change at a time into private storage with the same receiver and release
workspaces between changes. Discard the private result if any step fails.
Only the completed rebuild may be made available to readers.

## Scope and evidence

Use focused native tests for each track. Include failure before and after
the durability hook, uncertain checkpoint writes, repeat IDs, skipped
rollback, incremental resume and a mixed live transaction recovered into
an independently seeded mapped unit. Record actual results in the verdict.

This is an internal path for ordinary changes on a bootstrapped unit.
Public format selection stays unchanged. Catalog scheduling, bootstrap,
lifecycle, keyed collections, schema edits, merges, migration receipts,
notifications, Python ownership, conversion cutover and resource qualification
remain release gates. Scratch thresholds apply per workspace. Per-segment
metadata, mappings and retained views still need accounting and bounds.
Neither this milestone nor the generic journal test establishes a process
memory ceiling or qualifies larger-than-RAM public database transactions.
