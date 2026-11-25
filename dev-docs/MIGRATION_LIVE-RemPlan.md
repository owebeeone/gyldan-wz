# Phase 2 live conversion remediation

Target `main` for GyldanDB alpha. The Code and State reports both returned
NO-GO at workspace `95a133700ba7fc4dc1d7f208c731e1ccfa3aee83` with lock blob
`e24750d08f59a641e4a2fa18557a4cb253c4f96f`. Each defect is bounded within
the accepted source-capture, transaction and journal design.

| Finding | Correction | Closure evidence |
| --- | --- | --- |
| State P0-1 | Use the receiving layer's durable source cutoff or birth to establish whether an ancestor's applied prefix covers the record. Preserve ordinary local writes after the target schema became effective and keep pre-cutover local overrides in the conversion source. | Reference and installed Shared assignment and tombstone, idle read and query, committed reopen and replay, untouched inheritance, and genuine old overlay override. |
| Code P2-1 | Reuse an accepted capture projection only when its observed inputs, transitive dependencies, exact path and affected outputs agree with the frozen capture. Preserve each projected field's actual producing step in native capture evidence. | Native and Reference stale cursors over a changed dependency refuse before yielding. Compatible captures reuse accepted results without re-running converters or overwriting later work. |
| Code P2-2 | Match changed migration heads to the concept ancestry already recorded by generic lens dependencies, including captures from before vocabulary installation. | Both normal and explicitly generic tracking advance an initially empty lens to the same result as a fresh evaluation after publication. An unchanged COW capture retains its results. |
| Code P2-3 | Allow a previously idle capture to attach to an eligible caller attempt at the exact same base. Recheck observed inputs and affected outputs. | Native and Reference same-base attempt, unrelated edit, ended attempt and changed-base cases. |
| Code P2-4 and State P2-1 | Attest known script runtimes under the callback guard before implicit writer admission. Recheck the exact attempt and base and attest execution and newly discovered dependencies. | Malformed and differing dependency manifests leave an idle Shared endpoint idle throughout and retain an existing explicit attempt. |
| Code P2-5 | Expose the physical source capture in the invocation and keep receiving view and attempt identity separate. | A recording native runner sees the exact root and mixed overlay source Versions beside the exact old schema and source value. |
| Code P2-6 | Preserve the structured failure row and existing cause across the native read boundary. | Missing required slot and validator refusal expose migration, handle, record, phase and property, with atomic cleanup. |
| Code P2-7 | Propagate migration errors through native relationship lookup. Keep ordinary missing relationships empty. | Direct read, predicate and outward lens propagate the same named error and clean up any implicit attempt. |
| Code P3-1 | Restore ordinary unknown-attribute lookup after closing the backing storage. Preserve errors on actual fields. | The generated object tests exercise live, committed and fixed instances and cover both known and unknown fields. |

Repeat the provider, transaction, rollback, historical capture and journal
replay selections against one settled tuple. The amended epoch classification
and runtime admission move two previously reviewed boundaries. The fresh Code
and State review must rerun every original counterexample on its axis. Guarded
publication follows acceptance of the amended live conversion checkpoint.

[Code report](MIGRATION_LIVE-ReviewCode.md) · [State report](MIGRATION_LIVE-ReviewState.md)
