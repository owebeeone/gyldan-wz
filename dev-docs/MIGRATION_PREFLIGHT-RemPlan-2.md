# Migration preflight second remediation

Target `main` for alpha. The second independent Code and State reviews
returned NO-GO at workspace commit
`d7bde6b3563b5418884335d68ddc9e3e33fec8ab`. They verified the original
writer and recovery counterexamples are closed and classified the remaining
findings as bounded. Both independently reproduced the same assignment
attribution defect. The accepted Phase 0 contract governs all corrections.

| Finding | Correction | Closure check |
| --- | --- | --- |
| Code R2 P2-1 | Verify a package child's own declared artifact before a stored converter's from-import can load or use it. Refuse unverifiable child modules and preserve ordinary verified package exports and explicit host attestation. | Compare an undeclared child in an empty verified package, a declared unchanged child, a replaced or stale child, and a verified ordinary exported attribute. Refuse missing provenance without certifying a changed result. |
| Code R2 P2-2 | Record equivalent schema evidence on equivalent operations through old and new reference readers. | From matched native and reference captures compare exact evidence rows and canonical hashes for acquisition alone and acquisition followed by schema access. Include unaffected reference targets. |
| Code R2 P2-3, State R2 P2-2 | Carry the particular escaping detached assignment failure across the native/Python callback, including the stored runner's explicit cause. Attribute its selector only to that failure. | Compare full report rows for the actual propagated assignment, a distinct same-reason error after a caught refusal, a different later error, and a caught refusal followed by a valid assignment. Check both validator policies and the prior candidate state. |
| Code R2 P2-4 | Use the same canonical manifest identity fields and named refusal across providers. | Check unchanged, environment or module changed, interpreter identity changed and malformed returned manifests. Refuse mismatched manifests before invocation. |
| State R2 P2-1 | Serve healthy cold callback reads using supported committed admission with no writer or repair. Keep preparation pins independent of normal participant admission. | Read a healthy cold child through read-only and writable peers during a report and a converter. Verify committed values, no recovery and ordinary later access. Keep missing and unrepresented child storage refusal and later ordinary recovery controls. |

Publish the changes as one exact correction tuple. The next reviews inherit
the closure cases on their own axes. Live conversion follows Phase 1 acceptance.
