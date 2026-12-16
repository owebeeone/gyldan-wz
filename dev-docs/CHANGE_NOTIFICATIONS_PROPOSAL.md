# Committed change notifications for Python

Proposed target branch `main`, current GyldanDB alpha. A change handle wakes a
consumer when the committed view of a selected database handle advances, so the
consumer can rerun a query and act on the result. Each part of an application
opens its own change handles, reads them independently, and closes them
individually. A periodic check guarantees that a publication is observed.
Filesystem notifications reduce the time between checks.

## Change handles

`Catalog.open_changes(database_id, *, handle_uuid=None, include_initial=False)`
in `gyldan_shared` returns a `ChangeHandle`. The caller selects the durable
database UUID and can supply a handle UUID from that database. The default is
its `main` handle. Opening resolves the target, binds to both UUIDs, and
captures the baseline before returning, so a commit that lands after
`open_changes()` returns is reported. With `include_initial=True`, the first
read returns the current committed view. Otherwise, that view serves as the
baseline for the first change.

```python
@dataclass(frozen=True)
class Change:
    database_id: str
    handle_uuid: str        # version.layers[0].handle_uuid
    version: Version        # complete gyldan_core.Version
    initial: bool           # True only for the include_initial item


class ChangeHandle:
    database_id: str
    handle_uuid: str

    async def read(self, timeout: float | None = None) -> Change | None: ...
    def read_sync(self, timeout: float | None = None) -> Change | None: ...
    def poll(self) -> Change | None: ...
    def open_reader(self) -> CoreHandle: ...
    def close(self) -> None: ...
    @property
    def closed(self) -> bool: ...

    # Conveniences: `with` / `async with` close on exit; `for` / `async for`
    # call read_sync() / read() until the handle is closed.
```

Each handle keeps its own delivered position. `read()` and `read_sync()`
return the newest committed view whose version differs from the last one that
handle delivered, or from its baseline. They return `None` when `timeout`
expires first. `poll()` performs the same check without waiting. Handles on
the same target do not consume each other's changes, and a slow handle does not
delay another one.

### Version scope

The version includes every layer visible to a query. A parent commit can
advance an overlay even when the overlay's own change number stays the same.
A copy-on-write handle uses its pinned parent state. Compare the complete
version for equality. Local change numbers order transactions only within the
same handle. An unrelated database or sibling, a rollback, or a no-op that
preserves the version leaves the handle quiet. The scope is numbered changes to
the selected query view. Child discovery and handle lifecycle operations can
publish without advancing that version. [Engine live view and history](../gyldan-engine/include/gyldan/engine/database.h) · [Python Version](../gyldan-core-py/src/gyldan_core/values.py)

### Delivery

A handle reports the latest state when it is read. A burst, including commits
that arrive while a consumer is busy, may produce one update for the newest
observed view. A result that appears and disappears between reads can be
missed. If an action must run for every committed occurrence or survive a
listener restart, record the work durably in the same transaction and use a
change handle to wake a consumer of those pending records. Use a durable work
ID to make retried external actions idempotent.

### Reading, cancellation, and closing

- A handle accepts one pending read at a time. A second concurrent read raises
  `NotAcceptable("change_handle_busy")`. Use a separate handle for each
  consumer.
- Cancelling a pending `read()`, directly or through `asyncio.timeout`,
  `wait_for`, or a `TaskGroup`, abandons only that read. The handle stays open
  and its position is unchanged, so the next read reports any newer view
  immediately.
- `close()` is idempotent and callable from any thread. It affects only that
  handle. A pending read on it raises `NotThere("change_handle_closed")`, and
  iteration ends.
- Handles can be read from different threads and event loops. Each read is
  delivered to the thread or loop that is waiting on it.
- Rebuild, replacement, and other database refusals surface through the
  existing typed errors on the handles for that database, which then close.
  Handles on other databases continue. A caller can open a fresh handle with
  `include_initial=True` once the database is ready.
- A handle is process-bound. Use after fork is rejected before touching
  inherited locks. [Gyldan process policy](../gyldan-docs/docs/operations/platforms.md)

### Querying a delivered version

`open_reader()` returns a new read-only handle for the same database and handle
UUID, verified against the change handle's identities. The caller owns it and
closes it. It remains valid after the change handle closes. `at(change.version)`
on that reader resolves against the latest published state, so it succeeds for
any delivered version that is still in history and raises
`NotThere("version")` otherwise. It pins the exact view even if another
transaction commits before the query starts. [Historical views](../gyldan-docs/docs/concepts/versions.md)

## Filesystem monitor

Create a new member repository, `gyldan-fsmon`, with `gwz repo create`. It
provides a move-only `gyldan::fsmon::DirectoryWatch` with one backend per
platform and depends on `gyldan-files` for `FolderPath`, directory identity
and the Files error types. Change notification is not durable I/O, so it stays
out of Files, whose requirements and fault-injection qualification cover
durability. Fsmon becomes the second member that may contain native OS calls
and platform selection. Update the rule stated in the Mapped README, which
names Files as the only such member. Shared links `gyldan::fsmon` for the change
monitor. [Mapped platform rule](../gyldan-mapped/README.md)

`open(FolderPath)` returns an armed watch. One consumer calls
`wait_until(steady_clock::time_point)`, which returns `activity`, `rescan`,
`watch_lost`, `timeout`, or `stopped`. `rescan` reports that the watched directory
is still usable and the event history is incomplete. `watch_lost` reports that
the monitor needs to be rearmed against a verified directory. A concurrent,
idempotent `request_stop()` wakes a blocked wait. Teardown drains pending I/O or
callbacks before freeing the resources they reference. Other failures carry
the native error through the Files error types.

| Platform | Backend |
| --- | --- |
| Windows | Overlapped `ReadDirectoryChangesW` on a dedicated directory handle. Request file-name, size and last-write changes. Treat an overflow, including a zero-byte completion or `ERROR_NOTIFY_ENUM_DIR`, as `rescan`. Use `CancelIoEx` and drain completion before releasing the buffer and `OVERLAPPED`. [Directory changes](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-readdirectorychangesw) · [Cancellation](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelioex) |
| Linux | `inotify` with `IN_MODIFY` for writes through long-lived handles and create, delete and move events for directory entries. `IN_Q_OVERFLOW` requests `rescan`. `IN_DELETE_SELF`, `IN_MOVE_SELF`, `IN_IGNORED` and unmount report `watch_lost`. Wait on the inotify descriptor and a stop descriptor. [inotify](https://man7.org/linux/man-pages/man7/inotify.7.html) |
| macOS | FSEvents with `WatchRoot` and a serial dispatch queue. A coalesced or dropped batch prompts `rescan`. A changed root reports `watch_lost`. Keep callback state alive through stream teardown. [FSEvents](https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/FSEvents_ProgGuide/UsingtheFSEventsFramework/UsingtheFSEventsFramework.html) · [Dispatch queue](https://developer.apple.com/documentation/coreservices/1444164-fseventstreamsetdispatchqueue) |

Network and user-space filesystems, such as NFS, SMB and FUSE mounts, may not
deliver notifications for writes from other hosts. They run on the periodic
check alone.

**Implementation status (2026-11-22).** `gyldan-fsmon` exists in the
`lens-conformance` lane and passes its tests on Windows, Linux (WSL) and macOS.
Measured behaviour that affects this design:

| Platform | Unsynced write through a long-lived handle | Synced append |
| --- | --- | --- |
| Linux | Reported at once | Reported at once |
| Windows | Not reported until the handle closes | Reported at once |
| macOS | Reported only when the handle closes | Reported only when the handle closes |

Journal appends are synced, so Linux and Windows wake promptly. On macOS,
FSEvents alone leaves a continuously open journal dependent on the timer.
Windows does not report a rename or replacement of the watched directory
itself; the backend checks the path's identity at least every 500 ms while
waiting. `gyldan-files` has no folder-identity call and no watch fault value,
so `gyldan-fsmon` currently fills both gaps itself; a small `gyldan-files`
addition would remove those workarounds.

**macOS commit notifications (main, next alpha).** After the native Shared
writer publishes the mapped state, it posts a Darwin notification keyed by
the handle UUID. Rollback bypasses this step. A failed post cannot undo a
commit. One subscription per notified Shared Python monitor sets the same
event used for local wakeups and shutdown. It arms before the first version
read, wakes the existing worker without entering Python from dispatch, and
is cancelled when the last reader detaches. A queued callback retains only
the native signal state. A forked child must exec before using the channel.

Darwin notification names are system-wide. The channel carries no payload.
Any matching hint, including one from another copy of a catalog, only
requests a version check. Coalesced posts can yield a single delivery of the
latest state. Older writers, failed registrations and lost notifications
remain covered by the periodic check. Directory hints remain independent.
The macOS live selection test disables directory monitoring and checks two
commits while another process keeps its writer open.

For lenses, a watch is a change handle plus a stored last-delivered version;
see [Lens query design](LENS_QUERY_DESIGN.md#waking-a-consumer).

**Timer stage implemented in Python (2026-11-22).** `gyldan_core.changes`
provides `ChangeMonitor` and `ChangeHandle` with the semantics above, and
`gyldan_shared.Catalog.open_changes` serves them from one read-only observation
session per catalog, database and handle in the process. This differs from the
design above. A Python worker checks the live version on wakeup or timeout.
A live native session sees another session's commits. Coverage includes
`gyldan-test-py/tests/test_change_handles.py` and
`gyldan-shared-py/tests/test_changes.py`.

Shared watches the `.gyldan` directory. Journal writes usually provide the
wakeup. Directory scope also covers newly created or replaced files and avoids
binding to a single journal inode. Fsmon reports activity without interpreting
names, journal contents, or database IDs. A catalog directory can contain
multiple databases. Shared filters activity by reconciling each watched view.
[Storage location](../gyldan-shared/include/gyldan/shared/location.h) · [Journal layout](../gyldan-journal/dev-docs/API.md)

## Shared change monitor

A process keeps one change monitor per catalog directory. Open change handles
hold a reference to it. The monitor owns the `DirectoryWatch`, one monitor
thread, and one independent, read-only observation session per watched
database. The observation session is separate from application sessions,
because a writer's active endpoint can report its transaction's starting view
and writable open can perform recovery. Native code never waits on behalf of an
individual read.

Journal data and its end slot become durable before the mapped publication is
visible to readers. A writer can stop in that interval, leaving a record that a
later writable recovery will publish. The mapped head can advance without
another notification from the filesystem. The monitor uses Shared's normal
live read to observe publication. [Engine commit](../gyldan-engine/include/gyldan/engine/database.h) · [Native reader](../gyldan-shared/include/gyldan/shared/native_store.h) · [Shared recovery](../gyldan-shared/dev-docs/REQUIREMENTS.md) · [Linux mapping notification limits](https://man7.org/linux/man-pages/man7/inotify.7.html)

1. The first handle for a directory creates the monitor and arms directory
   notifications before any baseline is captured. Each `open_changes()` opens
   or reuses the observation session for its database, verifies the database
   and handle identities, and reads the live handle's complete committed
   version. Publications already visible in that capture belong to the new
   handle's baseline. Filesystem activity stays pending across capture.
2. The monitor thread waits for activity or a monotonic deadline. A native
   wait holds neither a session mutex nor writer authority. Coalesce wakeups
   within a short window under filesystem churn. Keep a periodic check
   deadline that new activity cannot postpone. Start with a one-second
   periodic check and measure its cost and the notification latency on
   supported filesystems.
3. On each wakeup, the monitor reads the live version of each watched target
   once. It completes the pending read of every handle whose position differs
   and records the newest version for handles without a pending read. A
   `read()`, `read_sync()` or `poll()` also checks the current live version
   before waiting, so a read never waits for the next monitor cycle to see a
   publication that is already visible.
4. On overflow, reconcile through the normal read path. On backend loss,
   verify directory identity and try to rearm. Periodically check the path's
   directory identity as well, since the Windows API reports changes within
   the directory. A temporarily unavailable or unsupported notification
   backend can use the same timer while Shared can still read the verified
   target. A refusal for one database closes only that database's handles.
5. When the last handle for a directory closes, the monitor calls
   `request_stop()`, joins its thread, and then releases the watch and
   observation sessions. A later `open_changes()` creates a fresh monitor.

## Python execution

The monitor thread runs without the GIL while it waits and while it reads live
versions, and restores the GIL only to hand results to waiting readers. The
Shared Python extension already releases the GIL for native model operations
in the same way. [Current native bridge](../gyldan-shared-py/native/model_bridge.h) · [CPython thread state](https://docs.python.org/3/c-api/threads.html#detaching-the-thread-state-from-extension-code)

A pending `read()` is a future on the caller's event loop, completed with
`loop.call_soon_threadsafe`. A pending `read_sync()` waits on a condition
variable. Because no native call belongs to an individual read, cancelling a
read only drops its future, and no worker needs to be drained. No read occupies
a thread in asyncio's default pool. This works with the Windows default event
loop, where `add_reader()` is unavailable. [asyncio on Windows](https://docs.python.org/3/library/asyncio-platforms.html#windows)

## Example

Two parts of an application watch different handles and are closed
independently.

```python
import asyncio
from contextlib import closing

from gyldan import ObjectHandle, instance_id, query


def pending_jobs(reader, version):
    view = ObjectHandle(reader.at(version))
    jobs = query(view.get_class("Job"))
    return [(instance_id(job), job.title)
            for job in jobs.where(jobs.status == "pending")]


async def job_worker(changes, dispatch_pending):
    with closing(changes.open_reader()) as reader:
        async for change in changes:
            rows = await asyncio.to_thread(pending_jobs, reader, change.version)
            await dispatch_pending(rows)


async def audit_logger(changes, log):
    async for change in changes:
        log.info("audit view now %s", change.version)


async def run(catalog, database_id, audit_overlay, dispatch_pending, log):
    jobs = catalog.open_changes(database_id, include_initial=True)
    audit = catalog.open_changes(database_id, handle_uuid=audit_overlay)
    async with asyncio.TaskGroup() as tasks:
        tasks.create_task(job_worker(jobs, dispatch_pending))
        tasks.create_task(audit_logger(audit, log))
        ...
        audit.close()   # stops the audit logger; the job worker continues
```

A timeout does not end a handle:

```python
while True:
    change = await jobs.read(timeout=5)
    if change is None:
        do_housekeeping()
        continue
    ...
```

A synchronous application uses the same handle from a background thread and
calls `close()` from any thread to stop it:

```python
def listener(catalog, database_id, work_queue):
    with catalog.open_changes(database_id, include_initial=True) as changes:
        with closing(changes.open_reader()) as reader:
            for change in changes:
                work_queue.put(pending_jobs(reader, change.version))
```

## Using Gyldan from asyncio

`ChangeHandle` is the only asynchronous API. Waiting for another process to
commit is open-ended, while queries, reads and commits work on local mapped
storage and return promptly. A writer that cannot obtain authority fails with
`WriterBusy` immediately and does not wait. The query and transaction API stays
synchronous for scripts, the CLI, tests and synchronous applications, and
asyncio code calls it through `asyncio.to_thread`, which runs in parallel with
the event loop because native operations release the GIL. [Writer authority](../gyldan-shared/include/gyldan/shared/authority.h) · [asyncio worker calls](https://docs.python.org/3/library/asyncio-task.html#asyncio.to_thread)

- Run large queries and commits through `asyncio.to_thread`. A commit includes
  a durable flush, which can take milliseconds on slower storage.
- Give each concurrent task its own reader. Calls on one session are
  serialized by the session mutex, so tasks sharing a reader take turns.
  [Session lock](../gyldan-shared-py/native/module.cpp)
- Build generated classes and queries inside the worker call and materialize
  plain values before returning to the event loop.
- Begin, mutate and commit a transaction inside one worker call. Do not hold a
  transaction open across an `await`.

## Implementation and qualification

1. Implement the Shared change monitor and Python change handles with the
   timer first. Qualify cross-process writes, same-process writes, baseline
   timing at open, slow consumers, overlay and copy-on-write scope, and
   historical requery while a newer commit lands. Use the existing publication
   hooks to stop a writer after `record_durable`, verify silence, then release
   it and verify a timed check finds the publication even without another
   filesystem event.
2. Qualify handle independence: several handles on one target with independent
   positions, handles on different databases in one directory sharing a
   monitor, closing one handle while others have pending reads, cancelling a
   pending read without moving the position, concurrent reads on one handle,
   reads from different threads and event loops, a refusal isolated to one
   database, last-close teardown and reopen, and use after fork.
3. Create `gyldan-fsmon` and qualify its backends on Windows, Linux and macOS
   against plain directories, then wire it into the Shared change monitor. Cover
   overflow, directory replacement, missing and duplicate hints, unrelated
   writes in the same directory, stop during a blocked wait, repeated
   open/close, and inherited watch disposal. Check that application timers
   continue to run while a watch is idle. Measure notification latency and
   idle probe cost with both native events and timer-only operation.

   **Status, 23 November 2026, lens lane:**
   - **Wired in:** `gyldan-shared-py` links `gyldan-fsmon`. The native module
     exposes a watch that waits without the GIL, and `gyldan_shared.changes`
     runs one waker per catalog directory. `open_changes(notify=False)` keeps
     the timer only.
   - **The event comes before the publication.** On Windows, a commit's
     activity arrives with the journal append, before readers can see the
     new version. Publication through the mapped file raises no event. So
     after any activity the waker wakes the monitors again at 10 ms, 50 ms,
     250 ms and 1 s.
   - **Latency:** median 15 ms across processes (p90 17.5 ms, 20 commits,
     Release), against a 30 s periodic check.
   - **Covered on Windows only:**
     - cross-process wakeup, through both `read_sync()` and asyncio `read()`;
     - timer-only operation;
     - quiet handles when another database in the directory commits;
     - teardown and reopen;
     - scripted rescan, loss, replacement and backend failure;
     - the native watch's stop and identity check.
   - **Not done:**
     - Linux and macOS runs;
     - the stopped-writer case (I3), real directory replacement under a live
       monitor (I5), the burst bound (I7) and fork (I9);
     - idle cost.
4. Run an end-to-end listener against a separate writer and exercise its query
   and action handoff. Include the normal Raspberry Pi Shared Python Release
   qualification on external XFS using four test processes with separate
   fixture directories and the same installed wheels.
