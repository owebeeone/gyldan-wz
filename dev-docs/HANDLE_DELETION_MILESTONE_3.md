# Durable child retirement

Target `main` for GyldanDB alpha. This extends [normal recovery](HANDLE_DELETION_MILESTONE_2.md)
through the retirement and drain portions of the [plan](HANDLE_DELETION_IMPLEMENTATION_PLAN.md).
Changes cover Engine, Shared, native tests, documentation and GWZ pins.
Core, Shared Python, Catalog, Journal, Files and Mapped use their existing
contracts. The [design](HANDLE_DELETION_DESIGN.md) continues through purge.

## Safety boundary

Only a writable native Shared session with `Options::enable_handle_retirement`
can initiate retirement. Use disposable catalogs. No supported purge or
completion transition exists yet. The operation keeps the child's storage,
birth coordinates and dependency evidence. Main handle close and journal
conversion remain blocked. There is no Python initiation API or Cowar change.

Main close holds structural authority through writer acquisition and close
publication. Retirement takes structural authority, target admission and
the Main writer in order. A concurrent contender can get busy. After close
wins, retirement sees closed Main. After retirement wins, close sees the
marker. A retry stabilizes Main and returns the recorded operation.

Before writing a new records-5 tag 4, Shared verifies birth and parentage,
checks Main identity and compares publication evidence across the catalog,
including dormant publishers. Pending attempts or incoming dependencies
block retirement conservatively. A commit failure carries an uncertain
operation ID. Writable retry distinguishes a retained marker from rollback.

## Admission and release

Engine checks durable state on new child work, including fixed views and
cached handles. The writer path rechecks after acquisition. Work admitted
earlier retains its leases through transaction outcome or cursor release.
After publication, Shared attempts local eviction outside the short guards.
Native sessions poll every 500 ms when children are open to reconcile
missed notifications, retry busy owners and release idle caches and seals.
The final exclusive access and writer probe returns a point-in-time drain
result. Failed probes leave the operation pending. File removal will need
fresh authority, platform qualification and its own recovery tests.

## Verification on macOS

* Shared public API and native process tests cover close contention, closed
  Main, dormant descendants, held wrappers, fixed views, inherited cursors,
  active writer commit, idle cache release, retry and death after sync
  before notification.
* Structural process tests inject sync failure with and without successful
  tail truncation. Native open, native factory, storage and seal executor
  regression suites also passed.
* Shared Python change, session lifetime and records-4 conversion tests
  passed. A separate cross-process smoke check observed `handle_deleted`
  on an existing Python child, Main-only read-only traversal and upgrade
  refusal with unchanged journals and no destination.

## Follow-up outside this change

The Shared source checker flags existing conditional sections and control
flow in `commit_notification.h`. This prevents a clean whole-member lint
report. Review those platform branches separately under the explicit scope
rule. They did not block the native tests. Windows and Linux qualification,
full client watch coverage and physical reclamation remain open.
