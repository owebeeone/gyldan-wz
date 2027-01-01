# Upgrade spool verdict

Accepted at `51b703c50668fa34739a77b8026d5f3ddeec4d78` after
[Code](BEYOND_MEMORY_TRANSACTIONS_SPOOL-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_SPOOL-ReviewState.md) reported GO
in one round with no findings. Scope is history payload storage on
`main`, next alpha, no backport. Both reviews leave repeated dependency
reads, directory growth and single-change memory for qualification.
