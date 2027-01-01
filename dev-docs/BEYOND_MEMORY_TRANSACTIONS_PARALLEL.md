# Streamed transaction providers and assembly checkpoint

Target main, next alpha, proposed RC3. No backport. Base 9357977.
Review all three tracks and their seams against the frozen interfaces.
This is a candidate path. No change to normal open, commit or upgrade selection.

## Writer and scratch

Shared stream_workspace, stream_index, stream_scratch and stream_budget provide
exclusive speculative batches, snapshots and independent cursors. Engine
stream_writer stages prevalidated operations and freezes ordinary Begin changes
without map activation. The caller binds the current exclusive snapshot,
validates schema and base semantics and classifies final writes. Equal local
rewrites alone do not justify committing. After partial staging the caller
must abandon the poisoned attempt.

The process pool accounts configured reservations. Size the worker and cursor
decode allowance for decoder expansion and one expanded metadata page per
concurrent reader. This does not establish a hard process memory bound.
Logical volume reservations last through pin retirement. Spare physical disk
and append space for discarded batches are still required.

## Journal and conversion

Core transaction_stream_codec packs decisions and ranks and emits activation
groups incrementally. transaction_stream_legacy adapts a validated resident
encoding-5 unit. Old input decoding still needs streaming and shipped-format
conversion fixtures before any switch. Physical framing in the test uses a
disposable journal only. There is no new catalog encoding discriminator yet.

## Recovery and publication

Shared stream_pipeline consumes a physical committed range, checks identity
and page completeness and pins the scratch capture. Engine stream_recovery
validates in a separate empty workspace with a caller-bound base validator.
Shared commit_change accepts a prepared publication for the same attempt.
The caller retains it to reconcile storage exceptions after durable commit.
Unknown outcomes require reconciliation before further work.

Windows Release focused tests passed for workspace, Core stream codec,
Engine stream recovery and Shared stream pipeline. The latter stages two
calls around an aborted speculative call, compares 260 distinct effects
including one overwrite, closes writer scratch, reopens the journal, then
repeats the comparison after recovery. Refused and unknown results are
injected before terminal emission. The test receiver checks ordering and
visibility. It does not implement mapped model storage.

## Outstanding qualification

Integrate the providers into catalog sessions, model reads and publication,
Python ownership, lifecycle and merge writers and the upgrade tool. Measure
worker sizing, disk growth and pinned reads. Qualify actual crash recovery,
disk failure, history and first reads under enforced memory budgets before
claiming larger-than-RAM support. The test adapter is not a production
implementation of journal failure classification.
