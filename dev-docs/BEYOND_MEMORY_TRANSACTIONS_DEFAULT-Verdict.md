# Default threshold decision

Accepted at `40f4a775426ed1c2085746efb87a63b688e84eb9` after
[Code](BEYOND_MEMORY_TRANSACTIONS_DEFAULT-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_DEFAULT-ReviewState.md) both reported GO.
One round, no findings. Scope limited to the 64 MiB default on main, next
alpha, proposed RC3, no backport. This supersedes the provisional 8 MiB
default in THRESHOLD. Windows Release passed shared.stream_pipeline,
shared.stream_workspace, shared.public_api and SourceRules. The rebuilt
Python extension passed all eight test_transaction_memory.py cases. No
format switch or whole-process memory claim.
