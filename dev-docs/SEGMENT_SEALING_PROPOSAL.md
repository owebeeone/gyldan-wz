# Segment sealing decision

Status: accepted policy; implementation and platform tests remain outstanding.
This document covers first-build mapped segments. It changes no journal-closure
policy. Every segment retains its configured full physical length for life;
a shortened file is damage even when its seal checks.

## Required behavior

A segment's **data body becomes immutable at logical sealing**, following
publication. Its mapping becomes read-only in place. The background worker may
still complete the kind-header seal through the existing file handle, using:

**Body durable → seal written → seal durable → filesystem read-only guard.**

Later commits do not wait for those background steps. The catalogue common
header and immutable kind fields stay unchanged. The seal records the body
extent, the generation that sealed it, body CRC-32C and a separate seal-record
CRC-32C. These rules are recorded in
[MAP-21/25/26/86/90](../gyldan-mapped/dev-docs/REQUIREMENTS.md#sealing) and
[GEN-91/92/94](../gyldan-generations/dev-docs/REQUIREMENTS.md#sealing).

Filesystem read-only state is an **extra write guard**, not evidence that the
body was checksummed, that a seal is durable, or that verification may be
skipped. Permissions can be changed or copied independently of contents.
Existing writable descriptors or mappings may remain writable; memory
protection and the logical sealing rules remain necessary. No permission-based
validation or checksum cache is authorized.

## Operations and ownership

The [files contract](../gyldan-files/dev-docs/REQUIREMENTS.md#interface-proposed)
already supplies whole-file mapping, `Mapping.make_read_only()`, range
mapping durability, bounded `File.write_at`, `File.read` and `File.sync`.
The additional filesystem guard requires the FILES-18 operation, proposed as
`File.make_read_only()`, on the same opened physical file. It is distinct from
memory protection. No range-protection or partial-mapping capability is needed
for this sequence.

1. Prepare the seal job and exact retained used extent before publication.
   After successful publication, preserve that frozen extent and original
   sealing generation, protect the writer's mapping, and report logical
   sealing without waiting for sync.
   Abandoned allocation or failed publication creates no seal job.
2. Shared supplies seal-job ownership and exclusion from replacement. Mapped
   revalidates file identity and takes no lock itself.
3. Compute body CRC-32C and call
   `Mapping.make_durable(body_offset, body_length)`. Proceed only on success.
4. Write only the kind-header seal range using `File.write_at`, then call
   `File.sync`. Only successful sync reports durable seal completion.
5. Apply filesystem read-only protection through files. Report that result
   separately from the already completed durable seal.

Read mutable seal records through `File.read`, including catalogue observations
and seal refresh. Do not depend on positional writes updating an already
mapped header: FILES-42 specifies mapping-to-mapping visibility, not that mixed
I/O guarantee. Body reads retain their stable read-only mapping.

Other writable opens must recognize logical sealing **before** a durable seal
record exists. Shared supplies the published allocation mark to refresh;
complete segments below its segment are logically sealed under GEN-91. That
frontier establishes immutability, not durability or a different sealing
generation. Refresh downgrades existing writable mappings before the next write.

## Failure and recovery

A failed body sync prevents the seal write. A partial seal write or failed seal
sync leaves completion uncertain; it never permits rewriting the frozen body
or claiming a published transaction rolled back. Do not blindly resync a
poisoned file object or truncate a segment to reset it. Reopen and validate
under recovery ownership before retry. Invalid seal CRC means unsealed; a valid
seal with a mismatching body means damage. A readable seal alone does not prove
that a failed sync succeeded.

Failure of the **later filesystem protection** operation is reported as a
protection failure. It preserves the valid durable seal and committed changes;
it does not require rewriting the seal. The owner can retry that guard after
revalidating identity. No exact error/status spelling is fixed here beyond the
files component's contract.

Recovery uses the existing staged replacement/removal protocol. It does not
make a sealed body mapping writable or overwrite that body in place. Files
owns platform-specific metadata adjustments needed for an already authorized
removal of the same read-only file; that permits no unrelated deletion or data
write. Retained snapshots keep their backing and read-only guarantees.

## Required implementation checks

- Inject crashes, partial writes and failures around both syncs and the final
  permission operation. Recovery may find an unsealed file or a complete valid
  seal, never trusted undurable body bytes. Guard-only failure retains the seal.
- Pause the worker before any seal record exists. Later commits progress, and
  another writable open uses the frontier to downgrade the sealed body.
  Body writes fault without moving mappings; rollback across rollover seals nothing.
- Exercise existing mappings, fresh opens and `File.read` while writing the
  seal. Confirm unchanged body/common-header bytes and the original sealing
  generation. Do not use filesystem attributes as validation evidence.
- On macOS, Linux and Windows, verify the mixed mapping/file durability order,
  read-only guard, surviving open writers, changed/copied permissions and safe
  replacement/removal. Byte-image tests or one host do not prove every platform.

The files member currently has no implementation against which to run those
native checks. The policy is settled; successful runtime behavior is not yet
claimed.

## Deferred features

Oversized allocations/larger segments and all sealed EOF trimming are deferred.
The first build neither schedules pending trim work nor requires a new reader
exclusion protocol; the complete future rationale and constraints are in
[Deferred storage features](DEFERRED_STORAGE_FEATURES.md). Durable sealing and
filesystem read-only protection remain required.
