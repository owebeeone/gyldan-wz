# Lens cost as the fixture scales

Step 5 of the [Lens conformance plan](LENS_CONFORMANCE_PLAN.md). Measured
2026-11-23 on Windows, native Shared, Release build, after the lens lane took
in the commit-path work from `gyldan-wz` (see [Revisions](#revisions)).

## What is measured

`gyldan_core.conformance.lens_scale` repeats the lens fixture N times. Each
copy is self-contained: its references stay inside the copy, copy 0 keeps the
fixture's names, and copy k uses the suffix `~k`. One dataset gives two kinds
of growth:

- **Director lens.** It scans every project, so its selection grows with N
  (9 records per copy).
- **Manager and reviewer lenses.** They are anchored in copy 0, so their
  selections stay at 20 and 10 records while the database grows around them.

For each scale, `measure_lens_scale` builds the fixture, then checks each
lens against the `LensGraph` oracle and times `evaluate`. It then applies five
commits. After each commit it advances every lens incrementally and computes
the same change as a full `delta`, requires the two to agree, and times both.
Every check passed at every scale.

Run it with:

```
pytest tests/test_performance.py -k lens_cost -s --run-performance
```

Run this in `gyldan-shared-py`, with the environment described in the handoff
document but pointing at the Release fixture and environment. The in-memory
test `test_scaled_measurement_checks_lenses_and_advances` in `gyldan-test-py`
runs the same harness at 1 and 3 copies as an ordinary test.

## Results

Times are wall clock through the Python bridge. A profile at 16 copies puts
all of `evaluate`'s time inside one native call, so these are C++ evaluator
and provider costs.

### Building the fixture

| Copies | Records | Values | Build |
| ---: | ---: | ---: | ---: |
| 1 | 80 | 219 | 1.75 s |
| 4 | 320 | 876 | 5.8 s |
| 16 | 1,280 | 3,504 | 75 s |
| 64 | 5,120 | 14,016 | 1,126 s |

The build grows faster than the data. At 16 copies, the one transaction that
creates all 1,280 record identities took 50 s of the 75 s. Each 20-record
value transaction took about 130 ms, with no trend across the build. Creating
many records in one transaction therefore costs more per record as the
transaction grows. This is a commit-path cost, not a lens cost.

### Evaluating a lens from scratch

| Copies | Director (selected) | Manager (20) | Reviewer (10) |
| ---: | ---: | ---: | ---: |
| 1 | 143 ms (9) | 438 ms | 566 ms |
| 4 | 245 ms (36) | 535 ms | 651 ms |
| 16 | 741 ms (144) | 1,615 ms | 1,452 ms |
| 64 | 4,836 ms (576) | 2,355 ms | 1,573 ms |

- **Anchored lenses still pay for the database.** The manager's and the
  reviewer's selections don't change size, yet their cost grows 5.4× and 2.8×
  over 64× the data.
- **Absolute cost is high even at 1 copy.** It is 16 to 57 ms per selected
  record.

Each inward step is one `handle.find(concept, property ∈ targets)`, and an
`Exists` over an inward path runs one `find` per candidate. That pattern fits
a `find` whose cost follows the concept's instance count. Whether native
Shared scans or uses an index there was not checked.

### Advancing after a commit

At 64 copies, against the full `delta` the client would otherwise compute:

| Commit | Lens | Nodes re-run | `advance` | Full `delta` |
| --- | --- | ---: | ---: | ---: |
| Retitle an issue in another copy | all three | 0 | 0.2 to 1.9 ms | 3.1 to 9.5 s |
| Retitle the director's blocking issue | director | 0 (1 projected) | 4.4 ms | 9.5 s |
| Retitle an issue in the manager's selection | manager | 0 (1 projected) | 1.0 ms | 4.7 s |
| Link a task to a new component (focus move) | manager | 10 | 732 ms | 4.6 s |
| Same commit | reviewer | 5 | 363 ms | 3.1 s |
| Create a project | director | 15 | 4,164 ms | 9.4 s |

Across scales, the same advances took:

| Commit, lens | 1 copy | 4 | 16 | 64 |
| --- | ---: | ---: | ---: | ---: |
| Unrelated commit, any lens | ≤ 0.8 ms | ≤ 0.8 ms | ≤ 1.7 ms | ≤ 1.9 ms |
| Focus move, manager | 165 ms | 197 ms | 677 ms | 732 ms |
| New project, director | 117 ms | 248 ms | 1,100 ms | 4,164 ms |

The single-record commits themselves took 23 to 35 ms at 1 copy and 119 to
322 ms at 64.

## What this says

1. **Incremental advance works.** A commit that a lens didn't read, or that
   only changes a projected field, costs a few milliseconds at every scale.
   The full delta costs seconds. Sessions should advance, not compare
   payloads.
2. **The partial re-walk is worth doing.** When a node must run again it
   restarts from its inputs, so its cost follows the selection or the data,
   not the change. One new project costs the director 4.2 s at 64 copies,
   against 1.9 ms for a change it didn't read. Scan-rooted rules gain most.
3. **Inward lookups set the floor.** Anchored lenses cost hundreds of
   milliseconds and grow with the database. Each `find` pays a fixed cost to
   build schema descriptors the evaluator doesn't use, then scans the whole
   concept. See [Why inward steps cost what they do](#why-inward-steps-cost-what-they-do).
4. **Creating many records in one transaction is superlinear.** This belongs
   to the commit-path performance work. It also makes fixtures much beyond
   64 copies impractical to build today.

## Why inward steps cost what they do

Investigated 2026-11-23 on the same Release build, with probes run outside
the test suite.

### The path

The evaluator (`gyldan/core/graph.h`) turns each inward step and each `Scan`
into one `handle.find(concept, condition)`. On native Shared this is
`make_query_cursor` in `gyldan-engine/include/gyldan/engine/query.h`, the
engine's first-build query path. Engine indexes are deferred for alpha
(ENG-62 and ENG-63, "Later"; engine DESIGN.md, "First-build queries scan
candidates"). `gyldan-query` already has the index planner (QRY-20 to
QRY-25), but no provider uses it. Each `find` does the following:

1. Validates the condition against the schema.
2. Captures the complete schema descriptor graph for the result. That means
   the concept and every concept reachable through reference targets, each
   with its name, parents and property definitions.
3. Lists the concept's instances. To find derived concepts, the listing walks
   every visible concept, and de-duplicates by searching a vector (quadratic
   in the result size).
4. For each candidate, reads its concept and the condition's property, and
   compares the value with each target in turn.

The evaluator uses only the identities. The descriptor graph is discarded.

### What each part costs

| Probe | Result |
| --- | --- |
| `find` with 1 target on a concept of 100 / 400 / 1,600 / 6,400 instances | 13 / 49 / 219 / 1,026 ms |
| The same with 64 targets instead of 1 | 9 to 14% more |
| `find` on a fixed 100-instance concept while 0 / 1,600 / 6,400 other records are added | 14 / 17 / 20 ms |
| `Scan` with no references to follow: Project (2 instances), Agent (4) | 5.4 ms, 5.9 ms |
| `Scan` TaskComponent (4 instances; references to Task and Component) | 12.4 ms |
| `Scan` Finding (2 instances; a long reference chain) | 21.3 ms |
| Manager lens at 1 copy: as written / every rule at REF detail | 427 ms / 407 ms |
| One record at FULL / SUMMARY / REF detail | 3.4 / 0.4 / ~0 ms |
| One property read from Python | 0.7 to 1.0 ms |

So `find` has two costs:

- **A fixed cost per call of 5 to 21 ms.** It follows the size of the schema
  reachable from the concept, which points to the descriptor graph and the
  concept walk. At small scale this dominates. The manager lens spends 407 of
  its 427 ms selecting records and about 20 ms projecting them.
- **About 140 µs per candidate.** That is several storage lookups each. The
  cost follows the concept's size, and the rest of the database adds a
  little.

### Fix options

1. **An identity-only find for the evaluator.** Add a handle-seam call that
   returns matching identities without capturing descriptors. Core would
   provide a default through `find`, and engine would implement it directly.
   It could also resolve derived concepts once per evaluation. This removes
   most of the fixed cost, so lenses at today's sizes should get several
   times faster. It stays within Core and engine, with no stored-format
   change.
2. **A reference index (ENG-62).** This removes the per-candidate scan, so an
   inward step costs what it returns. Engine and query own it, it changes the
   stored format, and the engine design defers query indexes past alpha. It
   needs a decision.
3. **The per-lookup cost.** About 140 µs per candidate and up to a
   millisecond per call from Python. This is read-path work, like the
   commit-path work in `gyldan-wz`.

## After the identity-only find

Implemented 2026-11-23. `HandleProvider` gains `instance_ids(concept)` and
`find_ids(concept, condition)`, which return the identities `instances_of`
and `find` return, in the same order. The defaults read those cursors.
Engine answers them with `matching_instances` (`query.h`), which validates
the condition, lists the instances and filters them. It builds no
descriptor graph and doesn't read each candidate's concept. `graph.h` uses
them for scans, inward steps and condition predicates. The C++ graph case
`IdentityQueriesMatchTheCursors` requires them to match the cursors,
including derived concepts, pending creations and refused conditions. It
passes on Memory and native Shared.

The same probes and scale run, on Release:

| | Before | After |
| --- | ---: | ---: |
| `Scan` Project (2; no references) | 5.4 ms | 6.9 ms |
| `Scan` TaskComponent (4; references) | 12.4 ms | 7.8 ms |
| `Scan` Finding (2; a long reference chain) | 21.3 ms | 8.5 ms |
| One inward step | 13.7 ms | 10.0 ms |
| Manager lens at 1 copy / every rule at REF | 427 / 407 ms | 331 / 285 ms |
| Evaluate at 1 copy: director, manager, reviewer | 143, 438, 566 ms | 106, 308, 246 ms |
| Evaluate at 64 copies: director, manager, reviewer | 4.8, 2.4, 1.6 s | 3.3, 1.6, 0.8 s |
| Advance at 64 copies: new project (director), focus move (manager) | 4.2 s, 732 ms | 2.7 s, 491 ms |
| Full delta at 64 copies: director, manager, reviewer | 9.5, 4.6, 3.1 s | 6.7, 3.1, 1.6 s |

The cost that depended on the reachable schema is gone: Finding and Project
now cost about the same. Two things remain:

- **A fixed cost of about 7 to 9 ms per `find`, whatever the concept.** The
  likely cause, not yet measured, is the listing itself. To include derived
  concepts, `instances_of` (`model_view.h`) lists every concept and checks
  each against the queried one on every call.
- **The per-candidate scan.**

The single-record commits in this run took 35 to 56 ms at 1 copy, against 23
to 35 ms before. Absolute times vary between runs, so compare within one run.

After that, the lane took in `gyldan-bplus-tree` `26985a9` (directory values
remembered across a transaction's mutations). The same probe then gave:

- building the 80-record fixture: 1.37 s;
- each `Scan`: 4.1 to 5.1 ms, and one inward step: 5.7 ms;
- the manager lens: 205 ms, or 185 ms at REF.

The 29 native lens cases ran in 17.7 s, against about 25 s before. These are
single runs, so treat them as indicative. The fixed cost per `find` is still
there, now at about 4 to 5 ms.

## After remembering derived concepts

Implemented 2026-11-23.

**Cause confirmed.** A probe added concepts to the 80-record fixture and timed
a REF `Scan`. Its cost followed the number of concepts, about 0.15 ms per
concept on every `find`:

| Concepts | `Scan` Project | `Scan` Issue |
| ---: | ---: | ---: |
| 23 | 4.0 ms | 5.0 ms |
| 63 | 10.0 ms | 10.9 ms |
| 223 | 36.3 ms | 37.2 ms |

Each listing ran a full ancestry walk for every visible concept, to find the
ones derived from the queried concept.

**The change.**

- `ConceptDescendants` (`model_view.h`) holds the strict descendants of every
  visible concept, each list in `visible_concepts()` order. It builds them on
  first use, with one ancestry walk per concept. A `ModelView` that carries one
  lists derived instances from it.
- The engine `Handle` keeps one cache, keyed by the committed version and the
  pending delta. Committed layers don't change for a given version. A pending
  delta is immutable, and the cache holds it, so its address can't be reused.
- `instances_of`, `find`, `instance_ids` and `find_ids` read through the cache.
- A captured read handle shares its source's cache. The key is checked on
  every listing, so a capture and its source can sit at different states
  safely.
- `exact_instances` now removes duplicates with a set instead of a linear
  search.

The new C++ graph case `ListingsFollowSchemaChanges` checks that listings
follow concepts created in a pending transaction, a rollback and a commit, at
two levels of inheritance. It also checks that a captured read keeps its own
view.

**Results**, from the same probes and scale run on Release:

| | Before | After |
| --- | ---: | ---: |
| `Scan` Project, 23 / 63 / 223 concepts | 4.0 / 10.0 / 36.3 ms | 1.1 / 2.3 / 7.4 ms |
| `Scan` TaskComponent / Finding / Issue | 4.6 / 5.1 / 5.0 ms | 1.7 / 2.1 / 2.1 ms |
| One inward step | 5.7 ms | 2.8 ms |
| Manager lens at 1 copy / every rule at REF | 205 / 185 ms | 92 / 77 ms |
| Evaluate at 1 copy: director, manager, reviewer | 106, 308, 246 ms | 31, 92, 75 ms |
| Evaluate at 16 copies: director, manager, reviewer | 741, 1,615, 1,452 ms (first run) | 369, 437, 226 ms |
| Evaluate at 64 copies: director, manager, reviewer | 3.3, 1.6, 0.8 s | 3.3, 1.6, 0.8 s |
| Advance at 64 copies: new project (director), focus move (manager) | 2.7 s, 491 ms | 2.6 s, 501 ms |
| Native lens cases (29) | 17.7 s | 16.1 s |
| Fixture build at 64 copies | 1,126 s (first run) | 920 s |

The "before" values for the probes and the native lens cases are from
`gyldan-bplus-tree` `26985a9`. The 1- and 64-copy evaluate and advance values
are from the identity-only find run. The 16-copy values are from the first
scale run, because no 16-copy run was recorded in between.

**What this says.**

- At fixture scale, the fixed cost per `find` is gone, and lenses are three to
  four times faster. The `Scan` cost still rises slightly with the number of
  concepts, by about 30 µs per concept. That is not investigated.
- At 64 copies, nothing changed. There, the cost is the per-candidate scan:
  about 140 µs per candidate, on every inward step and every `Exists`.
  Removing it needs the reference index (ENG-62) or a cheaper storage lookup.

## Revisions

The lens lane's members were brought up to the `gyldan-wz` commit-path
work before measuring:

| Member | Change |
| --- | --- |
| gyldan-base | fast-forward to `53c9dce` |
| gyldan-generations | fast-forward to `913d38b` |
| gyldan-bplus-tree | fast-forward to `38ed62b` (includes `19fd56c`); later to `26985a9`, after the scale runs |
| gyldan-object-table | fast-forward to `6da4554` |
| gyldan-mapped | fast-forward to `ae3bbfe` |
| gyldan-radix-map | fast-forward to `20e5c2f` |
| gyldan-engine | merged `a305cf3` |
| gyldan-shared | merged `6c513ed` |

With these, the 29 native lens cases pass in 27 s on Release.
