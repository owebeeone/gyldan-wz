# Handle deletion delivery plan

**Status: approved 2026-12-26 and implemented.** Target `main`, GyldanDB alpha,
before 0.1.0rc1. See [As built](#as-built) for what differs from the plan.

This plan finishes the work started in the
[implementation plan](HANDLE_DELETION_IMPLEMENTATION_PLAN.md). It changes parts
of the accepted [design](HANDLE_DELETION_DESIGN.md), listed under
[Design changes](#design-changes).

## Goal

One call permanently deletes a child handle and frees its disk space. If the
handle is in use, the call marks it, refuses new work on it, and the files go
once the last user releases it.

## As built

- **No separate "deleted" record.** The one deletion record in Main (tag 4)
  also carries the merge evidence that survivors need for replay. It is
  written before any file is removed. `deleted` means marked with no files
  left, `waiting` means files remain.
- **The upgrade tool accepts waiting deletions.** It drops the leftover files
  instead of refusing the catalog.
- **Cowar needed no change.** Its capture holds the writer locks of Main and
  every handle, and removal needs both Main's and the handle's.
- The refusals are `main_handle` and `handle_has_children`.

## What happened before

Checked on 2026-12-26 with a small native program against Shared `12a25c8` on
Windows.

| Case | Result |
| --- | --- |
| Delete an unused child holding 200 KB | Marked and drained. Its journal and two segment files stay, about 4.4 MB |
| Delete a child whose changes were merged to Main | **Refused as busy**, permanently |
| Delete a parent with a live child | Refused as busy, which is correct |
| Delete that child, then the parent | **Parent still refused** |
| Remove a marked child's files, then open the catalog | **Open fails** with `lineage_mismatch`, read-write and read-only |
| Close Main after any deletion | Refused permanently |

The second and fourth rows are missing from the earlier plan's summary of
remaining work. Create, merge, delete is likely to be the most common use, so
both are in scope here.

## API

Names are proposals. The experimental `retire_handle`, `retirement_markers` and
`Options::enable_handle_retirement` are replaced, with no compatibility shim.

| Call | Result |
| --- | --- |
| `delete_handle(id)` | Marks the handle and removes its files if nobody is using it. Returns the operation ID and `deleted` or `waiting`. Safe to repeat |
| `handle_state(id)` | `active`, `waiting`, `deleted` or `unknown`. Works after the files are gone |
| `pending_deletions()` | Handles marked but not yet removed |
| `unused_handles()` | Handles nobody has open and nothing depends on. A hint: `delete_handle` checks again |

- C++ and Python get all four. Python's `delete_handle` also takes an optional
  `wait` timeout.
- The command line gets `handles`, `handle-status` and `handle-delete`.
- A writable session finishes waiting deletions in the background, using the
  existing 500 ms poll. Opening a catalog for writing resumes them after a crash.
- Main cannot be deleted. A handle with live children is refused, and the error
  names the children. Deleting a whole subtree in one call is not included.

## Design changes

**1. Replace the file manifest and quarantine with one ownership rule.** The
accepted design records every file's identity, moves files to a private folder,
then unlinks them. Instead:

> Once a deletion mark is durable in Main's journal, any file whose validated
> header names that database and handle is garbage, and may be removed under the
> handle's exclusive access and writer locks.

This is safe because the mark cannot be undone, a handle ID is never reused, and
every Gyldan process refuses to open or create files for a marked handle.

- A crash part way through needs no special recovery. The next writable open
  removes whatever is left.
- A missing file of a marked handle is expected and never counts as damage. A
  missing file of an unmarked handle is still an error.
- If a power loss brings back a removed name, it is still garbage and is swept
  again. So the strict folder sync is not needed for safety, and **deletion also
  works on ReFS**. The accepted design refuses ReFS.
- A copied or restored catalog can finish a pending deletion by itself.

One accepted safety rule stays: before removing anything, take Main's writer
lock, sync its journal and read the mark back from the protected part. A mark
that is only readable never authorizes removal.

The cost is less protection if another program swaps files inside the catalog
folder during a deletion. Such edits are already outside the storage contract.

**2. Defer the coordinated Cowar backup.** Cowar already holds each handle's
writer lock during capture, and removal needs the same lock. Step 6 tests that
this is enough. If it is not, coordinated capture comes back into scope.

## Journal format

Add one Main control record, tag 5, "deleted". It holds the handle ID, the
operation ID and the merge evidence that survivors need (step 2).

**This is cheapest before rc1.** Alpha 15 wrote records 4. Records 5 has never
been published, so the tag can join it with no new format version or converter.
Added after rc1, it needs records 6 and another conversion step.

## Steps

| Step | Work | Done when |
| --- | --- | --- |
| 1. Survive missing files | Open, listing, recovery and rebuild treat a marked handle's files as optional. Ignore its leftover files | A catalog opens and rebuilds with none, some or all of a marked child's files gone. An unmarked child's missing journal still fails |
| 2. Release what blocks deletion | When a handle is deleted, drop its own links to its parents. Save the version and observation evidence that survivors' merge records name, and let replay use it in place of the child's journal | Merged children and emptied parents can be deleted. Main rebuilt from journals alone equals Main before the deletion |
| 3. Remove the files | Confirm the durable mark, take exclusive access and the writer lock, remove segments then the journal, write tag 5. Resume on open and in the poll | Space is freed. Killing the process at every stage and reopening always ends in `deleted`. Closing Main works again |
| 4. Public API | The four calls in C++, Python and the command line. Remove the experimental option | One Python test covers create, write, merge, delete, and state after reopening |
| 5. Upgrade tool | Converts catalogs that contain deleted handles. Still refuses waiting ones, with a message saying how to finish | Conversion matrix passes with a deleted handle present |
| 6. Backup check | Race Cowar capture against marking and removal, then restore | Every archive restores to a catalog that opens, or capture refuses |
| 7. Admin | Delete action with a confirmation, "waiting" status, and views that switch to Main when their handle goes | Admin suite passes, including deleting the handle on screen |
| 8. Qualify | Full suites on Windows (NTFS and ReFS), Linux GCC 14 and 15, macOS and the Raspberry Pi. Update docs, release notes and pins | All pass on the same commits |

Steps 1 to 3 are the core and run in order. Steps 5, 6 and 7 are independent
once step 4 is done.

**Smallest useful release: steps 1 to 5 and 8.** Backup (6) can only be left out
if the notes say to finish pending deletions before a backup. Admin (7) ships
separately anyway.

## Tests that must exist before this ships

- Kill the process before the mark, after the mark, between file removals, and
  before the "deleted" record. Reopen each time.
- Fail Main's journal sync, then lose the unsynced tail: no file may be removed.
- Hold the handle open from another process as a reader, a writer, a snapshot, a
  cursor and an idle cached mapping. Removal waits for each one, and other
  handles keep working.
- Two processes delete the same handle at once: one operation, one result.
- Race a deletion against creating a child of the handle, merging it, and
  closing Main.
- Delete a merged child, discard every segment file, rebuild from journals and
  compare all of Main's contents and history.

## Risks

| Risk | Response |
| --- | --- |
| **Merge evidence (step 2) is the least certain part.** Replay also uses the child's journal for migrations and observed versions | Do it before the removal code. If migrated merges prove too hard, refuse those with a clear reason and ship the ordinary ones |
| Deletion is permanent, so a mistake loses data | Every check runs before the mark. Removal matches the file's header, never its name alone |
| Windows may refuse to remove a file that is still mapped | Exclusive access should rule this out. If not, the deletion stays `waiting` and retries |
| Scanning Main's journal on each check gets slower as it grows | Measure with 1,000 deleted handles before release |

## Not included

Deleting a subtree in one call, undoing a deletion, shrinking Main's journal
(deleted handles leave a small permanent record), and changes to Gadren itself.
