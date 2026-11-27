# Order By review remediation 2

Target `main` for GyldanDB alpha. Both axes returned NO-GO on the sealed
revision `51969f35f9558701f52e5a56d119b6d13d54bf0a`. Apply the following
clarifications to the existing capture, token, lease and serving design.

| Finding | Disposition | Closure witness for the implementation gate |
| --- | --- | --- |
| Consistency P2-4 | Attach the issuing version to every returned entry and boundary key. Accept a key on an equivalent fixed query at that exact version, even if its producing query was live. Require equal or forward comparable version for live use. Expose the same handoff for the test service through an explicit fixed-version request. | At V read A from a size-one live page, then move A behind B. Pinned V continuation returns B once, incompatible fixed W refuses, and a live request can see B followed by moved A. Repeat through both providers and the test service. |
| Safety P2-2 | Make local lease expiry a terminal transition. Retire the client generation and discard challenges, buffered frames and the display checkpoint. A later fresh authorization check and snapshot open a new generation. | Hold a reply verified before revocation until after the existing lease expires but before the reply's own deadline. Deliver it and an old frame in both orders. Nothing revives visibility. Fresh verification and a new snapshot restore it at the same data version. |
| Safety P2-6 | Apply common, finite admission to all external page jobs before expensive setup, including initial seeks, one-shot pages, resnapshots and refreshes. Preserve resources for baseline foreground operations. | Saturate initial seeks with no watches and again with active refreshes. Excess work receives busy before provider work starts. Check queue and resource caps and foreground latency in both cases. |
| Consistency P3-3 | Reconcile ENG-69 with the identity-and-key page result. Preserve class metadata for ordinary cursor rows. | A derived ordinary row still owns its descriptor while a derived page entry satisfies Core and Engine using ID and key only. |
