# Debug location assertion decision

Accepted at `3480f24cfd05734662222e38004769467025d083` after
[Code](BEYOND_MEMORY_TRANSACTIONS_DEBUG_LOCATION-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_DEBUG_LOCATION-ReviewState.md)
reported GO in one round without findings. Scope limited to the
[location invariant](BEYOND_MEMORY_TRANSACTIONS_DEBUG_LOCATION.md) and
review guidance on main, next alpha, proposed RC3. No backport.

Windows Release passed the four located-read and diagnostic cases plus
source rules. The Journal and Shared Release builds define NDEBUG. The
Windows Release journal_tests binary contained no assertion text.

An isolated GCC 13 probe on Ubuntu WSL opened a MemoryFile containing
three bytes and a RecordIndex ending at offset three. Debug accepted a
two-byte read at offset one and aborted at the new assertion for a
three-byte request at that offset (exit 134). The same probe compiled
with -O3 -DNDEBUG passed the valid case. Its binary contained neither
the assertion text nor the __assert_fail import present in Debug.
