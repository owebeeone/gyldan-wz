# Candidate journal conversion and physical writer

Target main, next alpha, proposed RC3. No backport. Base 6584948.
Review the Core, Shared and Shared-py changes together. The checkpoint is
for offline qualification. Production sessions still write and read v5.

## Upgrade path

Use the released converter for versions 1–4 to create an intermediate
v5 catalog. The additional step is the native tool's internal final
argument `--candidate-v6`. It takes closed v5 catalogs only, with the same
lock policy and destination reservation as ordinary conversion. It cannot
rebuild segments. Keep the source and use a new location for every attempt.
A failure may leave a private staging directory. Current applications
cannot open the candidate output. Do not replace a live catalog with it.

The reader enumerates the records of one committed transaction, decodes
them with the existing Core v5 decoder and validates the unit before
writing its opening, operations, bounded metadata pages and terminal.
The decoded unit and per-transaction validation state retire on return
from the visitor. No v5 intra-transaction streaming decoder is needed.
Peak memory still includes one v5 unit, journal framing, database and
handle inventories and structural evidence. Source overrides may allow
larger transactions than the defaults. A decoder refusal is not permission
to skip the transaction. Interrupted or unsettled sources require repair
by their original runtime before conversion.

## Writer and replay

Shared JournalAttempt borrows the exclusive writer. Its owner binds the
opening, identity and terminal, abandons poisoned staging, and reconciles
uncertain commits. Only confirmed durability allows publication.
Core MetadataDecoder can drain one packed page incrementally without a
queue of expanded decisions. Shared scan_changes accepts a file and optional
resume mark, produces physical boundaries and typed controls or captured
changes, and returns the scan outcome. Callers own structural and model
validation and synchronization before publication. The fixture inspects
closed journals only. It never installs a model.

## Evidence and remaining work

The focused tests cover the native writer including append and terminal
faults, metadata page boundaries, physical replay, original and converted
logical transaction comparison, control bodies, resume at end and decoder
refusal. Comparison normalizes through the candidate codec on both sides.
It is not independent proof of that codec. The converter does not yet
run a bounded model rebuild. Keep the public CLI and open path at v5
until new-format model publication, recovery and historical reads,
older-format diagnostics, public upgrade orchestration and documentation
are ready. Larger-than-RAM crash qualification remains outstanding.
