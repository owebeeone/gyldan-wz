# Mixed parent handles design: remediation plan for round 4

Lane owner, 4 December 2026. One amendment to
[MIXED_PARENT_HANDLES_DESIGN.md](MIXED_PARENT_HANDLES_DESIGN.md), reviewed
in round 5 by fresh Consistency and Safety reviewers. Dispositions are in
[MIXED_PARENT_HANDLES-Triage-4.md](MIXED_PARENT_HANDLES-Triage-4.md).

| ID | Disposition | Design change | Closure test (re-trace on the round-5 tuple) |
| --- | --- | --- | --- |
| C-P2-1 / S-P2-1 | fix | Add owner `Child` admission to the structural publication invariant. Before the owner's creation record, compare the prospective receiver's bindings with every live binding reachable through its proposed links, using `copy_compatible` and the coordinated creation capture. Hold admission coordination until the owner decides. Refuse conflict or incomplete evidence with the child invisible and the owner listing unchanged. Replay of a committed birth keeps the recorded-evidence boundary. New qualification entries. | `R` with `Instrument` and record `i`. Sibling overlays `P` (text `sample`) and `A` (numeric `sample`), both committed and with no concurrent schema writer. Creating `C` over live owner `P` and live secondary `A` is refused before adoption. No owner child entry. Same-type definitions with independent UUIDs are refused. A shared definition on both parents is admitted. |
| C-P2-2 | fix (operator decision) | Converted pre-mixed-parent merges carry no source ordering evidence; only their destination base counts. Current-format merges keep both observations. State it in the causal rule, merge, history and upgrade sections, with the single-parent argument. New old-writer qualification entry. | Old-format `R → B → D` chain: `B@b1` writes `x = 1, z = 1`, a selected merge of `z` gives `R@r2`, `R@r3` writes `x = 3`, `D@d1` writes `title`. `D.at(d1)` reads `x = 1` before conversion and after conversion with journal-only recovery. Effective history gains no masked root update. The fresh current-format selected-merge example still gives `x = 3`. |
| C-P3-1 | fix | Name PYC-34 (pair-based `Version` equality and hashing), SHR-101 (one-parent immutable ancestry) and SHR-64 (child creation in the parent journal and its enumeration) in the replaced-contract inventory. | The inventory names all three with their intended change. |
| C-P3-2 | fix | Phase 2 names direct native effective history (Engine/Core history API) for ancestor-sourced entries bound to the receiver, alongside the Python provider route. | The phase-2 row and the effective-history qualification agree on the entry point. |
