# Active query documentation remediation

Target `main` for GyldanDB alpha. First candidate
`19dede975ec4cd904f88fdf3c2fb7cf69fbcfdeb` received NO-GO on both axes.
Correct the examples, documentation and their verification in one revision.
Provider and client source are references. The provider ordering and
cancellation observations are outside the documentation change.

| Original finding | Disposition | Closure check |
| --- | --- | --- |
| Consistency P2-1, Safety P2-1 | Guard the example and UI guidance with ordered-layer, forward-target checks. Ignore older and equal targets. Resnapshot after an incompatible version or unavailable retained history. | Reproduce delayed notification after both startup and resume. Check that displayed and saved state stay at the newer view, then accept the next forward patch. Force mismatched ancestry and unavailable history and verify fresh snapshot recovery. |
| Consistency P2-2, Safety P3-1 | Link the matching development wheel/source route and name the Reference package and Native Shared catalog prerequisites. State where fresh creation is required and what the seeded qualification proves. | Verify install links and imports in an isolated development environment, and run both example routes against supported setup. |
| Consistency P2-3, Safety P2-2 | Qualify cancellation at settlement and show current-view recovery without a subsequent commit. | Control cancellation before and after settlement. Recover the settled version by opening a new cursor with its initial observation. |
| Consistency P2-4 | Define keyless projections and demonstrate separate keyed reading at the delivered version. | On both providers verify keyed values separately and a graph metadata-only update after a keyed edit. |
| Consistency P2-5 | Identify the provider-neutral evaluation path and show an exact fixed view for a coherent result. | Commit a writer update during the Reference evaluation and verify the fixed projection, change metadata and version agree. |
| Safety P2-3 | Verify authority as part of checkpoint scope and clear cached rows and provenance on scope loss. | Trace viewer change and refused reconnect at the same data version with queued old frames, alongside a still-authorized transient failure. |
| Consistency P3-1 | Explain independent reader ownership and show the explicit read-only session route. | Close the two contexts through their public interfaces and verify they own independent lifetimes. |
| Consistency P3-2 | Record the exact fixture environment and separate one-off probes from the pytest results. | Verify the recorded setup selects all 42 cases and run the focused watch suite under it. |
