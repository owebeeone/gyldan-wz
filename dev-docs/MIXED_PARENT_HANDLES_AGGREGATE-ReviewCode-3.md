**GO — changed-range Code closure.**  
P0 0 · P1 0 · P2 0 · P3 0. Target: `main`, GyldanDB alpha.

Verified clean status and the pinned tuple at both endpoints: root `00a55db89f020713c28bc7feed46817fe7e68a1a`, Shared `a2806eb16aad8d8c2ad4f71f7b3544d9c18e20d8`; all other members retain the preceding reviewed revisions.

The new path preserves these boundaries:

- Preflight verifies the saved boundary, represented publication, logical records and dependencies. It returns “unchanged” only when no additional commit exists and the captured end is clean.
- Early admission additionally requires a saved mapped publication. `input.prepare()` runs under existing writer authority, followed by `journal_state`, which rechecks mapped generation/anchor and proves the represented commit’s adjacency to the latest journal commit.
- Torn suffixes, initial adoption and committed catch-up continue through the existing seal exclusion and recovery path.

The deterministic regression holds the seal-job lease throughout, exercises oversized-value rollback with and without a physically sealed historical prefix, then verifies that the next writer publishes successfully. Its negative controls require `busy` for both a torn suffix—without truncation—and actual committed catch-up.

No generalized waits, retries, public API changes or changes to the first-attachment deferral were introduced. No new blocker found.

Read-only inspection only; no builds, tests, writes or landing. The reported red/green reproduction and running Pi qualification remain separate execution evidence.