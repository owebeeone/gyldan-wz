# Mixed parent handles slice 3 remediation

The reviewed native checkpoint is workspace `aed260f7fda46170a9b48dc10398e7d1e650afe2`. Target `main`, GyldanDB alpha. The integration branch stays separate until the remaining checks pass.

| Finding | Correction and verification |
| --- | --- |
| Code P2-1 | Schedule effective history using the recorded Begin and creation anchors for each captured occurrence. Match the Reference sequence in which the intermediate publication observes a frozen sibling’s write before the root advances. Assert event order, retained snapshot values and backward traversal. |
| Code P2-2 | Allow change metadata if any occurrence admits the source coordinate. Test a frozen first occurrence and a newer live occurrence, with rejection beyond both bounds. |
| Code P2-3 | Carry both binding representations in native birth diagnostics. Verify the UUIDs, types and live path, with owner and journal state unchanged on refusal. |
| State equal rewrite | Preserve the writing coordinate of the final equal ordinary assignment when an unrelated effect makes the transaction publish. Exercise repeated assignment and a wholly net-no-op control. |

The accepted multiple-parent cycle gate includes an all-COW combination and rejects before storage allocation or recording. The first-attachment race remains [open and deferred](DETACHED_DEFINITION_ATTACHMENT_RACE.md).
