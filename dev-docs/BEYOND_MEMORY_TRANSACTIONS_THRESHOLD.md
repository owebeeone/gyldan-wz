# Per-session scratch threshold and process metrics workload

Target `main`, next alpha, proposed RC3. No backport. Draft for dual review.

## Contract

The user asked to set the threshold in database open options, keep small
transactions off temporary files and check Gadren at 4,000 processes times
ten changed properties. The unit is a byte of private workspace storage.
`shared::Options::transaction_memory_bytes` flows through create and open to
the session. Options before assembly and Storage after assembly both provide
`transaction_scratch_limits(quota, window)` for stream admission. Python
create/open and Catalog accept a nonnegative integer or None. Reopening
chooses independently. Zero spills immediately. 8 MiB is a provisional
general default, 64 MiB is an example for the workload below.

Admission still reserves the smaller of the threshold and the logical
quota against the shared cache for the lifetime of the pin. The ring
allocates at most 64 KiB of payload per page as reached. Only an overflowing
append opens scratch. Index entries and abandoned pages count. Active
workspaces can overlap, including journal capture and replay. Cursor,
allocator, worker and mapped memory are additional. Excessive reservations
can be refused. Normal database and journal writes continue.

## Stream changes

Private copy-on-write nodes now store only occupied entries. Each node
chooses independent byte widths for offsets and lengths up to 64 bits.
A zero width represents all zeros. The largest image fits the existing
488-byte window. Frozen writers store consecutive decisions in groups of
256 with an independent one-block cache per reader. Creation rank still
controls replay creation order. Subsequent writes come from pairing
immutable operation and decision cursors, skipping dropped and creation
records. Validation still checks every original operation and decision
before resolution. No wire or persistent format changes.

## Focused evidence

Windows Release. The existing Gadren `records.py` lists 13 numeric metrics
and writes only changed fields. Model ten of them changing per existing
identity with integer 12345678, unkeyed, one call per field. Exclude
process creation, sample metadata, keyed lists and the GUI. Random UUIDs
change the tree shape. Compare logical scratch end offsets in the same
physical journal fixture. These are private byte counts, neither RSS nor
actual disk traffic.

| 40,000 updates | Before compaction | After compaction |
| --- | ---: | ---: |
| Encoded operations | 3,576,000 | 3,576,000 |
| Journal growth | 3,744,992 | 3,744,992 |
| Writer after resolution | 314,199,608 | 44,794,178 |

A temporary instrumented probe denied scratch files at 64 MiB. Replay
initially spilled because it indexed copies of retained writes. With the
paired cursors the resolver used 44,303,499 bytes plus a separate capture
workspace. All 40,000 effects were recovered. The committed pipeline test
gates scratch opens and ordinals without requiring an exact allocation.
Focused tests cover Engine stream recovery, Shared public API, pipeline,
workspace, source rules and eight Python option cases.

## Boundary

This is a session configuration and candidate streaming checkpoint.
The current encoding 5 engine does not use streamed admission. Actual
production session routing, mapped publication, remaining transaction
kinds, release format selection and whole-process qualification remain
open. The probe uses an always-effective classifier and no model validator.
No claim about total Gadren runtime, a default suitable for all machines,
or an end-to-end memory cap. Keep full qualification for integration.
