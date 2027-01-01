# Direct decision decoder review

Target `main`, next alpha, no backport. Both independent reviews approved
`2d7d17b2f5e56f6588989d8293b7929dc8ac9195` with lock
`40d8d1b88b11b5613c059521709ab6d4d1dbded6` in one round.
See [Code](BEYOND_MEMORY_TRANSACTIONS_DIRECT-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_DIRECT-ReviewState.md).

Both P3 findings concern the same lost refusal test. The accompanying
test-only change submits 500,000 distinct creation UUIDs to the commit
guard and requires refusal, unchanged file length, no last commit, a
healthy writer and successful retry. The adapter passed again on Windows
and Ubuntu WSL Release. Production code is unchanged since review.

Scope is the [encoding 5 decoder](BEYOND_MEMORY_TRANSACTIONS_DIRECT.md).
Upgrade readers before new wide writes. Streaming activation remains gated.
