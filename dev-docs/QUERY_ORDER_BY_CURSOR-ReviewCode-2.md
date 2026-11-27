# Ordinary query ordering implementation review, round two

Code and Python Surface axis. Target `main` for GyldanDB alpha. Candidate `39d165969c70068e96aa7b1a0750fedb8eb9a1e4` with parent `5326d2f176e8c15519007a954795dd22939df943`.

**GO. P0 0, P1 0, P2 0, P3 3 carried forward.**

The standalone Core build exposed two override errors in its test stub. The focused remedy is necessary to compile that target and falls within the authorized Core test changes. The pinned Core baseline already declares `create_handle(HandleMode, base::TreeLayout)` and has the obsolete one-argument stub override. Round two gives the stub the same second argument using `gyldan::base::TreeLayout`. Its `find` override now takes the sealed Core virtual's `gyldan::core::QueryOrder` by value and retains its `const` qualifier. Both bodies still throw the same unused-seam exception. The only changed product file is `gyldan-core/tests/support/stub_handle.h`, with two replacement lines. Production headers, the Python surface and all runtime code match the first-round seal.

## Prior findings

| Finding | Status | Round-two check |
| --- | --- | --- |
| P3-1 Auxiliary patch replay omits the new Core header | Open | The Core patch still has four paths and omits `include/gyldan/core/query_order.h`. The manifest and sealed tree include it. |
| P3-2 Common comparator fixture omits several boundaries | Open | The conformance fixture is byte-for-byte unchanged. |
| P3-3 Failure validation has no derived-only witness | Open | The relevant Engine and provider conformance fixtures are byte-for-byte unchanged. |

## Evidence

- `git rev-parse HEAD HEAD^` returned the stated pair. `git status --porcelain=v1` returned empty at entry and exit, and `git diff --check HEAD^ HEAD -- candidate` passed.
- `git diff --name-status HEAD^ HEAD` showed the stub plus review authority, manifest and Core patch updates. A Python SHA-256 check verified each of the 22 product paths against both its sealed Git blob and checkout bytes. Only the stub's manifest digest changed.
- I compared the declarations in sealed `handle.h` lines 67 and 113–114 to the overrides in sealed `stub_handle.h` lines 70 and 201, and confirmed the pre-existing `TreeLayout` mismatch against Core pin `71186a4d894bafd29e9e8936fee74ace70360c14` using `git show`. I ran `gwz status` from the baseline workspace and made no workspace or candidate edits.
- The standalone Core build rerun is separate lane-owner evidence. This re-verdict verifies the sealed source correction and scope.

