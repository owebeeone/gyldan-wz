# Default streamed workspace memory

Target main, next alpha, proposed RC3. No backport. The user explicitly
selected 64 MiB per workspace following the [Gadren probe](BEYOND_MEMORY_TRANSACTIONS_THRESHOLD.md).
Change the common C++ default and both sets of docs. Verify explicit zero,
separate opens, Python None and the 40,000-operation fixture without an
override. The 64 MiB threshold is a reservation for admitted workspaces.
Memory pages still allocate on demand. Separate workspaces can overlap.
No change to journal encoding, existing explicit overrides or routing.

Review only this default delta against 23472de. Focused Windows Release
gates are public API, stream workspace, stream pipeline, source rules and
the eight Python option cases. Record execution results in the verdict.
