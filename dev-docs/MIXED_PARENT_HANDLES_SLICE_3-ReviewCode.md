# Slice 3 — Code review

**NO-GO.** Three P2 findings remain. Target: `main`, GyldanDB alpha; no backport target assigned.

## Reviewed object and scope

Read-only inspection against these exact candidate/base revisions:

| Repository | Candidate | Base |
|---|---|---|
| Workspace | `aed260f7fda46170a9b48dc10398e7d1e650afe2` | `bb5952d` |
| Catalog | `ab67190a647ac982dc4aa973a2f81451e2c06372` | `006c256` |
| Engine | `f2f60e7b2d541867492fb74302d739a1e4619de9` | `53901d6` |
| Memory | `6c82b116c880b643f92472436249176a9ad2c72c` | `13085fc` |

Start and end tuples matched; `gwz status` reported clean at both boundaries. No writes, builds, tests, or landing operations were performed. No peer reports were read.

## Problem, necessity, and authorized scope

The accepted mixed-parent design and implementation plan require native captured-graph semantics, winner/history parity, ordered Catalog ancestry, structural publication/birth checks, and Memory qualification. Those changes belong to the reviewed components. The multiple-parent birth acyclicity requirement is explicit and includes all-COW composition.

The findings below concern guarantees Engine itself owns. They require no independent downstream verification or additional infrastructure. The deferred first-attachment race, Shared durability qualification, conversion, and activation remain outside this verdict.

## P2-1 — History bypasses branch-local recorded anchors

**Locations:** Engine `capture/temporal.h:44–59,75–89`; `database_history.h:279–294`; `history.h:278–286`.

`temporal_ranks()` chooses precedence from the final capture’s first admitting occurrence, without checking whether that occurrence can advance under its branch’s current Begin/creation anchor. `prefix()` then advances every occurrence using one handle-wide bound. Receiver-bound traversal bypasses the former anchor-based selection path.

**Concrete counterexample:**

1. `R` contains a record with `x=0`.
2. Create `Q` as COW of `R`.
3. Create `B` with `[R overlay, Q overlay]`, before `Q` has local commits.
4. `Q@1` writes `x=1`.
5. `B@1` writes unrelated `z`, capturing `Q@1` and the old `R`.
6. `R` commits `x=2`.
7. Create `D` with `[B overlay, R overlay]`; inspect effective `x` history.

Under the required branch-local anchors, `B@1`’s inherited frontier must reach `Q@1` before advancing its `R` occurrence beyond the recorded old revision. The later direct `D→R` occurrence cannot give that event the earlier `B→R` precedence. Expected history includes `Q@1: x=1`, then the later `R: x=2`.

Current ranking gives the newer `R` event its final `D→B→R` precedence, ahead of `Q@1`. The global prefix exposes it through `B` immediately. Consequently `Q@1` is masked and omitted from effective history.

**Invariant:** design “Native effective item history”: advance under recorded branch-local anchors, choose the earliest path that *can advance*, and reuse consumed events at later frontiers.

**Impact:** incorrect effective history and reconstructed snapshots despite correct endpoint reads.

**Required correction/regression:** retain occurrence frontiers and branch-local anchors while sharing source consumption. Add this sequence to native/Reference parity coverage and verify source order, snapshot values, retained snapshots, and forward/backward navigation.

## P2-2 — Change metadata rejects valid later occurrences

**Location:** Engine `database.h:3779–3787`.

`change_metadata()` selects the first layer matching the source UUID, then checks the requested change against that occurrence alone.

**Counterexample:** `D` captures `[C COW→R@old, R overlay@new]`. A newer `R` publication modifies or creates visible data. `D` legitimately admits that publication, but:

- `D.changed_properties({R,new})`
- `D.created_instances({R,new})`

throw `unknown_change`, because the first `R` occurrence is the frozen older one.

**Invariant:** one captured graph can admit several source revisions; qualified change metadata must accept a change admitted by the captured receiver.

**Impact:** native history/change consumers cannot inspect valid source publications.

**Required correction/regression:** accept any occurrence admitting the requested source change, equivalently the maximum admitted bound for this metadata lookup. Test both metadata methods with frozen-first/live-second links, and retain rejection above every admitted bound.

## P2-3 — Birth conflict diagnostics omit both representations

**Locations:** Engine `structural_audit.h:9–16,28–33`; birth refusal at `database.h:4130–4132`.

`StructuralConflict` retains definition identities but no binding representations. `StructuralConflictError` consequently formats only the path, concept/property, and definition UUIDs.

**Counterexample:** sibling branches define incompatible text/numeric `Instrument.sample`; create a child with both links live. Birth refusal cannot report the two types/shapes, although ordinary publication diagnostics now use `describe_fallback_binding()`.

**Invariant:** design “Structural live binding compatibility” explicitly requires child creation’s `migration_conflict` to include both definition identities **and representations**, alongside receiver, ancestor, path, and property.

**Impact:** required conflict diagnosis remains incomplete on the new birth path.

**Required correction/regression:** preserve and format both binding descriptions when constructing the birth finding. Test differing type/shape or reference target, checking both descriptions and identities while confirming unchanged journal, registry, factory allocation count, and ordinal.

## Additional requested checks

**Winner and captured ancestry:** inspected `last_write`, tombstone metadata, causal frontier composition, exact checkpoint resolution, frozen-edge equality, ordered link validation, and projection. No additional concrete defect established.

**Catalog ordering:** comparisons preserve semantic order; duplicate membership checks remain; multiple parents are admitted. No blocking finding.

**Multiple-parent birth acyclicity:** correctly guarded by `parents.size() > 1` at `database.h:4121`. It runs before child `make_storage()` at 4135, journal creation at 4139, and registry insertion. The regression at `tests/database_test.cpp:1578` covers all four mode combinations, including all-COW, allocation/journal/registry preservation, single-parent control, and replay.

**Qualification boundary:** Catalog 56/56, Memory 92/92, and bounded-traversal results were owner-supplied evidence, not independently rerun. Latest Engine build completion was pending in the review brief.

No P0, P1, or P3 findings identified.