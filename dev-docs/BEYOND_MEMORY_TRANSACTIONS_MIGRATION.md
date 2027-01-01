# Preserving migration identity during a transaction

Target `main`, next alpha, no backport. Regression qualification of
[direct decision decoding](BEYOND_MEMORY_TRANSACTIONS_DIRECT.md) exposed
a pre-existing failure in the transaction lifecycle on Windows. The
filtered query in Shared Python's `test_migration_live_binding.py:207`
visited the expected two candidates and returned the correct record UUID
with a new Python wrapper. Both the pinned control and rebuilt binding
failed. The migration flag on the result was false. The independent
`engine.database` test also failed at its first migration candidate.

MSVC Release selected the fallback for a reader with migration support.
A reduced probe using a nested reader, an actual ID deduced inside the
loop and a captured requires-expression returned false for that reader.
Probing the const reader type and UUID directly returned true. Both
expressions returned false for a reader lacking the method.

Engine now checks the reader type directly and still calls the method
with the actual candidate concept. This leaves candidate order, lazy
predicate evaluation, result caching, operations and journal bytes alone.
The existing Engine database and query tests passed in Windows Release
after the change. Keep the original identity and implicit transaction
assertions. No change to the Python test or caller contract.
