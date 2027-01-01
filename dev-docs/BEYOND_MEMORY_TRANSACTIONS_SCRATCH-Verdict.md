# Phase 1 isolated primitives decision

The [scratch candidates](BEYOND_MEMORY_TRANSACTIONS_SCRATCH.md) at
`cd71e2897152e2575773af8c56475fceaab0c738`, lock
`c834ef2445df65e85c002af0cd2210728b5dd028`, passed independent
[Code](BEYOND_MEMORY_TRANSACTIONS_SCRATCH-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_SCRATCH-ReviewState.md) review.
One round, zero findings, no known escapes. Both identify the need for
integrated accounting. An unlink alone provides no crash-durable namespace
barrier. Continue isolated evaluation of lifetime, resource and fault
handling before production use.
