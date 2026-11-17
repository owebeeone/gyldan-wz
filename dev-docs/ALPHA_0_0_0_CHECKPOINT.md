# gyldan-alpha-0.0.0

17 November 2026. Workspace-wide development snapshot requested by the user,
capturing current source and documentation in every member repository.

This tag records work in progress, not a qualification verdict. Component test
evidence remains in each member's validation documents. No additional tests or
power-off recovery work were awaited before taking the snapshot.

Shared's working-set binding, NativeOpen repair/executor integration and the
Files/Catalog staged-replacement work include unfinished or unvalidated changes.
The heap working-set test support has a known uncompiled Coordinates API issue,
and its Database binding fallback is not yet wired. The complete assembled
Shared/Engine GCI qualification remains pending.

Sealed-prefix certificates, replay overlays and isolated segment repair remain
unfinished as recorded in the Mapped restart API proposal. Power-loss recovery
qualification is outside this alpha testing checkpoint.

Build output, scratch directories, private GCI configuration and the generated
root `.pdb` file are excluded. The root lock records the exact member commits;
the `gyldan-alpha-0.0.0` tag identifies those committed snapshots.
