# Round Four remediation follow-up

19 November 2026. Target **alpha on `main`**. The first patch is recorded in
the [remediation plan](ROUND4-RemPlan.md). The closure review found these
remaining paths for three of the original issues.

| Finding | Remaining case | Correction and closure evidence |
| --- | --- | --- |
| R4-002 | The admitted root journal is missing. | Identify confirmed absence of the previously admitted journal during discovery. Preserve the named refusal, retire the session, retain published reads and release the open and writer leases. Preserve the handling for an ambiguous inventory or a coordinated rebuild. |
| R4-002 | A catch-up dependency has already been replaced by the time it is rescanned. | Compare the freshly discovered file with the previously admitted identity before using it. Keep the check at the writable reopen to cover a subsequent change. Verify retirement and retained reads for both timings. |
| R4-004 | A staging directory distinguishes names that the live directory aliases. | Check the destination's lookup behavior before changing owned source bytes or the manifest. Preserve the directory policy through synchronization. Verify both file and parent path collisions with mixed lookup behavior. |
| R4-004 | An interrupted lookup probe can leave its scratch files in the source tree. | Record probe ownership before creating the scratch directory. On retry, remove recorded probes before source synchronization or configure. Cover interrupted probes followed by the ordinary transition from a directory to a file. |
| R4-007 | The public Runtime logger and its composed context can be rebound during a log call. | Pin the built-in Runtime logger at admission and keep arbitrary custom loggers on their existing path. Exercise direct and composed calls that rebind during argument evaluation. Verify the originally admitted runtime, category and owner for that call and the new binding for the next call. |

[Code review](ROUND4-ReviewCode-2.md) · [State review](ROUND4-ReviewState-2.md)
