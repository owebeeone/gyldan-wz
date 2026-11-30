# Map insertion order landing remediation

Both first-round reviewers withheld approval for the frozen next-alpha candidate. Submit all three fixes in one revision for `main` and return it to the same reviewers. [Code review](MAP_INSERTION_ORDER_LANDING-ReviewCode.md) · [State review](MAP_INSERTION_ORDER_LANDING-ReviewState.md)

| Finding | Fix and closure evidence |
| --- | --- |
| Code P1-1 | The publisher seeds positions for prospective winning entries written while an existing empty list is still a list and converted once to a map before commit. Exercise keys 8 and 0 in both providers and verify order and values after commit, native reopen and forced replay. Keep the empty activation and missing owner activation controls. |
| Code P2-1 | The Python decorator treats absent collection entry metadata as unspecified and uses the existing type checks. Exercise stored empty lists and maps, a repeated declaration with no version change, and normal writes after reconciliation. |
| State P2-1 | Recover eligible lower placement evidence for explicit historical captures when the live overlay has tombstoned the entry. Bound the lookup by the selected capture and require continuity of interpretation, binding and raw incarnation. Compare exact token and recipe and check the tombstoned live read, the fully pinned historical read, the explicit mixed read before and after forced replay, and changed incarnation. |

The existing writer and replay responsibilities apply. The format-changing release also requires the separate journal upgrade and documentation.
