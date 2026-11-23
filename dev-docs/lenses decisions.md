# Lenses: where we stand and what is left to decide

Handoff document, lane `lens-conformance`
(`E:\projects\limbo\gyldan-wz-lens-conformance`), 2026-11-22. It explains what
the lens work is for, what exists now, and the decisions still open. The
detailed designs are in [Lens conformance plan](LENS_CONFORMANCE_PLAN.md) and
[Lens query design](LENS_QUERY_DESIGN.md).

## 1. What this work is for

`gyld-gyldan-db` (the client application) gives AI agents role-specific
context called **lenses**. A reviewer sees one review and its candidate
document; a manager sees one work stream; a director sees a broad, shallow
view across projects. A lens session needs two things from the database:

- **The selection:** which records are in my context now, and at what detail:
  full, summary, or a reference only.
- **The deltas:** since the version I last acknowledged, which records
  entered, which left and which changed. The session also needs to be woken
  when that happens.

Today the client computes this itself, in Python (`lens_runner.py`,
`lens_session.py`). This lane moves the capability into Gyldan, natively, while
Gyldan stays free of application concepts: schema is data, and a lens is data
that the client compiles into a generic query.

| Piece | Owner |
| --- | --- |
| Application ontology and lens records | Client |
| Compiling a lens record into a query | Client |
| Graph query, deltas, incremental advance, watches | Gyldan |
| Test ontology and acceptance cases | Gyldan conformance |

## 2. The shape of what Gyldan provides

```
 client (gyld-gyldan-db)          compiles a lens into a Selection   <- not changed yet
        |
        v
 Selection = named rules, each a tree of set operators at one detail level
        |
        v
 gyldan_core.graph: evaluate, delta, evaluate_tracked, advance, watch_selection
        |                              |
  reference evaluator            native evaluator, C++ gyldan/core/graph.h
  (pure Python, every            (used automatically on native Shared;
   provider; defines the          incremental: re-runs only what a
   semantics)                     commit touched)
        |                              |
  in-memory provider             native Shared storage
```

- **Operators:** `Ids` (fixed identities or a session parameter), `Scan` (the
  instances of a concept), `Follow` (reference paths outward or inward, with
  repeat bounds, fanout limits and step filters), `Union`, `Intersect`,
  `Except`, and `Where` with `Condition`, `Exists` and `Compare` predicates.
- **Delivery:** each selected record is a `Record(concept, detail, values,
  changes, rules)`.
  - `changes` is the record's last change in each layer of the view: the
    client's edit precondition, the same coordinates `record_change` builds
    today.
  - `rules` names the rules that reached the record. A client tells "left my
    focus" from "changed" by its own focus rule's name; Gyldan knows no focus.
- **Deltas:** `delta` compares two versions. `advance` moves a tracked result
  forward and reuses every operator node and projection that no commit
  touched. `watch_selection` turns a change handle into a stream of non-empty
  deltas and resumes from a stored version without missing anything.
- **Change handles:** `gyldan_core.changes` and `Catalog.open_changes` in
  Shared Py wake a watcher when the committed view moves. Wakeups are
  timer-based today.

## 3. How correctness is checked

There is no application data inside Gyldan, so the plan created lens-shaped
test data:

- **`lens_ontology.json`**
  (`gyldan-core-py/src/gyldan_core/conformance/fixtures/`): 23 concepts and 80
  records shaped like a client project (projects, tasks, components,
  requirements, issues, documents, agents and reviews). The records are built
  to give each scenario something to hit: two paths to one requirement, five
  issues on one component for the fanout limit, a superseded decision, a
  cross-project dependency.
- **`LensGraph`** (`lens_fixture.py`): an independent oracle that reads the same
  JSON and computes expected answers directly, with no query engine.
- **`lens_cases.py`:** 10 scenarios, 5 role lenses, 6 shape cases, and the
  advance, agreement and delivery cases. Each runs a selection through Gyldan
  and compares it with the oracle.
- **`graph_suite.h`** (`gyldan-core/include/gyldan/core/conformance/`): 12 C++
  cases that pin each operator's semantics on a four-record chain built in
  code. It needs no JSON.

| Suite | Where it runs | Result |
| --- | --- | --- |
| C++ graph suite | Memory and native Shared | 12/12 |
| Core `core_tests` | C++ | 51 passed |
| In-memory Python (`gyldan-test-py`) | Reference provider | 137 passed, 1 skipped |
| Core Py unit tests | Python | 40 passed |
| Lens cases on native Shared (`TestNativeLens`) | Native Shared, through the C++ evaluator | 29 passed in a full run after the delivery round (11 min 18 s, Debug) |

How to run them:

- In-memory: in `gyldan-test-py`, with `PYTHONPATH` set to
  `../gyldan-core-py/src;src`, run
  `build/property-validator/python-env/Scripts/python.exe -m pytest tests -q -p no:cacheprovider`.
- Native lens cases: in `gyldan-shared-py`, set `GYLDAN_SHARED_PY_FIXTURE` to
  `build/lens-native/Debug/shared_py_fixture.exe` and `PYTHONPATH` to
  `../gyldan-core-py/src`, then run
  `build/lens-native/python-checks/Debug/environment/Scripts/python.exe -m pytest tests/test_core_provider.py -k TestNativeLens`.
  The fixture is built once per pytest session (about 87 s on the Debug
  build) and each case opens its own copy of that closed catalog. Two cases,
  the advance and evaluator-agreement checks, take most of the remaining time
  (about 277 s and 164 s).
- C++ graph suite: `tests/Debug/gyldan_memory_conformance_test.exe` in
  `gyldan-memory/build/lens-graph` and
  `tests/conformance/Debug/gyldan_shared_conformance_test.exe` in
  `gyldan-shared/build/lens-graph`, both with `--gtest_filter=*Graph*`.

## 4. Where the implementation stands

Commits in the lane. Nothing is pushed.

| Lane root | What it added |
| --- | --- |
| `68aee62` | Lens fixture, oracle and cases; the reference evaluator `gyldan_core.graph`; change handles |
| `4284462` | The native C++ evaluator and its Shared Py bridge |
| `650739d` | Incremental native `advance`; `created_instances` on the handle seam |
| `8abd850` | Delivery: `changes` and `rules` on each record |

Against the plan's order of work:

| Step | State |
| --- | --- |
| 1. Fixture and builder | Done (Python) |
| 2. Scenarios with an independent oracle | Done (Python) |
| 3. Operator and lens design | Done; accepted 2026-11-22 |
| 4. Operators, change sets, query deltas | Done, except the partial re-walk (below) |
| 5. Scaled fixture to measure cost | First measurement done, 2026-11-23: [Lens scale measurements](LENS_SCALE_MEASUREMENTS.md) |

Not done:

- **Partial re-walk.** When a commit forces an operator node to run again, the
  node restarts from its inputs. It should restart only from the records the
  commit touched. This only makes things faster; results don't change.
- **Filesystem wakeups.** Wired in on 23 November 2026, but qualified on
  Windows only. Change handles now wake through `gyldan-fsmon`, with a median
  latency of 15 ms across processes. The timer stays as the guarantee. See
  the status note under step 3 of the change notifications proposal. Linux
  and macOS runs through Shared, and the Raspberry Pi qualification, are
  still to do. `gyldan-fsmon` and `gyldan-json` got private GitHub
  repositories under `owebeeone` on 23 November 2026, so this lane has no
  local-only members left.
- **Client adoption.** `gyld-gyldan-db` is unchanged, as agreed.
- **C++ lens cases.** The scenarios exist in Python only (see decision D-3).

Unrelated, found in passing and since resolved: the full `gyldan-shared`
Debug build failed to compile `shared_working_set_binding_test`, because the
test helper's `inspect` took fewer arguments than `native_open.h` passes. The
merge of the gyldan-wz commit-path work brought the 3-argument helper. On
23 November 2026 the full Debug build compiled cleanly and all 62 ctest
cases passed.

## 5. Decisions that need you

### D-1. What comes next

Step 5 is measured (2026-11-23). An advance that a commit doesn't touch
costs milliseconds at every scale. Evaluating a lens, or re-running a node,
costs hundreds of milliseconds to seconds, and anchored lenses get slower as
the database grows.

| Option | What it gives |
| --- | --- |
| Derived-concept listing | Done 2026-11-23, in two steps. First, `instance_ids` and `find_ids` let the evaluator skip the schema descriptors each `find` built. Second, the engine handle now remembers derived concepts for each schema state. Lenses at fixture scale are three to four times faster. See [After remembering derived concepts](LENS_SCALE_MEASUREMENTS.md#after-remembering-derived-concepts). |
| **Reference index, recommended** | Removes the scan itself (ENG-62). At 64 copies the per-candidate scan is now the whole cost, and the derived-concept work didn't change it. Engine design defers query indexes past alpha, so it needs your decision. |
| Partial re-walk | Faster advance inside a node that must run again. The measurement shows it is worth doing, mostly for scan-rooted rules: one new project costs the director 2.6 s at 64 copies (4.2 s before the derived-concept work). |
| Client adoption | The point of the effort: replace `lens_runner.py`'s own walking with Gyldan selections and deltas. It touches `gyld-gyldan-db`, so it needs your go-ahead to change the client. |
| C++ lens cases | See D-3. |

### D-2. Changing the client

Agreed so far: no client changes in this work. Adoption means:

- the client compiles its lens records into `Selection` objects;
- `record_change` is replaced by `Record.changes`;
- session deltas come from `advance` or `watch_selection`, not from comparing
  two full payloads.

Decide when that starts, and whether it is done here or in its own session.

### D-3. Whether to write the C++ lens cases

The plan wanted the scenarios in C++ too, reading the same JSON through
`gyldan-json`. The C++ evaluator is already qualified against every scenario
on native Shared, driven from Python, and `graph_suite.h` pins the operators
in C++. C++ lens cases would add only the scenarios on C++ Memory, and a
scenario test that needs no Python environment.

- **Skip them for now (recommended).** `lens_ontology.json` stays where it is.
- **Write them.** Then D-4 applies.

### D-4. Where `lens_ontology.json` lives (only if D-3 is "write them")

The C++ suite can't read a file that lives inside the Python package, and an
installed `gyldan-core` would have no access to it.

- **Move it to `gyldan-core` (recommended if D-3 is "write them").** Core Py
  keeps a packaged copy, and a workspace test fails if the copies differ. Add
  `gyldan-json` as the C++ conformance suite's dependency and add its row to
  `DEPENDENCY_CONTRACTS.md`.
- **Keep it in Core Py.** The C++ build reads it from the sibling
  `gyldan-core-py` checkout. That works in a workspace, but not for an
  installed `gyldan-core`.

### D-5. Pushing

Nothing in this lane is pushed. On 23 November 2026:

- `gyldan-space-probe`, which the change notifications work registered in the
  gyldan-wz lane, got a private GitHub repository.
- Both lanes registered the members they lacked, with the same ids:
  `gyldan-fsmon` and `gyldan-json` in gyldan-wz, and `gyldan-space-probe`
  here. `gwz merge --remote root` refuses while the member sets differ.
- The gyldan-wz lane was then merged into this one (root `af629ba`, lock
  `b0c5bf8`). Every member of this lane is now at or ahead of its gyldan-wz
  counterpart, and every member has a GitHub remote.

What is left before a push is your go-ahead.

## 6. Open design questions (can wait)

From the design and the plan, none blocking:

1. Whether `Compare` should also compare property values reached by two paths,
   not just the identities they reach.
2. Whether a step should accept a property-definition identity, so a lens
   survives a property rename.
3. Counts per anchor for the director view (deferred by D2 in the plan).
4. How a fanout limit orders candidates: by identity, as now, or by a declared
   field.
5. Whether a revision pin stores a complete `Version`, as now, or a single
   change number.

Settled during this work:

- The native evaluator is a Core header over the handle seam.
- A client doesn't mark a focus; each record carries the rules that reached it.
- "Latest change" covers the whole record, in each layer of the view. Writing
  a field the projection leaves out therefore shows as an update, with the
  same values and new `changes`.

## 7. Related work in other sessions

- **Change notifications (fork).** Probes the filesystem behaviour behind
  wakeups and large sparse segments. Space exhaustion is tested on Linux,
  macOS and Windows. FILES-43 and MAP-12 still need amending before Gyldan
  changes. Filesystem wakeups for lenses depend on this.
- **Performance (fork).** A B+ tree write fix (`gyldan-bplus-tree` `19fd56c`)
  cut native commit time by 28 to 34%. The next target is
  `BPlusTree::image()`, now 42% of per-operation time. Faster commits shorten
  the native lens fixture setup.
