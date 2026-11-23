# Round Seven targeted source review

Review began 19 November 2026 and was completed 20 November 2026. The Round
Seven baseline is `adf41b74b72ac3e22c0a44d793870bc90775e053` on `main`, after
the Round Six fixes. The review resumed at root `6f4c2df`, with 28 members. Every
member checkout matched the [lockfile](../gwz.conf/gwz.lock.yml). Only the new
standalone `gyldan` member had uncommitted files, and those belong to a separate
documentation task. Every proposed fix targets **GyldanDB alpha on `main`**. No
backports are proposed.

The user's Round Seven scope was new serious issues that can happen from a healthy
database through supported use. Findings already reported in Rounds One to Six
were excluded, as were the follow-ups the user had deferred. Paths that need
pre-existing damage were also excluded, as were test-only providers and explicit
allocator rewind. Only reopened Round Six fixes are recorded again.

The first Round Seven session stalled. A content filter stopped four of its six
reviewer groups (durability, Engine, storage and indexes) within minutes. Two
groups finished: Python and qualification. Their reports were recovered from the
session logs. A later status pass recorded five candidates, but it missed one
Python result. This session followed the Round Six recovery procedure. It
accepted the two completed group reports and gave each of the 18 interrupted
members a dedicated reviewer. One more reviewer covered the changes landed after
the baseline. The review lead re-traced the strongest findings. This was a
single-reviewer-per-member source review with no double-blind loop. No builds,
tests or GitHub Actions ran in this session, and no code was changed.

**Verdict: NO-GO.** There is one P1 finding:

- **R7-004:** the R6-001 fix covers duplicate concept names, but not an inherited
  property-name collision. An acknowledged overlay commit can then make the
  database refuse to open on replay.

R7-001 stays at P2, the priority the user assigned on 19 November. The
default-configuration trigger described under R7-001 was found afterwards. It is
recorded for the user's review and does not change the assigned priority.

**Release decision, 23 November 2026:** The user decided that no Round Seven
finding blocks the alpha3 release, including R7-004. The NO-GO above is the
review's verdict, not a release decision. Finding priorities are unchanged.

The P2 findings sit in durable commit, visibility, provider parity, storage
identity and release qualification.

The **Check** column records how far each finding was verified:

- **Lead** means the review lead re-traced it in source.
- **Reproduced** means a Round Seven reviewer reproduced it at runtime in the
  first session. The lead also re-traced R7-003 and R7-007.
- **Reviewer** means a dedicated reviewer confirmed it in source. "×2" means two
  reviewers confirmed it independently.
- **Plausible** means the code path is confirmed but the trigger or impact
  depends on conditions the source cannot settle.

## Findings in priority order

Finding IDs R7-001 to R7-003 keep the numbers from the interim snapshot.

### P1

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R7-004 | P1 | Engine | Reopens R6-001 | Lead | Replay still refuses ordinary overlay commits when the overlay inherits a property-name collision. |

### P2: durable commit, replay and merge

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R7-001 | P2 | Core, Shared | New (user-assigned P2) | Lead, Reviewer ×2 | Replay decodes with Core's default budgets, which are narrower than what the writer admits. A committed value over 8 MiB, or a default-config transaction of about 16,700 operations, is acknowledged and then refused on replay. |
| R7-005 | P2 | Journal | Reopens R6-002 | Reviewer ×2, Plausible | After a failed data sync whose cleanup completes, retained staging bytes are never rewritten, and a later commit protects them. It is P1 where failed writeback pages are marked clean. |
| R7-006 | P2 | Engine | New | Reviewer | Merging into an overlay that inherited a duplicate concept name fails as `Damaged`, even for an empty plan. |

### P2: transaction visibility and provider parity

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R7-007 | P2 | Shared Python | New | Reproduced, Lead | `records()` lists an overlay with stale parent state after a parent-only commit. |
| R7-008 | P2 | Engine, Python | New | Reproduced, Reviewer | After `CommitOutcomeUnknown`, a retained object's edited field raises `stale_after_io_failure`, against ENG-38. |

### P2: storage identity and resources

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R7-009 | P2 | Files | New | Lead | On POSIX, a database created through `link/..` is created in one directory and reopened from another. |
| R7-002 | P2 | Object Table, Memory | New | Reviewer ×3 | Memory keeps Object Table bookkeeping for every rolled-back transaction, merge and no-op commit, for the life of the database. |

### P2: qualification and release

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R7-003 | P2 | Testing, GCI | New | Reproduced, Lead | A warm package-consumer check can pass using a header from an earlier installation. |
| R7-010 | P2 | Gyldan (release) | New | Lead | The release lock pins commits that predate the licensing work, so the wheel omits the third-party license texts it declares. |
| R7-011 | P2 | Gyldan (release) | New | Plausible | Windows wheels depend on a recent VC++ runtime that they do not bundle. |

Unrated observations and P3 notes are listed under
[Observations and P3 notes](#observations-and-p3-notes).

## P1

### R7-004 · Replay refuses overlay commits that inherit a property-name collision

The R6-001 fix relaxed only the duplicate concept-name check. Live ancestry
produces the same kind of supported state for property definitions:

1. In the root, create concept `C` and commit.
2. Create overlay `A`. In `A`, create concept `D` that extends `C`, then
   `create_property_definition(D, "q")`, and commit.
3. In the root, `create_property_definition(C, "q")` and commit. The root
   checks only its own visible concepts, so this passes.
4. In `A`, make any unrelated write, even a `set_store`, and commit. Live
   preparation runs no schema check because `schema_edited` is false, so the
   commit is durably acknowledged.

Replay runs `validate_replayed_transaction` on the recorded base. Its plan
validation calls `all_property_definitions` for every visible concept. Reading
`D` finds two different `q` references in its ancestry, and `conflict()` throws
`base::Damaged(inconsistent)`. The throw falls outside the replay catch, which
handles only `ValueError` and `KeyError`. On the open path, Shared's
`open_unit_with_refusals` turns the escaped `Damaged` into `not_trusted`.

Every later commit in `A` fails replay while the collision is visible. That
includes the repair that removes `D.properties["q"]`. Live reads of `D` in `A`
also already report `Damaged` for this supported state.

**Repair:** treat an inherited definition conflict as a logical state, not
damage. Ordinary replay should check definitions only when the plan changes the
schema, which is the trigger the live path uses.

**Regression:** extend `overlay_name_collisions_replay_effects_and_rename` with
the steps above. Replay both a `set_store` commit and the commit that removes the
attachment.

- [Conflict as damage](../gyldan-engine/include/gyldan/engine/schema.h#L32)
- [Reading purpose](../gyldan-engine/include/gyldan/engine/schema.h#L416)
- [Destination scan](../gyldan-engine/include/gyldan/engine/merge.h#L167)
- [Replay catch](../gyldan-engine/include/gyldan/engine/database.h#L2659)
- [Live schema trigger](../gyldan-engine/include/gyldan/engine/transaction.h#L557)

## P2: durable commit, replay and merge

### R7-001 · Replay budgets are narrower than writer admission

**Priority:** P2, assigned by the user on 19 November because the trigger
they reviewed needs an unusually large individual value. The element-budget
trigger below was found afterwards. It is recorded for the user's review and does
not change the assigned priority.

Core's trusted construction, `from_wire(wire)`, sets the record, string and
element budgets to the encoded byte count of the document itself. Every Shared
decode site instead calls Core's decoder with the default `DecodeLimits{}`. Those
defaults are 16 MiB per record, 8 MiB per byte string, 100,000 CBOR elements and
depth 32. The Journal admits records up to about 64 MiB and reads back
everything it admits, so the disagreement is between Core's two budgets.

**Default-configuration trigger (element budget):**

1. Open a Shared database with default options.
2. Run one transaction with at least 16,665 operations and commit it. Writes,
   removes, `set_store` calls and creates all count, including repeated writes
   to one slot. About 14,300 `create_instance` calls also reach the limit.
3. The commit is confirmed.
4. Reboot the system. Ordinary replay runs (SHR-34). A read-write open then
   refuses with `journal_invalid`, and a read-only open refuses with
   `not_trusted`.

The same refusal follows catch-up after a killed writer (SHR-41/42), a restart
rebuild of unsealed segments (SHR-47), or an explicit rebuild (SHR-43).

Engine records one `Decision` per operation, including dropped ones, and nothing
caps the count. Each decision is a two-entry map holding a bigint and a bool,
which is 6 CBOR items. A body of about 17,000 decisions is only about 140 KB.
The writer never decodes the body again. Replay's preflight counts every item
and throws `Damaged(invalid_value)`, which Shared reports as `journal_invalid`.

A same-boot open whose working copy already holds the latest transaction skips
the decode. The lead confirmed that `verify_current` does not decode. So the
failure appears only on catch-up, a reboot or a rebuild. Child units fail too,
because their replay plan parses the parent journal.

`resolve_outcome` also decodes with the defaults. For such an attempt after
`CommitOutcomeUnknown`, it reports `journal_invalid` instead of the outcome.

Core's own test asserts the mismatch: it builds a trusted commit body that the
default decoder refuses. `RECORD_ENCODING.md` already says that replay must
supply an explicit admission budget, but no caller passes one.

**Large-value trigger (string and record budgets):** `Options::segment_size`
accepts any multiple of 64 KiB.

- With segments of about 9 to 16 MiB or more, a string over 8 MiB is accepted.
  Engine's existing test commits a 9 MiB string with 16 MiB segments.
- With segments of 32 MiB or more, a record over 16 MiB is also accepted.
- The default 4 MiB segment keeps values below both limits.

**Affected Shared open modes:**

- read-write open after a reboot
- read-write catch-up
- journal checkpoint repair in `source()`
- resume and lazy child rebuild

Same-boot current opens, read-only opens and live refresh do not decode the
journal.

**Repair:** define one Core-owned replay admission budget that is at least as
wide as anything the writer can admit, for example derived from the Journal
payload limit. Pass it from every Shared decode site, including outcome lookup,
and use the same budget at trusted construction so the two cannot disagree.
Alternatively, refuse at commit, before anything becomes durable, any document
that replay would reject.

**Regression:**

1. Commit 20,000 `set_store` operations in one transaction.
2. Reopen read-write under a different boot identity.
3. Reopen again after removing the derived files.
4. Query `transaction_outcome`.
5. Add the 9 MiB string case with 16 MiB segments.

Decoders and limits:

- [Default budgets](../gyldan-core/include/gyldan/core/record_codec.h#L26)
- [Element count](../gyldan-core/include/gyldan/core/record_codec.h#L82)
- [Trusted construction](../gyldan-core/include/gyldan/core/record_codec.h#L522)
- [One decision per operation](../gyldan-engine/include/gyldan/engine/transaction.h#L551)
- [Replay decode](../gyldan-shared/include/gyldan/shared/native_replay.h#L32)
- [Recovery decode](../gyldan-shared/include/gyldan/shared/engine_recovery.h#L227)
- [Open repair decode](../gyldan-shared/include/gyldan/shared/native_open.h#L414)
- [Outcome decode](../gyldan-shared/include/gyldan/shared/outcome.h#L29)
- [Journal admission](../gyldan-journal/include/gyldan/journal/writer.h#L208)

Tests and documents:

- [Core mismatch test](../gyldan-core/tests/model_api_test.cpp#L117)
- [Accepted 9 MiB value](../gyldan-engine/tests/composition/value_limits_test.cpp#L166)
- [Segment size](../gyldan-shared/include/gyldan/shared/location.h#L16)
- [Design note](../gyldan-core/dev-docs/RECORD_ENCODING.md#L69)

### R7-005 · Retained staging bytes survive a completed failed-sync cleanup

This reopens R6-002. It is the ordering that the Journal fix does not cover.

1. A writer has streamed chunks since its last successful sync. This happens
   with a small `WriterOptions::buffer` or through `add_batch`.
2. `T.commit()` fails at `data_sync`. Cleanup truncates only back to the start
   of this commit's final frames. Its sync succeeds, so it reports
   `Cleanup::completed`.
3. On reopen, `prepare` finds no complete commit. It appends abort frames, and
   `resolve_outcome` correctly reports `not_committed`.

Shared therefore does not promote the uncertain commit. However, the R6-002
rewrite of recovered frames runs only when a commit is restored. The earlier
chunks, whose only sync failed, are never rewritten.

The next successful commit, U, syncs only dirty pages, and its slot then
protects a range that includes those chunks. On Linux, a sync on a freshly
reopened handle can succeed without reporting the earlier error. After a page
loss, a full read finds a hole inside the protected prefix. So do a
`NativeReplayStream` opened from the start and a rebuild. Acknowledged U, and
every commit after it, then fails replay.

**Repair:** in `prepare`, rewrite and sync every byte past the protected end
whenever that scan window is non-empty, not only when a commit is restored.

**Regression:** adapt
`RecoveryMakesCleanVolatileFramesDurableBeforeProtectingThem`:

1. Remove the truncate fault so cleanup completes.
2. Use a 1-byte buffer.
3. Reopen, then commit U.
4. Keep only the durable writes and require a clean full scan.

- [Restored-only rewrite](../gyldan-journal/include/gyldan/journal/writer.h#L155)
- [Cleanup range](../gyldan-journal/include/gyldan/journal/writer.h#L350)
- [Existing test](../gyldan-journal/tests/journal_test.cpp#L1439)
- [R6-002](ROUND6.md#r6-002--reopen-promotes-a-commit-whose-data-sync-failed)

### R7-006 · Merging into an overlay with an inherited duplicate concept name reports damage

Take root `R`, overlay `A` of `R`, and child `G` of `A`. `A` creates concept
`X` and commits, then `R` creates its own `X`. `G.merge_all_to_parent()` now
fails, even when `G` changed nothing or renames `A`'s `X`.

`Planner::finish` always validates against `A`'s live view. The
`Validation::merge` purpose still runs the destination duplicate-name scan,
which throws `Damaged` outside the `try`. The lifecycle failure handler does not
map it.

ENG-104 makes duplicate visible names a supported logical state. Every merge
into `A` is refused, so the collision cannot be repaired through a child. The
workaround is to rename `X` directly in `A`.

**Repair:** give live merge and replayed merge the same duplicate handling as
ordinary replay.

**Regression:** set up a three-level overlay with the collision. Run an empty
merge and a rename merge, then a full replay.

- [Merge scan](../gyldan-engine/include/gyldan/engine/merge.h#L176)
- [Planner validation](../gyldan-engine/include/gyldan/engine/merge.h#L332)
- [Merge capture](../gyldan-engine/include/gyldan/engine/database.h#L2155)
- [Failure mapping](../gyldan-engine/include/gyldan/engine/database.h#L1265)

## P2: transaction visibility and provider parity

### R7-007 · Overlay listing uses stale parent coordinates

`NativeHandle.records()` lists from `self.at(self.change)`. Engine's
`at(change)` returns the overlay's own publication together with the parent
coordinates recorded at that local commit. The Core Python conformance case
asserts exactly that. A parent-only commit leaves the overlay's local change
number unchanged.

After a parent updates one record and adds another, direct reads in the overlay
show both changes. `records()` returns the old value and omits the new record,
even on a fixed snapshot that contains both. The `gyldan-shared` CLI listing
uses the same path. The first-session Python reviewer reproduced this against
the native Shared Python build.

**Repair:** list from the full captured version, `at(self.version)`, or from
`fixed()`.

**Regression:** commit a parent-only update and insert, then require `records()`
on the overlay and on its fixed snapshot to match direct reads.

- [Listing](../gyldan-shared-py/src/gyldan_shared/model.py#L114)
- [Historical lookup](../gyldan-engine/include/gyldan/engine/database.h#L161)
- [Conformance case](../gyldan-core-py/src/gyldan_core/conformance/layer_cases.py#L60)
- [CLI caller](../gyldan-shared-py/src/gyldan_shared/cli.py#L122)

### R7-008 · A retained object refuses its edited value after an unknown commit

The first-session reviewer used an isolated POSIX file-size limit to reproduce
`CommitOutcomeUnknown`. The existing object's edited field then raised
`stale_after_io_failure`, while the direct provider read returned the tentative
value.

The Engine reviewer traced the cause. The object's liveness check reaches
Engine's `closure()`, which calls `refresh_unlocked` without checking for a
stale session. After an unknown outcome, the recovery attempt and change are
set. The refresh therefore throws `rebuilding`, or Shared's factory throws
`stale_after_io_failure`. ENG-38 says existing handles keep their readable state
after such a failure.

**Repair:** for a stale session, or for a fixed or retained handle, return the
unit's closed state without refreshing. Explicit-close behaviour must be
preserved.

**Regression:** inject a commit outcome failure, then read a field the retained
object edited. Do the same for an unedited field.

- [Closure check](../gyldan-engine/include/gyldan/engine/database.h#L1355)
- [Recovery state](../gyldan-engine/include/gyldan/engine/database.h#L1124)
- [ENG-38](../gyldan-engine/dev-docs/REQUIREMENTS.md#L187)
- [Object read](../gyldan-python/src/gyldan/objects.py#L388)
- [Python requirement](../gyldan-python/dev-docs/REQUIREMENTS.md#L500)

## P2: storage identity and resources

### R7-009 · POSIX create and open resolve `link/..` differently

On POSIX, `Location::prepare` resolves the path through `Ops::absolute`, which
returns `std::filesystem::absolute(path).lexically_normal()`. Creation, its
ancestor syncs and the creating session all use the `link/..`-free text path.
`Location::open` and `observe` instead pass the raw path to
`::open(O_DIRECTORY)`, and the kernel follows the link before applying `..`.

Suppose `/x/link` points to `/y/deep`. A database created at `/x/link/../db`
lives in `/x/db`, but reopening the same path looks in `/y/db`:

- **Confirmed:** the reopen refuses with `no_database` although its commits are
  durable.
- **Plausible:** if a database exists at `/y/db`, the reopen gets that one. A
  selector by ID would probably refuse, but the default selector was not traced.

Windows normalises both paths the same way and is not affected.

**Repair:** resolve both paths the same way. Either walk the raw components on
POSIX, or normalise in `BasicFolders::open` as well.

**Regression:** a POSIX test that creates through `link/../db`, reopens by the
same path, and checks the database identity.

- [Normalisation](../gyldan-files/platform/posix/native.inc#L159)
- [Raw open](../gyldan-files/platform/posix/native.inc#L169)
- [Prepare and open](../gyldan-files/include/gyldan/files/basic_folder.h#L436)
- [Shared location](../gyldan-shared/include/gyldan/shared/location.h#L46)

### R7-002 · Memory retains Object Table bookkeeping for every abandoned writer

Memory keeps one `UnitStorage`, and therefore one `TableStore`, for the life of
each unit. Starting a writer takes a writable copy of the model root. That
appends an owning `Access` record, holding a `shared_ptr<Epoch>`, to the
table-lifetime `access_` vector.

Abandoning the writer only marks the epoch abandoned and clears the cache, so
the record is never erased. The same append happens on rollback, on a no-op
commit, and on every merge, because the merge's source writer is always
abandoned. The next writer reuses the abandoned bytes at the same addresses,
which leaves the vector as the record's only owner.

The reviewers estimated the costs from struct layouts; nothing was measured:

- **Bare rollback:** about 150 to 170 bytes in Object Table. Engine adds about
  150 to 180 bytes more in its `outcomes` and `drawn` maps, which look
  intentional (P3 below). Together that is roughly 1 GB per 3 million rollbacks.
- **Writing transactions:** each value blob and each copied B+ tree or radix
  node adds another `Access`.
- **Index growth (Plausible):** `AddressIndex::clear` detaches subtries but
  keeps them in `nodes_`. A rolled-back large put followed by rolled-back small
  puts in the reused region allocates fresh 144-byte nodes each cycle. That is
  about 150 to 250 KB per 1,000 small allocations.

Nothing is reclaimed on commit, on later transactions or on session close. It is
freed only when the database state is destroyed. Shared is not affected, because
each writer candidate builds and drops its own table.

**Repair constraints:**

- A lease holds a raw `Access*`, but `validate_lease` checks the epoch's life
  before using it.
- The transaction cache holds raw pointers, so removal must go through
  `Mutation`.
- Published readers on other threads can briefly load any record pointer, so
  freeing must be deferred.

**Repair:** keep each epoch's records in a per-epoch list. On discard, unindex
them under `Mutation`, retire them for deferred freeing, and reuse detached
index nodes.

**Regression:** run 100,000 Memory start-and-rollback cycles, plus the
alternating large and small put variant. Assert through a test hook that the
sizes of `access_` and `nodes_` stay bounded.

- [Memory provider](../gyldan-memory/include/gyldan/memory/services.h#L132)
- [Writer root copy](../gyldan-engine/include/gyldan/engine/storage.h#L410)
- [Abort](../gyldan-engine/include/gyldan/engine/storage.h#L509)
- [Access ownership](../gyldan-object-table/include/gyldan/object_table/table_store.h#L47)
- [Recording](../gyldan-object-table/include/gyldan/object_table/table_store.h#L301)
- [Discard](../gyldan-object-table/include/gyldan/object_table/table_store.h#L272)
- [Index clear](../gyldan-object-table/include/gyldan/object_table/detail/address_index.h#L66)

## P2: qualification and release

### R7-003 · Warm package qualification can consume stale installation files

`gyldan_check_consumers` places `WORK_DIR` inside the project build directory.
`check_consumer.cmake` then installs into `WORK_DIR/prefix` and configures the
same consumer build directory on every run. An installation adds and replaces
files, but never removes ones the new installation omits. GCI reuses the
per-preset build directory across snapshots.

The first-session reviewer reproduced this on WSL, using the real helper and an
isolated sample package. In the second version of the package, a required
public header was no longer installed:

| Check | Exit code |
| --- | --- |
| Initial package | 0 |
| Changed package, warm consumer installation | 0 |
| Same changed package, fresh consumer installation | 1 |

GCI's final snapshot-specific installation goes into a new prefix, so a passing
qualification can publish a broken package. No current Gyldan package was shown
to be missing a header.

**Repair:** use a fresh prefix and consumer build directory for every package
check.

**Regression:** the same warm-versus-fresh sequence.

- [Consumer install](../gyldan-testing/cmake/check_consumer.cmake#L29)
- [Work directory](../gyldan-testing/cmake/GyldanTesting.cmake#L22)
- [GCI build reuse](../gyldan-gci/src/gyldan_gci/worker.py#L651)
- [Final installation](../gyldan-gci/src/gyldan_gci/worker.py#L695)

### R7-010 · The release wheel omits declared third-party license texts

The release repository's `sources.lock.json` pins each component one or two
commits behind the workspace. The missing commits are only the GPLv3 licensing
commits, plus Query's CI change. The lead checked the pinned trees:

- Shared Python (`11af6ad`), Core Python (`abc4533`) and Python (`96eb931`)
  have no license files and declare no `license-files`.
- Validator (`0577b59`) has `licenses/unicode.txt` but does not declare it.

`build_wheel.py` sets
`License-Expression = "GPL-3.0-only AND BSD-3-Clause AND MIT AND Unicode-3.0"`.
It adds only the release repository's own LICENSE and COPYRIGHT, plus whatever
license files the component wheels carry, which at these pins is none. The
native modules link re2, utf8proc, nlohmann-json and Taut's generated code. So
every wheel the publish workflow builds would ship BSD, MIT and Unicode-licensed
binary code without the required notices, and no qualification step checks for
them.

**Repair:** bump `sources.lock.json` to the current workspace pins.

**Regression:** in `assemble` or `verify`, require one `License-File` for each
SPDX component, including the expected `gyldan-shared-py/licenses/*.txt`.

- [Source lock](../gyldan/sources.lock.json#L4)
- [Wheel metadata](../gyldan/tools/build_wheel.py#L91)
- [Native dependencies](../gyldan-validator/CMakeLists.txt#L25)

### R7-011 · Windows wheels need a VC++ runtime that they do not bundle

The publish workflow builds with Visual Studio 2026. No CMake file in the chain
selects a static MSVC runtime, so the default dynamic `/MD` runtime applies. The
native code uses `std::mutex`, which needs `msvcp140.dll`. Python's installer
does not ship that DLL, and Windows wheels get no bundling step comparable to
the Linux `auditwheel` step.

On a machine without a recent VC++ redistributable, `import gyldan_shared` can
fail with "DLL load failed". If an older `msvcp140.dll` is already loaded, it
can hit the known `std::mutex` crash from newer toolsets. Qualification runs on
GitHub's runner image, which has the latest redistributable, so the gap does not
show there.

This is Plausible because the import table was not inspected in a built
artifact.

**Repair:** run delvewheel on Windows wheels, or link the runtime statically for
the wheel build.

**Regression:** inspect the wheel's PE imports in `qualify`.

- [Workflow generator](../gyldan/.github/workflows/publish.yml#L80)
- [Wheel repair step](../gyldan/tools/build_wheel.py#L256)

## Observations and P3 notes

**Unrated:**

- Shared Python's `query.first()` drains every match and decodes each result's
  descriptor graph before it yields the first one. The first-session reviewer
  confirmed this with 24 matches, but did not establish where it becomes an
  availability problem.
  [Cursor](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L637)

**P3 notes:**

| Member | Note |
| --- | --- |
| Engine | `State::outcomes` and `drawn` keep one entry for every attempt for the life of the database. They back the outcome lookup and UUID uniqueness, but are never pruned. [State](../gyldan-engine/include/gyldan/engine/database.h#L1005) |
| Journal | The two 128-byte slots sit together and may straddle a page boundary. Interaction with slot-sync failure was not explored. |
| Files | A failed `msync` marks only that mapping as failed. A later sync on the same file can then succeed on Linux. This shares R7-005's mechanism. [Mapping flush](../gyldan-files/include/gyldan/files/files.h#L160) |
| Generations | A Memory database held by a static object can outlive the function-local heap page registry at process exit. A huge `segment_size` raises unclassified `bad_alloc`. [Registry](../gyldan-generations/include/gyldan/generations/heap_segments.h#L63) |
| Mapped | An abandoned checkpoint proposal can be accepted as a segment's opening origin. This is reachable only during repair. [Origin check](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1123) |
| Catalog | `read_header` requires `aligned(used + 4) == common` for every common minor version, against CAT-12. No minor version above 0 exists yet. [Header](../gyldan-catalog/include/gyldan/catalog/header.h#L103) |
| Key Encoding | REQUIREMENTS says the encoding is never written to the journal, so it can change. The bytes are stored as B+ Tree keys, so a format change would need stored trees rebuilt. |
| Query | CI checks out Base, Key Encoding and Bigint at their default branches, not the locked pins. `merged` planning grows quadratically with the number of boxes. |
| Python | A concept declaration silently ignores `required` changes and validator removal on an existing field. A field shadowing an inherited one is accepted at creation but refused later. [Declarations](../gyldan-python/src/gyldan/concepts.py#L157) |
| Grow List | Each append builds a `std::map` of pending branches, each holding a 256-word array. This affects performance only. |

## Prior findings at the reviewed revision

| ID | Result |
| --- | --- |
| R6-001 | Holds for concept-name collisions on ordinary writes, renames, concept creation, property attachment and validator edits. Reopened for inherited property-name collisions (R7-004). The merge purpose still reports damage (R7-006). |
| R6-002 | Holds for the cleanup-failed ordering. Reopened for the cleanup-completed ordering (R7-005). |
| R6-003, R6-029 | Still present in source. The Journal fix commit did not touch them, so they remain open as triaged. |
| R6-015 | Holds. Losing the open lease marks the session stale, and Engine retires its writers. |
| R6-016 | Holds under every supported ordering of transaction start, commit and the seal worker. |
| R6-017 | Still present. It has no production caller of `unmap()`. A related gap in `refresh_seals` affects only `sealed_by`. |
| R6-023, R6-024, R6-025 | Hold. |
| R6-028 | Not visibly addressed: `Session` still destroys its journal in a fork child. Whether it was in the fix set is not recorded, so it is not reopened. |
| R6-035 | Core's new `capture_for_read` hook holds at the Core level. The Shared Python side was covered only by the recovered group review. |
| R6-006, R6-007 | Deferred. Generations noted that abandonment followed by a later rollover reaches R6-007's mechanism without rewind. No production path keeps such a reference, and the R6-007 repair covers it. |
| R6-031, R6-032 | Deferred. R6-032 has no production caller, and R6-031 is unreachable from Engine. |
| R6-005, R6-008, R6-009–R6-011, R6-013, R6-018–R6-022, R6-030, R6-033, R6-034, R6-047–R6-050, R6-057, R6-058, R6-060, R6-061, R6-063–R6-080 | Unchanged and still deferred. Not re-reported. |
| R1-010, R2-014, R2-015, R3-007, R3-008, R4-010, R4-011, R1-005, R2-007 | Hold in their members. |

The previously recorded follow-ups also remain open and are not counted:

- the Shared `DerivedRepair` fallback
- the JournalRouter attempt-open path by name
- the Files fork policy
- opt-in B+ Tree stored-state coverage

## Per-member coverage

**Recovered group** means a first-session reviewer report covering several
members, recovered from the stalled session's logs. Those reviewers' assignment
messages could not be recovered, so their member scope is inferred from their own
summaries. **Round Seven reviewer** means a dedicated reviewer ran in this
session.

| Member | Reviewer | Findings |
| --- | --- | --- |
| gyldan | Round Seven reviewer (committed HEAD only) | R7-010, R7-011 |
| gyldan-base | Round Seven reviewer | Clean |
| gyldan-bigint | Round Seven reviewer | Clean |
| gyldan-bplus-tree | Round Seven reviewer | Clean |
| gyldan-catalog | Round Seven reviewer | Clean, P3 only |
| gyldan-core | Round Seven reviewer, lead-verified | R7-001 |
| gyldan-core-py | Recovered Python group | R7-007 conformance anchor |
| gyldan-docs | Recovered qualification group | Clean |
| gyldan-engine | Round Seven reviewer, lead-verified R7-004 | R7-004, R7-006, R7-008, R7-002 |
| gyldan-files | Round Seven reviewer, lead-verified | R7-009 |
| gyldan-gci | Recovered qualification group, lead-verified | R7-003 |
| gyldan-generations | Round Seven reviewer | Clean, P3 only |
| gyldan-grow-list | Round Seven reviewer | Clean |
| gyldan-journal | Round Seven reviewer | R7-005 |
| gyldan-key-encoding | Round Seven reviewer | Clean, P3 only |
| gyldan-log | Recovered qualification group | Clean |
| gyldan-mapped | Round Seven reviewer | Clean, P3 only |
| gyldan-memory | Round Seven reviewer | R7-002 |
| gyldan-object-table | Round Seven reviewer | R7-002 |
| gyldan-python | Recovered Python group at `1dd710b`, plus a Round Seven reviewer for `1dd710b..fff5637` | R7-008 |
| gyldan-query | Round Seven reviewer | Clean, P3 only |
| gyldan-radix-map | Round Seven reviewer | Clean |
| gyldan-shared | Round Seven reviewer | R7-001, R7-005 |
| gyldan-shared-py | Recovered Python group, lead-verified R7-007 | R7-007 |
| gyldan-store | Round Seven reviewer | Clean |
| gyldan-test-py | Recovered Python group | Clean |
| gyldan-testing | Recovered qualification group, lead-verified | R7-003 |
| gyldan-validator | Recovered Python group | Clean |

## Revision and verification limits

| Item | Result |
| --- | --- |
| Baseline | `adf41b7` on `main`, after the Round Six fixes |
| Revision reviewed | Root `6f4c2df` on `main`, with 28 members |
| Changes since baseline | Licensing files and packaging metadata in every member. Code changes only in gyldan-python (concept declarations, reviewed separately), Query's CI workflow, and the new standalone `gyldan` member. Evidence at `6f4c2df` therefore applies to the baseline. |
| Member pins at entry and exit | All 28 matched `gwz.conf/gwz.lock.yml` at both points. The only dirty member was `gyldan`, with another task's uncommitted documentation, which was left untouched. The root stayed at `6f4c2df`. The only untracked root file is this document. |
| Code changes | None. The only file written is this document, which is local and uncommitted. |
| Builds, tests, GitHub Actions | None in this session. The first session ran three runtime reproductions: R7-003, R7-007 and R7-008. |

R7-001's threshold of 16,665 operations comes from counting CBOR items in source
and fixtures. No reproduction ran. The proposed regression would settle the
exact count.

Several results depend on conditions or measurements the source cannot settle:

- R7-005 depends on platform writeback-error behaviour, as R6-002 does.
- R7-002's byte costs are layout estimates. Its rate and exhaustion threshold
  still need a measurement.
- R7-011 depends on a built artifact's imports.

Four dedicated reviewers (Engine, Files, B+ Tree, Catalog) were interrupted by a
rate limit and resumed from their saved state. The two recovered group reviews
covered nine members at lower depth than a dedicated reviewer. They are accepted
as written, as Round Six did with its recovered reports. Only the findings marked
**Lead** were re-traced by the lead.
