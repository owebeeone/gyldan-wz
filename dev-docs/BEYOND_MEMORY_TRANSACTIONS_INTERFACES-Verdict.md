# Parallel transaction interface freeze

Approved on main for the next alpha (proposed RC3), no backport.
[Code](BEYOND_MEMORY_TRANSACTIONS_INTERFACES-ReviewCode-2.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_INTERFACES-ReviewState-2.md) closed
all findings on bec230ecc7d7b774f1cac56bb227d2ba535aed7e.
See the [correction plan](BEYOND_MEMORY_TRANSACTIONS_INTERFACES-RemPlan.md)
and [parallel track boundaries](BEYOND_MEMORY_TRANSACTIONS_INTERFACES.md).

Only the transaction interface target was built and tested in Release
on Windows and Ubuntu WSL. Both passed. The scope is contracts and
fixtures. Implementation, format activation and integration testing
remain pending. Pause before launching the three tracks.
