# Round Four second remediation — State-axis review

**19 November 2026 · Target alpha on `main` · NO-GO**

The submitted corrections close the three original counterexamples in source. One new P2 recovery defect blocks the GCI verification change.

## Prior-finding closure table

| Finding | Counterexample re-traced | Status |
| --- | --- | --- |
| State P2-1 · R4-002 | Discovery receives the admitted root identity. If inventory lacks that root and reopening its recorded name confirms absence, Discovery emits `journal_missing` with the admitted unit ID. Native Open routes that refusal to retirement. The regression removes the root journal with a child writer active and checks retained reads and released leases. [Discovery](../gyldan-shared/include/gyldan/shared/discovery.h#L398), [retirement dispatch](../gyldan-shared/include/gyldan/shared/native_open.h#L692), [fault regression](../gyldan-shared/tests/native_fault_test.cpp#L280) | Source-resolved |
| State P2-2 · R4-002 | Replay input compares the rescan's physical and file IDs to the admitted journal before reading it. The read-only and writable reopens also verify the captured physical identity. The fault regression covers replacement before inventory and on writable reopen. [Replay input](../gyldan-shared/include/gyldan/shared/native_open.h#L254), [dependency reopen](../gyldan-shared/include/gyldan/shared/native_open.h#L885), [fault regression](../gyldan-shared/tests/native_fault_test.cpp#L376) | Source-resolved |
| State P2-3 · R4-004 | A warmed live directory with different case behavior from staging now gets a probe under its own lookup policy. Exclusive creation refuses aliases before manifest publication. Refresh retains verified directory identities through pruning. The regression models file and directory aliases in a warm cache. [Destination check](../gyldan-gci/src/gyldan_gci/worker.py#L149), [regression](../gyldan-gci/tests/test_gci.py#L427) | Original counterexample source-resolved. See P2-4. |

## Evidence and scope

This read-only re-verdict covered the Shared and GCI follow-up in [ROUND4-RemPlan-2.md](ROUND4-RemPlan-2.md) against the original [State findings](ROUND4-ReviewState-2.md). The workspace HEAD was `97517aa64916550d59b2a0c5be45866f7cb9a9d6`. The start and end checks matched the combined digest `db865e36eefa6eceb4bae2d68d6e2fc6cf883b94375c49146c58e5b1f3716c0e`, the Shared diff digest `7d8dc373ecf760a32aa45b536a888adbfd192fd90c8a508443945ae9c82dd7ac` and the GCI diff digest `2ae362ad46f838369cd086113e3aeb56dcc98c709b45ae7bddd5409f9ada1bb8`.

The operator authorized correction of the Round Four defects. Existing Shared admission and retirement APIs support both journal fixes. Probing the live lookup policy addresses the demonstrated limit of staging-only checks. The new probe must preserve GCI's existing restart behavior for owned source paths. I ran no tests. The lane owner reported focused Shared Debug passes and a broader `native_open` timeout before the follow-up. The previously disclosed DerivedRepair and WSL 1 limitations are separate from the three closure cases. [GCI WSL 1 limitation](../gyldan-gci/README.md#L144)

## [P2-4] Interrupted path verification can prevent later cache refresh

Warm the cache with `include/old.txt`. Begin refreshing a snapshot that adds `include/Header.h`. Terminate the worker after it writes `include/.gci-path-check-*/Header.h` and before the temporary-directory cleanup. The probe lives inside the source tree and its path is absent from the ownership ledger. Once the stale lock is cleared, retry with a valid snapshot where `include` is a regular file. Pruning removes `include/old.txt`, but the probe directory prevents removing `include`. The subsequent `os.replace` fails because the destination is still a directory. Repeated refreshes cannot recover this cache through the existing ledger. [Probe creation](../gyldan-gci/src/gyldan_gci/worker.py#L181), [source pruning and replacement](../gyldan-gci/src/gyldan_gci/worker.py#L257), [file and directory transition regression](../gyldan-gci/tests/test_gci.py#L462)

Give live probes recoverable ownership before creating their contents. Reclaim only known worker probes under the cache lock before refresh. Extend the file-and-directory transition regression to start with an interrupted probe and verify successful retry and removal of the leftovers. This correction fits within the existing cache recovery design.
