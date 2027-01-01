# Delegated lease decision

Target `main`, next alpha, no backport. Accept the isolated experiment at
`9842cc7f2f946b5eea22b93f093c799d64ec813d`, lock
`95e564eaa946dfff14ed899b9c966d356604d957`.

[Code](BEYOND_MEMORY_TRANSACTIONS_DELEGATED-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_DELEGATED-ReviewState.md) independently
rejected fc3c0cd. After the [fix](BEYOND_MEMORY_TRANSACTIONS_DELEGATED-RemPlan.md)
the failing case passed along with all 12 transaction tests and 137 selected
Object Table checks. [Code](BEYOND_MEMORY_TRANSACTIONS_DELEGATED-ReviewCode-2.md)
and [State](BEYOND_MEMORY_TRANSACTIONS_DELEGATED-ReviewState-2.md) closed the
finding in round two. Continue isolated mapping work. Activation stays blocked.
