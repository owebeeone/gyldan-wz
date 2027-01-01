# Phase 0 resource decision

Accepted [resource measurements](BEYOND_MEMORY_TRANSACTIONS_RESOURCES.md)
at `251451c288f1aabccdab45efff0f3e7522279b38`, member lock
`8d484239e61260aa31b3a6e2d4890cb44a737181`.
[Code](BEYOND_MEMORY_TRANSACTIONS_RESOURCES-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_RESOURCES-ReviewState.md) each approved
in one round with identical nonblocking P3-1 and P3-2. No known escapes.
Both measurements were corrected following review. Both probe workers
receive the deadline and acquisition stops timing before rollback.
Nine Python checks and the 8-second cap self-check passed. The corrected
single sample was 0.27 ms busy and 3.20 ms available. The earlier 5.92 ms
included rollback. Phase 1 can evaluate isolated candidates. True resident
bounds, including all scratch and pinned resources, remain to be proved.
