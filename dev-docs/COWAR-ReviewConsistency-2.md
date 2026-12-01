# COWAR design — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/COWAR_DESIGN.md`, initial design at `b51f2611bcb1e5bd33dd4692e128e825b63dc6cf`  
**Baseline:** `gyldan-wz` root `6e3f577918221867bc737cc1203179a56c04ccf0`. Previous reviewed design `2083d8d828856e5a51c275d3cbf4adb44456a021`.  
**Date:** 2026-12-01, Sydney  
**Axis:** Consistency with the corrected operator directive, archive invariants, native interfaces and qualification criteria. Independent, adversarial, read-only. Filed verbatim by the lane owner.

**Verdict: GO** — Both prior P2 findings and the prior P3 are closed. One new P3 concerns a qualification expectation. No P0–P2 finding remains.

## Prior-finding closure table

As the replacement Consistency reviewer, I retraced each original counterexample on the corrected revision.

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Distinguish missing descriptive metadata, uncertain content inventory and promised bytes. | Lines 32 and 68–76 give a readable file with denied descriptive xattrs a reported partial archive by default and refusal under exact capture. If the denied listing is the only fork inventory, default and exact refuse. Preselected permission covering undiscovered content can yield partial capture. A known unreadable stream can be omitted only if excluded before selection. An included stream read failure prevents publication under every policy. | Closed |
| P2-2 | Define an inert omission for non-symlink reparse entries. | Lines 84, 86, 98 and 146 give a junction and an unknown tag the same trace. Default and exact capture refuse. Authorized partial capture records the parent, name, observed tag when available, and reason. Validation rejects a name conflict. Partial restore reports the omission and creates nothing there. Exact restore refuses. | Closed |
| P3-1 | Specify directory stream ownership. | Lines 16, 73–76, 83, 98 and 146 include inventory on the root and empty directories. A discovered directory stream is unrepresentable and requires a matching preselected exclusion for partial capture. The reader rejects any represented directory-owned stream. | Closed |

## Changed-range analysis

The design diff from `2083d8d8` changes capture decisions, omission validation, stream ownership, Windows staged-access rules and corresponding fixtures. Lines 104–108 now require restrictive access from object creation and a decision before each ownership or ACL change. A profile unable to isolate a broader grant can retain restrictive access and report partial fidelity, or refuse exact replay. Line 147 tests a known staging path and inherited grants. The change fits the existing single-installation design. I found no new architectural root cause.

## 0. Evidence base

`git rev-parse HEAD` returned the review SHA at both boundaries. I inspected the design at lines 1–149, the changed-range diff, first-round reports, remediation plan, workspace rules and C++ layout standard. I checked root-locked member sources for Shared authority and design, Catalog headers and API, Mapped segment encoding, the native Python reopen test, Base primitives, Files mapping and durability, and the space probe. Native documentation supports the distinct clone routes, directory-stream case and Windows traversal assumption. [ReFS](https://learn.microsoft.com/en-us/windows-server/storage/refs/block-cloning) · [Linux partial EOF checks](https://github.com/torvalds/linux/blob/master/fs/remap_range.c) · [Apple clonefile](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/man/man2/clonefile.2) · [Directory streams](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fscc/e2b19412-a925-4360-b009-86e3b8a020c8) · [Traverse checking](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/bypass-traverse-checking)

## Problem, requirement provenance, and scope

The operator requested a self-contained tree archive with cheap same-volume placement and faithful restoration of recorded bytes. The final scope correction permits mixed-time capture. Positioned reads, copied ranges and explicit fidelity outcomes provide a route without a snapshot, application lock or database change. Only the root design and review evidence are authorized. Numeric encoding and implementation qualification remain future work.

## 1. Findings

### [P3-2] The collision qualification row leaves the expected publication result ambiguous

Line 143 groups an injected candidate-hash collision with malformed archives and ends with a refusal expectation. Two unequal pages placed in the same candidate bucket are valid input under line 33. A qualification test could credit an implementation that refuses them. When writing that test, require successful publication with two separate units and restoration of both original pages. Apply the refusal expectation to malformed or over-budget inputs. This is a bounded test-description defect. The writer contract already specifies the correct behavior.

## 2. Invariant analysis

With `P = 4,096`, the distinct file objects expose 28,684 bytes. The archive stores two full units and three tail bytes, totaling 8,195 payload bytes. Reversing the page references reconstructs `b`. The hard-link name adds no object, and `z` retains its 8,201-byte EOF through an empty map. A rewrite between scan and clone fails the retained-byte comparison. A byte copy preserves every index target after source deletion.

The Shared format-reader lease at offset 1 excludes incompatible-format rebuilds for one database. Writers, compatible rebuilds and catalog membership changes can proceed. Lines 120–124 connect the reopen-by-ID and known-value check to a deliberately stable fixture. Archive integrity remains meaningful for a live capture even if the catalog fails to reopen. The segment-header precedent supplies encoding and validation patterns while COWAR owns its format identity and commitments.

## 3. Risks and next action

Native clone coverage, access isolation and crash durability need implementation evidence before platform claims. Accept this revision on the Consistency axis and retain P3-2 for fixture specification. The documentation target is root `main`, alpha, with no implementation release or backport.
