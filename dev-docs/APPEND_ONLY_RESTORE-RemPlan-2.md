# Append-only restore design remediation plan 2

Target `main`, GyldanDB alpha. The [Consistency and Surface](APPEND_ONLY_RESTORE-ReviewConsistency-2.md)
and [Safety](APPEND_ONLY_RESTORE-ReviewSafety-2.md) reports returned NO-GO on
`791303e77dc3b22b19c8531a7b58be858f54a89c). They verified the original
counterexamples against that checkpoint and independently found the bootstrap
history conflict. Safety classified one new architectural root cause, the
replay evidence boundary. This is the second authorized remediation. The
architectural stop threshold has not been reached.

| Finding | Disposition | Design-level closure test |
| --- | --- | --- |
| Consistency P2-4, Safety P2-1 | Correct together. Keep numbered built-in state and creation order at root 1, with the native empty public bootstrap creation and touch event lists. | Read a stored built-in slot at 1 and verify no bootstrap slot event through native property history or the two Python methods. Repeat on replay and durable reopen where supported. Still restore bootstrap after a store-only write at 2. |
| Consistency P2-5 | Keep the latest visible occurrence per coordinate, then reconcile the coordinate list with the same-layer ascending requirement. Keep cursor occurrence chronology. | For the explicit `O6/R3` counterexample, check the relevant newest-first cursor subsequence `R3,O6,R4,R3` and the convenience subsequence `R3,O6,R4`, with just one `R3`. |
| Consistency P3-2 | Clarify both Shared paths. The production session returns `CoreHandle` and its inherited helpers go through `core_call`. Exercise the exported raw `NativeHandle` separately in a bridge fixture. | Observe the actual dispatch routine for restore, inspection, backward mode and forward navigation. Compare result types and faults through both entry points, and check physical helpers on the session-returned handle. |
| Safety P2-2 | Treat already-interned receiver-local UUID identities as unavailable for ordinary new allocation. Preserve that guard across durable reopen and replay. | Create X, restore it away, reopen and make the test UUID source offer X. Ordinary creation cannot use X, the restore still reintroduces X with its original order, and history distinguishes the removal from any new creation. Exercise the separate heap captured replay and reference same-owner paths. |
| Safety P2-3 | Persist and advance a receiver-local live ancestry lower bound from admitted publications. Verify restore input ancestry against the bound on replay, alongside the existing chain, COW and materialization checks. | Replay the well-shaped stale `O5/R3` validation claim after admitted `O5/R4` and reject before publication. Confirm the bound survives a restore whose historical pins regress, unnumbered child adoption, and checkpoint-plus-suffix. Admit a valid capture below the incidental cross-journal replay frontier when it meets the receiver bound. Reference checks the matching live refusal. |

Apply one scoped design revision. The replay trust-boundary change triggers
fresh peer-blind reviewers under Step 5.5. Each replacement inherits the new
findings and the relevant prior closure traces. Scope here is source-backed
design review. No runtime implementation, landing or release is authorized.
