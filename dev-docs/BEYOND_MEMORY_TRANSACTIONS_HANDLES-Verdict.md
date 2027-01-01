# Private handle release decision

GO on `main` for the next alpha, no backport. Reviewed root
`19fad2f558957109aa6b1b1cdf544f2bc1dc39b4`, lock
`7c9dd7dfc1596d9af159bd7563668a17906b8d1b`.

[Code](BEYOND_MEMORY_TRANSACTIONS_HANDLES-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_HANDLES-ReviewState.md) independently
approved in round one with no findings. Six additional Windows Shared tests
passed (native_store, native_open, native_replay_plan, journal_adapter,
engine_recovery and outcome). Accept the isolated handle checkpoint only.
Activation and production qualification remain open.
