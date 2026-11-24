# Note for the lens lane: copy the native lens fixture instead of rebuilding it

Written 2026-11-23 by the commit-path performance work in `gyldan-wz`, for the
lens conformance lane (`gyldan-wz-lens-conformance`). Nothing in the lens lane
has been changed.

Target: lens lane `main`, gyldan-core-py and gyldan-shared-py, alpha. Test code
only; no product change.

## What costs the time

`LensCases.lens` (`gyldan-core-py/src/gyldan_core/conformance/lens_cases.py`,
line 258) is function-scoped. Every one of the 29 lens cases builds the whole
fixture from scratch through `build_lens_fixture`:

- 23 concepts, 64 property definitions (36 of them references with a target
  concept), 80 records and 219 values;
- 6 transactions: schema, record identities, then values in 4 batches of 20.

With the Debug build of this workspace as of `gyldan-generations` `913d38b` and
`gyldan-object-table` `6da4554`, one build takes about 9.9 s, so fixture setup
alone is about 29 × 9.9 s ≈ 4.8 minutes of a native lens run. The case bodies
are extra.

## What copying costs

Measured in this workspace: build the fixture once, close the session, then
copy the catalog folder and open the copy, three times.

| | Release 4 MiB | Debug 4 MiB |
|---|---|---|
| Build the fixture | 0.50 s | 9.86 s |
| Copy the catalog folder | 0.004 s | 0.004 s |
| Open the copy | 0.027 s | 0.048 s |

The catalog is 6 files, 4.3 MB: one 4 MiB segment, a 77 KB journal and a
64 KiB root file. Each copy read back a fixture value and accepted a committed
write.

At these figures, fixture setup for the 29 cases falls from about 4.8 minutes
to about 11 s in Debug: one build plus 29 copies.

## Proposal

1. A session-scoped template in `gyldan-shared-py/tests/conftest.py`: make a
   catalog the way `native_catalog` makes one, build the fixture into it with
   `build_lens_fixture`, close the session, and keep the folder and the
   returned `LensFixture`.
2. `TestNativeLens` overrides `lens`: copy the template folder into the case's
   own temporary directory, open the copy, and return its `root` handle with
   the template's `LensFixture`. Close the session at teardown, as
   `storage_factory` does.
3. The in-memory provider keeps building the fixture as it does now; its whole
   lens run is about 40 s.

The template's `LensFixture` is valid in every copy: the copy has the same
bytes, so the same identities. Each case still gets its own catalog, so a case
that writes cannot affect another.

## Why the copy is trusted, and the conditions that keep it so

From gyldan-mapped's requirements:

- **MAP-40.** Within one boot of the system, every process sees what any
  process wrote to a segment, synced or not. A copy reads the files through
  the same page cache, so it gets the builder's bytes.
- **MAP-41 and MAP-44.** Unsealed segments and the root file are trusted only
  if last written in the boot running now; the root file records that boot.
  The fixture never seals a segment, so this is what makes the copy usable as
  it is. That is why opening a copy took 48 ms rather than a rebuild.

So:

- **Copy only after the builder's session is closed.** Copying files a process
  is still writing is not safe.
- **Build the template once per pytest session, never keep it across a
  reboot.** A template from an earlier boot opens as not trusted, and
  gyldan-shared rebuilds it from its journal. That cost was not measured.
- **Open copies one at a time.** Copies share the database ID and the UUIDs in
  their file names. Opening them one after another was measured. Two copies
  open at once in one process was not tested and may collide in a
  process-wide registry. The lens cases use one catalog each, so this does not
  arise today.

## Not changed by this

It only shortens the tests. A native commit still costs about 1 ms per
provider call in Release and about 25 times that in Debug; the performance work
in `gyldan-wz` continues on that.
