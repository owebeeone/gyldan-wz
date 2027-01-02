Read and follow `AGENTS_GWZ.md` before doing any work in this workspace.

## Review scope for mutation and corruption

Include this rule in every reviewer brief, including re-reviews. For a
mutation finding, show how supported use, an implementation defect, or a
failure covered by the component's contract can produce the state. Identify
the responsible component and the violated invariant.

Omit scenarios that require spontaneous bit flips, arbitrary changes to
private scratch data or pinned immutable inputs, unsupported operator
actions such as renaming or overwriting files, or physical destruction
of the storage device. Do not report them even as P3 findings or optional
hardening, or request production checks, checksums or tests for them.
If a contract explicitly covers one of these failures, cite it and review
the component responsible for handling it.

Continue to check actual I/O errors, short reads and writes, disk
exhaustion, crashes, invalid input at trust boundaries, and bugs in code
that produces, retains or consumes validated data.

Debug-only assertions may check invariants established by Gyldan's own
code. Keep the expression free of side effects and verify that it compiles
out of production and performance builds. Keep required error handling
active in all builds.

## Release compatibility policy

Until GyldanDB ships its first actual minor release, update APIs, callers,
derived storage formats, tests, and documentation together. Alpha interfaces
and derived segment files can change without compatibility modes or shims.

Every journal format shipped by GyldanDB, including alpha formats and earlier
major lines, must have a tested conversion path to the current format.
A release that changes the journal format ships any new conversion step
and its user documentation. The separate upgrade tool reads older journals
and writes a new catalog in the current format. Normal open of a recognized
older format reports that upgrade is required and points to the tool.
Normal recovery builds new segment files from the converted journals.

Once interface compatibility applies, newer minor and patch releases must
remain compatible with earlier releases covered by the policy in the same
major release line. Each new major release starts a new interface
compatibility line.

## Release targets for fixes

When proposing or reporting a fix, state the target branch and the intended
release line and level. Record each target if the fix will also be backported.
After the first major release, treat `main` as the default target for the next
major release. Use the corresponding release branch for a minor or patch
target and apply that line's compatibility policy.

GyldanDB is currently in alpha. Label fixes targeting `main` as targeting
alpha until a release target is explicitly assigned.

## Raspberry Pi qualification

For routine Shared Python qualification on the Raspberry Pi, prefer a Release
build on the external XFS volume. Keep the build cache, wheel preparation, and
test fixtures on that volume. Run the full suite in four pytest processes
with separate fixture directories, reusing the same installed wheels.

The measured run took 5m 21s to configure, build, and prepare the wheels,
then 35s to test. All 75 runnable tests passed and 3 were skipped. The
four-process split was used for this benchmark and requires explicit setup
beyond the standard GCI run. Use Debug or Btrfs runs when the change calls for
that coverage.
