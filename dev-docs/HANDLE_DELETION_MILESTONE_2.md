# Main lifecycle recovery and journal upgrade

Target `main` for GyldanDB alpha. This integrates the
[first milestone](HANDLE_DELETION_MILESTONE_1.md) into normal native catalog
open and implements the non-destructive part of the
[plan](HANDLE_DELETION_IMPLEMENTATION_PLAN.md). Changes cover Core, Shared,
Engine, Shared Python, tests, documentation and GWZ pins. Journal, Catalog,
Files and Mapped provide existing primitives. No new removal authority,
public retirement command, platform purge, Cowar or viewer behavior is enabled.

## Journal contract

All newly created journals use framing 1 and records 5. Core model documents
retain their records-4 encoding. Main reserves transactions with no records
for controls. Their commit bodies have a one-byte tag followed by two
16-byte UUIDs. Tags 1, 2 and 3 encode registration, committed resolution and
aborted resolution. The UUIDs identify publisher and attempt. The remaining
bytes are the exact Child or Merge record. Tag 4 takes the retired child
and operation UUIDs and has no trailing bytes. It is a permanent admission
fence. Only test fixtures initiate retirement.

Normal open inspects Main before model admission. On writable takeover,
the provider selects each pending publisher from the catalog, including
dormant units, and resolves under the structural, admission and writer
locks. An occupied publisher can require retry. A live publication tries
the same resolution when its registration leaves scope after writer release.
If settlement fails, the durable intent remains discoverable on reopen.
A readable flag denies access even before recovery has stabilized the tail.
When damaged framing prevents discovery, a trusted read-only Main snapshot
can still be used but child admission fails closed.

Controls advance the physical journal cursor without creating a model
publication. Replay checks structural evidence, including seeded adoption.
Structural admission checks Main again under reservation. A positive flag
is permanent. Child admission and enumeration consult Main again on a miss.
The separate Main scan reads journal frames from the beginning even on a
sealed restart. The bounded restart test distinguishes those reads from
model replay and slot repair, which must still respect the sealed cut.

## Conversion and verification

Use the [standalone upgrade command](../gyldan-shared-py/docs/cli-reference.md)
with a closed source and a new destination. Normal open directs records 1
through 4 to the converter. It reconstructs Main evidence for the adopted
histories before making the new catalog visible. Records 5 copies require
resolved publications and no unfinished retirement. No physical purge
inventory is supported by this milestone.

Run Shared CTest targets `shared.native_open`, `shared.native_process`,
`shared.native_factory`, `shared.structural_process` and `shared.public_api`.
Run the [upgrade suite](../gyldan-shared-py/tests/test_journal_upgrade.py)
against the rebuilt native extension and converter together. The
[records-4 fixture](../gyldan-shared-py/tests/fixtures/journal-v4/README.md)
was produced with the prior native writer. Process exit tests cover abrupt
termination, not hardware power failure.

## Remaining gates

- Main scans currently scale with journal size. Measure large histories
  before rollout and add a validated control frontier if needed. Full
  scans can increase latency even when the model is current.
- Retirement is fixture-only. Serialization with Main close, full cached
  handle and watch fencing, active drain notification, release of obsolete
  dependency evidence, purge inventories and completion remain separate
  gates. Keep the original catalog intact if a retirement is present.
- The upgrade path for completed tombstones and qualified restores depends
  on those later records. No current operation can issue them.
- The [existing source-check findings](HANDLE_DELETION_MILESTONE_1.md#findings-outside-this-change)
  remain separate from lifecycle integration.
- The Shared Python native bridge also contains existing platform branches
  in `native/module.cpp` near lines 28 and 1403–1435. A direct lexical check
  found the same diagnostics before and after this change. The normal checker
  scans include and tests directories. Consider separating platform code
  and adding native sources to that check in a follow-up. This does not block
  catalog recovery.

## macOS development checks

All 64 Core cases and 33 Python journal upgrade cases passed. The latter
include four previous encodings, a current-format copy with nested births,
and a new structural write after journal-only reconstruction. Native
process tests cover Main and overlay births stopped before journal commit
and after confirmed durability. A separate integration check killed the
overlay publisher after commit, verified conversion refusal with identical
source journal hashes and no destination, opened the source writable,
then converted and cold-opened all three handles. These tests used local
macOS builds. Other platforms and the full release matrix remain unqualified.
