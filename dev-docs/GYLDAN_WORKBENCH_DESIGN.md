# Gyldan Workbench

**Status** · Design draft for two prototypes. The read-only desktop prototype
is built in `gyldan-admin`. The transaction editor and the React option are
not built. Release target unassigned.

## Why build it

Gyldan Workbench is a local database administration and diagnostic tool for
operators and developers. It shortens the path from opening a real catalog to
understanding its schema, inspecting typed objects and their relationships,
watching an application reproduce a problem, and reviewing a deliberate repair.

A library operator investigating an overdue loan opens the library catalog,
selects its working handle, and runs an overdue-loan query for a borrower. They
follow the loan's borrower and copy references in one captured view, then watch
the same query while reproducing the return workflow in the library application.
If the returned copy still has an open loan, the operator can stage the corrected
loan status and return time, check the actual changes and validation results,
commit the reviewed repair, and verify that the loan leaves the overdue results.
The pinned inspection remains available as evidence of the original state.

## Repository and release

The Workbench and its related admin tools live in a separate repository,
`gyldan-admin`, and are released on their own schedule, independent of Gyldan
releases. The purpose is to keep GUI, web, and server dependencies (PySide6,
React tooling, the admin service stack) out of Gyldan and its packages.

- `gyldan-admin` depends on released Shared Python and Core Py packages through
  their public APIs only. Gyldan packages take no dependency on
  `gyldan-admin`.
- Anything the tools need that the public APIs lack, such as a staged write-set
  API, is proposed and released in Gyldan first. The admin tools do not reach
  into private modules.
- `gyldan-admin` declares the range of Gyldan releases it supports and
  reports an unsupported provider or journal format clearly instead of
  guessing. Its release notes state that range.
- Source links in this document that point into other repositories describe
  the APIs the tools build on, not a shared source tree.
- This document stays in `gyldan-wz` as the design record until the
  `gyldan-admin` repository carries its own design docs.

## Interface and deployment options

Both options use Shared Python and Core Py for administration. Keep the catalog
and concept browser, object inspector, and query editor with its results
visible together during an investigation. The editor builds existing Core
selections and binds typed inputs. The `gyldan-shared` terminal CLI remains
useful for headless and SSH inspection. The ordinary Python REPL and scripts
can use the same Python APIs for ad hoc work and repeatable investigations.
[CLI reference](../gyldan-docs/docs/reference/cli.md) ·
[Python API](../gyldan-docs/docs/reference/python.md#choose-the-interface)

| Option | Operator access | Deployment and ownership |
| --- | --- | --- |
| Standalone Qt 6 desktop with PySide6 and Qt Widgets | Direct filesystem access to a local catalog. The operator runs the tool where the data is available. | Install PySide6 and matching native Shared wheels on operator machines. The desktop process owns its sessions. |
| React with a server-side admin API | A browser connects from the operator's machine to a running Gyldan-backed system. A local launcher could bind the same service to loopback for single-machine use. | Deploy the frontend and admin service near the application. The deployment owns service upgrades, identity, TLS for remote access, audit storage, and connection and session limits. |

The first prototype is the Qt desktop, built with PyRolyze and GRIP as
recorded in [Desktop prototype decisions](#desktop-prototype-decisions). The
React option stays open for remote access. Qt fits direct local catalog access when per-machine
installation is practical. React fits remote access to a running system when
there is an owner for the admin endpoint and its access controls. Validate
each path on a representative host with the same catalog, inspection, and
external-commit watch checks. For React, also establish where the service runs
and how it obtains authorized sessions before implementing remote writes.

In Qt, keep blocking catalog, query, and watch work off the UI thread. Workers
own the sessions and pass display data and results through queued signals.
Closing a catalog or changing the target retires its subscriptions and views,
discards queued results for the old target, and releases resources once
in-flight work has finished.
[Qt Widgets](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/index.html) ·
[Qt worker threads](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QThread.html) ·
[Shared session ownership](../gyldan-docs/docs/operations/opening-databases.md#own-sessions-explicitly)

### Web service boundary

React calls an admin service embedded in the running application or deployed
alongside it. An embedded service can delegate session ownership to the
application using its integration boundary. A companion opens its own sessions
where the Shared provider's concurrent-open and recovery rules permit it.
The service resolves browser-selected scope IDs to server-configured catalogs,
databases, and handles. Filesystem paths and database credentials stay on the
server. Keep both remote and loopback modes read-only by default. Authenticate
the operator and check read access to the resolved scope on every request and
subscription. Gate Preview and Commit separately on explicit repair permission
for that scope and enable remote writes only in deployments that support them.
[Shared session and writer ownership](../gyldan-docs/docs/operations/opening-databases.md#own-sessions-explicitly)

Server-sent events are one transport option for the same committed watch
contract. Send a subscription ID, snapshot or delta, and complete version
coordinates. Preserve typed values and keys in transport, including exact
integers and reference tags. On reconnect, resume from the last applied version
only for the same authorized scope, selection, and parameters, or send a fresh
snapshot. On authorization loss, retire the stream, invalidate its checkpoint,
and clear the browser's scoped data. Inspector requests independently use their
original version and recheck permission on each reference hop. Bound the number
and lifetime of server-side pins and report when a pinned version is unavailable.
[Server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html) ·
[Versioned watch consumer rules](../gyldan/docs/graph-queries-and-watches.md#apply-updates-in-an-active-ui)

## Desktop prototype decisions

These decisions were made while building the read-only prototype in
`gyldan-admin`. They apply to the Qt desktop. The plugin contract is written so
a React frontend could follow the same shape.

### PyRolyze and GRIP

- **Declarative views on Qt Widgets.** Tool views are PyRolyze components
  rendered through `pyrolyze-qt6` on PySide6. The prototype runs on Python 3.14
  and installs only released PyPI packages: `grip-pyrolyze 0.1.0rc3`,
  `grip-core-py 0.1.0rc2`, `pyrolyze-qt6 0.1.0rc4`, `pyrolyze 0.1.0rc5`, and
  `gyldan 0.0.0a13`.
- **State is grips fed by taps.** Views read named grips from a context and
  never hold a session. A tap owns the Gyldan work behind a grip: the catalog
  inventory, the schema of a target, a live selection, an inspection, the
  console. Views send commands through function-valued grips and do not import
  taps.
- **Live queries are the default data source.** The rows tap awaits
  `graph.watch_selection` with its own read-only session and change handle,
  applies each delta to its rows by UUID, and publishes an immutable row set
  labelled with the applied version. A delta whose base is not the applied
  version restarts from a fresh snapshot. The schema browser uses the same
  pattern, so concepts and properties follow commits too.
- **Data taps are GRIP's async taps.** `AsyncStreamMultiTap` carries what keeps
  delivering (rows, schema, the handle list) and `AsyncTap` carries one answer
  per request (the catalog inventory, an inspection). Request keys, sharing
  between consumers, cancellation, and dropping an overtaken result come from
  those classes. Operator choices and commands live in small state taps that
  change the request key of the async tap behind them.
- **Taps run on GRIP's engine loop.** The async taps run on the asyncio loop
  GRIP keeps on its own thread, and blocking Gyldan calls run in
  `asyncio.to_thread`. Only the `data` package imports Gyldan. This replaces
  the queued-signal workers sketched above. The first port ran the taps on
  Qt's event loop through `PySide6.QtAsyncio`, which needed a private asyncio
  call. That loop was deleted once the thread crossing moved into the
  libraries.
- **The libraries cross to the Qt thread.** PyRolyze posts a grip change that
  arrives off the Qt thread through the root's flush poster, so components read
  grips with no wrapper. Native code outside a root, such as the watcher that
  feeds the table's item model, posts through `QtUiPoster` from `pyrolyze-qt6`.
  Roots are mounted with that package's `mount_root`.
- **Events and widget lifetime are declared.** Enter in the console and row
  double-click are declared events (`on_returnPressed`, `on_doubleClicked`).
  What has no declared form is attached in the widget's `on_mount` and released
  in its `on_unmount`. Tools have no native hook, and nothing looks a widget up
  by object name.
- **Native Qt where no declared form exists.** These pieces stay native:
  - the result table's item model and header settings. A table is one model,
    not rows of widgets;
  - the console's Up and Down input history, an event filter on the input line
    until PyRolyze declares key events;
  - scrolling the console output to its end after each change;
  - the window frame. Each pane is its own PyRolyze root, and reordering a tab
    or dragging it to another area needs drag events PyRolyze does not have.

  The `gyldan-admin` README lists each one with what would remove it. The rc1
  releases this prototype started on exposed four widget events and had no
  lifecycle props, thread-safe poster, or root helper. The requests that
  closed those gaps are in the PyRolyze repository
  (`dev-docs/NativeEventsProposal.md` and `NativeEventsImplementationPlan.md`).

### Plugin architecture

The shell follows the Gryth plugin contract used by the React apps
(`gryth-ui/dev-docs/GrythPluginContract.md`): a plugin is data plus grips.

- **A plugin is one typed grip in a registry map.** Its value lists tool
  definitions: label, glyph, role, view component, per-tab taps, and a reuse
  policy. The shell builds the tool rail, docking, and tab titles from that
  data and imports no plugin. One module lists the plugins that ship.
- **Four roles place a tool in the window.** `explorer` on the left, `stage` in
  the centre, `detail` on the right, and `pulse` along the bottom.
- **A tab is a context.** Opening a tool creates a grip context for the tab and
  registers the tool's taps on it. Closing the tab unregisters them, which
  stops their watches and releases their sessions and fixed views. This is how
  the lifetime rules in this document are enforced.
- **Plugins talk through shell intents.** Open tool, close tab, set tab
  parameters, notice, status, and theme are function-valued grips. A results
  table opens the inspector by sending a tool link with the object UUID and the
  displayed version. It does not know the inspector exists.
- **A reuse policy per tool.** `new` always opens a tab, `match` reuses a tab
  with the same parameters, `single` keeps one tab, and `preview` reuses a
  transient tab until the operator keeps it. The inspector uses `preview`, and
  **Keep** holds an inspection as evidence.
- **The desktop document is the only persisted state.** It records tabs with
  their parameters, area sizes, the theme, and the catalog and target as JSON.
  Taps, contexts, and widgets are rebuilt from it. A tab whose plugin is
  missing restores as a placeholder.

- **Tabs move between areas.** A tool's role is only where its tab first opens.
  The operator drags a tab onto another area, and the desktop document records
  the area per tab. The tab keeps its context and taps through the move.

The shipped plugins are Catalog, Handles, Instances, Query, Inspector, and
Console. Handles shows the handle tree with each handle's parents and committed
version, and selects the handle every tool reads. The Console is a Python REPL
holding a read-only handle on the target.

### Differences from this design

- The query editor takes a concept, a typed filter, and one optional reference
  step. A filter clause can test a property reached through single references,
  such as `copy.book.title = Dune`. Projection and `graph.Param` inputs are not
  built.
- `get_handle` and `Catalog.open_changes` in `gyldan 0.0.0a13` resolve only
  `main`, so a child UUID is found by walking the handle iterator, and a watch
  on a child handle polls its committed version and takes a fresh snapshot when
  it advances. A change handle on a child, and a handle's mode in the public
  API, are requests for Gyldan.
- The inspector distinguishes absent, explicit null, and targetless references,
  but only the absent and targetless paths have been exercised against data.
- The sample library catalog was written on ReFS with best-effort directory
  durability. The tool reports that when it creates the sample.
- The read-only acceptance check below has not been run as written. Automated
  tests and a simulator process committing to the sample catalog cover rows
  entering and updating in a watch while an inspector stays pinned.

## Read-only workspace

### Catalog, handle, and concept browser

For local access, choose a directory and show the catalog inventory with
database names, UUIDs, root journals, and any discovery problems. Open the
selected database by resolved identity with `Catalog.open(..., read_only=True)`.
Offer `main` and discover its visible descendants through the Core handle
iterator. Accept an existing child UUID through `get_handle`. The web option
presents the configured scopes visible to the operator. Show the selected
handle and its UUID alongside the database identity. For that handle, browse
concepts, their property definitions, and instances. Keep provider refusals
visible with their reasons, including catalogs that require recovery or a
journal upgrade.
[Opening databases](../gyldan-docs/docs/operations/opening-databases.md) ·
[Shared Python catalog and handles](../gyldan-shared-py/src/gyldan_shared/provider.py) ·
[Shared Core handle traversal](../gyldan-shared-py/src/gyldan_shared/core_provider.py) ·
[Existing CLI inspection](../gyldan-shared-py/src/gyldan_shared/cli.py)

### Object inspector

Show the instance UUID, concept, typed properties, and keyed entries. Distinguish
explicit null, absent values, and actual references. Make reference targets
navigable by UUID and report targets that cannot be resolved in the current
view. Use one fixed Core view for the object, its schema, and every reference
hop in that inspector. Capture a committed snapshot when opening from the
browser, or use `reader.at(result.version)` when opening from a query result.
Display and retain the complete ordered `Version` for that inspection. If the
operator wants the latest state, open a separate inspection at a newly captured
version. Release fixed views when their inspections close.
[Core handle inspection API](../gyldan-core-py/src/gyldan_core/interfaces.py) ·
[Shared fixed-view adapter](../gyldan-shared-py/src/gyldan_shared/core_provider.py) ·
[Core values and versions](../gyldan-core-py/src/gyldan_core/values.py)

### Query editor and results

Use a simple editor for a concept, filters, optional reference steps, and
projection. Both **Run once** and **Watch** use the same compiled
`gyldan_core.graph.Selection` and bound inputs. `graph.Param` binds a record
UUID or reusable collection of UUIDs. The editor can build Core conditions from
typed filter inputs. **Run once** calls `graph.evaluate` on a fixed committed
view and presents inspectable rows with the result version.
[Selection operators and parameters](../gyldan/docs/python-reference.md#operators) ·
[Core graph implementation](../gyldan-core-py/src/gyldan_core/graph.py)

**Watch** pairs `Catalog.open_changes` with a live read-only Core reader for the
same database and resolved handle, and consumes `graph.watch_selection`. Apply
the first snapshot even if it is empty. Add, update, and remove rows by UUID as
matches enter, change, or leave. Label the table with the complete committed
version of its applied rows. Keep that version independent of the inspector's
pin. Opening a row from Watch starts an inspection at the version displayed
when the row was selected.

Commits can coalesce, and unrelated commits may produce no result frame. Apply
a delta only to the matching subscription, ordered ancestry, and exact base
version. Ignore obsolete targets and take a fresh snapshot on a forward gap or
ancestry mismatch. A change of target, selection, or bound inputs starts a new
subscription. **Stop** retires the subscription, closes its iterator, change
handle, and reader session, and leaves the last applied rows marked as stopped
at their version. Discard any late frames from the retired subscription.
[Active query consumer guidance](../gyldan-docs/docs/reference/active-queries.md) ·
[Graph watch examples](../gyldan/docs/graph-queries-and-watches.md#apply-updates-in-an-active-ui) ·
[Shared cross-process watch tests](../gyldan-shared-py/tests/test_changes.py)

## Transaction editor

The second prototype adds an editor for a sequence of operations or a script
representation with bound parameters. It displays an explicit catalog,
database UUID, and resolved handle UUID for **Preview** and **Commit**.
Opening a writable session is an explicit action in this editor. Browsing and
watching use their own read-only sessions.

1. **Preview** starts a real transaction on the chosen target through explicit
   Core calls. Use `transaction_info()` to record the attempt ID and complete
   base version. Check operation preconditions and execute the edits inside the
   attempt. Show validation failures against the operation and field where
   possible. On a staging error, end the failed attempt through the provider's
   cleanup protocol. Compare `writer.at(base)` to the actual staged view from
   `writer.snapshot()` after the edits reach the provider, and record the
   revision under review.
   Show object additions and removals supported by the editor, typed property
   and collection-entry changes, and old and new reference targets. Enable
   Commit only once the full effect of the supported operations can be shown
   and the attempt is eligible to commit.
2. **Commit** checks the attempt ID and revision against the preview, submits
   that attempt once, and disables repeat submission while it is in flight.
   Editing the operations, parameters, or target first abandons the existing
   review and requires a new preview. On
   acknowledgment, show the provider's change number and distinguish an
   acknowledged no-op. Report any additional validation failure from Commit.
   Verify the repair in a committed reader. A committed watch only sees
   published effects that affect its selection.
3. **Rollback** abandons the active attempt and discards the staged view. A
   preview owns the handle's writer slot through review, so show that ownership
   and report `WriterBusy` on a contested begin. Open the attempt only on
   Preview. Cancellation, target changes, or closing the editor roll back an
   unpublished attempt and release the writer session when cleanup completes.
   If Commit is already in flight, defer close until its outcome has been
   handled and preserve the diagnostics.

Keep a confirmed staging failure distinct from an uncertain commit. Record the
database, handle, and attempt IDs, operation phase, and original provider error.
On `CommitOutcomeUnknown` or another outcome the provider cannot establish,
disable another submission and use the provider's recovery and
`transaction_outcome(handle_uuid, transaction_uuid)` protocol with a fresh
writable session on the original catalog. Show a confirmed commit and its
change when available. Allow the same repair to be staged again only after
noncommit is established. Keep an unresolved attempt marked unknown. If cleanup
fails, report the failure and release the session through the documented close
path.
[Rollback and staged edits](../gyldan-docs/docs/recipes/rollback.md) ·
[Failure outcomes and writer contention](../gyldan-docs/docs/operations/errors.md#transaction-failure-outcomes) ·
[Shared recovery and outcome resolution](../gyldan/docs/operations.md#commit-outcomes) ·
[Core Py transaction contract](../gyldan-core-py/dev-docs/REQUIREMENTS.md) ·
[Shared outcome lookup](../gyldan-shared-py/src/gyldan_shared/provider.py)

Staged change capture is open design work. The current Core API exposes
transaction metadata and staged reads, and the graph change helpers enumerate
committed history. A complete preview needs a reliable inventory of every staged
effect, including indirect changes and affected references. Evaluate a provider
write-set API against a constrained operation set whose effects can be captured
and verified exhaustively. A difference between the requested inputs and the
base would miss provider-generated effects. Keep the editor representation and
execution boundary open, including how a script form would restrict writes to
the reviewed attempt and prevent external side effects. Desktop packaging and
admin service integration are also open.
[Core handle interface](../gyldan-core-py/src/gyldan_core/interfaces.py) ·
[Committed graph change helpers](../gyldan/docs/python-reference.md#evaluation-tracked-changes-and-results)

### Bounded remote review

A remote preview holds a writer slot while an operator decides over the
network. Give the server-owned attempt a short, finite review window and show
its expiry. Bind the review ID to the authenticated operator and session,
resolved target, inputs, base, and staged revision. Serialize approval and
cancellation on the attempt's owner. Roll back when the review expires, repair
permission is revoked, or the review connection is lost before commit starts.
Use server-side expiry to release the writer even if a disconnect goes
undetected. Expiry and input changes require a new preview. If a repair depends
on ancestry staying current, require a provider-supported atomic precondition
or restrict the supported repairs to those valid against the captured base.
[Captured transaction ancestry](../gyldan-docs/docs/concepts/transactions.md#stable-transaction-start-ancestry)

Accept Commit only for the active reviewed attempt after checking the operator's
current permission and the review binding. Record the actor, target, attempt
identity, and reviewed operation summary durably before dispatch. Audit the
result, cancellation, or uncertainty. Once Commit starts, a lost connection or
expired session ends the operator's wait while the service tracks the outcome.
On duplicate submission or after a service restart, use the durable record
to report status and reconcile uncertain publication by identity. Allow the
operator to retrieve that status after reauthenticating with scope access.

## Prototype acceptance

1. **Read-only.** Open a real local Shared fixture by catalog and database,
   select a root or known child, and find the `Loan` concept. Open the borrower
   and copy from a loan and verify identity and typed values at the same complete
   version. Run a bound selection once and start a watch on the same selection
   and inputs. At the same captured version both show the same matching UUIDs.
   Use another process to commit changes that make a loan enter, update, and
   leave the watched results. Observe each result before committing the next
   change. The table shows each applied version and the pinned inspector
   continues resolving references at its original version. Verify Stop and a
   fresh start after another commit, including an empty initial snapshot.
   For React, use a second machine to verify authenticated scope selection
   and that revoking access ends a live watch and clears its scoped data.
2. **Transaction review.** On the same fixture, preview a repair that changes a
   scalar property and a reference. Verify the displayed before-and-after values
   against staged reads and verify the existing data through the committed
   reader. A wrong reference type raises a visible validation error. Exercise
   Rollback, window close, and `WriterBusy` against a second writer. After
   rollback, the other writer can start and the committed reader still shows
   the old values. Repeat the preview and accept it once. Verify one acknowledged
   publication and its effects in the committed reader and watch. Use fault
   injection to verify handling of a proven staging failure and an uncertain
   commit, including preservation of attempt identity and suppression of retry
   while the outcome is unknown.
   For React, verify denial of Preview to a read-only operator and denial of
   Commit outside the review's authorized scope. Let a preview expire and
   confirm that another writer can start. Then drop the connection during a
   separate Commit and verify that reconnection returns the audited outcome
   for the original attempt without a second publication.

## Risks to measure

- Broad scans and reference traversals can make a query expensive even when the
  UI displays few rows. Start with bounded traversals and measure latency and
  stop responsiveness on a representative local catalog.
- Fixed views and live sessions can retain mapped resources and file
  descriptors. Measure resource use across repeated opens, watch restarts, and
  shutdown with an inspector pinned. [Session lifetime and format locks](../gyldan-docs/docs/operations/opening-databases.md#own-sessions-explicitly)
- Time spent reviewing staged effects delays writers on the target handle.
  Measure lock hold time and recovery after cancellation or close, especially
  with a busy external application. [Writer contention](../gyldan-docs/docs/operations/errors.md#writer-contention)
- For React, slow or disconnected clients can retain streams and pinned views.
  Verify cleanup and bounds on queued rows, review attempts, and session
  resources against the application's deployment limits.
