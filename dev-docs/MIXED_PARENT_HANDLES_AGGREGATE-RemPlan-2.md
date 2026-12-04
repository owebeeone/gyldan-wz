# Mixed parent handles Raspberry Pi rollback qualification

On Raspberry Pi Release with external XFS, the two candidate runs each
reported 338 passed, 8 skipped and one failure in
`test_bytes_history_rebuilds_from_journal`. The next transaction after
the rejected oversized value reported `DatabaseRefused("busy")`.
An isolated test passed eight times. Running the focused test in four
independent Python processes reproduced the failure immediately on
multiple processes.

The failed transaction leaves a journal suffix without a committed
publication. The next writer can enter the full recovery path while the
background sealer still holds the seal-job lease. The correction must
validate the suffix and leave normal admission independent of sealing
when the journal and mapped checkpoint already agree. The existing
recovery exclusion still applies when a committed change or a torn
suffix needs recovery.

Closure requires a deterministic held-seal test for both cases and a
fresh four-process Pi qualification. This issue is separate from the
[deferred first-attachment race](DETACHED_DEFINITION_ATTACHMENT_RACE.md).
Target `main`, GyldanDB alpha.
