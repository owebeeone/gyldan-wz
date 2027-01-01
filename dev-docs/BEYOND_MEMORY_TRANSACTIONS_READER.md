# Independent read-only open with bounded initial mappings

Target `main`, next alpha, no backport. Extend the private
[model restart](BEYOND_MEMORY_TRANSACTIONS_RESTART.md).
MAP-15 requires the listed members to be physically mapped before use.
With 1 MiB segments the 1,024-row fixture exceeds 64 MiB of additional
mapping allowance during an ordinary open.

An explicit `open_windowed_reader` runs the full inventory and admission
path but performs MAP-5 unmap after inspecting each listed member, while
no other user has the context. The caller guarantees a stable namespace
for the reader lifetime. This mode retains number, physical and logical
identity bindings. Unmap drops the segment file and mapping. Ordinary
open keeps eager mappings. No writer or production catalog selects the
new reader. Subsequent access still requires admission and seal checks.

## Controls

Use the RESTART commands and caps. After activation and ready validation,
measure the existing charge and grant a further 64 MiB to the reader.
For 1,024 rows require eager open to refuse and restore the existing
charge. Open a fresh read-only context and storage provider on the same
private folder. Check every creation and value again through this reader.
After trimming, require no file or mapping in any data slot except the
pinned first segment, and require complete release at reader destruction.
The Mapped control checks the second segment remains detached, reads it,
checks the seal, unmaps, reattaches and checks the original head.

An intermediate check read the original allocation mark after capturing
the reader quota baseline. That check itself remapped the original tail
and failed the release assertion. Obtain the mark before trimming the
original reader. The release assertion is unchanged.

## Evidence

Windows and Ubuntu WSL Release passed all 110 selected Mapped tests
(excluding Consumer), the 128-row restart control and the two independent
1,024-row restarts at each boundary. The Windows generic crash control and
SourceRules also passed. The larger tests required the eager control to
exhaust its mapping allowance, then verified the entire activated model
through each new reader. Windows elapsed 43.45 seconds under the RESTART
caps. Postcommit verification peaks were 9,170,944 private bytes,
90,787,840 working set bytes and 207 sampled handles across the two
workers. WSL elapsed 34.67 seconds with mapping caps only.

The ready writer side still owns one file per segment and the reader
retains identity and slot metadata. Mapping reduction does not qualify
a complete process envelope. Quiescent unmap still requires all users
of borrowed addresses to have released them. Live concurrent catalog
open and production selection remain outside this experiment.
