# Phase 3 ordinary inheritance remediation

The [Code re-review](MIGRATION_PUBLICATION-ReviewCode-2.md) and
[State re-review](MIGRATION_PUBLICATION-ReviewState-2.md) verified the original
closures on `2633cf647b5c4d0a495a4fa4bd167c5afd134d11` on `main` for alpha.
Both identified the same new bounded defect. The installed Shared probe
committed an ordinary inheritance edit, after which a previously readable
record failed through the current handle and on reopen.

| Findings | Disposition | Focused closure |
| --- | --- | --- |
| Code P2-3 and State P2-4 | Compare the Migration heads reachable by each existing concept in both the committed and prospective receiving graphs. Refuse a change in participation for a concept with existing records when ordinary schema publication cannot prove the new epoch. Verify the same pins under the ordinary compatibility guard. Preserve ordinary unrelated changes and empty concepts that have no older records to convert. | Publish an identity migration for A. Give a separately populated B a path to A through an ordinary inheritance edit. The commit must refuse without advancing the version, writing the relationship or attaching a receipt. Preserve B's existing value in live and fixed views, reopen and forced replay. Exercise Engine, Reference and installed Shared, with an ordinary extension and empty-concept control. |

The empty-concept control also covers creation before and after the inherited
relationship is written in one transaction. A record skips a transition when
its exact source view predates that record. An overlay's own records also
skip transitions that were already visible at the overlay's birth. Resolve
and verify the stored source and target history before applying these rules.
Evaluate later transitions when the record needs them.

Apply this second Phase 3 remediation through the existing transaction,
journal and stored formats. Return the settled revision to the original
reviewers before beginning bulk conversion or later qualification.
