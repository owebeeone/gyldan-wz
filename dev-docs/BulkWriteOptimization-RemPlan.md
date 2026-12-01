# Bulk-write plan remediation

Target `main`, GyldanDB alpha. Both axes reviewed plan checkpoint `b8b96ae41bae52c57b00ecf87f051c62acbe99e2` and returned NO-GO. This patch specifies the existing fallback and admission boundaries while preserving the three-change scope.

| Finding | Disposition | Closure at plan review and implementation |
| --- | --- | --- |
| Consistency P2-1 | Remove the required combined benchmark and LMDB comparison, in line with the operator’s direction. Retain the independent probes and the estimate caveat. | Read the revised acceptance steps and confirm that functional qualification can pass without new combined timing. |
| Consistency P2-2 | Limit the ordinary lookup to a usable writer. Preserve terminal replay failure after an error or identity mismatch. | Check the revised failure rule, then exercise successful replay and a changed ID after a put using the original ID. The latter must close the writer without publication. |
| Safety P2-1 | Require a supported decoder for each admitted publication, including row-wise and packed changes in one retained lineage. | Open a real old-build catalog, append a packed change, reopen, and verify both histories and indexed reads. Rebuild against the same journals. |
| Safety P2-2 | Before mutation, ordinary create may run. After native success, finish the existing UUID through ordinary lookup and register it once if the optional wrapper proof is unavailable. | Force the post-create proof miss and verify canonical identity, one committed creation and rollback invalidation. |
| Consistency P3-1 | Specify the independently measured retry results. Record the typed harness’s 16 MiB setting and the absence of native retry counts in its log. | Match the configured capacity to the retained harness and the measured retry result to the two native logs. |
