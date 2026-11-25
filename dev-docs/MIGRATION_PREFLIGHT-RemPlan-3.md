# Migration preflight third remediation

Target `main` for alpha. The second correction at
`fd7065e697520d02eb79c141e08fd10ab6dc79c0` closed the previous Code and
State counterexamples. Both reviewers returned NO-GO on the remaining
bounded findings below. They independently identified the forbidden-output
selector discrepancy. This last bounded remediation leaves the accepted
contract, stored formats, transaction boundary and public provider interfaces
intact.

| Finding | Correction | Closure check |
| --- | --- | --- |
| Code R3 P2-1 | Attest ordinary imports performed by a verified local source module during initialization and migration execution. Retain the actual artifact identities needed to reuse its initialized state. Refuse uncertifiable imports through the built-in resolver. | With an unchanged verified package source, vary an undeclared separate helper's artifact and require refusal. Verify a declared matching helper, an already initialized or cached module, and ordinary relative and explicit host-attested controls. |
| Code R3 P2-2, State R3 P2-1 | Report the attempted name, typed key and any resolved definition with the exact escaping Reference assignment refusal. | Compare complete Shared and Reference rows and unchanged committed data for excluded scalar and keyed operations and unknown target names under both policies. A fresh same-reason error after a caught refusal has no selector. |
| Code R3 P2-3 | Require a plain Python string for runtime-manifest text in Shared, consistent with Core Py and Reference. | Both providers refuse canonical text in a string subtype before invocation, with the same reason and absent runtime digest. A plain canonical manifest still invokes normally. |

Publish this correction as one settled tuple. The originating reviewers
re-verify these cases and record independent verdicts before live conversion.
