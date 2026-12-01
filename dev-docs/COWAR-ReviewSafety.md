# COWAR design — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/COWAR_DESIGN.md`, initial design, root `2083d8d828856e5a51c275d3cbf4adb44456a021`.

**Baseline:** Root `6e3f577918221867bc737cc1203179a56c04ccf0`. Design and reference sources inspected at immutable revisions.

**Date:** 2026-12-01, Sydney.

**Axis:** Safety of capture, extraction, degradation and publication. Independent, adversarial, read-only. The other axis runs in parallel. This report relies solely on the evidence below. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P2 findings block. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

---

## 0. Evidence base

I read `AGENTS_GWZ.md`, `AGENTS.md`, the individual Safety brief, the complete sealed design (lines 1–139), and the workspace C++ environment and layout standard. `git rev-parse HEAD` returned the review SHA at both the beginning and end. I used `git show` for the design and root lock, and `git show` or `git grep` against the locked Shared authority and design (`6ff1d146`), Catalog API (`006c256a`), Mapped segment header (`39be3d15`) and Files directory-durability note (`17fb6bbf`). Microsoft’s documented access model supplies the platform evidence for P2-1. The review involved no writes or execution tests.

## Problem, requirement provenance, and scope

The operator requested a design for a self-contained tree archive that can share local payload extents, survive ordinary transport, and restore the bytes it actually recorded. The final correction permits mixed-time source observations. Neither database quiescence nor a new lock is required. The blocking invariants come from the design’s own promises of private staging until installation and explicit treatment of capture loss. Both corrections belong in the root design. Existing filesystem and Gyldan components are reference-only. No implementation, protocol change or release is required.

## 1. Findings

### [P2-1] A private ancestor alone cannot isolate descendants during Windows ACL replay

**Location and invariant.** Lines 96 and 100 rely on the extractor’s private wrapper while it applies native permissions before installation. The extractor must preserve staged confidentiality and integrity until publication, including when replay broadens access on a child.

**Failure.** On NTFS, ordinary users can have the default traverse-bypass privilege. A child DACL can therefore grant access by known path even while its ancestor denies listing and traversal. During authorized replay, a child may become readable or writable to a second account before the final checks and rename. A later refusal cannot retract a disclosure. A write after final verification can also invalidate the published result. Microsoft documents this distinction explicitly. [Bypass traverse checking](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/bypass-traverse-checking)

**Correction and closure.** Require isolation effective for each affected descendant through installation. On profiles lacking a qualified isolation mechanism, keep restrictive object permissions with a recorded loss where permitted, or refuse exact replay **before** broadening access. A secret staging name is insufficient. Add a Windows qualification case with a known staging path and a second ordinary principal granted final access. Require that staging stays inaccessible through refusal or installation, or that the adapter selects its documented restrictive outcome.

### [P2-2] Failed stream inventory has two default capture outcomes

**Location and invariant.** Line 32 requires the writer to abort on an unresolved inventory. Lines 18 and 68–75 permit recording undetermined or uncapturable families with partial status, and separately require permission to omit a *known* data stream. The writer must give a deterministic result when it cannot determine whether a file carries additional bytes.

**Failure.** A file’s main stream is readable, but the adapter cannot enumerate its named streams. The file may have no additional streams or several. One reading requires aborting. Another permits publishing a partial archive under the default policy because no specific missing stream was identified. Callers cannot determine which completeness guarantee the default establishes.

**Correction and closure.** State one rule for an indeterminate content-stream inventory and distinguish it from inaccessible descriptive metadata, an observed inventory change, and failure to read a promised stream. Apply the rule consistently to default capture, explicit loss permission and exact capture. Add a fixture with successful primary reads and failed stream discovery. Specify publication, diagnostic and completion status for each policy.

## 2. Invariant analysis

The archive-local index, collision byte comparison and captured-byte readback close the scan-to-clone mutation window. The reader retains validated structure and verifies the bytes actually copied or cloned. A shortened live file uses bounded positioned reads and can fail without a mapping fault. No-replace installation preserves a concurrently created destination. A failed post-install barrier has a distinct visible result.

The existing Gyldan format-reader lease covers one database’s incompatible-format operation. Separate writer and maintenance authorities and the non-atomic Catalog scan support the design’s limited claim. The known-record reopen check applies to the deliberately stable fixture. It imposes no prerequisite on ordinary capture.

## 3. Risks and next action

Native isolation and crash durability ultimately need platform evidence. The immediate action is to amend the two design contracts and return the sealed revision for re-verdict. The documentation target is root `main`, alpha, with no implementation release or backport.
