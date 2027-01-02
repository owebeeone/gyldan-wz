# Merged decision for f7f72dc

NO-GO for both reviews on the same P2-1. Enforce destination budgets
using cached record usage before emitting each opening or operation.
Report destination limits separately from retryable v5 input limits,
including candidate metadata encoding. Exercise a fixture with an 8 MiB
plus one byte string admitted by an explicit source override. Require
no published catalog, unchanged source and a destination-specific reason.
Recheck the original successful cases and return to the same reviewers.
Target main, next alpha, proposed RC3. No backport.
