# LENS_ACTIVE_QUERY_DOCS — CONSISTENCY-AXIS REVIEW

- Review object SHA `19dede975ec4cd904f88fdf3c2fb7cf69fbcfdeb`
- Baseline `baseline/` graph sections in that snapshot, with member revisions recorded in `TUPLE.json`
- Date 25 November 2026, Sydney
- Axis Consistency
- Verdict **NO-GO** for `main`, alpha
- Counts P0 0, P1 0, P2 5, P3 2

## 0. Evidence base

The isolated checkout remained clean at the exact review SHA. All nine workspace and reference repository HEADs matched `TUPLE.json` before and after inspection. I read the candidate user guides first, then compared the graph changes against the baseline, `DRAFT.md`, the lens design and decisions, the change notification proposal, the Native lens handoff, and the pinned provider, tests and Gyld client sources.

The snapshot records two different types of evidence. `VALIDATION.md` reports an author-run Windows provider suite, examples, documentation builds and browser checks. The review independently checked source and test coverage through read-only inspection. It did not execute the examples, tests, site builds or browser checks. The provider qualification test starts its first write after obtaining the initial result and opens the resumed monitor after its disconnected write, leaving the startup skew in P2-1 untested by that case. `reference/gyldan-shared-py/tests/test_changes.py:184–220`

### Problem, requirement provenance, and scope

The user asked for fuller examples, corner cases grounded in Gyld’s active UI queries, and independent review. The baseline gave subscribers an incomplete path from learning the operators to applying and resuming a live result. The candidate addresses that problem with a parameterized example, a native checkpoint example, lifecycle and UI guidance, and discovery in the separate documentation site. The graph changes in the candidate stay within those deliverables.

The examples can use existing provider APIs and documented development installation paths. The correctness issues below can be addressed with precise claims, a supported setup route, and consumer-side checks or an exact-version example. Runtime, migration, application and deployment changes have no demonstrated necessity for the documentation revision. Provider races identified here also have value as separately scoped runtime follow-ups.

## 1. Findings

### P2-1 — The checkpoint recipe can apply a backward watch delta

**Location.** `candidate/gyldan/docs/graph-queries-and-watches.md:131–166, 228–237, 262` and `candidate/gyldan-docs/docs/reference/active-queries.md:14–18`.

**Invariant and sequence.** A continuing active query should advance its applied checkpoint within one ancestry. `watch_selection()` evaluates its initial snapshot on the live reader, or advances the resumed checkpoint to that reader’s current version. It subsequently passes each monitor coordinate to `advance()` without comparing it with the tracked version. A polling monitor can start at V1, observe a title change at V2, then lag while the separate live reader sees a second title change at V3. The first snapshot can contain V3 and the monitor’s next unseen delivery can still be V2. Native advance receives that older target. The controlling design specifies a fresh evaluation and comparison when the target is older. The sample accepts a patch based on V3 without checking its target. Its gap branch can also compute `graph.delta` from a newer applied checkpoint to an older target. The example can regress displayed and persisted rows until another delivery repairs them. The same issue can follow an initial resume. `reference/gyldan-core-py/src/gyldan_core/graph.py:688–744`, `reference/gyldan-core-py/src/gyldan_core/changes.py:139–156`, `reference/gyldan-wz/dev-docs/LENS_QUERY_DESIGN.md:182–200`

**Required correction and closure.** Require matching ordered layer identities and forward target coordinates before applying or bridging a patch. Give consumers a recovery action for an older or incompatible target, or teach a first snapshot and subsequent updates from one direct change cursor when a monotonic checkpoint is required. Exercise V1, V2 and V3 with controlled monitor lag and assert that the applied checkpoint never moves backward, including after resume.

### P2-2 — The example setup leads through an incompatible installation

**Location.** `candidate/gyldan/docs/graph-queries-and-watches.md:14–29, 98–111`.

**Invariant and sequence.** A reader following the setup for a runnable example needs a way to obtain the APIs and seed data in use. The guide identifies `0.0.0a2` as too old and names the Reference provider distribution, then leaves the reader without a current build route. The native example sends the reader through *Concepts and objects*, whose installation link directs them to install `gyldan==0.0.0a2`. The expected `graph` and `Catalog.open_changes()` imports are absent from that documented route. On the author-qualified Windows route, the native example also used an already seeded catalog, while the linked public setup calls `Catalog.create()`. The published validation therefore cannot establish the linked fresh-creation route for that platform and build. `reference/gyldan/docs/concepts-and-objects.md:7–10, 33–42`, `reference/gyldan/docs/installation.md:26–37`, `candidate/gyldan-docs/VALIDATION.md:69–77`

**Required correction and closure.** Link the matching supplied-wheel or workspace development instructions, identify how to install `gyldan-test-py` for the first example, and give the native example’s supported creation or prepared-catalog prerequisite. Existing development installation instructions in `gyldan-docs/docs/getting-started/installation.md` provide a route. Follow the resulting links and run both examples from a fresh environment on a documented supported route.

### P2-3 — Direct cancellation can consume a delivery before the caller receives it

**Location.** `candidate/gyldan/docs/python-reference.md:171–178` and `candidate/gyldan/docs/graph-queries-and-watches.md:295–299`.

**Invariant and sequence.** The claim that cancelling a pending direct read leaves the position unchanged needs to hold from the awaiting consumer’s perspective. `_settle` calls `_take`, which advances `_position`, clears `_future` and completes the future. Cancel the awaiting task after future settlement and before the task resumes. The task can receive `CancelledError` after the position has moved, and the next read can return no item for that version. The proposal describes cancellation preserving the position, but the pinned implementation marks the version delivered during settlement. A consumer that simply retries the same read can miss its only wakeup. `reference/gyldan-core-py/src/gyldan_core/changes.py:147–181, 218–244`, `reference/gyldan-wz/dev-docs/CHANGE_NOTIFICATIONS_PROPOSAL.md:74–85`

**Required correction and closure.** Document that cancellation before settlement preserves the cursor and that cancellation racing delivery requires reopening or checking the current view against the last applied version when loss matters. Use a controlled settlement-and-cancellation regression on both sides of the settlement boundary.

### P2-4 — `FULL` can silently omit stored collection entries

**Location.** `candidate/gyldan/docs/python-reference.md:138–146` and `candidate/gyldan/docs/graph-queries-and-watches.md:3–7`.

**Invariant and sequence.** A documented projection must identify which stored fields its payload can represent. The reference describes `FULL` as projecting the record’s defined fields with present values. Reference evaluation enumerates definitions and calls one `get_property_or(name)` per field. The Shared Core implementation of that call reads the keyless slot, and a `PropertyValue` has no collection payload. In the adjacent *Concepts and objects* example, select `Note` with `FULL` after storing `tags` or `ratings` entries. A client cannot obtain those entries from `Record.values`, even though the fields are defined and contain stored data. A collection write can still move the record-wide change metadata on a selected row. `reference/gyldan-core-py/src/gyldan_core/graph.py:273–288, 430–470`, `reference/gyldan-shared-py/src/gyldan_shared/core_provider.py:644–689`, `reference/gyldan-core-py/src/gyldan_core/values.py:150–175`

**Required correction and closure.** Define `FULL` and `SUMMARY` as scalar/keyless projections. Explain how to fetch keyed entries separately at the delivered version. Verify both providers with a populated collection and a scalar on the same record, then change a keyed entry and verify the reported values and metadata.

### P2-5 — The Reference path has no documented captured-view requirement

**Location.** `candidate/gyldan/docs/python-reference.md:124–136`.

**Invariant and sequence.** A result used as a versioned checkpoint or edit precondition should describe one view. The table presents `evaluate_set`, `evaluate` and `evaluate_tracked` over a Core handle without explaining the live Reference limit. `evaluate_set` stays on the provider-neutral path even on Shared. Reference evaluation reads through the supplied handle repeatedly and obtains the returned version after assembling the records. With a live reader, pause after the projected value read, commit a change from another session, then allow metadata and version reads. The result can contain a pre-commit value labelled with the later version. Native selection evaluation has its own capture, which the design calls out explicitly. `reference/gyldan-core-py/src/gyldan_core/graph.py:248–288, 379–397, 493–522, 595–606`, `reference/gyldan-wz/dev-docs/LENS_QUERY_DESIGN.md:238–264`

**Required correction and closure.** Identify `evaluate_set` as provider-neutral and teach an explicit fixed view for a single committed-version result from Reference evaluation on a concurrently changing database. Run an interleaved reader/writer scenario and confirm the documented fixed-view route returns mutually consistent values, change metadata and version.

### P3-1 — `open_reader()` lacks an actionable ownership rule

**Location.** `candidate/gyldan/docs/python-reference.md:167, 186–190`.

**Invariant and sequence.** A client must be able to determine which object owns a native reader and how it goes away. `open_reader()` constructs a separate read-only session and returns only its handle. That handle retains its database internally. Closing the change handle detaches the monitor without closing the reader, and `CoreHandle.close()` is a write-side operation. The reference lists the convenience API, then directs readers to close the owning session without making clear that this call gives them no public session context. A client can retain extra sessions across repeated subscriptions while believing the subscription context owns them. `reference/gyldan-shared-py/src/gyldan_shared/changes.py:279–303`, `reference/gyldan-core-py/src/gyldan_core/changes.py:246–260`, `reference/gyldan-shared-py/src/gyldan_shared/core_provider.py:186–196, 300–302`

**Required correction and closure.** State that reader lifetime is independent of the change handle, and show the explicit `Catalog.open(..., read_only=True)` context as the public route for deterministic release. Walk the lifecycle using only public calls and verify that switching subscriptions releases both contexts.

### P3-2 — The qualification entry omits executable fixture setup

**Location.** `candidate/gyldan-docs/VALIDATION.md:69–87`.

**Invariant and sequence.** The recorded test command needs its required environment, and qualification must distinguish the author’s supplementary probes from the named suite. `_seed` indexes `os.environ["GYLDAN_SHARED_PY_FIXTURE"]` and immediately invokes that executable. Running the recorded pytest command in the named venv without this setting fails in fixture setup. The entry gives no exact invocation or reproduction path for the additional timeout, cancellation, skipped-base and close checks. `reference/gyldan-shared-py/tests/conftest.py:75–105, 109–134`

**Required correction and closure.** Record the fixture variable and how to obtain the matching executable. Give commands or precise procedure for the examples and supplementary checks, or label those checks as author observations with their limits. Reproduce the command from a clean shell with the recorded setup and confirm it collects and runs the intended cases.

## 2. Invariant analysis

The operators and most signatures match the pinned implementation. The guide correctly describes the inbound concept requirement, identity-ordered fanout, highest requested detail, rule order, metadata-only updates, removal from selection, and the distinction between a full comparison and tracked advance. The component guide and changelog-style validation entry use interface names from the implementation. Historical proposal names such as `handle_uuid` for the selector were superseded by the actual `handle` keyword.

The Gyld descriptions match the pinned application paths. The Concepts server captures a delivered view, uses `changes_between` for a custom schema projection, resets its projection on ancestry or migration-head changes, and sends separate provenance. The browser scopes the stream, checks patch bases, joins provenance by version, and cancels on scope changes. The saved-lens runner uses tracked scans, checks ancestry before advancing, and maintains a separate application projection. The candidate correctly places serialization, authorization, ordering, and acknowledgment in the application. `reference/gyld-gyldan-db/glade_concept_watch.py:45–105`, `reference/gyld-gyldan-db/lens_runner.py:481–526`, `reference/gyld-gyldan-ui/src/concept-watch.ts:59–114`

The home, reference index, persisted Python reference, generator and MkDocs configuration consistently point to the new landing page. The component’s existing navigation and the new ordinary-query cross-link reach the full guide. The relevant historical documents serve as design evidence. The candidate makes no claim to supersede them.

## Surface walkthrough

The component guide gives a reader an immediate path from a fixed UUID parameter to an inbound traversal, a summary, a metadata-only update and removal. The watch example explains its file boundaries and the reader, writer and change contexts. The active UI table translates the application code to practical actions around scope and versioned patches. The separate site makes the feature discoverable from both task-oriented and reference navigation.

The walkthrough breaks before the first runnable example for a reader with only the published installation. At the next boundary, the result reference does not make keyed projection or Reference capture behavior clear enough to build a versioned UI cache. The watch sections describe common recovery accurately but need the additional forward-version and cancellation rules above.

## 3. Risks and next action

Revise the in-scope documentation for `main`, alpha, and confirm the closure scenarios before approval. The startup and cancellation findings can be handed to the provider owner as separate runtime observations. Approval of the documentation does not depend on runtime changes when the docs teach a supported recovery path and state the limits accurately.

I pre-commit to GO on a revision that resolves P2-1 through P2-5 as specified and introduces no new blocking defect.
