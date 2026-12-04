# Mixed parent handles slice 2 verdict

**GO for the corrected contract and Reference checkpoint** at workspace
`bb5952dde4e9c923bc0e5c90fbf59d9d7ab03330`. Target `main`, GyldanDB alpha.
Release slot unassigned.

The independent Code and State re-reviews closed all in-scope P2 findings.
Their checks covered occurrence-aware query advancement, borrowed Version
accessors, retained history cutoffs, birth diagnostics, bounded construction
of a captured graph, Shared ancestry requirements and atomic rejection of
cycles at multiple-parent birth. The first-attachment race remains
[open and deferred](DETACHED_DEFINITION_ATTACHMENT_RACE.md).

The exact checkpoint passed 225 Core Python and facade tests, and 360
Reference tests with one skip. The matching Core C++ repair passed 62
unit tests and independent public-header compilation. Both native
runtime qualification and journal activation belong to the later reviews.
