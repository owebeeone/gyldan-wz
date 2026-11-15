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
An unknown commit outcome poisons the writing session until recovery determines
the authoritative history. A subsequent successful sync alone cannot establish
the outcome of an earlier failed sync.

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

Logical journal positions must remain usable when mutable physical file IDs
change during independent copying. Persistent positions identify a logical
stream and validated prefix; runtime capabilities also bind the actual open
file. This preserves immutable segment bytes while rejecting mismatched local
streams or diverged prefixes.

## Sealing and recovery

A durable seal requires an immutable body, durable body sync, a checksummed
seal record containing the body extent and checksum, then another durable
sync. Only a valid seal and matching body checksum justify trusting the segment
after restart. A torn seal is incomplete. Publication state lives outside
permanently sealed bytes.

Boot identity limits a trust assumption; it does not detect same-boot volume
loss or prove that arbitrary data is undamaged. A sealed body's verification
cost belongs to first-use integrity checking, not to a claimed constant-cost
metadata lookup.

Allocation rollover, continued mutation of transaction-owned objects and
irreversible sealing need compatible lifetimes. A transaction may revisit an
object after allocating into a later segment. The proposed separation between
allocation closure, transaction finalization and durable sealing is S-01;
the literal conflicting requirements are not claimed satisfied.

An asynchronous sealer can accumulate completed but not durably sealed
segments. Recovery work depends on that span and on transaction boundaries.
A one-segment recovery bound needs an explicit protocol that establishes it;
it cannot be inferred from having one current allocation segment.

Rebuild prepares replacement files separately and marks the old control state
as superseded before activation. Readers holding old mappings receive a named
reopen signal. They are never silently moved between physical file sets.

## Bounded operations need bounded inputs

A known validated file identity permits direct lookup. Discovering every
database in an arbitrary folder, proving uniqueness and verifying every body
necessarily inspect more data as the folder grows. Separate targeted opening,
full discovery and integrity auditing in both API behavior and measurements.

A segment number is not a file UUID. The mapped provider needs an explicit
coordinate-to-file locator; a directory scan is a valid discovery mechanism
but not proof of bounded cold attachment. S-03 records the remaining locator
and opening decision.

Read-only callers write no shared state and acquire no writer lock. If the
working copy requires repair, their opening behavior must say how that occurs.
The proposed named `recovery_required` result and writable-recovery handoff are
recorded as S-04 rather than being hidden behind an unconditional open promise.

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

Successful pointer resolution performs no allocation or diagnostic formatting.
Construct error text only on the failure branch. Count these operations
directly in tests after fixture setup, rather than imposing a machine-specific
latency threshold.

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
