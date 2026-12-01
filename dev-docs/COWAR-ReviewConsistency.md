# COWAR design — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/COWAR_DESIGN.md`, initial design at `2083d8d828856e5a51c275d3cbf4adb44456a021`  
**Baseline:** `gyldan-wz` at `6e3f577918221867bc737cc1203179a56c04ccf0`. Member sources were read at the reviewed root’s lockfile revisions.  
**Date:** 2026-12-01, Sydney  
**Axis:** Consistency with the operator’s corrected scope, source contracts, archive model and qualification examples. Independent, adversarial, read-only. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P2 findings block. One P3 clarification concerns directory streams. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

---

## 0. Evidence base

`git rev-parse HEAD` returned the review SHA at both boundaries. `git show` supplied design lines 1–139. The scoped baseline diff adds that one file. I checked the workspace instructions, C++ layout standard, Base primitives, Files API and directory durability contract, space probe, GCI example configuration, Mapped segment header lines 6–118, Catalog header and API, Shared authority lines 275–301, Shared design lines 184–192, 385–410 and 591–602, and the native Python reopen example. I also checked the documented filesystem operations. [ReFS restrictions](https://learn.microsoft.com/en-us/windows-server/storage/refs/block-cloning) · [Linux range cloning](https://man7.org/linux/man-pages/man2/ioctl_ficlonerange.2.html) · [Linux partial EOF checks](https://github.com/torvalds/linux/blob/master/fs/remap_range.c) · [Apple clonefile](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/man/man2/clonefile.2)

## Problem, requirement provenance, and scope

The operator requested a portable tree archive with cheap same-volume creation and explicit handling of uncapturable native metadata. The final correction permits live, mixed-time input. Both blockers concern decisions the archive writer and reader must make for ordinary source entries. Each can be resolved in this design. The only authorized changes are the root design and review evidence. Files, Gyldan database protocols and native filesystem interfaces remain reference dependencies. No source lock, snapshot, new member or executable qualification is necessary to close either finding.

## 1. Findings

### [P2-1] Unavailable metadata inventory has two default capture outcomes

Lines 32 and 68 assign different results to an unresolved inventory. Consider a stable regular file whose ordinary bytes can be read but whose extended-attribute names cannot be enumerated. Step 3 directs the writer to abort on unresolved inventory. Section 3 directs default capture to record the unavailable family and return partial completion. Two conforming implementations could disagree on whether an archive exists. Distinguish required tree, identity and promised stream-data observations from optional metadata inventory. State the outcome for an unknown stream inventory as well as a known stream whose bytes cannot be read. Close with expected results for denied xattr enumeration, denied stream enumeration and a known unreadable stream under default and exact capture.

### [P2-2] Non-symlink reparse replay has no corresponding archive object

Lines 14–20 define three object kinds. Lines 76 and 99 describe capture of other reparse tags and replay through an authorized handler. Consider a directory junction. Encoding it as a directory implies ordinary directory traversal, encoding it as a symbolic link claims different semantics, and omitting it leaves no object for the replay handler. The writer and reader need a common representation or an explicit initial-profile limit. A bounded correction can decline such nodes by default, define an inert omission record when partial capture is permitted, and defer replay. Alternatively specify a distinct leaf type and its reader rules. Close by tracing a junction and an unknown tag through capture, validation and restore, including the recorded loss or refusal.

### [P3-1] Directory-owned stream rules are implicit

Lines 15–16 describe regular-file streams. Line 75 covers every distinct named stream. A directory, including the archive root, can own a named NTFS data stream despite having no unnamed data stream. Clarify the allowed owner types and missing-main-stream rule, or apply the explicit stream-loss policy where unsupported. Include a root or empty directory with a named stream in the metadata fixture. [Microsoft directory stream semantics](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fscc/e2b19412-a925-4360-b009-86e3b8a020c8)

## 2. Invariant analysis

The worked example gives 28,684 logical bytes across distinct files and 8,195 payload bytes. Its reversed pages, shared hard-link object, trailing zeros and packed tail restore at the specified offsets. The bounded scan/clone comparison detects a rewrite between observation and installation. Stable mapped windows are optional. The copied archive retains its map and payload after source deletion.

The Shared format-reader lease occupies byte 1 and excludes incompatible-format rebuilds for one database. Ordinary commits, compatible rebuilding and catalog membership changes can proceed. Lines 112–116 correctly reserve reopen-by-ID and value comparison for a known stable fixture. The proposed envelope borrows checked decoding patterns while retaining archive-specific identity and integrity rules.

## 3. Risks and next action

Numeric encoding and measured native route coverage belong to future implementation work. Revise the two conflicting capture contracts and return the settled design for re-verdict.
