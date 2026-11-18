# Round Two bug update

18 November 2026. The [Round Two review](ROUND2.md) is the baseline. Of its
33 open findings, **13 have fixes on member `main` branches, one was closed
as intended behavior, and 19 are still unfixed**. This snapshot reflects
member commits, source and work in progress.

## Open queue, in priority order

This order weighs impact on current database and validation paths. The
coordination notes flag overlap with the active ReFS work. Start with
**R2-004** for the highest-ranked finding without an active workstream.
The original ranks are retained for discussion, with the empty GCI matrix
moved to the bottom group by the owner.

| Original rank | Finding | Why it matters now |
| ---: | --- | --- |
| 4 | **R2-004 · Shared Python record names** | Embedded NULs can truncate names and collapse distinct properties on a read. Coordinate installed-wheel validation with the Shared Python ReFS work. |
| 6 | **R1-012 · Files identity registry** | Long-running processes retain expired registry entries as distinct physical files come and go. Coordinate changes in Files. |
| 7 | **R2-014 · Store allocation failure** | A failing layout hook in the plain store can consume placement or identity and return the wrong failure. |
| 8 | **R2-003 · Log capture failures** | Replacing or disconnecting a route during capture can lose failure evidence or attribute it to the wrong destination. |
| 9 | **R2-010 · GCI target architecture** | Host metadata can pass a target check for the wrong ABI. |
| 10 | **R2-020 · Python reference inheritance** | The test provider accepts invalid inheritance keys, so it can give false confidence about schema validation. |
| 11 | **R1-015 · Core Python entry selectors** | Wrapping a no-key value can bypass validation for keyed entry selection. |
| 12 | **R2-015 · Object Table fixed references** | A retained reference can keep a stale address under a conforming provider that remaps between views. Current stable-address binding was unaffected in the review. |
| 13 | **R1-011 · Core integer binding** | Key normalization bypasses the supplied integer type, undermining custom bindings. |
| 14 | **R2-013 · BigInt custom allocators** | Assignment is unsafe with accepted unequal stateful allocators. Current always-equal bindings are unaffected. |
| 15 | **R2-018 · Radix Map custom codecs** | Removal fails to compile for otherwise supported codecs without a null factory. |
| 16 | **R2-012 · Base numeric codec** | Explicit cv-qualified boolean and character types can bypass integer-only constraints. |
| 17 | **R1-016 · Testing allocator counters** | Cross-thread destruction can underflow or leave phantom live bytes in test accounting. |
| 18 | **R2-016 · Memory fork coverage** | The full session lifecycle lacks an injectable process token for testing on systems without fork. |
| 19 | **R2-008 · Core change-number binding** | The facade prevents narrow change-number bindings used to test exhaustion. |
| 20 | **R1-017 · Source rule checker** | An unrelated loop can be mistaken for a do-while terminator, weakening the brace check. |
| 5 | **R1-014 · GCI empty test matrix** | A profile with no presets can report success without running any tests. Moved to the bottom group by the owner. |
| 21 | **R2-009 · Core Python negation · P3+** | Invalid operands can return an integer instead of a named validation error. Reprioritized to last by the owner. |

## Work already being handled

- **R1-013 · Files fork teardown** has a [fork policy study](FORK_POLICY_STUDY.md).
  The finding remains open pending a supported-lifecycle decision.
- **ReFS durable creation** has an active workstream across Files, Shared
  and Shared Python. It is a platform capability tracked separately from the
  33 findings. The queue flags overlap where a separate bug has no confirmed
  owner. No numbered finding is excluded solely because its repository has
  active changes.

## Fixed or closed

| Finding | Disposition |
| --- | --- |
| **R1-002, R1-008, R2-005 · Mapped sealing** | Seal state synchronization, recorded generation and retry fixed in `dba14d8`. |
| **R1-005, R2-007 · Query lifetimes** | Traversal owns its plan and choices share ownership of their specifications. Fixed in `cdff250`. |
| **R1-010 · Grow-list reentrancy** | Guard scoped to its store in `948df57`. |
| **R2-001 · Engine failed commit preparation** | Rolls back and releases the writer in `e35b4c7`. |
| **R2-002 · Engine repeated close** | Already-closed handles are a no-op in `a3cdc2b`. |
| **R2-006 · Python collection references** | Collection references resolve through the owning handle in `a20384c`. |
| **R1-004 · Shared recovery** | Published Journal `b441bb7` and Shared `c120deb` reject a saved anchor that skips a journal commit. Windows passed 72 Journal tests and six focused Shared checks. Sync the workspace pins after the staged ReFS work lands. |
| **R1-009 · B+ tree corruption checks** | Inspection rejects a reachable branch with no children in `745b593`. All 32 tests passed on Windows and on WSL with address and undefined behavior sanitizers. |
| **R2-011 · B+ tree inspection lifetimes** | Temporary contexts are rejected in `7bafa3b`. |
| **R2-019 · Python reference creation order** | Local-first order agrees with Engine in `2da88df`. |
| **R2-017 · Catalog reserved logs name** | Closed as intended behavior. CAT-57 reserves the name for diagnostic logging in `3f794cd`, with the review disposition in `518dd79`. |

Round Two had already recorded **R1-001, R1-003, R1-006 and R1-007** as fixed
in source. Those four are outside the 33-finding count.
