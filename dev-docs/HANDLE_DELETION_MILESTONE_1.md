# Structural publication and ownership drain

Target `main` for GyldanDB alpha. This is the non-destructive milestone from
the [publication spike](HANDLE_DELETION_PUBLICATION_SPIKE.md) and
[implementation plan](HANDLE_DELETION_IMPLEMENTATION_PLAN.md). Scope includes
Engine, Shared, Mapped, their tests and workspace bookkeeping. Catalog, Files,
Journal and Core supply existing primitives. No shipped journal encoding,
normal open, conversion tool or client opt-in is enabled for deletion here.

## Implementation boundary

- Engine reserves the union of the complete captured graphs before acquiring
  birth or merge writers. Ordinary writes skip this reservation. Shared takes
  structural authority and UUID-ordered gates and rechecks the final set.
  The fixture provides the current admission decision. A changed set or busy
  writer stops the attempt without waiting under short locks.
- In the isolated format, Main control transactions have no model records.
  Their commit bodies carry phase, publisher, attempt and the complete encoded
  Child or Merge header, including secondary and frozen captures. Registration
  precedes child preparation. The staging check binds the exact attempt and
  header to the live writer proof. Main publication borrows that same proof.
  The normal format remains unchanged and rejects the experimental encoding.
- [StructuralJournal](../gyldan-shared/include/gyldan/shared/structural_publication.h)
  reconstructs pending attempts from Main. The caller supplies pinned journal
  identities including dormant publishers. Explicit resolution excludes the
  writer, validates readable input, runs writable journal preparation, syncs
  and rereads the protected boundary before recording a decision. Retry a
  pending attempt after uncertainty. Successful registration permanently
  consumes its attempt ID. A committed resolution keeps the entire edge in
  Main, avoiding a gap while derived state catches up.
- Replay with the resulting index checks the exact structural record before
  delivering it to Engine. Checkpoint child adoption compares the complete
  link set. A control transaction advances the physical journal position
  without creating a model change.
- Access and admission use bytes one and two of the unit writer lock.
  Structural serialization uses byte two of the database open lock.
  The mapped context retains access through final descriptor and segment
  destruction. Fixture drain removes the
  Engine unit and parent cache references, retaining the archived child ID,
  and evicts the Shared registry entry. The seal
  worker owns queue removal and releases finished work after a running call
  returns. A task awaiting journal resolution still needs its completion signal.

## Reproduction and remaining gates

Build Shared with its debug preset. Run CTest for `shared.structural_process`,
`shared.native_factory`, `shared.native_process` and `shared.seal_executor`.
The [crash matrix](../gyldan-shared/tests/structural_process_test.py) uses
separate processes and fresh disposable journals for each combination of
Main or sibling, birth or merge, and six stop or completion points. The
readable-tail case exits before data sync, then fails a takeover sync before
retry. Process exit does not simulate power loss. The factory test exercises
Engine with actual mapped storage. The drain tests use a fixture fence and
an exclusive lock probe. No test invokes physical purge.

Before rollout, connect lifecycle state and resolution to normal open,
publish the format and converter together, qualify every provider including
private recovery spaces and all cached public read paths, and test full
survivor reconstruction. The current index conservatively retains committed
edges. It is insufficient to authorize deletion or to release historical
dependencies after successive retirements. Cowar, clients, platform removal
and namespace durability remain later gates.

## Native observations on macOS

The 24 process cases passed, including a busy publisher, an interrupted
registration handoff, a failed sync before retry, a stale or absent proof,
and refusal of attempt reuse. The separate Engine fixture resolves actual
Main and nested births and a nested merge, and checks an ordinary write.
The mapping test keeps Main alive and publishes there during drain. It
checks same-process and cross-process exclusion after closing the child
wrapper, then release after the final view or abrupt process exit.
A second test opens two read-only sessions, drains an idle cache and
a pinned child, reads inherited data from the snapshot, and checks
exclusive access before and after releasing that last snapshot. The
executor test pauses a running seal, injects a persistent failure and
retains a queued ticket while another unit continues.

The four milestone targets passed together. The other 26 Shared runtime
targets, all 30 native conformance cases, the Shared header build and
96 Mapped checks passed across the development runs. The conformance
build kept the signed-conversion diagnostics below as warnings. This evidence covers macOS only. A fixture callback
stands in for the durable retirement flag. Native provider integration
uses explicit resolution, and the crash matrix drives the journal protocol
directly. These tests do not qualify general user-facing deletion.

## Findings outside this change

- Shared SourceRules reports the existing conditional sections in
  `commit_notification.h` at lines 4–50. Move platform selection into
  separately selected implementation files in a follow-up. This blocks a
  green aggregate source check, independently of the milestone tests.
- The strict Apple Clang build reports signed iterator conversions in Engine
  `model_view.h` at lines 750, 850, 983 and 1003. Review range bounds and use
  the iterator difference type in a separate correction. These diagnostics
  block strict Engine and Shared conformance builds. Qualification can retain
  the diagnostics as warnings in a disposable build without editing the rules.
