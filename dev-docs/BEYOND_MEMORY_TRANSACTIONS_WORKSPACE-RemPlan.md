# Workspace reservation correction

Both axes independently reported the same defect at `0dc851b`.

| ID | Disposition | Closure test |
| --- | --- | --- |
| Code P2-1 | Accept. Pin generation for the entire lookup and refuse moved snapshots. | Release last snapshot during first chunk. Refuse competing admission until the lookup returns. |
| State P2-1 | Accept. Same correction. | Check file charge during second and third chunks, then admit replacement and verify idle accounting. |

The new regression failed against the original implementation with
"refunded a live lookup". After the local lifetime correction the five
Release tests and source rules passed. No interface or mutation boundary
changed. Request focused re-verdicts from both reviewers.
