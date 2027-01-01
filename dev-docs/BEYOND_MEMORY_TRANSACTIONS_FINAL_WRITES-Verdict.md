# Live writer verdict

Accepted at `6809777e713e74283dafc4f49df069ad1b6d0d98` after
[Code](BEYOND_MEMORY_TRANSACTIONS_FINAL_WRITES-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_FINAL_WRITES-ReviewState.md) reported GO
in one round. Scope is final-write retention on `main`, next alpha,
proposed RC3. No backport. Both reviews keep recovery qualification open.

At the requested 300 MiB Windows process limit, 2,048 rewrites of 64 KiB
passed ordinary reopen and forced journal rebuild plus second open.
The latter run sampled 293,916,672 private bytes during recovery. Increasing
to 5,120 rewrites under the same cap committed, then failed with MemoryError
on forced journal recovery. No production limit changed.
