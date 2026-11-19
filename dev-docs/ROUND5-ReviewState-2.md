# Round Five remediation — State-axis re-review

**19 November 2026 · Alpha on `main` · GO for R5-001, R5-002 and R5-005 in source**

## Evidence and scope

I retraced the three original counterexamples against workspace HEAD `d1d6c7f43e10b93c41493e4e3b38322c6114ea31`. The GCI diff SHA-256 was `b954714d24b3e41bac22261b808a45b9099fadcbd4cdff9195bbcaa4edb47fce`. During review, Shared’s diff advanced from `72c9e52cfebf298854b55c3a9d4b3bb5702552f550f444cf7274ac3171f42832` to `b5e007aab1b66d338704ec3e934dc577d0e6ed1d6cf3eca1341bbe9e126a7b7c`. Its production header diff remained identical. I reviewed the revised fixture and design text and verified the final digests twice. The final combined digest was `39c940de48584e399c633efa19d6de871cd2ff1ca5957f5c1491a57ad56b7057`.

The corrections fit the existing Shared admission and GCI cache ownership boundaries. I ran no builds or tests. The later Journal Router attempt-open issue and previously identified DerivedRepair fallback were outside this focused re-review. [Original findings](ROUND5.md), [remediation plan](ROUND5-RemPlan.md)

## Prior-finding closure table

| ID | Counterexample re-traced | Status |
| --- | --- | --- |
| R5-001 | An admitted dependency that disappears before the writable reopen now triggers one fresh Catalog scan. The retry requires the same observed name and physical identity. A transient miss can succeed, a replacement raises `files_replaced`, and continued absence raises `journal_missing` with the observed unit and file IDs. The two refusals enter Engine retirement for an admitted unit. The target journal uses the same checked reopen during normal admission. The replay source and its stored openers are local to recovery and borrow the observation and rescan state for that call. The revised fixture counts a read-only open of an uninvolved sibling journal as evidence of a whole Catalog scan, then checks retained views and released leases. [Checked reopen](../gyldan-shared/include/gyldan/shared/native_open.h#L102), [retirement dispatch](../gyldan-shared/include/gyldan/shared/native_open.h#L732), [fixture](../gyldan-shared/tests/native_fault_test.cpp#L466) | Source-resolved |
| R5-002 | A current child’s admission compares every journal in its scanned chain with the retained identities before the healthy early returns. An admitted ancestor replaced by a distinct physical copy therefore enters retirement even if the child’s checkpoint needs no replay. The comparison uses catalogued headers and identities. It reads no additional journal records and takes no ancestor writer lock. [Chain comparison](../gyldan-shared/include/gyldan/shared/native_open.h#L298), [admission order](../gyldan-shared/include/gyldan/shared/native_open.h#L769), [design](../gyldan-shared/dev-docs/DESIGN.md#L322) | Source-resolved |
| R5-005 | A warm alias of the prior directory spelling is no longer retained as an exact match. The worker confirms ownership, plans the incoming spelling as a fresh directory, and checks that the alias is gone before installing staged files and publishing the final manifest. Unowned content causes refusal before pruning. The ownership ledger retains both sets of names before pruning, so retry can finish after an interruption during removal or partial installation. The fixture compares actual enumerated names on warm and cold caches and exercises refusal and restart. [Ownership and identity](../gyldan-gci/src/gyldan_gci/worker.py#L209), [pruning and publication](../gyldan-gci/src/gyldan_gci/worker.py#L333), [regressions](../gyldan-gci/tests/test_gci.py#L475) | Source-resolved |

No new blockers were found in the reviewed changes. Runtime closure depends on the focused qualification for this revision.
