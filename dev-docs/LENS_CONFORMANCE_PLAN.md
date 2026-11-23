# Lens conformance: test ontology and acceptance cases

Planning document, lane `lens-conformance`, 2026-11-22. This is a work plan for
review, not an implementation. It defines a test ontology and acceptance cases
inside Gyldan so that graph queries, query deltas and query watches can be
designed and qualified against the kind of selection that application lenses
need. No client repository changes in this work.

## Background

Application lenses deliver role-specific context to agents. A director gets a
broad, shallow view across projects; a manager a deeper view of one work
stream; a reviewer one review and its candidate, with nothing unrelated. The
agreed lens model is:

- **Focus.** What the role is working on now. It is seeded from a session
  parameter, such as a task or a review, and grows through declared
  relationships, such as the components the task changes.
- **Impact.** A bounded expansion from the focus, such as components that
  depend on the focus components.
- **Relevance rules.** Paths from the focus or impact set to the records that
  matter, each with bounds, filters and a detail level.
- **Detail by distance.** Full records for the focus, summaries one relationship
  away, references beyond that. The application defines which fields make up a
  summary for each concept.
- **Moving focus.** As the focus changes, records enter and leave the
  selection. Those membership changes are delivered as deltas.

A lens session needs to know which records entered its selection, which left,
and which selected records changed in projected fields, between the version it
last acknowledged and the current one. See
[Change notifications](CHANGE_NOTIFICATIONS_PROPOSAL.md) for the change handle
that wakes a consumer.

## Boundary

Gyldan knows no application concepts. Schema is data, and lens definitions are
data. Gyldan supplies generic operators that refer to property definitions by
identity, resolved in the queried view:

| Piece | Owner |
| --- | --- |
| Application ontology and lens records | Client, such as `gyld-gyldan-db` |
| Compiling a lens record into a query | Client |
| Graph query, change sets, query deltas, query watches | Gyldan, native |
| Test ontology and acceptance cases in this plan | Gyldan conformance |

Client repositories are reference material only. Their lens runner and
ontology informed the cases below; nothing here changes them.

## Location

The test ontology and cases live with the existing provider conformance suites,
so the in-memory reference database and the native provider run the same cases.

- `gyldan-core-py/src/gyldan_core/conformance/fixtures/lens_ontology.json`:
  concepts, properties and fixture records as data, shared by the Python and C++
  suites.
- `gyldan-core-py/src/gyldan_core/conformance/lens_fixture.py`: builds the
  fixture through the provider interface and returns named identities.
- `gyldan-core-py/src/gyldan_core/conformance/lens_cases.py`: acceptance cases,
  imported by each provider's tests like `query_cases.py`.
- `gyldan-core/include/gyldan/core/conformance/`: matching C++ cases, loading the
  same fixture data.

Cases follow the existing conformance pattern: expected results come from an
independent oracle written over the fixture data, never from the provider's own
evaluator. [Query cases](../gyldan-core-py/src/gyldan_core/conformance/query_cases.py)

## Decisions

### D1: C++ fixture loading uses a new `gyldan-json` member

Decided 2026-11-22. The C++ conformance suite reads the same
`lens_ontology.json` as the Python suite. Gyldan's C++ code has no JSON parser,
so a new member repository, `gyldan-json`, provides one, written for Gyldan
rather than taken from a third party.

- Header-only C++23, like the other libraries. It depends on `gyldan-base` and
  `gyldan-bigint` and makes no native OS calls.
- It parses complete JSON text into a value tree of null, boolean, string,
  number, array and object.
- Every integer literal, one with no fraction or exponent, becomes a
  `gyldan::bigint::BigInt`, whatever its size. The parser never chooses between
  integer widths, and a caller that needs a narrower type converts explicitly.
  A literal with a fraction or exponent becomes a real number.
- Its own requirements, design and validation documents follow the existing
  member layout. It is created with `gwz repo create` when step 1 needs it.

### D2: Defaults for the scenario oracle

Recorded 2026-11-22 as defaults for review; each can be overruled.

- A fanout limit keeps candidates in identity order. Identities are chosen by
  the provider, so the oracle computes this order from the built fixture.
- A revision pin records a complete `Version`. The fixture stores it as text in
  `ReviewRequest.candidate_version`, written by the scenario that needs it.
- Counts per anchor are deferred. No first-stage scenario requires them.
- A record reached by several rules is delivered once, at the highest detail
  level among those rules (`full` over `summary` over `ref`).
- A direct `Requirement.component` reference gives scenario 3 its short path,
  alongside the three-hop path through `Allocation`, `Responsibility` and
  `MustMeet`.

## Test ontology

The domain is shaped like a project so that it has the structures lenses rely
on: hierarchies, link records, dependency chains, assignments, review state and
superseding records. It is deliberately not any client's ontology.

| Concept | Properties | Exercises |
| --- | --- | --- |
| `Project` | title, summary | Views across projects |
| `Component` | title, project | Focus and impact |
| `ComponentDependency` | component, depends_on | Impact expansion, inward steps |
| `Responsibility` | title, project | Middle of a three-hop chain |
| `MustMeet` | requirement, responsibility | Link record |
| `Allocation` | responsibility, component | Link record |
| `Requirement` | statement, status, project, component → Component | Relevance by distance; two paths |
| `Task` | title, status, project, parent → Task | Hierarchy depth |
| `TaskDependency` | task, depends_on | Prerequisites, cross-project links |
| `TaskComponent` | task, component, effect ∈ {changes, uses} | Filtering on a link record; moving focus |
| `Issue` | title, severity, status, project | Many records narrowed by relevance |
| `IssueComponent` | issue, component | Issues relevant only through impact |
| `IssueTask` | issue, task, relationship ∈ {raised_by, blocks} | Blocking issues |
| `Document` | title, body, project, author → Person | Detail falling off with distance |
| `ProjectDocument` | project, document, role ∈ {brief, primary} | Primary documents |
| `Person` | name, email, bio | Reference-only delivery of distant records |
| `Agent` | name | Session parameters |
| `Role` | name | Session parameters |
| `Assignment` | agent, role, task | Role-specific selection |
| `ReviewRequest` | task, candidate → Document, reviewer → Agent, candidate_version | Review scope; own review; revision pin |
| `ReviewReport` | request, reviewer → Agent, approved | Completion derived from a linked record |
| `Finding` | report, title, blocking | Adjudication input |
| `Decision` | title, project, supersedes → Decision | Selection of records nothing supersedes |

`candidate_version` records the candidate's complete version when the review
was requested, so a case can read the candidate at that version.

### Lenses as data, second stage

Generic `Lens`, `LensParameter`, `LensSet`, `PathStep`, `SetFilter` and
`DetailFields` concepts will let a case store a lens, compile it into a query
and watch the lens definition itself. Their shape depends on the query operator
tree, so they are added after the operators are designed.

## Fixture records

- **Atlas**
  - Components `ui`, `api`, `store` and `auth`. `ui` depends on `api`, `api`
    depends on `store`, and `api` uses `auth`.
  - Tasks: umbrella `Release 1` with children `Paginate API`, which changes
    `api`, and `Fix login form`, which changes `ui`. `Paginate API` has a
    subtask `Index store`, which changes `store`.
  - One open issue on each component, five issues on `store` for the fanout
    case, and one issue that blocks `Fix login form`.
  - Requirements allocated to components through `MustMeet` and `Allocation`,
    one also reachable through a shorter path.
  - A brief and a primary document, each with a `Person` author.
  - Agents A and B with reviewer assignments, a review request on a
    document candidate, a completed report with findings, and a second review
    still in progress.
  - Two decisions, one superseding the other.
- **Borealis**
  - A small project with one task that an Atlas task depends on.

Providers choose instance identities, so `create_instance` cannot take a fixed
UUID. The fixture returns a name-to-identity map, and the oracle computes any
identity-ordered expectation from the actual identities.

## Acceptance scenarios

Each scenario states a selection, a starting result, a scripted commit where
relevant, and the expected delta: added, removed and updated records, each at
its detail level.

1. **Relevance through impact.** Focus is `Paginate API`. Without impact
   expansion, the `ui` issue is absent. With dependents at one level, it is
   present.
2. **Moving focus.** A commit adds `TaskComponent(Paginate API, auth, changes)`.
   The delta adds the `auth` issue and nothing else.
3. **Two paths.** A requirement is reachable at depth 1 and depth 3. Removing
   the short path leaves it selected. Removing both removes it.
4. **Fanout cutoff.** `store` has five issues and the fanout is 3, in identity
   order. Adding an issue that sorts earlier adds it and removes the issue it
   displaces.
5. **Detail by distance.** A document author is delivered as a reference, with
   no `email` or `bio`.
6. **Reviewer isolation.** Reviewer A's selection includes the completed report
   on the candidate and excludes reviewer B's review in progress.
7. **Superseded records.** Only decisions that no decision supersedes are
   selected.
8. **Across projects.** The Atlas to Borealis task dependency appears in a view
   across projects and not in Atlas's view.
9. **Schema as data.** A watch over property definitions reports an added
   property, with no special handling.
10. **Revision pin.** A review candidate is read at `candidate_version` after a
    later commit changes the candidate.
11. **Role lenses.** Director, manager, reviewer, adjudicator and executor
    selections over the fixture each match their expected record sets and
    detail levels.

## Query capabilities the cases require

| Capability | Scenarios |
| --- | --- |
| Chained path steps through link records, outward and inward | 1, 2, 3, 6, 11 |
| Session parameters such as `$task`, `$review` and `$agent` | 1, 6, 11 |
| Hierarchy depth separate from relationship hops | 11 |
| Path predicates and tests for a missing linked record | 6, 7 |
| Comparing values reached by two paths | 8 |
| Reading a record at a recorded version; history windows | 10 |
| Detail level per rule, merged to the highest level per record | 5, 11 |
| Focus that grows from its seed through declared paths | 1, 2 |
| Deterministic fanout, step and record limits | 4 |
| Latest change returned with each selected record | Delivery protocol |
| Counts per anchor | 11, director view; may be deferred |

Value joins between unrelated records are not required by any scenario.

## Order of work

1. Write the fixture data and builder. Load it through the provider interface
   on the in-memory and native providers, with tests that check the fixture's
   shape using today's query API.
2. Write the scenarios as acceptance cases with an independent oracle. They are
   marked pending until the operators exist.
3. Design the query operator tree against these cases, then the lens-as-data
   concepts.
4. Implement the operators, change sets and query deltas, and enable the cases
   as each capability lands.
5. Add a scaled variant of the fixture to measure query and delta cost in the
   native layer as the selection grows.

## Status, 2026-11-22

- **Steps 1 and 2, Python side: done.** `lens_ontology.json`, `lens_fixture.py`
  (loader, builder and the `LensGraph` oracle) and `lens_cases.py` (6 shape
  cases, 10 scenarios and 5 role lenses). Wired into the in-memory provider
  (`gyldan-test-py/tests/test_lens_conformance.py`) and native Shared
  (`TestNativeLens` in `gyldan-shared-py/tests/test_core_provider.py`).
- **Step 3: done.** [Lens query design](LENS_QUERY_DESIGN.md) was reviewed and
  accepted on 2026-11-22. The reference evaluator is `gyldan_core.graph`.
- **In-memory provider:** 23 of 23 lens cases pass, including two that check
  the incremental `advance` against full deltas.
- **Native Shared:** all 21 scenario, role and shape cases pass (47 minutes on
  the local Debug build, which builds the fixture in about 160 seconds in
  batches and 350 seconds as one transaction; see the design document). The
  two `advance` cases, run separately, also pass, so all 23 lens cases pass
  on both providers.
- **C++ side:** `gyldan-json` exists (D1) and passes its own tests on Windows and
  WSL. The C++ lens cases are not written yet. Two choices are needed first:
  where the canonical `lens_ontology.json` lives, since a C++ suite reading a
  file from `gyldan-core-py` crosses build systems (moving it to `gyldan-core`
  and having Core Py read a packaged copy is the likely answer); and adding
  `gyldan-json` as a test-only dependency of the C++ conformance header, which
  touches the CMake setup of `gyldan-core`, `gyldan-memory` and `gyldan-shared`.
- **Operator tests:** `gyldan-test-py/tests/test_graph_selection.py` pins each
  operator's semantics on a small chain (8 cases, passing). The whole in-memory
  suite passes (130 passed, 1 skipped, including 9 change handle and lens
  watch cases), and Core Py's own tests pass.
- **Step 4, native operators: first stage done.** `gyldan/core/graph.h` evaluates
  the operator tree in C++ over Core's handle seam and records the read set.
  Native Shared Py uses it through the `graph_track` and `graph_advance`
  operations, so `evaluate`, `delta`, `evaluate_tracked`, `advance` and
  `watch_selection` run natively there. The C++ operator suite
  `conformance/graph_suite.h` (8 cases) passes on Memory and on native Shared. A
  new lens case requires the native and reference evaluators to agree on
  records, values and read sets; it passes on both providers. With it, all 24
  lens cases pass on native Shared (62 minutes on the Debug build, mostly
  fixture setup). Since then: `created_instances` on the handle seam closes the
  gap where a record created with no values was invisible to `advance`, and
  `graph::advance` re-evaluates only the operator nodes and projections whose
  read sets a change meets (11 C++ graph cases on Memory and native Shared; the
  lens `advance` case checks reuse natively). Still open in step 4: re-walking
  only from touched records inside a node that must run again.
- **Delivery:** each delivered record carries its latest change in each layer of
  the view (the client's edit precondition) and the rules that reached it, so
  a client can tell a record leaving its focus rule from one whose values
  changed ([Delivery](LENS_QUERY_DESIGN.md#delivery)). The C++ graph case
  `RecordsCarryTheirLatestChangeAndRules` and four lens cases pin it,
  including a layered view.
- **Change notifications:** `gyldan-fsmon` exists and passes on Windows, WSL and
  macOS; its measured platform behaviour is recorded in the change
  notifications proposal. Timer-based change handles exist in Core Py and
  Shared Py (`Catalog.open_changes`), and `gyldan_core.graph.watch_selection`
  turns a change handle into a stream of lens deltas. Shared is not yet wired
  to `gyldan-fsmon` for faster wakeups.

- **Step 5: first measurement done, 2026-11-23.** `lens_scale.py` builds the
  fixture repeated N times and measures the director, manager and reviewer
  lenses, `advance` and full deltas. It checks each lens against the oracle
  and each advance against a full delta. Results for 1 to 64 copies on
  Release are in [Lens scale measurements](LENS_SCALE_MEASUREMENTS.md).

## Open questions

- Whether counts per anchor belong in the first operator set or later.
- How a fanout limit orders candidates when identity order is provider-chosen:
  identity, or a declared field.
- Whether a revision pin records a complete `Version` or a single change
  number.
