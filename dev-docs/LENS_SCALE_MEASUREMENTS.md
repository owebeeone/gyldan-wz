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
   milliseconds and grow with the database. Making inward steps follow the
   targets, not the concept's instances, would help a full evaluation and
   any node that re-runs. That is likely worth more than the partial re-walk
   for anchored lenses, and it should be investigated first.
4. **Creating many records in one transaction is superlinear.** This belongs
   to the commit-path performance work. It also makes fixtures much beyond
   64 copies impractical to build today.

## Revisions

The lens lane's members were brought up to the `gyldan-wz` commit-path
work before measuring:

| Member | Change |
| --- | --- |
| gyldan-base | fast-forward to `53c9dce` |
| gyldan-generations | fast-forward to `913d38b` |
| gyldan-bplus-tree | fast-forward to `38ed62b` (includes `19fd56c`) |
| gyldan-object-table | fast-forward to `6da4554` |
| gyldan-mapped | fast-forward to `ae3bbfe` |
| gyldan-radix-map | fast-forward to `20e5c2f` |
| gyldan-engine | merged `a305cf3` |
| gyldan-shared | merged `6c513ed` |

With these, the 29 native lens cases pass in 27 s on Release.
