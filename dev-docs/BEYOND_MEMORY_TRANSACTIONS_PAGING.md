# Memory-first scratch and bounded publication history

Target main, next alpha, proposed RC3. No backport. Base edbfb6f.

## Candidate workspace

Set the third field of Shared stream::ScratchLimits, memory, to the desired
resident size. The default is 1 MiB per workspace, capped by the logical
quota. This is an initial engineering default, not a measured optimum or
a public Python setting. Zero selects immediate disk backing. The admission
pool charges this reservation to cache through the last pin. Logical scratch
quota is still reserved on admission. No temporary file is opened on
admission or for any attempt that fits. Durable journal and model writes
are unaffected.

The threshold counts all appended scratch bytes including index pages,
replaced rows and discarded batches. At exact fit nothing spills. The next
append writes the oldest page to an unnamed temporary file and reuses its
memory. Large appends can send older bytes straight to the file. Readers
use the original offsets across file and resident tail. Only one owner
appends. A mutex protects ring reuse, lazy file creation and reads. A
failed spill ends the writer, leaving accepted ranges readable.

## Active Engine

Live, merge and replay publication project resolved rows directly into
existing history blocks. Their inputs are unique final effects, already
resolved upstream. Explicit generic metadata writes keep their validation.
A publication may retain a small copy when the selector estimate fits
4096 bytes. Wide publications leave both selector vectors empty and use
the immutable storage root. Point history walks blocks on demand. Explicit
list APIs still allocate their requested result. Repeated point queries
may rescan blocks. The optional read index preflights each range against
remaining marks and an estimated history allowance (64 MiB default per
layer), restarting on refusal before loading full lists.

## Qualification boundary

The Windows workspace comparison uses 50 batches of 16 updates with
1,000-byte values. Compare memory-first and zero threshold in the same
process. Timing is diagnostic. The invariant is zero scratch opens for the
fitting path. A separate real journal pipeline test denies scratch creation
for small live and recovered workspaces. Exercise exact fit, failed spill,
wrap and crossing reads with an odd threshold as well.

This checkpoint does not bound all transaction memory. Prepared operation
and model effect arrays, publication count, UUID retention, application
results, storage rollover, Python ownership and crash qualification remain
separate concerns. The active v5 writer has not switched to candidate
scratch. No wire change or compatibility change for stored data.
