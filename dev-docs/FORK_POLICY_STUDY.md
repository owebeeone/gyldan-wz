# Gyldan Shared fork and exec study

The parent should be able to launch a new program while its database and
write transaction remain open. The new program opens its own session. A child
that stays in the same process image needs a separate feasibility decision.

**Recommendation.** Qualify spawn and exec with an open parent database
first. Audit the Files lock hook before promising portable raw fork followed
by exec. Defer a public detach API until a supported single-threaded mode has
been demonstrated across Shared and its Python binding.

| Path | Assessment |
| --- | --- |
| Spawn or fork followed immediately by exec | Preferred first target. The parent retains its transaction. The new program can read committed data, and a competing writer follows normal writer contention. Qualify the supported launch paths on Linux and macOS. |
| Close in the parent before fork and reopen | An application can choose this when it wants a fully closed database. It ends the live session and is unsuitable as a general launch requirement. |
| Detach inherited state and open a fresh session in a child that skips exec | A candidate for a tightly controlled single-threaded launch mode. An ordinary multithreaded fork leaves the child subject to POSIX async-signal-safety rules until exec. |
| Continue an inherited session or transaction | Keep rejecting this. The parent owns the original writer and its pending journal and publication state. A child that needs to write acquires its own writer and begins a fresh transaction. |

## Launch a new program while the parent keeps working

Start by testing a launch with `posix_spawn`. For Python, the corresponding
path is `subprocess` without a `preexec_fn`. Files opens the relevant POSIX
descriptors with close-on-exec. Successful exec also discards the child's
inherited mappings. A child that cannot exec can exit with `_exit`, bypassing
C++ destruction. If the parent holds the writer, the new program can open a
reader and see the published snapshot. Its writer must wait or receive the
normal busy result until the parent releases that writer.
[POSIX spawn reference](https://man7.org/linux/man-pages/man3/posix_spawn.3.html)
[Linux exec reference](https://man7.org/linux/man-pages/man2/execve.2.html)
[Python subprocess reference](https://docs.python.org/3/library/subprocess.html)

An optional launch helper could prepare file actions in the parent. Ordinary
`fork` still needs an audit. The Files at-fork handler closes the child's
registered lock descriptors, which preserves the parent's lock while it keeps
its descriptor. The handler also unlocks inherited mutexes, an operation
outside the portable async-signal-safe set. Any process-launch design must
preserve parent lock ownership. An explicit unlock of a shared open file
description can release the parent's lock.
[Files POSIX implementation](../gyldan-files/platform/posix/native.inc)
[POSIX at-fork reference](https://www.man7.org/linux/man-pages/man3/pthread_atfork.3p.html)
[Linux fork reference](https://man7.org/linux/man-pages/man2/fork.2.html)

## What child detach and reopen would take

- Control threading before the fork. A read-write Shared open starts a seal
  thread, even for a single-threaded application. A controlled mode would
  need to prevent or join Gyldan workers before the fork and require the
  application to control its own threads and runtime. An after-fork API
  cannot supply those preconditions retroactively.
- Invalidate all inherited handles. Child cleanup would have to avoid
  inherited observer locks, callbacks, worker joins, and writes to parent
  journal or publication state. Close child descriptor copies without
  unlocking parent locks. Engine and Shared already deliberately abandon
  some inherited objects on process mismatch to avoid running their normal
  destructors.
- Make fresh open safe. Mapped's fresh reservation install takes a static
  address-table mutex. Leaving inherited session objects alone therefore
  does not establish that a fresh open is safe. Audit process globals,
  cached pointers and process-owned resources across Files, Mapped, Journal,
  Log and Shared before designing a detach API.
- Include the Python binding. Its public close checks process identity, but
  the capsule finalizer enters C++ connection teardown, which can acquire a
  copied connection mutex. Fresh Python open and logging also use inherited
  process-wide locks.

[Files observers](../gyldan-files/include/gyldan/files/files.h)
[Mapped address table](../gyldan-mapped/include/gyldan/mapped/address_table.h)
[Shared seal executor](../gyldan-shared/include/gyldan/shared/seal_executor.h)
[Shared Python native module](../gyldan-shared-py/native/module.cpp)

Shared currently promises more than launch and exec. SHR-95 permits a fresh
child open and safe disposal of inherited state, and the design describes a
discard operation. The existing process test exercises a fresh child open and
parent rollback. It does not exercise exec or deliberately fork while a mutex
is held by another thread. Qualifying launch and exec first leaves the broader
promise and the teardown finding open. Narrowing the promise requires a
decision and coordination across the Shared, Core and Python contracts.
[Shared requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md)
[Shared design](../gyldan-shared/dev-docs/DESIGN.md)
[POSIX process test](../gyldan-shared/tests/native_process_posix.cpp)

## Evidence to collect

1. On Linux and macOS, launch and exec a probe while the parent has an open
   writer and active background services. Check the probe sees committed state,
   encounters normal competing-writer behavior, and inherits no Gyldan
   descriptors across exec. Check that the parent can commit its original
   transaction and that the probe can acquire a fresh writer afterward.
2. Exercise exec failure and immediate child exit. Use deadlines on each
   process and verify the parent's writer lock and transaction are still valid.
   Repeat with the installed Python wheel and logging enabled.
3. For any proposed detach mode, reproduce the inherited observer-lock hazard
   with deterministic synchronization. Prove supported calls dispose of child
   mappings and descriptor copies, reject inherited handles and open fresh
   under the mode's thread constraints. Keep this evidence distinct from
   successful exec.

This is a source and contract study. The lock hazard is source-traced, and
the launch and detach scenarios above have yet to be qualified.
