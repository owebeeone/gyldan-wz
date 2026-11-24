# Native lens and query watch handoff

Continue from the local changes in the workzones below. Check the new
thread’s active permission profile before editing. The previous thread
reported workspace-write even after Full Access was selected in the app.

## Gyldan — native query notification facility

Workspace: `~/limbo/gyldan-wz`.

- Gyldan already exposes native graph selections and incremental query
  updates via `gyldan_core.graph`. Use `Catalog.open_changes()` with
  `watch_selection()` to deliver query deltas after commits. A watch can
  resume from a previously acknowledged version.
- `gyldan-shared-py/tests/test_changes.py` adds cross-process query-watch
  regression cases for filesystem notifications and the polling timer.
  They cover suppression of unrelated commits and catch-up from the
  acknowledged version. All 22 targeted tests passed twice on macOS.
- `gyldan/docs/graph-queries-and-watches.md`, `gyldan/docs/python-reference.md`,
  and `gyldan/mkdocs.yml` add the public guide, API reference, and navigation.
  The strict MkDocs build passed.

## Gyld client — saved lens execution

Workspace member: `~/limbo/gyld-gyldan-wz/gyld-gyldan-db`.

- Saved-lens context uses native concept scans and scalar relationship
  lookups. The client still applies visibility, traversal budgets, keyed
  relationship reads, and its existing response and acknowledgment protocol.
- Eight client unit tests passed. Both mock workflow outcomes passed against
  Native Shared and the in-memory provider. A focused native regression
  verified C++ traversal and step-budget parity after the scalar shape fix.
- Remaining client work: connect query-watch deltas to session delivery.
  Start from the last acknowledged version per authorized source and retain
  the client’s visibility and edit-precondition behavior. The current
  client still delivers updates on explicit context requests.

The tests, documentation, and client changes were local and uncommitted at
handoff. Review current working-tree changes before editing. Keep unrelated
work in both workzones intact.
