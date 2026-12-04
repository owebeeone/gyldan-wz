# Native handles with mixed parent links — Consistency review stopped

**Review object** `dev-docs/MIXED_PARENT_HANDLES_DESIGN.md` at `7943d61c1b42078323f03dd916c13484021521b6`, blob `3d0ff8d930bce22d4fe221ea36787c38a456ad69`  
**Date** 4 December 2026  
**Verdict withheld** The reference tuple changed during the review.

At entry, all repository heads matched the assigned tuple. At exit, the `gyldan` member’s `HEAD` had advanced from `0bd5385e1ddb3c7c78eb1f7ce23fc3eb467587ad` to `71ebf8f304e848a9da613da78dfc4501c5c38f87`. The pinned `gyldan` commit still resolved. The workspace-root commit, draft blob, and every other member head matched the assigned tuple at exit.

The checkpoint changed only the design document, and `git diff --check` returned no diagnostics. The reviewer stopped at the tuple discrepancy as required by the review protocol. No files were modified and no build or runtime tests were run.
