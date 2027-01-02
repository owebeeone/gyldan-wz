# Store replay decision

Accepted at `d5b4e53f5f34f7b14d7b2e282a1254ac566a0276` after
[Code](BEYOND_MEMORY_TRANSACTIONS_STORE_REPLAY-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_STORE_REPLAY-ReviewState.md)
reported GO in one round with no findings. Scope limited to
[ordinary store-only replay](BEYOND_MEMORY_TRANSACTIONS_STORE_REPLAY.md)
on main, next alpha, proposed RC3. No backport.

Windows Release passed Engine replay, Shared engine recovery, native
replay including the final deferred-dispatch test, and source rules.
No change to mixed transaction routing or live staging.
