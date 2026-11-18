Read and follow `AGENTS_GWZ.md` before doing any work in this workspace.

## Alpha compatibility policy

Until GyldanDB ships its first actual minor release, do not provide backward
compatibility with earlier alpha revisions anywhere in this workspace. Update
affected APIs, callers, stored formats, journals, tests, and documentation
together as needed. Do not add compatibility modes, legacy readers, shims, or
migrations for earlier alpha data or interfaces. Revisit this policy after
the first minor release.
