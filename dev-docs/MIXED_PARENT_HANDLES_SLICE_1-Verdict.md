# Mixed parent handles slice 1 verdict

**Status — accepted at workspace `8721527ac0bc337b4e99852c1f4336e32dd2a294` after [Code](MIXED_PARENT_HANDLES_SLICE_1-ReviewCode-2.md) and [State](MIXED_PARENT_HANDLES_SLICE_1-ReviewState.md) reported GO.** This accepts the Python migration-policy default on the existing topology. Target `main`, GyldanDB alpha. No numbered release or backport assigned.

The settled candidate passed 23 Shared migration tests and ran the schema migration tutorial against Reference and Shared. Before the documentation and cold-reopen remediation, the unchanged Python implementation passed 112 Core Py and facade tests and 19 reference preflight tests.

The State review's P3-1 remains nonblocking. The incomplete-storage fixture currently covers explicit retention. The mixed-parent qualification will exercise both policies with an unreadable live participant.
