# COWAR design remediation plan

Both axes returned **NO-GO** on root `2083d8d828856e5a51c275d3cbf4adb44456a021`. The [Consistency report](COWAR-ReviewConsistency.md) and [Safety report](COWAR-ReviewSafety.md) independently identified the stream-inventory ambiguity. Both reports are filed verbatim. The lane owner accepts all four blocking findings. Each concerns a decision the capture writer or staging extractor already owns.

## One design patch

| Finding | Disposition | Design-level closure test |
| --- | --- | --- |
| Consistency P2-1 | Separate inaccessible descriptive metadata, uncertain content-stream inventory and failures in a required tree observation. Specify when a stream becomes promised. | Trace a readable file with denied descriptive xattr listing, denied stream listing, and a known unreadable named stream. For each policy, determine the diagnostic, archive visibility and completion status. |
| Safety P2-2 | Use the same capture decision for an unknown stream inventory across creation and fidelity. Loss permission must identify the affected family, including permission to omit potentially undiscovered content. | Keep the main stream readable while enumeration of other streams fails. The default and exact modes must refuse. Only explicit permission for the unknown inventory can yield a published partial archive with that uncertainty recorded. |
| Consistency P2-2 | Use the existing unsupported-entry policy for non-symlink reparse points. Define what a loss record can preserve and how readers treat it. Keep the three core object kinds. | Walk a junction and an unknown reparse tag through default, exact and explicitly partial capture and restore. No path can descend through the node, invent a symlink or activate a raw record. |
| Safety P2-1 | Require effective isolation of each staged descendant through publication. A profile that cannot isolate a requested access change must decide on restrictive partial replay or refusal before applying it. | Trace a known Windows staging path with a second ordinary principal who has traverse bypass and would have final access. The principal cannot read or mutate staged data. The result either installs with qualified isolation, keeps private access and reports the loss, or refuses exact replay before broadening permissions. |

Consistency P3-1 is nonblocking. The content-inventory clarification will explicitly cover directory-owned streams on the root and empty directories, with the same loss rule for content the initial profile cannot represent.

The correction stays within the three core object kinds and single no-replace installation. It changes a platform assumption about staging with Windows permissions. Under review-loop step 5.5 a fresh peer-blind pair will replace the first pair for a full review of the corrected SHA. Each incoming reviewer must retrace every prior finding on their axis. Platform qualification cases in the design describe future implementation evidence. This gate checks the design text and its decision traces.
