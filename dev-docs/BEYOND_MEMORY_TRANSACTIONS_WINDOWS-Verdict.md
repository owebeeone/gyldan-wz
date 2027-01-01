# Mapping window decision

Target `main`, next alpha, no backport. Accept cold publication and
the private measurement at `66172268589090d07c786011107e9660d6756b07`,
lock `ced8f4a62c2f8680a790d2c6ef3112c2e560e8ec`.

[Code](BEYOND_MEMORY_TRANSACTIONS_WINDOWS-ReviewCode.md) approved
894d6468. [State](BEYOND_MEMORY_TRANSACTIONS_WINDOWS-ReviewState.md)
found a race during checkpoint I/O. After the
[correction](BEYOND_MEMORY_TRANSACTIONS_WINDOWS-RemPlan.md), both
[Code](BEYOND_MEMORY_TRANSACTIONS_WINDOWS-ReviewCode-2.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_WINDOWS-ReviewState-2.md) approved
in round two. Continue evaluating mapping cost and scalability under
isolation. No production streaming activation.
