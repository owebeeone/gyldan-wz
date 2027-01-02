# Paging production replay directories

Target main, next alpha, proposed RC3. No backport. Review draft.

The user requested production integration of memory-first paging. A pinned
encoding 5 journal already keeps its payload on disk. The old replay plan
also retained a location vector, a slot set, a creation map, and write and
ordered effect vectors. Those structures grew with the number and size of
different writes. Replace those specific structures in writable NativeOpen
rebuild, repair, validation and catch-up when the source supports file
pins and the folder supports private temporary files. No journal format
or decoder change. Existing read-only and standalone nonpaging callers
keep their existing contracts.

## Ownership and ordering

Journal exposes windowed reads at a previously validated record location
from a pinned immutable range. Diagnostic ordinal lookup still checks the
optional checksum. Engine reads decisions under RecordedUnit validation,
rejects any operation after an effective write on the same slot and delegates
storage to a private effect directory. Distinguish store and property keys
with separate prefixes and encode keys with the existing model key codec.
An effective creation is addressed by UUID, a write by big-endian ordinal.
Visit creations in commit order and writes in operation order. Each visit
starts with its own read window and cursor. An I/O failure during apply
still aborts the candidate. A retry starts from the same captured source.

Shared supplies one directory per retained plan using the session threshold
and existing paged scratch index. The file opens on first overflow and
is private until the plan dies. No reader mutates the directory after
validation. Scratch may fail due to available storage. No scratch is needed
for a lifecycle-only plan. Read-only opens must never create a file.

## Evidence and outstanding work

Windows Release Journal memory/disk location and diagnostic cases plus
source rules passed. Engine replay and source rules passed. Shared native
replay and source rules passed with forced spill, memory-only, dropped
writes, creation ranks, repeat application and I/O retry. The rebuilt Python
extension passed the 11 option/rebuild cases plus bytes history, committed
migration and mixed parent rebuilds. NativeOpen, native replay plan and
engine recovery qualification are pending at draft time. The seeded
checkpoint fixture forces spill under a file observer and fences pre-cut
journal reads. Record results in the verdict.

Scope is per-plan paging. The 64 MiB default is independent for each plan.
The active v5 decoder still holds one commit and checks creation membership.
The model receiver still collects deltas, the storage writer retains its
retry log, and live staging, structural deletion analysis and aggregate
process admission remain separate work. No format promotion, no claim of
whole-process limits, and no full-suite run until integration.
