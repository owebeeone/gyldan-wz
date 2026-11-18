# Round Two bug update

18 November 2026. The [Round Two review](ROUND2.md) is the baseline. Of its
33 open findings, **13 have previously recorded fixes, 15 have locally
committed fixes, three were closed by disposition, and two remain unfixed**.

The current release target for fixes in this update is alpha on `main`.

## Open queue, in priority order

This order weighs impact on current database and validation paths. The
original rank is retained for discussion. The remaining unassigned finding
was moved to the bottom group at the owner's direction.

| Original rank | Finding | Why it matters now |
| ---: | --- | --- |
| 21 | **R2-009 · Core Python negation · P3+** | Invalid operands can return an integer instead of a named validation error. Reprioritized to last by the owner. |

## Newly committed local fixes

- **R2-004 · Shared Python record names** has a tested local fix in the
  [Validator workstream](../gyldan-validator/dev-docs/VALIDATOR_SYNTAX.md).
  The standalone validator passed all 15 GCI profiles in Debug and
  Release. Core and Engine enforce the built-in identifier rule.
  The focused Shared Python check rejects NULs in both schema name
  kinds and verifies a property rule after reopen. WSL Shared Python
  checks covered the full suite across two runs, with 72 passing cases
  and one platform skip. Commits: Validator `0577b59`, Core `73396f0`,
  Engine `50dd670`, Core Python `7f8c523`, Test Python `af59875`, and
  Shared Python `61bb9a1`.
- **R1-012 · Files identity registry** has a tested local fix in Files and
  Catalog. Rescans prune expired identities and preserve live ones. Catalog
  passed 54 tests each on Windows and WSL. Files passed 91 on Windows with
  one ReFS-only skip and 86 on WSL. Files `dba3d96` and Catalog `a11564b`.
- **R2-014 · Store allocation failure** has a tested local fix. A failed
  layout hook preserves placement and identity. All 60 tests passed on
  Windows and WSL. Store `81b735f`.
- **R2-010 · GCI target architecture** has a tested local fix. GCI reads the
  compiler ABI artifact and rejects unverified targets. WSL passed 25 tests
  including a real GNU 32-bit build. Windows passed 24 with the Linux-only
  case skipped. GCI `8845630`.
- **R2-020 · Python reference inheritance** has a tested local fix in the
  Python test provider. Invalid keys leave the transaction and inheritance
  unchanged. Windows installed-wheel validation passed 114 tests with one
  POSIX-only fork skip. Test Python `af59875`.
- **R1-015 · Core Python entry selectors** has a tested local fix. Keyed
  selectors reject both bare and wrapped no-key values. All 36 Core Python
  tests passed on Windows. Core Python `c423f08`.
- **R2-015 · Object Table fixed references** has a tested local fix.
  Resolve through the base store's fixed pointer in the current view.
  Windows and WSL each passed 133 Object Table tests and seven Grow-list
  tests, including the downstream prepared-write path. Object Table
  `3dbd38a` and Grow-list `7959f31`.
- **R1-011 · Core integer binding** has a tested local fix. Key normalization
  uses the selected integer binding. Windows and WSL each passed 58 tests.
  Core `73396f0`.

- **R2-013 · BigInt custom allocators.** Assignment and swap reject unequal
  allocators before changing either operand. Windows and WSL each passed 45
  tests. Nine allocator checks passed with sanitizers. BigInt `3b1ba72`.
- **R2-018 · Radix Map custom codecs.** Removal uses the codec's empty-slot
  operation. Windows passed 45 tests. WSL passed 44 with one compiler
  capability skip. All seven downstream Grow-list checks passed.
  Radix Map `cfe3ef7`.
- **R2-012 · Base numeric codec.** Explicit codec calls reject qualified
  boolean and character types. Windows and WSL each passed all 79 tests.
  Base `b97dcd2`.

- **R1-016 · Testing allocator counters.** Cross-thread frees debit the
  allocating thread's counter even after that thread exits. Testing `1f4e1a6`.
- **R1-017 · Source rule checker.** A trailing `while` is exempt only when
  the preceding brace closes a `do` body. The regression catches an unbraced
  `while` after an unrelated `if` block and preserves nested `do-while` loops.
  Testing `2c98b28`.

The full Testing suite passed all 12 checks on Windows and on WSL with
address and undefined behavior sanitizers.

- **R1-014 · GCI empty test matrix.** Test profiles with empty preset lists
  fail before workers start. WSL passed all 29 tests. Windows passed 28
  with one Linux-only skip. GCI `7c10287`.
- **R2-003 · Log capture failures · P3+.** Reports the error to the
  original destination and discards the partial record. All 31 Log tests
  passed on Windows and on WSL with sanitizers. Log `93abf12`.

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
| **R1-004 · Shared recovery** | Published Journal `b441bb7` and Shared `c120deb` reject a saved anchor that skips a journal commit. Windows passed 72 Journal tests and six focused Shared checks. The workspace pins include Journal and the local Shared merge `f3e43ab` with ReFS. |
| **R1-009 · B+ tree corruption checks** | Inspection rejects a reachable branch with no children in `745b593`. All 32 tests passed on Windows and on WSL with address and undefined behavior sanitizers. |
| **R2-011 · B+ tree inspection lifetimes** | Temporary contexts are rejected in `7bafa3b`. |
| **R2-019 · Python reference creation order** | Local-first order agrees with Engine in `2da88df`. |
| **R2-017 · Catalog reserved logs name** | Closed as intended behavior. CAT-57 reserves the name for diagnostic logging in `3f794cd`, with the review disposition in `518dd79`. |
| **R2-016 · Memory fork coverage** | Closed by requirements change. MEM-14 uses the existing real POSIX fork test for session lifecycle coverage. |
| **R2-008 · Core change-number binding** | Closed as a non-issue. Core can keep its fixed change-number type across the provider and handle APIs. |

Round Two had already recorded **R1-001, R1-003, R1-006 and R1-007** as fixed
in source. Those four are outside the 33-finding count.
