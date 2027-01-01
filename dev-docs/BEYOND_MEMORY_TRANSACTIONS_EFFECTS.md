# Journal-backed effective replay

Target main, next alpha (proposed RC3), no backport. Base 20fced0.
Scope is recovery of many distinct writes. Journal encoding remains 5.

The original [wide control](BEYOND_MEMORY_TRANSACTIONS_CATCHUP.md) used
792043520 sampled private reader bytes while rebuilding 131072 properties.
The receiver, validation and publication held overlapping copies.

## Ownership and bounds

Native pinnable files back the effective plan. The initial scan still
checks the entire transaction. Save offsets and lengths for
effective records, indexed in encounter order. The plan pairs these with
the existing creation order and operation numbers. Each application copies
a cursor with an initially empty byte window, shares the file pin and
index, then decodes one selected document at a time. As clarified by the owner, direct lookup assumes the
validated range remains immutable under the existing authority. The
original frame and range verification still runs during admission.
Only the opt-in diagnostic index compares per-record CRCs. Production
does not detect out-of-contract same-length replacement during direct
lookup. Short reads and I/O errors abort before publication.
The cache reads at most 64 KiB or one larger document per refill.
During replacement, old and new windows can coexist. Non-pinnable files
continue to use owning documents.

Ordinary replay and merge validation borrow spans over receiver deltas.
After validation, move those vectors into physical application, including
map activation and placement checks. The source vectors are no longer used.

The location table, effective slot set, operation metadata, receiver
values, prospective model, segment state and publications can still grow.
Large numbers of blocked sources can retain multiple pins. This change
bounds decoded payload retention in the plan. It does not bound total
memory for the transaction. Future work includes paging indexes and
receiver state and bounding the live writer.

## Checks

Journal tests cover reader destruction and a replacement with a valid
frame checksum. Engine tests cover dropped writes, reordered creations,
an injected read failure, candidate abort and retry. Shared tests cross
window boundaries and include a larger-than-window record. Repeat the
wide and overwrite controls and verify version, final data and second
restart before recording memory comparisons.
