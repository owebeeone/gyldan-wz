# Shared design rationale

Status: 16 November 2026. Design constraints, their reasons and the checks
needed to establish them. Member requirements remain authoritative; proposed
resolutions of conflicting requirements are recorded in
[dependency contracts](DEPENDENCY_CONTRACTS.md).

## Separate model behavior from storage

The same engine implements the database model over heap and mapped segment
spaces. Model algorithms therefore cannot depend on files, OS locks or mapping
addresses. Data structures depend on store capabilities, and a separate pure
Python implementation supplies an independent semantic comparison.

An immutable generation lets a reader retain a stable state without taking a
writer lock. Publishing a completed descriptor with release ordering, and
acquiring that descriptor before reading, establishes one visible generation.
Several individually consistent calls do not establish one consistent view:
callers needing agreement across calls must retain a fixed view.

The implementation must validate these properties on macOS, Linux and Windows.
A host build, an isolated component test or a syntax check does not establish
the complete database's behavior on another platform.

## Identity and file ownership

A production UUID source takes fresh entropy from the operating system for
each UUID. A generator seeded once from a small seed has a small number of
possible sequences; equal seeds repeat across stores, and copying generator
state across a process fork repeats subsequent output. Base defines UUID
values and the source contract; files supplies the native system source.
Deterministic counting sources are test doubles only.

A history-sized table of issued UUIDs is not a substitute for sound generation.
It also makes journal startup consume time and memory proportional to history.
Identity validation instead checks the relevant file, database, role and
transaction boundaries.

File paths are locators, not proof of identity. The common header states file
identity, database membership, role and dependencies. Physical file identity
and link count are separate facts needed to detect mutable aliases. A copied
database has independent mutable files; exact reconstruction of a closed
segment preserves the logical identity and digest that existing dependencies
name.

## Locks and resource lifetime

Lock ownership must survive unrelated descriptor closures. Select a documented
primitive per platform and distinguish OS ownership from any process-local
guard required for threads or repeated opens. Test descriptor closure,
contention, process termination and inherited state explicitly.

All resources enter an owning RAII object before the next operation that can
fail. In staged file creation, failure of a file or directory sync must still
release descriptors and remove disposable staging state. File-content
durability and directory-entry durability are separate obligations.

Maintenance must exclude sealing jobs as well as ordinary writers when it
replaces or copies affected files. Acquire sorted unit writer locks before
sorted seal-job leases; refuse contention without retaining a partial lock
set. A sealer never acquires a writer lock, and ordinary commits do not acquire
seal-job leases. This order prevents a sealer from writing metadata into a
file being replaced without serializing unrelated commits.

## Journal authority and commit outcomes

The journal is sufficient to reconstruct committed model state. Records carry
assigned identities, creation order and all resolved semantic effects needed
for deterministic application. They contain no segment-layout or seal data.
Core owns logical encoding; journal owns framing; shared orders recording and
publication.

Prepare the complete candidate generation and its exact journal position
before making the record durable. Publish only after successful durability.
A commit I/O failure or unknown outcome permanently stales that session.
Existing objects retain readable captured state and pending edits; a fresh
session performs recovery and never revives them. A subsequent successful sync
alone cannot establish the outcome of an earlier failed sync.

Cleanup after failed appends occurs under the same writer lock. Proved durable
truncation can establish abort; uncertain cleanup cannot. Every error path
distinguishes proved commit, proved abort and unknown outcome.

End slots accelerate opening only when their claims are validated. A checksum
protects a slot's bytes; it does not prove that referenced payload bytes reached
storage before it. A checkpoint of an already synchronized prefix permits
validation of the remaining suffix. If transactions may remain open across an
unbounded span, that suffix is not bounded merely because the slot is small.
The checkpoint ordering and opening guarantees requiring a decision are
listed as S-02 in the contract record.

Tail recovery validates transaction framing, ordering and completion. A valid
frame after damaged bytes does not alone distinguish interior corruption from
an interrupted multi-frame tail. Recovery must not silently discard possibly
acknowledged data when the available evidence cannot distinguish the cases.

## Deterministic working copies

Later segments contain references into earlier ones. Rebuilding an earlier
segment must therefore reproduce its logical coordinates and canonical bytes.
Allocation and ordering depend on recorded inputs and configuration, never on
wall time, process addresses, hash iteration, background timing or allocator
accidents. Zero padding is part of that deterministic image.

Normalize a logical record before applying it to storage. If application fails,
abandon the unpublished generation before retrying. Otherwise unreachable
allocations left by failed operations could enter a successful generation
without corresponding journal inputs and make replay differ.

Logical journal positions remain usable across ordinary directory copying,
which preserves stored file UUIDs. Runtime capabilities additionally bind the
actual open file and cannot be transferred between copies. This preserves
immutable segment bytes while rejecting mismatched local streams or diverged
prefixes.

## Sealing and recovery

A durable seal requires an immutable body, durable body sync, a checksummed
seal record containing the body extent and checksum, then another durable
sync. Only a valid seal and matching body checksum justify trusting the segment
after restart. A torn seal is incomplete. Publication state lives outside
permanently sealed bytes.

The data mapping stays read-only while the worker writes only the kind-header
seal through the file handle. After the seal is durable, filesystem read-only
protection adds a guard against later writes. That protection neither revokes
already-open writable capabilities nor establishes a body's integrity. A
permission flag can be changed or copied independently of file contents, so it
cannot serve as a cached checksum result. Required verification still uses the
seal and body; a failure to apply permissions leaves a valid durable seal
intact and is reported as a protection failure.

The first build uses fixed configured segment capacity and rejects a single
allocation above its advertised usable limit before changing state. Multi-segment
transactions remain supported. Sealing records the exact retained content
extent, including required metadata and padding, but the physical file stays
at full capacity. Ordinary rollback retains files for reuse. Automatic larger
segments and physical tail trimming are deferred; their complete future
constraints are kept in [deferred storage features](DEFERRED_STORAGE_FEATURES.md).
They introduce no first-build mapping-exclusion or resizing prerequisite.

Boot identity limits a trust assumption; it does not detect same-boot volume
loss or prove that arbitrary data is undamaged. A sealed body's verification
cost belongs to first-use integrity checking, not to a claimed constant-cost
metadata lookup.

Allocation rollover does not seal a segment. A transaction may revisit an
object after allocating into a later segment, or rewind and abandon its work.
Publication seals segments wholly below the published allocation mark;
durable sealing may follow. GEN-90 through GEN-96 establish these lifetimes.

An asynchronous sealer can accumulate completed but not durably sealed
segments. Recovery work depends on that span and on transaction boundaries.
SHR-47 bounds recovery by journal work since the newest durable seal, rather
than promising that at most one segment needs reconstruction.

Rebuild prepares replacement files separately. While a unit is rebuilding,
new current reads and transactions requiring that state refuse by name; only
the completed state with its final change number becomes available. Healthy
writable sessions exclude rebuild. Already captured immutable views can finish
their reads, and retained stale snapshots keep their separate read guarantee.
Replacement marks the old control state as superseded; no old object is
silently moved between physical file sets or made writable again.

## Header relationships describe handle ancestry

Every file records its logical database, its own file identity, its owning
handle and that handle's list of direct parents. All files of one handle must
agree. Root ancestry is empty, and first-build child ancestry has one entry.
The list allows a later multiple-parent feature without pretending its value
precedence or merge behavior is already defined. Handle ancestry must be
acyclic and remain within one logical database.

This graph is distinct from pointers between stored objects and from journal
replay relationships. It uses parent handle UUIDs, with no per-parent file
checksum or generic file-dependency graph. Immutable common headers can record
the complete ancestry at file creation. Kind owners retain their actual file
chains, content checksums and verification rules.

## Opening inventories the directory

Every database open scans the directory's files and builds a header catalogue
of file UUIDs, database membership and owning handles/units. A supplied database
name or root-journal filename selects from that observation; it does not skip
discovery. File relationships cannot be inferred from filename prefixes alone.
Opening cost therefore grows with the entries and headers inspected.

A segment number is not a file UUID. The catalogue's inventory and validated
file coordinates establish that association for mapped lookup. A known file
can then be opened directly and revalidated. Scanning headers does not replay
journal records or verify every file body; those remain owner responsibilities
with separately measured costs. S-03 records this opening contract.

Read-only callers write no shared state and acquire no writer lock. SHR-55/56
require refusal when the working copy needs writable repair and otherwise
return the last published state without reading journal records. S-04 records
this settled behavior.

## Python object and query semantics

The Python object layer uses the storage contract and released YIDL templates.
The native binding translates the abstract model interface and selects a
backend at its factory. A separate dynamically loaded engine ABI is outside
the first build.

Ordinary absence is a result, distinct from explicit null and from failure.
Atomic value-with-definition reads prevent a value and its schema from coming
from different states. Schema caches use the complete read-view token because
an overlay's parent may change without changing the child's local number.

Python equality does not define model identity. Boolean, integer and real keys
retain their tags; integer, real and bigint values retain their declared kinds.
Normalize alternate spellings of the same UUID identity before equality and
hashing. Reject lone Unicode surrogates consistently so the reference and
native backends accept the same text domain.

Condition construction validates cached schema and view identity without
reading the store. At iteration, flush edited objects into the transaction,
then capture the query's read view. The store evaluates the condition tree.
The result view retains the staged state as of that run, so later edits, commit
or rollback cannot change already yielded objects. No Python-side filtering
substitutes for backend query behavior.

## Cost and verification

Successful pointer resolution with the needed segments already mapped and
their required first-use validation complete performs no allocation or
diagnostic formatting. Opening a handle maps its existing
segments; later growth can require another open to attach a new segment.
Attachment and required first-use validation are separate work: they may
allocate and propagate provider exceptions through either checking mode to
the storage and Python boundaries. System failures remain I/O errors;
failed integrity checks retain their named damage diagnosis. Mapping all a
handle's segments does not require verifying every body at opening.
This avoids making an ordinary mapping failure terminate inside a nonthrowing
pointer wrapper. It requires neither touching an invalid address nor handling
a resulting signal. Construct error text only on the failure branch. Count
handle-open mapping, growth attachment, first-use validation and subsequent resolution separately
in tests, rather than imposing a machine-specific latency threshold.

Count object-table reads, copied nodes and bytes per commit separately.
Repeated resolution and unnecessary path copies amplify both time and retained
space. Writer-local preparation and caches are useful only when their lifetime,
invalidation and deterministic behavior are explicit. Process-private relocation
caches remain deferred.

Prepare whole segment capacity before applying a commit so file creation does
not unexpectedly enter the publication path. Measure capacity admission, cold
mapping, warm reads, durable sync, reader scaling and replay separately.
Long-running memory-pressure and concurrent-process tests are required to
establish behavior that short isolated runs cannot show.

Each member design gives the relevant isolated tests and provider handshakes.
Repository-local algorithms can be implemented independently; unresolved shared
requirements remain explicit integration gates, not passed acceptance tests.
