# Memory-first scratch and publication history decision

GO for this checkpoint on main, next alpha, proposed RC3. Both reviewers
closed P2-1 on d3264a9. No backport. The default 1 MiB resident scratch
allowance is provisional and configurable through C++ ScratchLimits.

Windows and Ubuntu WSL passed the focused workspace and pipeline tests,
including denied scratch creation for a small physical commit and replay.
On Windows the 50-batch comparison recorded 1,802 microseconds with zero
files and 62,129 microseconds with 50 files. This is a scratch comparison,
not a database benchmark. Actual durable journal writes remain necessary.

The pre-remediation checks passed 12 Windows read-index tests, 12 Python
history and deletion tests and Ubuntu history and metadata tests. The
Ubuntu database run covered the earlier wide case before the final
large-integer heuristic. After the correction Windows Release passed
engine.database, engine.unit_metadata, engine.metadata_occurrences and
Engine.SourceRules. A separate Python probe on the rebuilt binding checked
520 creations and 1,040 changed properties live and after read-only reopen,
using Python's sorted UUID order. No complete-suite run at this checkpoint.

This decision covers bounded history projection and temporary storage.
It does not qualify total process memory, crash recovery or RC3 release.
