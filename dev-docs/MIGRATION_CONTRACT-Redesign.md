# Migration contract redesign

Target `main` for alpha. The operator settled the design and authorized a
fresh Phase 0 review on 25 November 2026. The second NO-GO at
`e94990210558b8980c65015fe6c33d4ed7ddb216` remains the verdict on the former
candidate. All earlier reviews remain filed.

The first milestone is a reviewed contract. The implementation order is
detached prepare and preflight, live conversion, guarded publication in the
caller's transaction, focused rollback and journal replay qualification, bulk
conversion, and COW local-migration and merge qualification.

| Prior finding | Settled rule in the replacement | Closure case |
| --- | --- | --- |
| Safety P1-3 | An overlay that runs a converter owns surviving output writes and tombstones. The receipt commits with ordinary local fields. A current inherited record and untouched compatible fields retain ordinary inheritance. | Convert against a lazy parent with a changing host value; roll back and retry, then commit. Reopen and rebuild without Python. Check the committed result, its shadow over parent edits, and untouched inheritance. |
| Safety P2-6 | A COW child authors and publishes its own transitions against creation ancestry and local state. The provider resolves visible Migration records through ordinary history. | Rebuild a child with a local migration from its journal and the captured parent prefix. A newer parent change is outside the required prefix. |
| Consistency P2-9 | Publish exact schema edges individually. An old record can execute the ordered path in one conversion, using each validated detached result as the next immutable source. | Publish at least three child-local edges, convert an old record through them with its local override, and verify atomic failure on the last step and exact results after replay. |
| Consistency P2-7 | Specify canonical nested preimages for reads, read sets, scans, and assessment. | Reproduce missing-slot and keyed-read digests, order and deduplicate rows, and verify the two-handle assessment digest on both providers. |
| Consistency P2-10 | Guard the initial facade and provider mutation points, including warm Python working buffers. | During preflight attempt a pending scalar edit and a collection edit on a separate active facade transaction. Both fail before changing state. |
| Consistency P3-3 | The facade name defaults to `migration`. The field-split and validator examples supply explicit names. | Check the normalized names and confirm invalid identifiers are refused. |

The overlay rule supersedes the old same-input ownership test. The COW rule
supersedes special provider adoption of post-creation parent transitions.
Per-hop merge still assesses the direct receiving parent and applies only
approved exact paths and authorized outputs. Previously settled transaction
identity, capture isolation, retained reads, and stale-query protections
remain part of the contract.
