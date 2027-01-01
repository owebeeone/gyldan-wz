# Parallel implementation interfaces

Target main, next alpha (proposed RC3), no backport. Base e990b1a.
This checkpoint defines internal C++ contracts and test doubles only.
No wire version is assigned. No runtime entry point, build default,
journal encoding, recovery authority or release policy changes.

The [approved design](BEYOND_MEMORY_TRANSACTIONS_DESIGN.md) and
[implementation plan](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md)
govern semantics. The two shared headers are
[Core transaction streams](../gyldan-core/include/gyldan/core/transaction_stream.h)
and [Engine transaction workspace](../gyldan-engine/include/gyldan/engine/transaction_workspace.h).
Use the existing providers until integration. Coordinate any shared header
change across the affected tracks first.

## Independent work after the pause

| Track | Owns | Can substitute during focused testing |
| --- | --- | --- |
| Writer and scratch | Shared admission, storage generations and indexes. Engine pending state, preflight and LiveResolver. | Journal attempt recording one call at a time and a consuming receiver |
| Journal and conversion | Core codec and validation, Journal framing adapter, Shared Journal and Attempt, separate upgrade tool | Generated Change and opaque marks, captured input, temporary destination |
| Recovery and publication | Engine ReplayResolver, Shared scheduler, Receiver, mapped publication, history, Python retention | Captured changes and a test workspace, failed and uncertain provider outcomes |

Put new providers in track-owned files. The integration owner connects
factories, controller and build registration once the three sides agree.
The journal adapter lives above Engine and Journal. Core and physical
Journal do not depend on Engine. Conversion reads a legacy source and
feeds the same destination attempt protocol. Keep all shipped upgrade
paths and normal older-format refusal when selecting the new format.

## Stream boundary

A sequence opens independent readers over a frozen source. Cursor results
own one bounded item. A cursor pins backing, authority as required and
budget charges independently of the sequence object. Sequence references
are borrowed only while their owner lives. Pass input spans synchronously.
Empty is clean EOF. Failure throws and abandons that cursor. Never treat
an I/O, quota, decode or partial-tail failure as successful exhaustion.
Existing source preparation, tail classification, synchronization and
repair stay with the controller outside this committed-range interface.

A capture covers (after, through] on one pinned journal. Marks bind source
incarnation, position and prior identity. A reused UUID cannot select a
different range. Model content always contains a non-null change. A
structural control carries its own identity and bounded bytes and uses
the existing separate structural authority. Neither controls nor metadata
advance operation numbers. Capture does not authorize publication.

For each change the opening is separate. Operations start at one. Emit
one decision for each operation in that order, then one-based authoritative
creation ranks, then activation headers, each immediately followed by its
counted sources and entries. Use checked totals and exact coverage. The
codec groups these items into bounded physical ranges, validates framing,
counts and phase boundaries, and emits a single terminal commit. No full
metadata array is required. A lifecycle opening has no operations or
metadata and no change number. A live no-op returns an empty resolution
and rolls back. Record, value, ancestry and descriptor bounds still apply.

## State and failure boundaries

1. Bind admission to the process pool, scratch volume and worker type.
   Reserve before mutation. Charge every resident item and pin, including
   cursors and retained roots. Scratch is disposable. The journal alone
   remains sufficient to rebuild.
2. A workspace holds one accepted root. A batch reads its own puts,
   erases and appends. Missing differs from an empty value. Erase removes
   a private key. A model tombstone is an explicit value. Scan freezes
   the matching prefix in unsigned byte order at cursor creation.
   Keys and cells fit the admitted page budget through fragmentation or
   bounded descriptors. Table encodings are private to each resolver.
   No cross-track consumer may depend on another resolver's private cells.
   Use typed streams for exchange. The shared provider owns byte ordering,
   point lookup, prefix traversal and generation lifetime.
3. Append consecutive operations after the accepted prefix. Seal once
   with the new revision and total operation count. Count every ordinary
   operation toward logical revision, including superseded writes. A
   migration materialization advances only physical operation count.
   Three materialization operations followed by two ordinary operations
   leave logical revision two and physical count five. The returned range
   contains only this call. No more writes after seal. Stage synchronously,
   then install once without failure. Destruction otherwise discards the
   speculative root. A clean pre-emission refusal preserves the accepted
   prefix. A partial emission poisons the attempt and requires abandonment.
   Stage reports the existing staging JournalError for journal failures.
   Consult poisoned() after any stage exception, including cursor failures.
   An unconfirmed terminal result is never a staging retry.
   Within make_durable, a metadata append I/O failure proven unable
   to commit throws staging JournalError with refused/io and poisons
   the attempt. Apply CORE-149 to the entire transaction, including
   the existing end-call notification rules. Terminal commit I/O and
   unknown outcomes return JournalResult and trigger CORE-143 stale
   retained reads, release of writer authority and no mutation. Never
   claim definite staging failure without proof of noncommit.
4. Freeze the accepted snapshot after receipts and final validation.
   Live resolution preserves existing equal-rewrite and placement rules.
   Replay validates the complete capture against recorded decisions,
   dependencies and the bound base model. It produces creations by rank
   and effective writes by original ordinal. Returned resolutions own
   their pins. The receiver uses opening, effects and metadata for
   publication. Resolver-private snapshot cells are not an exchange format.
5. Prepare a private publication and reserve installation state. Keep
   resolution and base alive through publication. Live calls make_durable
   once. Only confirmed durability or a fully validated and synchronized
   recovery input permits storage publication. Refusal discards private
   work. Unknown durability ends the attempt and requires reconciliation,
   never rollback or automatic retry. A throwing publication may already
   be visible. Preserve the existing published-failure classification,
   block stale reads and reconcile. Destruction only releases private
   resources. Successful publication precedes exactly one no-fail install.
   No irreversible operation belongs in a cursor destructor.

## Focused gate

Build only `gyldan_engine_transaction_interfaces_test` and run only
`engine.transaction_interfaces`. The fixture checks independent cursors,
generation lifetime, opaque marks, separate controls, original ordinal
after a dropped operation, revision versus operation count, and the
controller fixture's publication ordering. Compile-time assertions cover
no-fail handoff signatures. These checks demonstrate interface composition.
They do not test real storage, codecs, crash behavior or memory bounds.

Each track owns its focused behavior tests. Review once per completed
track. Run the complete suite and larger-than-RAM crash qualification
after integration. Stop here until the interface checkpoint is accepted.
