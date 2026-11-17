# Mapped and Generations development checkpoint

17 November 2026. Requested checkpoint for continued testing; no further
recovery implementation or qualification was awaited before publication.

| Repository | Commit | Scope |
| --- | --- | --- |
| gyldan-generations | `a2a4b9a` | Canonical snapshot checkpoint, explicit resume, provider origin hooks and abandonment cleanup. |
| gyldan-mapped | `c551f4f` | Reopened sealed-candidate durability fix and prior root-v2/current-replay interfaces. |

Generations passed 103 checks per Debug/Release mode on seven compiler and
architecture profiles. The latest Mapped fix passed 66 checks per mode on
Windows 11 and WSL GCC; its preceding root-v2 checkpoint passed 65 checks per
mode on all eleven platform/filesystem profiles plus GCC/Clang sanitizers.
Exact reports and source bundles are recorded in the member validation docs.

Remaining work includes sealed-prefix restart, two-origin durable certificates,
private replay overlays, isolated damaged-segment repair and the Store-level
checkpoint-to-published view adapter. Power-loss qualification remains outside
this testing checkpoint. The API/proposal documents identify these gaps; they
remain requirements for the complete implementation.

Shared/Engine assembled qualification is tracked by their owners. Their
uncommitted implementation and unrelated workspace documentation are excluded
from these member commits. Use reproducible test databases while integration
qualification continues.
