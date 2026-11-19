# Round Six targeted source review

19 November 2026. Reviewed workspace `8c448ff415facb8ad70050b0a13f1e785b1d3f17`
on `main`. All 27 member checkouts matched the [lockfile](../gwz.conf/gwz.lock.yml)
and were clean at entry. The exit check is recorded under
[Revision and verification limits](#revision-and-verification-limits).
Every proposed fix targets **alpha on `main`**. No backports are proposed.

This was a single-reviewer-per-member deep source review with no double-blind
loop. Fourteen member reviews and the Journal parent notes were recovered from
an interrupted session. Thirteen members (the eight pending, the four
interrupted, and Journal) received a fresh dedicated reviewer. The review lead
re-traced the strongest recovered findings. No builds, tests or GitHub Actions
ran, and no code was changed.

**Verdict: NO-GO.** One P1 finding remains. Durable overlay commits can make the
database unopenable on replay. Most P2 findings sit in the priority areas:
durable commit, reopen, storage identity, transaction visibility and provider
parity.

The **Check** column records how far each finding was verified:

- **Lead** means the review lead re-traced it in source.
- **Reviewer** means the dedicated reviewer confirmed it in source.
- **Plausible** means the code path is confirmed but the trigger or the impact
  depends on conditions the source cannot settle.

## Findings in priority order

### Durable commit, replay and reopen

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R6-001 | P1 | Engine | New | Lead | Replay refuses any ordinary overlay commit made while two visible concepts share a name. |
| R6-002 | P2 | Journal | New | Plausible | Reopen promotes an uncertain commit after a failed data sync whose cleanup also failed. P1 where failed writeback pages are marked clean. |
| R6-003 | P2 | Journal | New | Lead | A refused single `add` stays buffered and becomes durable at a later commit. |
| R6-004 | P2 | Python | New | Lead | Reading a sparse list inside a transaction renumbers its stored positions at commit. |
| R6-005 | P2 | Base, Engine | New | Lead | Engine stores intern IDs and record numbers in host byte order, against BASE-40. |
| R6-006 | P2 | Generations | New | Lead | Rewinding to a discarded mark expands a rolled-over segment's used extent. |
| R6-007 | P2 | Generations | New | Lead | After rollover, root validation accepts a pointer into rewound bytes. |
| R6-008 | P2 | Bigint, Engine | New | Lead | Validated bigint writes do a quadratic decimal conversion at commit and again on replay. |
| R6-009 | P2 | B+ Tree | Reopens R1-009 class | Reviewer | Mutation turns a damaged empty leaf or empty sibling branch into a valid-looking wrong tree. |
| R6-010 | P2 | B+ Tree | New | Reviewer | The fixed-key layout identity ignores key type and comparator. |
| R6-011 | P2 | B+ Tree | New | Reviewer | `lower_bound` trusts a damaged forward link and returns short ranges silently. |
| R6-012 | P2 | Validator | New | Plausible | The regex size limit depends on the platform's `sizeof(re2::Prog)`, so a validator committed on one platform can be refused on reopen on another. |

### Storage identity

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R6-013 | P2 | Catalog, Files | New | Lead | A staging-name symlink hides an external hard link to a writable journal. |
| R6-014 | P2 | Shared | New | Reviewer | Lazy child rebuild drops journal admissions still in use, so a replaced journal escapes SHR-66. |
| R6-015 | P2 | Shared | New | Reviewer | A failed rebuild lease upgrade marks Shared stale without retiring Engine's writers. |
| R6-016 | P2 | Mapped | New | Reviewer | A completing seal worker can make a healthy Shared transaction fail to open. |
| R6-017 | P2 | Mapped | New | Reviewer | Remapping a logically sealed segment loses its exact extent. |
| R6-018 | P2 | Files | New | Reviewer | Windows folder handles silently retarget after rename and recreation. |
| R6-019 | P2 | Files | New | Reviewer | Windows deletion clears the readonly guard on surviving hard links. |
| R6-020 | P2 | Files | New | Reviewer | Cleanup can report a competing entry's durability as confirmed. |
| R6-021 | P2 | Files | New | Reviewer | POSIX can shrink a file after another local handle maps it. |
| R6-022 | P2 | Files | New | Reviewer | Temporary identity lookup requires data access and can block on a FIFO. |

### Transaction visibility and session state

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R6-023 | P2 | Engine | New | Lead | Ending a rollback-only transaction in a stale session erases its retained view. |
| R6-024 | P2 | Engine | New | Lead | `at(change)` and live `at(version)` miss commits made by another Shared open. |
| R6-025 | P2 | Engine (Memory) | New | Reviewer | Fixed readers and writers race on the unit and endpoint registries. |
| R6-026 | P2 | Engine (Memory) | New | Reviewer | One child's uncertain commit blocks transactions on healthy siblings. |
| R6-027 | P2 | Engine (Memory) | New | Lead | A root-label allocation failure leaves an abandoned unit registered. |
| R6-028 | P2 | Engine (Memory) | New | Reviewer | POSIX fork discard still runs the caller's journal binding teardown. |
| R6-029 | P2 | Journal | New | Reviewer | The staging-failure proof is issued for transactions whose add never failed. |
| R6-030 | P2 | B+ Tree | Reopens R2-011 | Reviewer | `NodeView` captures no epoch, and `for_each_node` accepts a temporary context. |
| R6-031 | P2 | Grow List | New | Reviewer | A reentrant history-key comparison breaks GROW-20 append order. |
| R6-032 | P2 | Grow List | New | Reviewer | Inline storage reads entries whose lifetime the byte copy never started. |
| R6-033 | P2 | Store | New | Reviewer | PlainStore and TestStore resurrect a record removed from inside a clone hook. |
| R6-034 | P2 | Store | New | Lead | SharedStore commits duplicate allocation IDs after layout reentry. This is a testing provider. |

### Provider parity

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R6-035 | P2 | Shared Python | New | Reviewer | Stale sessions still open cached handles and new fixed views. |
| R6-036 | P2 | Shared Python, Core Python | New | Reviewer | `Handle.get_id()` returns a UUID, and the shared suite checks neither labels nor stale-session rules. |
| R6-037 | P2 | Core Python, Shared Python | New | Reviewer | PYC-7 is not enforced, and Shared Python runs a hand-picked subset of the suite. |
| R6-038 | P2 | Test Python | New | Reviewer | Property-definition writes that CORE-87 refuses are accepted. |
| R6-039 | P2 | Test Python | New | Reviewer | Removing an absent value succeeds silently, against CORE-59. |
| R6-040 | P2 | Core | New | Reviewer | Core does not decide whether an attached definition must stay complete, and the providers disagree. |
| R6-041 | P2 | Test Python | New | Reviewer | A merge reports a stale-session error in place of the commit I/O failure. |
| R6-042 | P2 | Test Python | New | Reviewer | After a commit I/O failure, other handles' writers are never released. |
| R6-043 | P2 | Python | New | Plausible | An I/O error from a read during the exit flush marks the handle permanently stale. |
| R6-044 | P2 | Shared Python | New | Reviewer | Inherited logging controls take bridge locks before the fork check. |

### Runtime, query and tooling

| ID | P | Member | Status | Check | Finding |
| --- | --- | --- | --- | --- | --- |
| R6-045 | P2 | Log | New | Reviewer | Replacing a retained exception can deadlock logging. |
| R6-046 | P2 | Log, Shared | New | Reviewer | Shared open diagnostics can change the native operation's outcome. |
| R6-047 | P2 | Query, Key Encoding | New | Reviewer | A custom interval with a two-part bound makes traversal loop indefinitely. |
| R6-048 | P2 | Query | New | Reviewer | Complete owner coverage does not prove that a field can narrow a single-value query. |
| R6-049 | P2 | Query | New | Reviewer | Per-entry intervals lose owners that satisfy independent keyed predicates. |
| R6-050 | P2 | Catalog | New | Reviewer | A valid ancestry chain makes every scan quadratic, against CAT-39. |
| R6-051 | P2 | GCI | Reopens R5-005 | Reviewer | An unstaged case-only rename sends the stale source spelling. |
| R6-052 | P2 | GCI | New | Reviewer | An interrupted refresh can leave a directory that blocks every retry. |
| R6-053 | P2 | GCI | New | Reviewer | A warm build can pass with the previous compiler ABI. |
| R6-054 | P2 | Python | New | Reviewer | The qualification tool resolves `gyldan-validator` from the public package index. |
| R6-055 | P2 | Testing | New | Plausible | Allocation probes ignore aligned `operator new` and other threads. |
| R6-056 | P2 | Testing | New | Reviewer | The shared source checker skips platform directories. |
| R6-057 | P2 | Files | New | Reviewer | POSIX recursive make rejects a search-only ancestor. |
| R6-058 | P2 | Files | New | Reviewer | ReFS opt-in misses a ReFS target mounted under NTFS parents. |
| R6-059 | P2 | Docs | New | Plausible | The docs present read-only reopen as a durability check, but SHR-56 lets it lag the journal. |

P3 findings are listed under [P3 findings](#p3-findings).

## P1

### R6-001 · Replay refuses durable overlay commits that see duplicate concept names

An overlay reads its parent live: `capture_unlocked` appends the parent's
current layers for any non-COW unit. Visible duplicate concept names are a
supported state. ENG-104 defines lookup as "the first match in the order a
listing of concepts yields them".

The duplicate arises as follows. Create concept `X` in an overlay, then create
a different concept `X` in its root. The root transaction validates only the
root's visible concepts, so it passes. The overlay now sees both.

Live commits validate only the prospective schema (`validate_pending_schema`).
Replay validates every ordinary transaction through `merge::validate` on its
recorded base. That function first scans the base's concept names and throws
`base::Damaged(inconsistent, "destination concept names")` on a duplicate. The
throw sits outside its own `try`, and the replay catch only handles `ValueError`
and `KeyError`.

So any ordinary overlay commit made while the duplicate is visible fails replay.
That includes the schema repair that renames `X` to `Y`, and it also includes an
unrelated value write. The commit is durably acknowledged and the database then
refuses to reopen.

**Repair:** replay should validate the transaction's own schema effect, as the
live path does. It should not run merge's destination-damage scan over the
recorded base. Alternatively, it should treat visible duplicates as a logical
state, not damage.

**Regression:** run a full-journal reopen of the sequence above, covering both
an unrelated value write and the rename. Verify that both commits replay and
that `X` and `Y` resolve as ENG-104 specifies.

[Live ancestry](../gyldan-engine/include/gyldan/engine/database.h#L122)
· [ENG-104](../gyldan-engine/dev-docs/REQUIREMENTS.md#L606)
· [Replay validation](../gyldan-engine/include/gyldan/engine/database.h#L2609)
· [Baseline name scan](../gyldan-engine/include/gyldan/engine/merge.h#L162)
· [Live schema check](../gyldan-engine/include/gyldan/engine/transaction.h#L348)

## P2 — durable commit, replay and reopen

### R6-002 · Reopen promotes a commit whose data sync failed

In this case, `commit` fails its data sync, and cleanup also fails (often from
the same device error), so the frames stay in the file. A fresh writer's
`prepare` finds the complete commit past the protected end, syncs, and writes a
slot that protects it. On platforms that mark failed writeback pages clean, that
later sync succeeds without the bytes being durable.

This contradicts JRN-35 ("A later successful sync never proves the failed one's
bytes were durable") and JRN-55. A later loss leaves a hole inside the protected
prefix, and full replay then stops at it.

**Repair:** in `prepare`, either rewrite the unprotected bytes with `write_at`
before the authorizing sync, or refuse with `untrusted_commit_boundary`.

**Regression:** use the memory crash model to simulate a failed sync whose bytes
stay readable but are not persisted, then reopen and crash. Assert that no slot
protects missing bytes. The existing data-barrier test covers only the case
where the data sync succeeded.

[Commit cleanup](../gyldan-journal/include/gyldan/journal/writer.h#L327)
· [Prepare promotion](../gyldan-journal/include/gyldan/journal/writer.h#L130)
· [JRN-35](../gyldan-journal/dev-docs/REQUIREMENTS.md#L185)

### R6-003 · A refused single add becomes durable

`WriterState::add` pushes the record into the buffer before the threshold
flush. Several calls in `flush` can throw before the append that stops the
writer: `next_chunk`, `encode_records`, `file.length()` and `encode_frame`. The
wrapper latches `staging_failed` only when the writer is already stopped. The
writer therefore stays healthy, the record stays buffered, and a later `commit`
re-encodes it.

The repro uses an injected `IoFault::length` during `T.add("r")`, followed by
`heal()` and `commit()`. The reader then returns `"r"` as committed. This
violates JRN-81 and breaks parity with `add_batch`, which prepares a candidate
first. Shared routes through `add_batch` and is not exposed.

**Repair:** implement `add` as a one-record `add_batch`.

**Regression:** run the repro, asserting that the writer is stopped, a staging
proof is available, and the record is absent after recovery.

[Single add](../gyldan-journal/include/gyldan/journal/writer.h#L189)
· [Flush](../gyldan-journal/include/gyldan/journal/writer.h#L170)
· [Wrapper](../gyldan-journal/include/gyldan/journal/writer.h#L440)
· [JRN-81](../gyldan-journal/dev-docs/REQUIREMENTS.md#L220)

### R6-004 · Reading a sparse list publishes a renumbered list

`_decode` packs list entries densely. Inside a mutable transaction, `_value`
stages that dense list as working state, and `_touch` records the sparse
provider entries as the baseline. At commit, the re-encoded dense list differs
from the baseline, so a stored `{0:a, 3:d}` is rewritten as `{0:a, 1:d}`. That
publishes a change and new history from a read alone, which breaks PY-83 and
PY-75.

A sparse list can arise through `merge_to_parent` with a per-entry
`PropertyKey`, or through entry-wise overlay removal. The reviewer confirmed
reachability through the public API, and the lead confirmed the staging
mechanism. This finding should rise to P1 once a test reproduces it.

**Repair:** stage collections on first mutation, not on read, or refuse sparse
lists by name.

**Regression:** merge a sparse list, read it in a transaction, exit, and assert
that the version and entries are unchanged.

[Decode](../gyldan-python/src/gyldan/objects.py#L370)
· [Stage on read](../gyldan-python/src/gyldan/objects.py#L396)
· [Baseline](../gyldan-python/src/gyldan/objects.py#L415)
· [Change set](../gyldan-python/src/gyldan/objects.py#L454)

### R6-005 · Stored numbers in host byte order

`PlainValue` accepts any trivially copyable standard-layout type, which
includes native multi-byte integers. Engine's `InternId` and `RecordNumber` are
`TypedNumber<…, std::uint64_t>`. Engine uses them as B+ Tree `FixedKeys`, which
persist `std::as_bytes(&key)`, as the `GrowHistory` key, and as the
`InternForward` value. They are therefore stored little-endian on x86 and ARM64.

BASE-40 says every number in store memory is big-endian. A big-endian host,
which BASE-46 admits, would misread history and intern IDs without raising
`Damaged`. Padded plain keys would also persist indeterminate bytes.

**Repair:** require unique object representations and exclude native
multi-byte arithmetic from `PlainValue`, then move these instantiations to
`Fixed`-backed types. Alternatively, amend BASE-40 deliberately.

**Regression:** add `static_assert`s on the concept, and an Engine golden-bytes
test for a stored record number.

[PlainValue](../gyldan-base/include/gyldan/base/plain_value.h#L17)
· [BASE-40](../gyldan-base/dev-docs/REQUIREMENTS.md#L115)
· [Engine types](../gyldan-engine/include/gyldan/engine/storage.h#L24)
· [Model instantiation](../gyldan-engine/include/gyldan/engine/storage.h#L85)
· [Raw key bytes](../gyldan-bplus-tree/include/gyldan/bplus_tree/fixed_keys.h#L61)

### R6-006 · Rewind can expand a rolled-over segment

The sequence takes place in a 64 KiB segment:

1. Allocate 24 KiB and save mark A.
2. Allocate 16 KiB and save mark B.
3. Rewind to A.
4. Allocate 40 KiB. This rolls over to the next segment.
5. Rewind to B. This succeeds, because B's segment precedes the frontier and
   still has a `used_` entry.

The final rewind sets the earlier segment's used end past the discarded bytes,
and a later publication seals them.

**Repair:** refuse an offset above the selected segment's actual used end.

**Regression:** run the sequence and assert that the refusal preserves both the
mark and the extent.

[Rewind](../gyldan-generations/include/gyldan/generations/allocation.h#L146)
· [Extent capture](../gyldan-generations/include/gyldan/generations/writer.h#L248)

### R6-007 · Rollover makes rewound data visible again

This follows the same sequence as R6-006. A root set to the 16 KiB allocation
before the rewind passes `publish`, because `below_mark` compares only against
the final segment and offset. The Heap allocation index also keeps the rewound
entry. Readers can then reach discarded bytes, and Mapped can publish a root
beyond the segment's sealed end.

**Repair:** validate roots and live checked access against each segment's
actual used end, and enforce the published end for closed segments.

**Regression:** keep a reference across a clean rollover, and check that a stale
root is refused before the durability hook runs.

[Root validation](../gyldan-generations/include/gyldan/generations/writer.h#L212)
· [Visibility](../gyldan-generations/include/gyldan/generations/store.h#L280)
· [Mapped seal bound](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1164)

### R6-008 · Validated bigint writes cost quadratic time at commit and replay

`format_decimal` divides the whole remaining magnitude once per nine digits,
which is O(d·n) and has no cap. Engine converts every bigint to decimal text
before evaluating a validator, both at commit and during replay validation.

Shared Python deliberately accepts integers of millions of digits through a
byte path. A 1 MiB magnitude costs on the order of 10^11 limb operations. A
single write can therefore stall the commit and every later reopen.

**Repair:** evaluate numeric rules without decimal text, or set a documented
size limit before conversion. Optionally, add a divide-and-conquer conversion
in Bigint.

**Regression:** validate a 1 MiB magnitude under a step or time budget.

[Formatter](../gyldan-bigint/include/gyldan/bigint/detail/decimal.h#L110)
· [Engine conversion](../gyldan-engine/include/gyldan/engine/schema.h#L244)
· [Python boundary](../gyldan-shared-py/native/integer_boundary.h#L2)

### R6-009 · Mutation repairs a damaged empty node into a wrong tree

`image()` accepts a zero-occupancy node, and only the root is checked. An
insert into a zeroed non-root leaf rewrites its slots, destroying any entries
still bound there. Erasing next to an empty left sibling branch merges it and
misaligns the fences by one child, which silently misroutes every key in the
first child. Inspection visits the empty leaf without complaint.

Reads already refuse an empty leaf. This is the leaf and sibling-branch
counterpart of R1-009.

**Repair:** refuse `count == 0` in `image()` for every reachable node.

**Regression:** zero a leaf's count, and separately a sibling branch's count.
Expect `Damaged` from insert, erase, `for_each_node` and `path_to`.

[Image](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L235)
· [Insert](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L289)
· [Sibling merge](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L819)

### R6-010 · Fixed-key layout identity ignores key type and comparator

The policy tag is only `Identity::value`, and `open()` compares only that tag.
`FixedKeys<B, u64>`, `FixedKeys<B, i64>` and `FixedKeys<B, u64, std::greater>`
share the default identity. A root written by one opens through another, and
binary search then runs over keys in the wrong order. Inserts commit out of
order, which violates BPT-8.

**Repair:** assert that the default identity is used only with `std::less`,
and fold a stable key descriptor into the identity.

**Regression:** a compile-time rejection test, and a test that cross-type opens
are refused.

[Identity](../gyldan-bplus-tree/include/gyldan/bplus_tree/fixed_keys.h#L6)
· [Open check](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L183)

### R6-011 · `lower_bound` trusts a damaged forward link

When the routed leaf has no entry at or above the probe, the code follows the
raw next link. A cleared link returns `end` while later keys exist. A redirected
link skips keys. Seek-then-scan cursors treat truncation as a normal end. Only
full scans from `begin()` detect it, which is what the existing test covers.

**Repair:** record the deepest ancestor with a right sibling during descent,
and require the link to equal that sibling's leftmost leaf.

**Regression:** a cleared-link test and a redirected-link test.

[Lower bound](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L547)
· [Cursor end](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L515)

### R6-012 · The validator regex limit differs between platforms

Validator sets RE2 `max_mem` to 2 MiB and maps `ErrorPatternTooLarge` to
`limit_exceeded`. Engine recompiles every stored validator when it reads a
schema and when it replays.

RE2 caps the forward program at `(max_mem*2/3 - sizeof(re2::Prog)) / sizeof(Inst)`
instructions. `Prog` ends with two `std::once_flag` members, which are 4 bytes
each in libstdc++ and 8 bytes each in the MSVC STL and libc++. The cap is
therefore one instruction higher on Linux/GCC than on Windows or macOS, and
32-bit builds differ further.

A pattern under 4,096 bytes that compiles to exactly the GCC cap installs on a
Pi or Linux build. That database then fails to open on Windows with
`invalid_validator`. The same split can occur between Engine and a Python wheel
built against a different standard library.

**Repair:** fix the limit as an instruction count that does not depend on the
platform. Either derive `max_mem` from `sizeof(Prog)` plus `K*sizeof(Inst)`
with a `static_assert`, or add an independent complexity limit. Document the
limit in VALIDATOR_SYNTAX.

**Regression:** add shared fixtures at K and K+1 instructions, run in both
providers on Windows and Pi.

[Memory limit](../gyldan-validator/src/primitives.cpp#L69)
· [Error mapping](../gyldan-validator/src/primitives.cpp#L141)
· [Engine recompilation](../gyldan-engine/include/gyldan/engine/schema.h#L258)
· [Documented limit](../gyldan-validator/dev-docs/VALIDATOR_SYNTAX.md#L164)

## P2 — storage identity

### R6-013 · A staging symlink hides an external hard link

`Catalog::scan` discounts every staging-named entry whose identity matches a
written file. `physical(TemporaryName)` opens the name with symlinks followed,
and no POSIX open in Files uses `O_NOFOLLOW`. A staging-named symlink to the
journal therefore discounts a real external hard link. The
`second_name_on_written_file` problem is then never raised, and Shared can
admit the journal for writing.

**Repair:** discount only entries that provably contribute a link to the
file. Use `lstat`-style metadata that refuses symlinks, which also addresses
R6-022.

**Regression:** a genuine staging hard link, and a staging symlink alongside an
external hard link.

[Scan](../gyldan-catalog/include/gyldan/catalog/catalog.h#L127)
· [Alias discount](../gyldan-catalog/include/gyldan/catalog/catalog.h#L185)
· [Temporary identity](../gyldan-files/include/gyldan/files/basic_folder.h#L99)
· [Shared admission](../gyldan-shared/include/gyldan/shared/discovery.h#L227)

### R6-014 · Lazy child rebuild drops live journal admissions

A full rebuild replaces the controller's factory and clears `admitted`, while
the public Engine still holds the original root entry. A later nested lookup
re-admits a byte-identical replacement journal at the same name without the
`files_replaced` refusal and retirement that SHR-66 requires.

**Repair:** preserve live admissions across private rebuilds.

**Regression:** set up a root, child A and grandchild B. Remove only A's derived
files, rebuild through `root.children()`, replace the root journal, then call
`A.children()`.

[Rebuild reset](../gyldan-shared/include/gyldan/shared/native_open.h#L1585)
· [Admission](../gyldan-shared/include/gyldan/shared/native_open.h#L299)
· [SHR-66](../gyldan-shared/dev-docs/REQUIREMENTS.md#L575)

### R6-015 · Failed rebuild lease upgrade leaves Engine writers held

Two writable sessions can both release their shared open lease to rebuild. The
loser fails both the exclusive request and the shared reacquisition, marks
Shared's control stale, and throws `busy`. Engine never receives the
admission-loss signal. An unrelated transaction therefore keeps its writer, and
live handles never enter retained-read mode. The failed-downgrade path has the
same gap.

**Repair:** route loss of open authority through Engine retirement while
preserving the original refusal.

[Lease transitions](../gyldan-shared/include/gyldan/shared/native_open.h#L572)
· [Engine retirement](../gyldan-engine/include/gyldan/engine/database.h#L743)

### R6-016 · A completing seal worker can fail transaction startup

The writer maps historical segments before it loads the frontier. It reads each
seal through a read-only handle, then reopens writable if the seal was absent.
If the independent worker seals and protects the file in between, the writable
reopen fails and transaction start propagates the error.

**Repair:** establish the published frontier under writer authority before
eager historical attachment.

**Regression:** a paused-interleaving process test.

[Initial open](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L607)
· [Reopen](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L369)
· [Seal authority](../gyldan-shared/include/gyldan/shared/seal_executor.h#L95)

### R6-017 · Remapping a logically sealed segment loses its exact extent

When a seal job is still queued, unmap and reattachment restore full physical
capacity as the view bound. The view nevertheless reports the segment as
sealed, and worker completion does not restore the bound.

**Repair:** preserve the pending extent across a remap and reconcile it with
the disk seal under the seal mutex.

**Regression:** extend the existing remap test with a delayed seal.

[Extent](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1163)
· [Reattachment](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L403)
· [Completion](../gyldan-mapped/include/gyldan/mapped/segment_files.h#L1345)
· [Remap test](../gyldan-mapped/tests/mapped_test.cpp#L635)

### R6-018 to R6-022 · Files identity and durability gaps

The Files reviewer confirmed each of these in source.

- **R6-018.** After `A` is renamed and recreated, a retained Windows folder
  handle lists, opens and locks objects in the replacement.
  **Repair:** use handle-relative operations.
  [Contract](../gyldan-files/dev-docs/API.md#L236)
  · [Windows open](../gyldan-files/platform/windows/native_operations.cpp#L253)
- **R6-019.** Removing a hard-link alias clears the readonly attribute of the
  physical file, and restores it only on failure.
  **Repair:** use a handle-bound ignore-readonly disposition.
  [Windows removal](../gyldan-files/platform/windows/native_operations.cpp#L332)
- **R6-020.** A competitor publishes between the cleanup barrier and the final
  observation, and the barrier is then attached to the competitor's identity.
  **Repair:** attach confirmation only to an absent observation.
  [Cleanup observation](../gyldan-files/include/gyldan/files/basic_folder.h#L203)
- **R6-021.** Alias truncation sees zero mappings, another open then maps the
  file, and truncation resumes. Access past the new end of file can fault.
  **Repair:** serialize map creation and resize by physical identity.
  [Truncate](../gyldan-files/include/gyldan/files/basic_file.h#L168)
  · [POSIX map](../gyldan-files/platform/posix/native.inc#L459)
- **R6-022.** Temporary identity lookup opens the staging name for reading. An
  unreadable staging file fails the lookup, and a FIFO can block it.
  **Repair:** use metadata-only lookup and refuse unsupported types without
  blocking.
  [Temporary identity](../gyldan-files/include/gyldan/files/basic_folder.h#L99)
  · [POSIX open](../gyldan-files/platform/posix/native.inc#L227)

## P2 — transaction visibility and session state

### R6-023 · A rollback-only end call erases a stale session's retained view

A staging failure latches overlay A as rollback-only. A commit I/O failure on
sibling B then retires the session. A's `commit()` or `rollback()` runs the
non-writing `check()`, then `acknowledge`, which resets `retained` before the
writing staleness check in `writable()` can refuse. The next read falls through
to `capture()` and returns live ancestry.

**Repair:** check staleness before acknowledging, and never drop `retained`
from a stale session.

**Regression:** use two siblings and advance the root through a fresh session.
Assert that both end calls refuse and that an unread inherited value still comes
from the retained view.

[End calls](../gyldan-engine/include/gyldan/engine/database.h#L1423)
· [Acknowledge](../gyldan-engine/include/gyldan/engine/database.h#L812)
· [Read fallback](../gyldan-engine/include/gyldan/engine/database.h#L678)

### R6-024 · Historical lookup misses another open's commits

`at(change)` and live `at(version)` call `historical()`, which searches
`unit->history` without `refresh_unlocked`. By contrast, `closure()` refreshes.
When the first call after an independent writer commits is one of these, the
lookup raises `unknown_change`. The existing fixture masks this, because a
scalar read runs first.

**Repair:** refresh under the metadata lock before the checkpoint lookup, while
keeping fixed handles bounded.

**Regression:** call each overload first in the independent-open test.

[Lookup](../gyldan-engine/include/gyldan/engine/database.h#L1321)
· [Checkpoint search](../gyldan-engine/include/gyldan/engine/database.h#L145)
· [Fixture](../gyldan-shared/tests/public_api_test.cpp#L234)

### R6-025 to R6-028 · Engine session faults surfaced by the Memory review

- **R6-025.** Two races exist.
  - A fixed root reader enumerating a child inserts a same-session endpoint
    while the writer traverses the endpoint map to prepare failure views.
  - A transaction reads the shared unit map while an independent writer adopts
    a child.

  This breaks MEM-10.
  **Repair:** lock registry lookup and mutation, and qualify both combinations
  under ThreadSanitizer.
  [Child enumeration](../gyldan-engine/include/gyldan/engine/database.h#L1387)
  · [Endpoint backup](../gyldan-engine/include/gyldan/engine/database.h#L667)
  · [Adoption](../gyldan-engine/include/gyldan/engine/database.h#L1920)
- **R6-026.** Child enumeration registers every sibling. Starting a
  transaction on a healthy sibling then refreshes all registered endpoints, and
  an uncertain child's recovery check rejects the transaction with
  `rebuilding`.
  **Repair:** prepare unrelated backups from the last admitted publications.
  [Recovery check](../gyldan-engine/include/gyldan/engine/database.h#L365)
  · [Failure views](../gyldan-engine/include/gyldan/engine/database.h#L705)
- **R6-027.** `root_name = std::string(name)` can throw after `units.emplace`
  and outside the cleanup `try`. A retry can then return a root while the
  registry still names the abandoned empty unit.
  **Repair:** prepare the label first and check the result of `emplace`.
  [Root registration](../gyldan-engine/include/gyldan/engine/database.h#L1832)
- **R6-028.** Fork discard suppresses the inherited attempt, but final session
  release still destroys the caller's journal binding in the child. MEM-14
  requires the opposite.
  **Repair:** quarantine the inherited journal ownership as well.
  [Journal ownership](../gyldan-engine/include/gyldan/engine/database.h#L580)
  · [Fork discard](../gyldan-engine/include/gyldan/engine/database.h#L826)
  · [MEM-14](../gyldan-memory/dev-docs/REQUIREMENTS.md#L106)

### R6-029 · The staging-failure proof is issued without a staging failure

The wrapper records `staging_failed = id_` for any throw while the writer is
stopped. That includes the `writer_stopped` refusal a sibling transaction gets
after a commit-phase failure. The API says commit-phase failures cannot
manufacture this proof. A second refusal also overwrites the first proof.
Shared is not exposed.

**Repair:** issue the proof only on a healthy-to-stopped transition within that
call, and never overwrite an existing proof.

[Wrapper](../gyldan-journal/include/gyldan/journal/writer.h#L444)
· [API](../gyldan-journal/dev-docs/API.md#L116)

### R6-030 to R6-034 · Lifetime and reentrancy

- **R6-030.** `NodeView` stores no epoch. A retained writer view silently reads
  the newer structure, and after retirement it reports `Damaged` instead of
  `invalidated`. `for_each_node` also lacks the deleted rvalue-context overload
  that R2-011 added to `path_to`.
  **Repair:** capture and check the epoch, and add the deleted overloads.
  [Node view](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L596)
  · [for_each_node](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L649)
- **R6-031.** `GrowHistory::append` evaluates the user's key comparison with no
  read guard. A nested append installs a larger key first, and the outer append
  then lands after it. Lookups then run on an unpartitioned history.
  **Repair:** run the comparison under the list guard, or refuse with
  `reentrant_append` if the length changed.
  [Append](../gyldan-grow-list/include/gyldan/grow_list/grow_history.h#L171)
- **R6-032.** `inline_entry` admits plain values that are not implicit-lifetime,
  for example `ImmovablePlainValue` in the radix tests. Inline reads then
  `launder` bytes in which no object exists.
  **Repair:** require implicit lifetime, and route other types through
  `Payload`.
  [Eligibility](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L170)
  · [Slot copy](../gyldan-grow-list/include/gyldan/grow_list/detail/slot.h#L60)
  · [Read](../gyldan-grow-list/include/gyldan/grow_list/grow_list.h#L276)
- **R6-033.** A clone hook removes its own source, and the outer first write
  then installs its clone in the cleared cell.
  **Repair:** guard same-writer removal during preparation.
  [Clone and install](../gyldan-store/include/gyldan/store/plain_store.h#L525)
  · [Remove](../gyldan-store/include/gyldan/store/plain_store.h#L621)
- **R6-034.** `allocate_object` captures the ID and cursor before running the
  caller's `make()`. A nested allocation commits the same ID, and the outer
  reference then fails with `no_object`. Only the SharedStore testing provider
  is affected.
  **Repair:** extend the PlainStore reentry guard to SharedStore.
  [Reservation](../gyldan-store/include/gyldan/store/testing/shared_store.h#L457)

## P2 — provider parity

### R6-035 · Shared Python stale sessions still open handles and views

After a commit I/O failure, `get_handle("main")` returns its cached wrapper
without native admission. `snapshot()` and `at()` can also create fresh fixed
handles. PYC-39 and CORE-143 require new views to refuse with
`stale_after_io_failure`, and Test Python does refuse.

**Repair:** route cached lookup and both view kinds through native admission,
while keeping internal captures for retained reads.

[Root cache](../gyldan-shared-py/src/gyldan_shared/provider.py#L120)
· [Native dispatch](../gyldan-shared-py/native/core_provider.h#L688)
· [PYC-39](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L277)

### R6-036 · `get_id()` returns a UUID, and the suite cannot catch it

Core Python maps `Handle.get_id` to the label. Shared Python returns the UUID
text. The shared bootstrap case never checks the label, and the shared suite
has no case for PYC-37, 38, 39, 41 or 45, even though the required-test list
names them. That gap is why R6-035 and this finding went unnoticed.

**Repair:** return `label()`, and assert the label in the bootstrap case. Add
`reopen_factory` and `commit_fault` hooks to the suite, and move Test Python's
stale-session regressions into it.

[Native return](../gyldan-shared-py/native/core_provider.h#L670)
· [Requirement](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L539)
· [Bootstrap case](../gyldan-core-py/src/gyldan_core/conformance/cases.py#L47)
· [Required tests](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L596)

### R6-037 · PYC-7 is not enforced

PYC-7 says the whole suite runs against an implementation named in one place.
Shared Python runs `ModelCases` and `QueryCases`, copies three `LayerCases`
methods, and runs no `CatalogCases`. It also asserts an "unsupported" refusal
for multiple parents, which PYC-40 requires. The Core Python docs name
`gyldan-python` as the second runner, but that member imports no conformance
cases.

**Repair:** provide one aggregate conformance entry point with explicit
capability gates, decide whether PYC-40 binds Shared Python, and run
`CatalogCases`.

[PYC-7](../gyldan-core-py/dev-docs/REQUIREMENTS.md#L42)
· [Shared Python wiring](../gyldan-shared-py/tests/test_core_provider.py#L21)

### R6-038 · Test Python accepts CORE-87 refusals

`_validate_assignment` refuses a key only on the `validator` field. Keyed
writes to `name`, `required`, `default` and `property_type` therefore commit,
through both `set` and the builder. Topology validation skips detached
definitions that have no validator, so a bogus `property_type` or a mistyped
`default` also commits. Engine refuses each of these when the call is made.
Two reviewers confirmed this independently.

**Repair:** validate every write to a `property` instance the way Engine does,
whether or not it is attached.

**Regression:** add a shared conformance case.

[Assignment guard](../gyldan-test-py/src/gyldan_testing/schema.py#L276)
· [Topology scope](../gyldan-test-py/src/gyldan_testing/schema.py#L226)
· [Engine](../gyldan-engine/include/gyldan/engine/schema.h#L499)
· [CORE-87](../gyldan-core/dev-docs/REQUIREMENTS.md#L564)

### R6-039 · Test Python silently accepts removal of an absent value

`_remove` returns early. Engine raises `KeyError(missing_value)`, and Shared
Python maps that to `NotThere`. CORE-59 requires a key error. The randomized
suite deliberately generates only valid removals, and only Shared Python tests
the refusal.

**Repair:** raise `NotThere`, validate a non-empty name first, and move the
refusal test into the shared suite.

[Remove](../gyldan-test-py/src/gyldan_testing/storage.py#L249)
· [CORE-59](../gyldan-core/dev-docs/REQUIREMENTS.md#L523)
· [Suite exclusion](../gyldan-core-py/src/gyldan_core/conformance/query_cases.py#L230)

### R6-040 · Core leaves attached-definition completeness undecided

The providers disagree on four points.

- **Name.** Engine takes a definition's name from its attachment key and never
  reads the stored `name`. Test Python requires the two to match.
- **Missing `required`.** Engine treats it as optional. Test Python refuses it.
- **Removing `property_type`.** Engine refuses at commit. Test Python refuses
  when the call is made.
- **R5-004 bypass.** A plain keyed write to `properties` attaches a definition
  without `required`, which bypasses the R5-004 check in `use_property`.

CORE-8 favours Engine on `required`: an unapplied required flag "refuses
neither a write nor a commit". Open decision 2 leaves the name question
unresolved.

**Repair:** resolve open decision 2, and state when each attached-definition
check runs. Then align Engine, Test Python and Shared Python, or narrow PYC-22.
On current text, Test Python should treat a missing `required` as optional,
which resolves the Shared Python reviewer's P3 parity claim.

[Open decision 2](../gyldan-core/dev-docs/REQUIREMENTS.md#L1182)
· [CORE-8](../gyldan-core/dev-docs/REQUIREMENTS.md#L102)
· [Engine default](../gyldan-engine/include/gyldan/engine/schema.h#L171)
· [Test Python check](../gyldan-test-py/src/gyldan_testing/schema.py#L116)

### R6-041 and R6-042 · Test Python commit-failure handling

- **R6-041.** The commit `OSError` path marks the session stale but leaves
  `parent._tx` set. The merge's cleanup `rollback()` is then refused as stale,
  and that refusal replaces the I/O error.
  **Repair:** re-raise the `OSError` unchanged.
  [Merge](../gyldan-test-py/src/gyldan_testing/merge.py#L136)
  · [Commit handler](../gyldan-test-py/src/gyldan_testing/storage.py#L461)
- **R6-042.** Only the failing handle releases its writer. Other handles'
  rollbacks are refused as stale, and close skips cleanup. A fresh session that
  shares the owner then gets `WriterBusy`, which breaks CORE-143.
  **Repair:** release every writer in the session when it goes stale, while
  keeping `_tx` for retained reads.
  [Commit handler](../gyldan-test-py/src/gyldan_testing/storage.py#L465)
  · [Close](../gyldan-test-py/src/gyldan_testing/storage.py#L78)
  · [CORE-143](../gyldan-core/dev-docs/REQUIREMENTS.md#L165)

### R6-043 · Exit-flush read errors mark the object handle stale

`_flush()` and `commit()` share one `except OSError` block. A plain read
`OSError` during the flush therefore sets `_stale` and skips rollback, which
leaves the provider transaction and its writer open. PY-107 excludes arbitrary
read I/O errors from the commit-failure rule.

**Repair:** flush outside the commit I/O `try`.

[Exit](../gyldan-python/src/gyldan/objects.py#L579)
· [PY-107](../gyldan-python/dev-docs/REQUIREMENTS.md#L500)

### R6-044 · Logging controls lock before the fork check

The public logging control bypasses the session's PID check and takes the
bridge mutexes before Shared's process check. A child receives a generic
`RuntimeError` instead of `NotAllowed("forked")`. If the mutex was held at
fork, the child can block. Capsule destruction has the same ordering problem.

**Repair:** check the process first.

**Regression:** add POSIX regressions for the plain refusal and for a fork
during reconfiguration.

[Control](../gyldan-shared-py/src/gyldan_shared/provider.py#L128)
· [Bridge lock](../gyldan-shared-py/native/module.cpp#L1026)
· [SHR-95](../gyldan-shared/dev-docs/REQUIREMENTS.md#L709)

## P2 — runtime, query and tooling

- **R6-045.** `State::fail` assigns the new failure while holding
  `failure_mutex_`. Destroying the previous exception there can call
  `last_failure()` and self-deadlock.
  **Repair:** retire the old failure after unlocking.
  [Failure replacement](../gyldan-log/include/gyldan/log/runtime.h#L94)
- **R6-046.** Shared's open and create diagnostics allocate a category through
  `logging->logger("shared")` before the macro's catch boundary. An allocation
  failure can mask the native exception or turn completed work into a failure.
  **Repair:** cache the category before native work.
  [Call sites](../gyldan-shared/include/gyldan/shared/database.h#L248)
  · [Macro boundary](../gyldan-log/include/gyldan/log/macros.h#L20)
- **R6-047.** A custom policy can return a two-part lower bound such as
  `[false_part + absent_part, end_of_prefix(true_part))`. The seek then lands on
  the same key repeatedly, and the default step budget of zero makes that loop
  unbounded. Key Encoding confirms the whole-key ordering. The contract Query
  relies on, that every bound is exactly one part, is not written down (P3
  below). Query's comment that `none` sorts first is also wrong for descending
  keys.
  **Repair:** validate custom bounds against the supported shapes, and require
  every seek to advance.
  [Interval](../gyldan-query/include/gyldan/query/key_space.h#L86)
  · [Traversal](../gyldan-query/include/gyldan/query/traversal.h#L129)
- **R6-048.** The planner matches index fields by name. A complete per-entry
  `x` index can exclude an owner whose single `x` is `42`.
  **Repair:** require a canonical single-value projection before using default
  intervals.
  [Field matching](../gyldan-query/include/gyldan/query/plan.h#L87)
- **R6-049.** Intersecting disjoint per-entry intervals on one field produces
  an empty exact plan, even for owners that satisfy both keyed leaves.
  **Repair:** widen multi-entry leaves until owner-level composition exists.
  [Conjunction](../gyldan-query/include/gyldan/query/plan.h#L124)
- **R6-050.** The cycle check walks ancestors separately from each unit, so an
  N-unit chain costs N(N−1)/2 edge visits per scan.
  **Repair:** use one iterative strongly-connected-components pass.
  [Cycle check](../gyldan-catalog/include/gyldan/catalog/inventory.h#L556)
  · [CAT-39](../gyldan-catalog/dev-docs/REQUIREMENTS.md#L198)
- **R6-051.** On a case-insensitive controller, Git supplies the old indexed
  spelling, and the archive keeps that name. The same capture path refuses a
  tracked file that was replaced by a directory. This is the controller-side
  sibling of R5-005, whose worker trace now holds.
  **Repair:** resolve the actual directory-entry spelling.
  [Capture](../gyldan-gci/src/gyldan_gci/cli.py#L53)
- **R6-052.** Stale-path pruning stops at a missing descendant, so an empty
  owned parent directory blocks installing a file at that path.
  **Repair:** keep pruning past absent descendants.
  [Pruning](../gyldan-gci/src/gyldan_gci/worker.py#L333)
- **R6-053.** After a warm preset-only change from `-m64` to `-m32`, CMake
  restores the cached ABI result. GCI accepts the old probe and then builds and
  tests x86.
  **Repair:** require fresh ABI evidence whenever the effective flags change.
  [ABI evidence](../gyldan-gci/src/gyldan_gci/worker.py#L498)
- **R6-054.** The tool builds wheels with `--no-deps` and omits
  `gyldan-validator`, which Test Python now imports at load time. Pip resolves
  it from the default index, and stale wheels are never cleared. Recorded
  qualification counts predate the dependency.
  **Repair:** build the validator wheel, clear old wheels, and install with
  `--no-index`.
  [Tool](../gyldan-python/tools/check.py#L30)
  · [Dependency](../gyldan-test-py/pyproject.toml#L11)
  · [Correct pattern](../gyldan-shared-py/tools/check.py#L43)
- **R6-055.** Seven members keep their own copy of the allocation probe. Each
  replaces only the unaligned and nothrow `operator new` forms, and each counts
  per thread. Store, Generations and Mapped production code uses aligned `new`,
  so their zero-allocation tests and failure sweeps cannot see those
  allocations.
  **Repair:** provide one shared probe in gyldan-testing that covers every form
  and counts per process.
  [Store probe](../gyldan-store/tests/allocation_probe.cpp#L12)
  · [Aligned use](../gyldan-generations/include/gyldan/generations/heap_segments.h#L34)
- **R6-056.** The checker's inventory is only `include/` and `tests/`. Files
  platform sources, Memory platform headers and Core's generated `.hpp` files
  are never checked, although DESIGN requires every platform directory.
  **Repair:** let each member declare its source roots.
  [Inventory](../gyldan-testing/checks/check_source_rules.py#L7)
  · [Requirement](../gyldan-testing/dev-docs/DESIGN.md#L381)
- **R6-057.** On `EEXIST`, `mkdir` requires list access before the common
  permission exception runs.
  **Repair:** check the directory type without list access.
  [POSIX mkdir](../gyldan-files/platform/posix/native.inc#L183)
- **R6-058.** An empty ReFS volume mounted under NTFS has no ReFS parent
  route, so the target itself is never classified.
  **Repair:** classify the target independently.
  [Preparation](../gyldan-files/include/gyldan/files/basic_folder.h#L479)
- **R6-059.** The recipes and operations pages present read-only reopen as the
  way to check persisted data. SHR-56 lets a read-only open serve the last
  published state, behind durable journal records. A reader can wrongly
  conclude a commit was lost and retry it.
  **Repair:** state SHR-56, and direct readers to `transaction_outcome`.
  [Recipe](../gyldan-docs/docs/recipes/reopen.md#L20)
  · [SHR-56](../gyldan-shared/dev-docs/REQUIREMENTS.md#L468)

## P3 findings

### Earlier-alpha compatibility (AGENTS.md policy)

| ID | Member | Finding | Anchor | Repair |
| --- | --- | --- | --- | --- |
| R6-060 | Mapped, Docs | The production reader still accepts major version 1 segments. The Mapped API, `SEALED_REPLAY.md` and the bundled docs promise v1 stays readable and keep the legacy `prepare_ready` wrappers. | [Registration](../gyldan-mapped/include/gyldan/mapped/segment_header.h#L195) · [Docs](../gyldan-mapped/dev-docs/SEALED_REPLAY.md#L9) | Drop the v1 reader and wrappers, assert that v1 is refused, and add the alpha policy to the docs' compatibility page. |
| R6-061 | Files | The staging-name parser still decodes v1 names. The reviewer rated this P2. | [Decoder](../gyldan-files/include/gyldan/files/names.h#L47) · [API](../gyldan-files/dev-docs/API.md#L257) | Remove the v1 decoder, its tests and its documentation. |
| R6-062 | Core Python | The `conditions` compatibility module, the first-version `leaf(Look, test)` form and the unused `HandleId` remain. Consumers are the shared suite, Core Python and Test Python tests, gyldan-python's `Look.property_name` use, and the bundled docs copy. | [conditions.py](../gyldan-core-py/src/gyldan_core/conditions.py#L1) · [query.py](../gyldan-core-py/src/gyldan_core/query.py#L164) | Delete them, update every consumer and both doc passages, and assert that the old forms fail. |

### Correctness hardening

| ID | Member | Finding | Anchor |
| --- | --- | --- | --- |
| R6-063 | Core | `RecordedUnit` accepts `SetStore` inside a merge unit, and Engine replay applies it, against CORE-66 and CORE-112. | [Recorded unit](../gyldan-core/include/gyldan/core/recorded_unit.h#L38) · [Replay queue](../gyldan-engine/include/gyldan/engine/database.h#L2541) |
| R6-064 | Test Python | A default is accepted on an `unknown`-typed definition, against CORE-88. An empty store property name is accepted, against CORE-58. | [Default check](../gyldan-test-py/src/gyldan_testing/schema.py#L132) · [Store name](../gyldan-test-py/src/gyldan_testing/storage.py#L392) |
| R6-065 | B+ Tree | The public `prepare_insert_reference` bypasses `CanonicalKey` domain admission. | [Adoption](../gyldan-bplus-tree/include/gyldan/bplus_tree/bplus_tree.h#L769) |
| R6-066 | Store | Checked fixed access admits a different untagged type of equal size and alignment. | [TestStore check](../gyldan-store/include/gyldan/store/plain_store.h#L453) |
| R6-067 | Radix Map | A damaged look-aside root reads a typed `Head` before checking its kind on unchecked PlainStore. Visitation orders custom dense keys by `operator<` instead of by number. | [Open](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L76) · [Visit merge](../gyldan-radix-map/include/gyldan/radix_map/look_aside_map.h#L396) |
| R6-068 | Log | A failed queue allocation can run a snapshot finalizer while holding the queue mutex. | [Queue admission](../gyldan-log/include/gyldan/log/runtime.h#L104) |
| R6-069 | Query | Filtered execution deduces the held type from an rvalue cursor and rejects valid `OrderedIndex` bindings. | [Executor](../gyldan-query/include/gyldan/query/executor.h#L139) |
| R6-070 | GCI | A later run unlinks or overwrites JUnit XML that an earlier summary references. | [Publication](../gyldan-gci/src/gyldan_gci/worker.py#L674) |
| R6-071 | Base | `holds_no_address` misses `std::array`, `pair`, `optional` and `atomic` of pointers. Base's checked byte codec is unused, while Journal and Catalog decode with unchecked helpers. A negative `ShiftCount` is undocumented undefined behaviour. The word size is defined twice. | [Store object](../gyldan-base/include/gyldan/base/store_object.h#L24) · [Journal helpers](../gyldan-journal/include/gyldan/journal/types.h#L173) |
| R6-072 | Python | `install_folders` is not atomic, and a partial install never repairs itself. | [Folders](../gyldan-python/src/gyldan/folders.py#L35) |
| R6-073 | Testing | The checker reads a digit separator as a character literal. `reason_of` binds to the class that declares the accessor. Memory and Object Table skip checks silently when support is absent. Store installs a header that needs gyldan-testing and GoogleTest, but its package config does not declare them. | [Tokenizer](../gyldan-testing/checks/check_source_rules.py#L11) · [reason_of](../gyldan-testing/include/gyldan/testing/reason.h#L9) |
| R6-080 | Validator | Native error codes for documents that are invalid in two ways depend on unspecified argument evaluation order, and native depth counting differs from Python's. Engine collapses both to `invalid_validator`. The member also has no REQUIREMENTS document. | [Operand parse](../gyldan-validator/src/validator.cpp#L630) · [Depth](../gyldan-validator/src/validator.cpp#L753) · [Python](../gyldan-validator/python/gyldan_validator/__init__.py#L358) |

### Contracts, coverage and documentation

| ID | Member | Finding | Anchor |
| --- | --- | --- | --- |
| R6-074 | Key Encoding | The per-part bound rule Query depends on is unwritten. `make_range` throws a bare `std::invalid_argument`, against KEY-1. No API skips a part without decoding it. Coverage gaps: no mutation test, thin KEY-31 bounds, integer-only `make_range`, missing extended and descending vectors. | [Bounds](../gyldan-key-encoding/include/gyldan/key_encoding/bounds.h#L31) · [Design](../gyldan-key-encoding/dev-docs/DESIGN.md#L278) |
| R6-075 | Core, Core Python | Open decisions 4 and 12 are already implemented. The bootstrap list in DESIGN is incomplete. The required CORE-59 and CORE-86–98 tests are not in either suite. The R5-003 shared case never reopens. | [Tests required](../gyldan-core/dev-docs/REQUIREMENTS.md#L1055) · [R5-003 case](../gyldan-core-py/src/gyldan_core/conformance/cases.py#L123) |
| R6-076 | Docs | The stale-session rules are undocumented. "No force flag" contradicts the ReFS opt-in. Generated CLI and Python references predate ReFS. 89 of 266 bundled files differ from HEAD. Status pages still call committed work uncommitted or ongoing, and the Windows 10 row reflects a Windows 11 run. Validator is missing from the member map, including the workspace `repo-map.svg`. Fork advice promises a fresh session in a non-exec child. | [Errors](../gyldan-docs/docs/operations/errors.md#L56) · [Status](../gyldan-docs/docs/releases/status.md#L7) · [Overview](../gyldan-docs/docs/architecture/overview.md#L10) |
| R6-077 | Python | The README and IMPLEMENTATION say native Core handles are unimplemented. `for_query` is a dead parameter. `_hierarchy_key` is recomputed on every read. | [README](../gyldan-python/README.md#L25) · [Hierarchy](../gyldan-python/src/gyldan/objects.py#L57) |
| R6-078 | Bigint | DESIGN describes single-digit parse and format, capacity checks, and significand extraction that the code does not use. | [Design](../gyldan-bigint/dev-docs/DESIGN.md#L165) |
| R6-079 | Generations, Object Table, B+ Tree | Coding standard issues: a doubled blank line, raw revision-state literals, and a bare `std::uint64_t` epoch in an interface. | [Generations test](../gyldan-generations/tests/generation_test.cpp#L653) · [Address index](../gyldan-object-table/include/gyldan/object_table/detail/address_index.h#L24) · [Binding](../gyldan-bplus-tree/include/gyldan/bplus_tree/binding.h#L154) |

## Prior findings at the reviewed revision

| ID | Result |
| --- | --- |
| R5-001, R5-002 | Source-resolved for their reported triggers. R6-014 and R6-015 cover other admission paths. |
| R5-003, R4-001 | Holds in Engine and Test Python. The shared case lacks a reopen check (R6-075). |
| R5-004 | Holds for `use_property`. A plain keyed `properties` write can bypass it (R6-040). |
| R5-005 | The worker trace holds. The controller sibling is reopened as R6-051. |
| R5-006 | The workspace README is resolved. The same staleness class remains in gyldan-docs (R6-076). |
| R4-002 | No regression in the traced paths. See R6-014 and R6-015. |
| R4-003 | Holds. |
| R4-006 | Holds. The value-limits test links Engine, which links Validator. |
| R4-004, R4-005, R4-009 | Hold for their reported triggers. |
| R4-007 | Holds for ordinary macros. R6-046 is a separate call-site issue. |
| R4-010, R4-011 | Hold. |
| R3-009, R3-013, R1-006 | Hold in gyldan-python. |
| R2-011 | Holds for `path_to`. Reopened for `for_each_node` (R6-030). |
| R1-009 | Holds for branches in inspection. The leaf and sibling-branch class is reopened as R6-009. |
| R1-010, R2-012, R2-013, R2-014 | Hold. |
| R1-004 | The Journal side holds. |
| R1-003, R1-007 | Hold in Generations. |
| R1-005, R2-007 | Hold in Query. |
| R1-016, R1-017 | Hold in gyldan-testing. The vendored copy in Docs predates them. |
| R3-015 | Not rechecked, because the formatter was outside the read-only rules. |

These previously recorded follow-ups remain open and are not counted as new:

- the Shared `DerivedRepair` fallback
- the JournalRouter attempt-open path that opens by name without an identity
  check
- the Files fork policy
- opt-in B+ Tree stored-state coverage

## Per-member coverage

**Recovered** means the reviewer report was written before the interruption at
the same pins. **Round Six reviewer** means a dedicated reviewer ran in this
session.

| Member | Reviewer | Findings |
| --- | --- | --- |
| gyldan-base | Round Six reviewer | R6-005, R6-071 |
| gyldan-bigint | Round Six reviewer | R6-008, R6-078 |
| gyldan-bplus-tree | Round Six reviewer (recovered candidates verified) | R6-009–R6-011, R6-030, R6-065, R6-079 |
| gyldan-catalog | Recovered, lead-verified R6-013 | R6-013, R6-050 |
| gyldan-core | Round Six reviewer (recovered candidate verified) | R6-038, R6-040, R6-063, R6-075 |
| gyldan-core-py | Round Six reviewer (recovered candidate verified) | R6-036, R6-037, R6-062, R6-075 |
| gyldan-docs | Round Six reviewer, sampled by priority | R6-059, R6-060, R6-076 |
| gyldan-engine | Recovered, lead-verified | R6-001, R6-023, R6-024 |
| gyldan-files | Recovered | R6-018–R6-022, R6-057, R6-058, R6-061 |
| gyldan-gci | Recovered | R6-051–R6-053, R6-070 |
| gyldan-generations | Recovered, lead-verified | R6-006, R6-007, R6-079 |
| gyldan-grow-list | Round Six reviewer (recovered candidates verified) | R6-031, R6-032 |
| gyldan-journal | Round Six reviewer (parent candidate verified, lead-verified) | R6-002, R6-003, R6-029 |
| gyldan-key-encoding | Round Six reviewer | R6-074. The codec itself is clean. |
| gyldan-log | Recovered | R6-045, R6-046, R6-068 |
| gyldan-mapped | Recovered | R6-016, R6-017, R6-060 |
| gyldan-memory | Recovered, lead-verified R6-027 | R6-025–R6-028 |
| gyldan-object-table | Recovered | R6-079 only. The cache is clean. |
| gyldan-python | Round Six reviewer | R6-004, R6-043, R6-054, R6-072, R6-077 |
| gyldan-query | Recovered | R6-047–R6-049, R6-069 |
| gyldan-radix-map | Recovered | R6-067 |
| gyldan-shared | Recovered | R6-014, R6-015, R6-046 |
| gyldan-shared-py | Recovered | R6-035, R6-036, R6-044. Its parity P3 is folded into R6-040. |
| gyldan-store | Recovered, lead-verified R6-034 | R6-033, R6-034, R6-066 |
| gyldan-test-py | Round Six reviewer | R6-038, R6-039, R6-041, R6-042, R6-064 |
| gyldan-testing | Round Six reviewer | R6-055, R6-056, R6-073 |
| gyldan-validator | Round Six reviewer | R6-012, R6-080. Numeric, text and JSON parity with Python holds. |

## Revision and verification limits

| Item | Result |
| --- | --- |
| Root revision | `8c448ff415facb8ad70050b0a13f1e785b1d3f17` on `main`, clean |
| Member pins at entry | All 27 matched `gwz.conf/gwz.lock.yml`, and every checkout was clean |
| Member pins at exit | All 27 still matched the lock and were clean. The root remained at `8c448ff`. The only untracked root file is this document. |
| Code changes | None. The only file written is this document, which is local and uncommitted. |
| Builds, tests, GitHub Actions | None |

Every finding comes from reading the source. None was reproduced by a test, and
the proposed regressions do not yet exist in the suites.

R6-002 depends on the platform's writeback-error behaviour. R6-004's
reachability rests on the reviewer's trace. Several performance figures, in
R6-008 and R6-050, are estimates from complexity, not measurements.

The gyldan-docs review sampled about 69,000 lines by priority. It read every
durability, recovery and visibility page and checked all relative links, but
did not read every tutorial and reference page line by line. Recovered reports
for the 14 completed members were accepted as written after their pins were
confirmed. Only the findings marked **Lead** were re-traced by the lead.
