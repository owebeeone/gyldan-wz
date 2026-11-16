# Deferred storage features

Status: deferred beyond the first build. This document preserves the design
constraints for future work; it does not add implementation prerequisites.

## Model UUID interning

See [UUID interning and object identity](UUID_INTERNING_FUTURE.md). Future work
can map canonical UUID keys to their model objects without duplicating UUID
bytes in each object's payload, while preserving explicit UUID recovery,
transactions and retained-snapshot lifetimes. This is not a first-build task.

## First-build behavior

Each handle's segment space uses its configured fixed segment capacity.
An allocation above its advertised usable object limit is refused before the
allocation mark changes or a segment is created. The limit accounts for
headers, allocation metadata and supported alignment. The numeric segment
default and any additional smaller object cap remain governed by their owning
requirements; no one-gigabyte or one-tenth constant is selected here.

Transactions may contain many individually supported allocations and span many
segments. Ordinary rollback restores allocation marks, retains files and later
reuses them. Creating and mapping files leaves unused body pages untouched.
Actual allocated ranges and required padding are initialized when used.

Sealed files retain their original physical length. Publication-time sealing,
exact used-content extents, CRC-32C, body sync, seal write, seal sync and the
filesystem read-only guard remain required. Required first-use verification
also remains. No tail-trim task, cross-process mapping-exclusion mechanism or
shortened-segment admission path is required for the first build.

## Automatic larger segments for oversized objects

Deferred: making a larger segment because a single object cannot fit in the
configured segment. The first build raises the existing named allocation-size
error instead. This deferral does not impose a total transaction-size limit.

Future design work must define the supported object limit, whole-segment size
rounding, provider bounds and error behavior. It must also reconcile retained
files with deterministic allocation: an aborted transaction can leave a segment
whose capacity differs from what a later allocation would choose. Ordinary
abort retains files, so deleting or recreating them is not an assumed solution.
Replay must preserve allocation coordinates and canonical bytes. Larger
segments must not weaken checked/unchecked error propagation or publication
and retained-reader guarantees.

## Sealed unused-tail truncation

Deferred: shrinking the unused tail of a sealed segment. This is a space-saving
feature and not part of first-build seal completion. The first build accepts
only the full physical length declared by the segment header. A short file
remains damage even if its seal record is otherwise well formed.

The future proposal is limited to sealing. It would freeze each segment's
exclusive retained used end, including required metadata, padding and all
published historical allocations. Rewound or abandoned speculative bytes do
not extend that boundary; byte-value scans and the final frontier alone cannot
reconstruct it. The allocator's exact extent handoff and deterministic replay
can provide the necessary facts without prescribing a new descriptor format.

Original creation capacity, sealed content extent and current physical EOF
would be distinct. With a valid durable seal already present, the proposed final
EOF is the used end rounded up to the files provider's mapping-length unit,
preserving every header and retained byte. Object offsets, logical identity,
capacity, seal generation and checksum would remain unchanged. There would be
no ordinary abort/rewind shrink, live mapping resize, body compaction or later
regrowth for allocation.

Before any truncate, a future protocol must prove that every process has
released every mapping and native mapping object for that physical file, and
exclude new mappings until truncation, metadata sync and guard handling finish.
Private unadmitted mappings and retained fixed/stale snapshots count. Writer,
writable-open and seal-job locks alone do not exclude lock-free readers.
Closing one local session is insufficient. No reader lock, new lease hierarchy,
forced reader drain or commit delay is authorized by this proposal. The
cross-process exclusion mechanism remains unresolved future work.

The existing unmapped file truncate and sync operations are the starting route.
Any needed filesystem-guard adjustment would be narrowly limited to that same
authorized tail operation, with restoration attempted on every outcome and
failures reported. Permission status would never prove integrity. Truncation
must never reset a failed-sync object or disguise damaged used contents.

A future format/admission policy must distinguish healthy original-length and
exactly rounded shorter files, reject lengths below sealed data or unexpected
intermediate lengths, and refuse shortened files without a valid seal. Remapping
must refresh physical EOF and safe body bounds rather than reuse cached creation
capacity. Copy, repair and replay must compare canonical retained content.

Verification would include partial failures/crashes around truncate, sync and
permission restoration; mapping races in other processes; pinned readers;
idempotent retries; remap bounds; and real macOS, Linux and Windows fixtures.
None of these future tests is a first-build completion gate.
