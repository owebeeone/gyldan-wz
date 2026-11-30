# Alpha 7 landing remediation

Both reviews withheld approval for the frozen Alpha 7 candidate. Apply the
converter corrections in one patch and return the revised candidate to the
same reviewers. [Code review](JOURNAL_FORMAT_UPGRADE_LANDING-ReviewCode.md) · [State review](JOURNAL_FORMAT_UPGRADE_LANDING-ReviewState.md)

| Finding | Correction and focused closure evidence |
| --- | --- |
| State P2-1 | Respect recorded merge dependencies before closing the source handle. Check merge and subsequent close in both UUID orderings, then verify merged data and the closed state through recovery. |
| Code P2-1, State P2-2 | Treat committed parent adoption as authoritative for child membership. Preserve adopted children with empty journals, omit header-only preparations with no adoption, and refuse missing adopted journals or committed histories with no adoption. Test all four outcomes. |
| State P2-3 | Accept a valid empty root and preserve its identity and first-access initialization boundary. Check an empty older and current database alongside a populated database, including optional eager recovery. |
| Code P2-3, State P2-4 | Check whether the resolved destination lies under the source before staging. Verify direct and aliased inside-source refusal, a successful sibling destination, and an unchanged source directory. |
| Code P2-2, State P2-5 | Support a complete offline journal set without fabricating source lock files. Keep exclusive protection for ordinary mutable sources. Check offline old journals, a current journals-only destination as input, and refusal when an existing source writer owns the lease. |
| Code P3-1 | Explain the Alpha 7 upgrade command in compatibility documentation and separate framing and record versions. Verify the guide and navigation in the strict site build. |

The observed offline and nested path failures were reproduced against the frozen
Windows build. Keep the large probes outside routine tests and preserve the
operator’s chosen decode budget, layout defaults, and writer-owned carry.
