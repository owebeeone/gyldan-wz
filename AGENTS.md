Read and follow `AGENTS_GWZ.md` before doing any work in this workspace.

## Release compatibility policy

Until GyldanDB ships its first actual minor release, do not provide backward
compatibility with earlier alpha revisions anywhere in this workspace. Update
affected APIs, callers, stored formats, journals, tests, and documentation
together as needed. Do not add compatibility modes, legacy readers, shims, or
migrations for earlier alpha data or interfaces.

Once backward compatibility applies, newer minor and patch releases must
remain compatible with earlier releases covered by the policy in the same
major release line. Each new major release starts a new compatibility line.
GyldanDB 1.0 starts the 1.x line with no compatibility requirement for 0.x.

## Release targets for fixes

When proposing or reporting a fix, state the target branch and the intended
release line and level. Record each target if the fix will also be backported.
After the first major release, treat `main` as the default target for the next
major release. Use the corresponding release branch for a minor or patch
target and apply that line's compatibility policy.

GyldanDB is currently in alpha. Label fixes targeting `main` as targeting
alpha until a release target is explicitly assigned.
