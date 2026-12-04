# Aggregate State review

**Source verdict: NO-GO — one open P2.**

Target: `main`, GyldanDB alpha; no backport assigned.

# P2-1 — Transaction schema keys still use first-layer presence

Location: `gyldan-engine/include/gyldan/engine/transaction.h:136–147`.

`committed_slot()` now uses the causal winner, but `committed_keys()` still accepts the first physical value or tombstone for each key. Consequently, schema enumeration and schema value lookup can disagree.

Concrete sequence:

1. Root `R` defines concept `C` with optional property binding `C.properties["x"]`.
2. Create COW child `B`; in `B`, remove that binding.
3. Create `D` with ordered COW links to `R` first and `B` second. `B`’s later tombstone wins, so `D` correctly has no `x` binding.
4. In `D`, start a transaction and rename `C`.

The rename calls `validate_candidate()` (`transaction.h:636`) and `validate_schema()` (`:469–473`). `committed_keys()` incorrectly lists `x` from `R`; `SchemaReader::raw_slot()` correctly returns `B`’s winning tombstone. `schema::detail::own_refs()` consequently raises `Damaged(missing, "properties entry")` at `schema.h:160`.

This rejects a valid ordinary schema edit and diagnoses a coherent mixed-parent view as damaged. The inverse case—an earlier tombstone followed by a causally newer binding—omits a valid schema binding during transaction validation.

**Required correction:** Derive committed key membership through the same winner resolution as `ModelView::keys()`, retaining the existing pending-delta and cache behavior.

**Closure:** Add focused regressions for both presence directions. Verify ordinary schema edits and subsequent writes against the effective binding, including Shared reopen/journal rebuild. The counterexample above must cease producing a damage error. This is a localized incomplete winner-rule conversion; no architectural redesign is asserted.

This sequence has no concurrent attachment and does not reopen the deferred first-attachment race.

# Other state boundaries

Shared headers and Shared-Py native sources are byte-identical to the preliminary reviewed tree. Inspection continues to support owner-journal adoption authority, ordered birth leases, complete captured-source dependency preflight, legacy-marker ordering semantics, recognized-old refusal before writable setup, and staged conversion publication.

The latest Engine history consumes persisted checkpoint captures and frontiers preserved by Shared replay. I found no additional blocking cross-slice recovery or retention defect.

# Object and verification

All requested SHAs matched at both boundaries:

| Repository | HEAD |
|---|---|
| Root | `471ed74e2f20c3251eb7afe7f98d06f7f23653ed` |
| Core | `be1e443aeb0976e9dc81189f69e7a68d4a15d7eb` |
| Engine | `2f4e0615bb8df87fcc9ffe49d80fb8506665fa9c` |
| Memory | `315c93a2c167ecdf143db279f8448a3131e6d21b` |
| Shared | `0c3e6da179520f40da69cb5ab7f116ef4810cefc` |
| Shared Py | `971b47c022e56bbd8777a0de5674968f1858d2c0` |
| Docs | `d6e81e6e05dc5771ea73f861533065dc973b03a9` |

GWZ porcelain was empty at both boundaries. No tests, builds, writes or landing operations were performed. No peer report was read.

The finding is established by the source call path; it was not executed under the read-only review instruction. Reported qualification results remain lane-owner evidence, with Windows/Shared-native and Pi runs pending at dispatch.