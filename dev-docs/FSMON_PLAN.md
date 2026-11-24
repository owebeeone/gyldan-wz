# gyldan-fsmon test and integration plan

This plan targets alpha on `main`. It expands step 3 of the
[change notifications proposal](CHANGE_NOTIFICATIONS_PROPOSAL.md) into the work
for creating `gyldan-fsmon`, testing it, and wiring it into the Shared change
monitor. No part of this exists yet: there is no `gyldan-fsmon` member, no
Shared change monitor and no Python `ChangeHandle`.

The design rule is unchanged. A periodic check guarantees that every
publication is observed. Fsmon only shortens the time until that check runs,
so every fsmon failure must degrade to timer-only operation, never to a missed
publication.

## Decisions needed before work starts

| ID | Decision | Recommendation |
| --- | --- | --- |
| D1 | **Directory identity.** The proposal relies on Files for "directory identity", but Files publicly identifies only files (`PhysicalFile`). Native folder identities already exist inside Files: `FILE_ID_INFO` on a folder handle on Windows, and `st_dev`/`st_ino` on POSIX. Fsmon and Shared need one identity to detect a replaced or renamed `.gyldan` directory. | Add a public folder identity to Files with its own FILES requirement and a memory-world implementation. Fsmon should not query native identity itself. |
| D2 | **Error types.** Fsmon failures should carry Files error types. `IoFault` has no watch-related values. | Add `open_watch` and `read_watch` to `IoFault`, in the same Files change as D1. |
| D3 | **Native-code rule.** The Mapped README says native calls and platform selection belong only to Files. | Update that rule and `DEPENDENCY_CONTRACTS.md` to name fsmon as the second member allowed native OS calls. |
| D4 | **Windows rename.** `ReadDirectoryChangesW` keeps watching a directory after it is renamed, and reports nothing about the watched directory itself. | Accept the platform difference. Fsmon on Windows reports `watch_lost` only when the handle fails. Shared's periodic identity check (D1) catches renames. FSMON requirements state this per platform. |
| D5 | **Probe first.** Several backend behaviours are empirical (Phase 0). | Run a standalone probe before freezing FSMON requirements, as `gyldan-space-probe` did for sparse segments. |
| D6 | **Ordering.** The proposal implements the timer monitor (steps 1 and 2) before fsmon. | Build fsmon (Phases 0 to 2) in parallel with the timer monitor. Its only dependency is Files (D1 and D2). Integration (Phase 3) starts when the monitor exists. |

## Phase 0 — backend probe

The probe is a standalone program in the style of `gyldan-space-probe`, with
per-OS run scripts and a results summary. It does not use the Gyldan libraries.
It answers the questions that decide the requirements.

| Question | Why it matters |
| --- | --- |
| Does an append through a long-lived handle, the journal's write pattern, produce an event promptly? Check NTFS and ReFS with `FILE_NOTIFY_CHANGE_SIZE` versus deferred last-write updates, `IN_MODIFY` on ext4, XFS and Btrfs, and FSEvents with file events and the chosen latency. | Journal appends are the expected wakeup. |
| Do stores into a shared mapping produce no event, as the inotify documentation says? | This confirms that mapped publication relies on journal writes and the timer, never on a mapping event. |
| What does each backend report for delete, rename, and delete-then-recreate of the watched directory? | This defines `watch_lost` per platform (D4). |
| How is overflow reported, and does the watch stay armed afterwards? Force it with a small buffer and a flood of writes. | This defines `rescan`. |
| What arrives on WSL `/mnt/c`, SMB and FUSE for writes from the other side? | These run on the timer alone. Fsmon must not report a false `watch_lost` or spin. |
| What are the event latency distribution and the idle CPU cost per backend? | This sets the coalescing window and confirms the one-second default period. |

The output is a results table in `gyldan-fsmon/dev-docs/PROBE_RESULTS.md`,
listing platform and filesystem for each row.

## Phase 1 — member and contract

1. Create the member with `gwz repo create gyldan-fsmon`. Follow the layout
   standard: `include/`, `platform/{windows,linux,macos}/`, `tests/`, `cmake/`,
   `CMakePresets.json`, and `dev-docs/` with REQUIREMENTS, API and DESIGN.
   Mirror Files' targets: header-only `gyldan::fsmon` plus a static
   `gyldan::fsmon_native`, with the same per-OS selection and warnings-as-errors
   flags.
2. Write the FSMON requirements, covering:
   - `DirectoryWatch::open(FolderPath)` returns an armed, move-only watch. The
     watch is non-recursive and reports no names.
   - `wait_until(steady_clock::time_point)` returns one of `activity`, `rescan`,
     `watch_lost`, `timeout` or `stopped`.
   - One consumer at a time. A concurrent wait is refused with a named error.
   - `request_stop()` is idempotent and callable from any thread. It wakes a
     blocked wait promptly.
   - The destructor drains pending I/O and callbacks before freeing anything
     they reference. Destroying a watch while another thread is inside
     `wait_until` is a caller error, and the requirements say so.
   - The watch is process-bound. Use after fork is refused before touching
     inherited state. Descriptors and handles are close-on-exec or
     non-inheritable.
   - Each platform's `watch_lost` and `rescan` triggers are listed, taken from
     the Phase 0 results.
   - Native failures carry Files `IoError` values (D2).
3. Add a backend seam with a scripted fake backend in
   `include/gyldan/fsmon/testing/`. Fsmon's own state handling and Shared's
   integration tests then run deterministically on every platform.

## Phase 2 — fsmon tests

**Deterministic tests** use the fake backend and run on every platform:

- stop before a wait, stop during a blocked wait, and repeated stops
- timeout against a steady-clock deadline
- refusal of a concurrent wait
- move construction and move assignment, including from a watch with a wait
  pending
- each backend result maps to the right `wait_until` value
- teardown order when the fake backend has I/O pending

**Native functional tests** use real directories. They run on every GCI
platform unless noted.

| # | Test | Expected result |
| --- | --- | --- |
| N1 | Create, append, rename and delete a file in the watched directory | `activity` within the latency bound for each operation |
| N2 | Append through a long-lived handle, the journal pattern | `activity` |
| N3 | Write in a subdirectory and in a sibling directory | No `activity` |
| N4 | Unrelated writes in the watched directory | `activity`. Fsmon does not filter; Shared does. |
| N5 | Overflow, forced by a test buffer-size knob or a flood | `rescan`, then the watch keeps delivering `activity` |
| N6 | Delete the watched directory | `watch_lost` |
| N7 | Rename the watched directory | `watch_lost` on Linux and macOS. On Windows, behaviour follows D4 and the test checks the documented result. |
| N8 | Delete, then recreate the directory at the same path | Never silent: `watch_lost`, or activity together with an identity change |
| N9 | 10,000 open and close cycles | No descriptor or handle growth, measured with `/proc/self/fd` or `GetProcessHandleCount` |
| N10 | `request_stop()` from another thread during a blocked wait | `stopped` within the bound |
| N11 | POSIX fork: the child's use is refused, and the parent's watch still works after the child exits. A `posix_spawn` child does not inherit the descriptor. | Reuses the Files `posix_fork_test` pattern |
| N12 | An idle watch alongside an application timer thread | The timer runs on schedule. Fsmon uses no signals and no process-wide handlers. |
| N13 | WSL `/mnt/c` only, with a write from Windows | Informational: `timeout` with no false `watch_lost`. Records whether events arrive. |

Latency and idle CPU are measured and recorded in a test report. No test fails
on them.

## Phase 3 — Shared integration

The precondition is the Shared change monitor with the timer (proposal step 1).

- **Seam.** The monitor takes a wake source. Two implementations ship: timer
  only, and fsmon over `database_folder(at)`. Shared tests inject the fake
  backend.
- **Ordering.** Arm the watch before capturing any baseline. Activity stays
  pending across the capture.
- **`rescan`.** Reconcile every watched target through the normal live read.
- **`watch_lost`.** Compare the directory identity (D1) and rearm. If the
  directory is gone or replaced, the affected databases surface their existing
  refusals and only their handles close.
- **Windows rename.** Run a periodic identity check alongside the periodic
  version check.
- **Unavailable backend.** If opening the watch fails or the backend is
  unsupported, fall back to the timer and log once through gyldan-log.
- **Teardown.** Call `request_stop()`, join the monitor thread, destroy the
  watch, then release the observation sessions.

**Integration tests** run in Shared C++, with the Python cases in Shared
Python:

| # | Test |
| --- | --- |
| I1 | With the periodic check set to 30 s, a commit by a writer in another process wakes the handle well before the timer. This proves the fsmon path. |
| I2 | The same test with fsmon disabled wakes at the timer. |
| I3 | A Watch hook stops the writer after `record_durable`, and the handle stays silent. After release, the timer finds the publication with no new filesystem event. |
| I4 | Fake-backend `rescan` and `watch_lost` cause a reconcile and a rearm, with no missed version. |
| I5 | Replacing the real `.gyldan` directory under a live monitor causes a rearm or the database refusal. Another database in the same directory continues. |
| I6 | A commit to an unrelated database in the same directory leaves the target handle quiet. |
| I7 | A burst of 1,000 commits delivers the final version, with a bounded number of monitor wakeups and no busy loop. |
| I8 | After the last close, the thread is joined and the watch released, measured by descriptor count. A reopen then works. |
| I9 | In a fork child, use is refused, and disposing of the inherited watch does not disturb the parent. |
| I10 | Python: an asyncio `read()` wakes through fsmon on the Windows default (Proactor) loop, and `read_sync()` wakes from a background thread. |

## Phase 4 — qualification

| Run | Platforms |
| --- | --- |
| `gyldan-fsmon` through GCI | `rpi`, `rpi-xfs`, `rpi-btrfs`, `win11-x64-ntfs`, `win11-x64-refs`, `macos-arm`, `macos-x86`, `wsl-gcc`, `wsl-clang`. The `win10` aliases currently run on Windows 11 build 26200, so Windows 10 stays unverified. |
| Shared and Shared Python | The same platforms after Phase 3 |
| Raspberry Pi Shared Python | Release build on the external XFS volume: four pytest processes with separate fixture directories, reusing the same installed wheels |

## Exit criteria

- N1 to N12 and I1 to I10 pass on every listed platform. N13 results are
  recorded.
- No failure mode found in Phases 0 to 3 delays a publication past the
  periodic check.
- The FSMON requirements, Files D1 and D2, and the native-code rule (D3) are
  committed together with the code.
