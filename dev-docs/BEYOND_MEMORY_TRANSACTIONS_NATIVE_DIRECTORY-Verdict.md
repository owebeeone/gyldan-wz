# Native replay directory decision

Accepted at `2c50b531b1a81877ebe76005f25797e6847abadc` after
[Code](BEYOND_MEMORY_TRANSACTIONS_NATIVE_DIRECTORY-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_NATIVE_DIRECTORY-ReviewState.md)
reported GO. Scope limited to [writable replay directories](BEYOND_MEMORY_TRANSACTIONS_NATIVE_DIRECTORY.md)
on main, next alpha, proposed RC3, no backport.

One round. No blocking findings. P3-1 is outside the supported contract.
The directory contains private locations from the validated immutable
range. No check for external corruption of those locations was added,
consistent with the user's explicit scope for production checks.

Windows Release passed Journal memory and disk located-read and diagnostic
cases, Engine replay, Shared native replay, native replay plan, engine
recovery, native open and corresponding source rules. Native open observed
scratch creation under a zero threshold and retained the sealed restart
read fence. The Python extension passed 14 focused cases covering options,
rebuild, bytes history, migrations and mixed parent topology.
Whole-process qualification and remaining production routing are open.
