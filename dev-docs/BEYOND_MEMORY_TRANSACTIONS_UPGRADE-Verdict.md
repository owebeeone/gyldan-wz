# Candidate conversion and journal I/O decision

Both reviewers approved c9db853 after one correction to the shared P2-1
finding. GO for the candidate on main, next alpha, proposed RC3. No backport.

Windows Release passed four Core codec tests, Shared attempt, pipeline
and source rules, 37 existing upgrade tests and seven candidate tests.
The seven were run after the destination admission correction. Ubuntu WSL
passed the focused journal attempt test. A separate Windows probe compared
logical histories after merging and deleting a child. All tests used
disposable catalogs. No full-suite rerun at this checkpoint.

The tool retires decoded source transactions individually. V5 source
overrides cannot enlarge the destination reader's individual record limits.
There is no new transaction-wide limit implied by the destination check.
Keep the v6 reader and converter internal while model construction,
publication, retained reads, public upgrade and crash qualification remain
open. This decision does not authorize an RC3 release or a format switch.
