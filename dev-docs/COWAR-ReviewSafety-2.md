# COWAR design — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/COWAR_DESIGN.md`, corrected initial design at `b51f2611bcb1e5bd33dd4692e128e825b63dc6cf`.  
**Baseline:** Workspace root `6e3f577918221867bc737cc1203179a56c04ccf0`. First reviewed design at `2083d8d828856e5a51c275d3cbf4adb44456a021`.  
**Date:** 2026-12-01, Sydney.  
**Axis:** Safety of capture, validation, extraction and publication. Independent, adversarial, read-only. A fresh replacement Safety reviewer retraced the original counterexamples without access to the current peer report. Filed verbatim by the lane owner.

**Verdict: GO.** Both prior Safety P2 findings are closed. No new findings.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Preserve effective isolation of every descendant through installation. | At lines 104 and 108, give a second Windows principal traverse bypass, the full staging path and prospective child access through either an inherited grant or ownership. The extractor must start with restrictive effective access and assess each change before applying it. If the principal could gain access during staging, the extractor withholds the change and reports partial fidelity, or refuses exact replay before the grant. The same rule covers the interval after verification. Line 147 checks that the principal cannot retain a pre-install handle. | Closed |
| P2-2 | Give denied stream discovery one result under each capture policy. | At lines 32 and 68–76, keep primary data readable and deny enumeration of additional streams. Default and exact capture report the indeterminate family and publish nothing. A prior permission covering undiscovered content of that family and scope permits a partial archive, with the uncertainty in both manifest and result. Permission for an unrelated family does not qualify. A read failure on a promised stream still refuses publication. Line 146 repeats the case when discovery depends on xattrs. | Closed |

## Changed-range analysis

The diff from the first review changes stream ownership, capture-policy decisions, reparse omissions, reader validation, extraction isolation and their qualification cases. A junction or unknown reparse tag can produce an explicitly authorized omission record. Its parent and name are validated, and it has no children, object ID or replay action. Root and empty-directory streams now follow the same content-loss decision as other unrepresentable streams. These changes match the merged dispositions. I found no new architectural root cause.

## 0. Evidence base

`git rev-parse HEAD` returned the review SHA at both boundaries. I read design lines 1–149 with `git show`, compared the two design revisions, and read both first-round reports, the remediation plan, the workspace rules and the C++ layout standard. I checked the root-locked Shared authority and design (`6ff1d146`), Catalog API and header (`006c256a`), Mapped segment header (`39be3d15`) and Files directory-durability note (`17fb6bbf`). Microsoft documents the traverse privilege underlying P2-1. The closure checks were design traces. [Windows traverse-bypass semantics](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/bypass-traverse-checking)

## Problem, requirement provenance, and scope

The operator wants a portable archive that can share local storage and reconstruct the tree it recorded after the source disappears. The final scope correction permits live capture and mixed-time observations. A detected membership change aborts the attempt. Same-length writes can yield a mixed-version file. The optional Gyldan format-reader lease excludes incompatible-format rebuilding for one database. It supplies no catalog-wide exclusion. The closed-fixture reopen test therefore establishes a result only for that known source state. Positioned reads and ordinary copies provide a supported design route when stable mapping or cloning is unavailable. The authorized deliverables are the root design and its review evidence. Neither closure requires a member change, lock redesign or implementation release.

## 2. Invariant analysis

- **Captured bytes.** A hash match requires byte comparison. A source change between scan and clone is checked against retained observations before the destination unit enters the index. Mutable inputs use bounded positioned reads when truncation could invalidate a mapping.
- **Restore integrity.** The reader retains the validated structural bytes and verifies the buffer actually copied or the bytes in the staged clone. Archive mutation after preflight cannot silently substitute an unchecked payload. Checked logical lengths and cumulative budgets cover files with large holes.
- **Publication.** Handle-relative staging, inert link handling and atomic no-replace installation protect the destination during extraction. A concurrent destination creator keeps its entry. A failed post-install durability barrier produces a visible, durability-unconfirmed result. Retry cannot overwrite that result.

## 3. Risks and next action

Actual clone eligibility, Windows access isolation and crash durability still require the platform exercises in lines 137–147 before an implementation claims those capabilities. The lane owner can merge this GO with the independent Consistency verdict on the same SHA. The target is root `main`, alpha documentation only.
