# Upgrade history payloads on disk

Target `main`, next alpha. No backport. [Phase 6](BEYOND_MEMORY_TRANSACTIONS_IMPLEMENTATION_PLAN.md)
requires retaining every historical conversion path without retaining
whole histories in RAM. This checkpoint moves decoded change payloads
out of the upgrade tool's history containers. Encoding 5 stays current.

For the model-validation path, the destination parent supplies one temporary
file through Files. Its name is removed before any payload is appended.
A source change passes legacy conversion and engine validation first.
The private copy contains length-prefixed canonical documents, commit first.
A process-local entry carries the extent, maximum document size, CRC32C,
transaction, previous journal mark and scheduling hints. The converter
decodes with the configured limits and validates again before returning a
change. No consumer publishes anything during scratch reads. Only altered
bodies require another extent. Short I/O or corruption aborts conversion.
The ordinary source lease, structural checks, staging and publication
sequence remain in place. Direct records-4 staging bypasses this file.

Each file transfer is at most 64 KiB. One change still has to fit in
memory. The compact directory and dependency sets grow with history.
Legacy definitions, ranks and the replay model also remain resident.
A blocked dependency can cause repeated reads. Measure and eliminate that
amplification before qualification. The scratch volume needs additional
space alongside output. No cross-process resume or new format is promised.

Windows Release passed CTest `upgrade-spool` (split lengths, multi-window
payloads, repeat reads, damaged lengths, checksum, truncation and short writes)
and 42 tests from `test_journal_upgrade.py` and `test_transaction_recovery.py`
with the installed native converter and fixture. These checks cover
existing upgrade semantics. The integrated resource gate remains open.
