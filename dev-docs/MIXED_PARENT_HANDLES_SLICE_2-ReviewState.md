# Mixed parent handles Slice 2 — State-axis review

**Verdict: NO-GO.** P0: 0. P1: 0. P2: 5. P3: 1. The reference provider can publish a child whose effective schema already contains a cycle. A retained historical entry also allows a caller to read beyond that entry’s reconstructed cutoff.

## Evidence base

Reviewed on 5 December 2026. `gwz status` reported a clean `codex/mixed-parent-handles` at the start and end. `git rev-parse HEAD` confirmed the following tuple at both checks.

| Repository | Diff base | Reviewed HEAD |
|---|---|---|
| Workspace | `8568301` | `19e2b4ec5a501ad07aa40a815a36c79478f37460` |
| Core | `d1810ce` | `9ebc52ccb21d96a978cd6a85cb7f8f44b9155c7a` |
| Core Py | `81f1cf0` | `310e15fcadc19fef33fd291789fbbd8a2ef5ee41` |
| Test Py | `1726579` | `e1e6712b2c72313e3013ea65f4ac1a8406e4f0f0` |
| Python | `1ecd1d8` | `3fd9eaeb27db90626f22e6c6e12f321c808bd492` |

This was an independent, peer-blind, read-only inspection. Evidence came from member-local searches, Git diffs, the accepted design and implementation plan, the Core fixtures, and the call paths cited below. I ran no tests or builds. The lane owner reported 224 Core Py and facade passes and an exact Reference run with 350 passes, one skip, and the failure identified in P2-3. The other counterexamples below are source traces.

## Problem, requirement provenance, and scope

The operator accepted the design and implementation plan and authorized integrated implementation. Slice 2 replaces the flat version model with exact captured ancestry, supplies the logical record contract and establishes an independent reference for winner selection, history and mixed-parent operations. Repeated occurrences can have different cutoffs or ancestry even when they refer to the same local publication.

The target is the integration branch `codex/mixed-parent-handles`, ultimately targeting `main`, GyldanDB alpha, release slot unassigned. The accepted landing sequence places Slices 2–5 on one branch. Native runtime integration, cross-process fencing, normal-open activation and the tested journal conversion belong to later gates. The separately recorded first-attachment race is explicitly operator-deferred. None of the findings requires moving that race or those later deliverables into Slice 2.

## Findings

### P2-1 — An all-COW birth can publish a cyclic effective concept schema

**Location.** Test Py `_migration_schema.py:427–434` and `storage.py:1064–1075`. `_check_birth_bindings` returns immediately when the child has no live ancestors. The creation path then installs the registry entry and owner child without validating the composed concept topology. Core requires transitive concept inheritance to be acyclic and defines the ancestry through the reading handle in CORE-80, CORE-82 and CORE-84. A public schema read through the new child demonstrates the failure directly.

**Reproduction.** Create sibling handles `P` and `Q` over a root containing distinct concepts `X` and `Y`. Commit `X extends Y` on `P`, and `Y extends X` on `Q`. Each parent is individually valid. Create a child with `P:COW, Q:COW`. The two `extends` writes occupy distinct keyed slots, so both are visible. Creation publishes the child. Reading its schema reaches `schema.py:203–213` and raises `concept_cycle`.

**Correction and closure.** Validate the effective schema composed by a multi-parent birth before installing the child. The existing topology check in `schema.py:217–247` provides a local implementation route. A regression should assert atomic refusal, unchanged owner iteration and parent versions, and successful creation for a neighboring acyclic all-COW pair. This check concerns the child’s present schema. It requires no writer reservation on frozen ancestors.

### P2-2 — A pre-birth effective-history entry can open data newer than its own snapshot

**Location.** Test Py `history.py:58–69`, `storage.py:838–843` and `storage.py:776–789`. Effective history reconstructs inherited prefixes before the receiver existed. It exposes each prefix through a general `_Handle`. Integer `at()` checks only the receiver’s local number and then opens the publication’s recorded ancestry. The design at lines 645–651 and Core `dev-docs/HISTORY_API.md`, “Owned entries and readable state,” specifically require pre-birth history to expose retained reads without a reopenable historical child handle.

**Reproduction.** Commit `x=1`, then `x=2` on root `R`. Create a COW child `C` after the second write. In `C.property_history(x)`, move to the first write. Reading `entry.state` gives `1`. The reconstructed child’s local change is zero, so `entry.state.at(0)` succeeds and returns the actual birth pin, where reading `x` gives `2`. This needs no later commit or concurrency.

**Correction and closure.** Expose a retained receiver-bound history read surface or otherwise prevent reconstructed effective-history states from reopening or navigating outside their frontier. Test the two-write sequence, holding the older entry while moving the cursor and opening the real child separately. The entry must continue to read `1` and must provide no route through its historical coordinates to the later state. Ordinary `C.at(0)` must still restore `2`.

### P2-3 — The conformance suite and Reference specify incompatible reasons for the same composed cycle

**Location.** Core Py `conformance/layer_cases.py:126–150`, Test Py `tests/test_layers.py:125–145`, `_migration_schema.py:356–367` and `_migration_publication.py:708–711`.

**Reproduction and impact.** An overlay child contributes `Left extends Right`. A parent commit would add `Right extends Left`. The Core Py fixture expects `migration_conflict`. The Reference’s prospective topology walk raises `concept_cycle` and preserves that reason. The Reference-specific secondary-parent case explicitly expects `concept_cycle` for the same kind of cycle. The exact run reported by the lane owner failed on this disagreement. The proposed change is refused, so the observed failure is diagnostic parity.

**Correction and closure.** Align both topologies and both fixtures on the reason for a cyclic concept graph. `concept_cycle` is the existing Reference reason for that condition. The design separately assigns `migration_conflict` to incompatible live property bindings. Preserve the state-preservation assertions and run both cycle cases plus a competing-binding case that still asserts `migration_conflict`. The full Reference suite must pass at the corrected tuple.

### P2-4 — The birth-conflict diagnostic omits both binding representations

**Location.** Test Py `_migration_schema.py:435–444`. The accepted design at lines 527–530 and 540–544 requires a birth conflict to identify the prospective receiver, live path, concept/slot, both definition identities **and representations**. The birth path formats the two UUIDs alone. Ordinary publication already formats representations in `_migration_publication.py:546–556`.

**Reproduction and impact.** Give sibling overlays independent definitions of `Instrument.sample`, one string and one number. Attempt a child with live links to both. Its refusal includes the path and UUIDs. It omits the types that explain the conflict. A caller cannot inspect the refused prospective child afterwards.

**Correction and closure.** Reuse the binding-description formatting in the birth diagnostic. Extend the existing `test_secondary_live_binding_is_checked_at_publication_and_birth` to assert both IDs, both types, the affected concept/property and path, and unchanged owner iteration.

### P2-5 — Shared’s normative ancestry requirements still prohibit the topology Slice 2 specifies

**Location.** The accepted implementation plan names Shared requirements in the Slice 2 row at line 587 and expressly assigns SHR-64 and SHR-101 in its capability map. Shared `dev-docs/REQUIREMENTS.md:524–530`, `:551–553`, `:1049–1055` and `:1176–1178` still describe a one-parent first build or leave ownership ambiguous. The updated workspace `DEPENDENCY_CONTRACTS.md` points readers to those requirements.

**Reproduction and impact.** Apply the normative texts to a child with two ordered parents. The updated workspace contract requires the header to carry both UUIDs and only the owner to enumerate the child. SHR-101 and its qualification still prescribe a child with one parent and classify multiple parents as deferred. These instructions give the author of the later native gate inconsistent acceptance criteria.

**Correction and closure.** Update the named Shared requirements and qualification cases for ordered direct parents, immutable per-link modes, owner-only creation/listing, and order agreement. Mark runtime delivery at its assigned gate. Verify the Shared and workspace requirements give the same result for an owner, secondary parent, reordered header and omitted secondary registry entry. This is a contract amendment already assigned to Slice 2.

### P3-1 — Core’s record-encoding guide describes the superseded chain as the current codec

**Location.** Core `dev-docs/RECORD_ENCODING.md:69–75`. The guide describes versions as unrepeated chains, requires exactly one parent and states that the decoder refuses multi-parent input. Core `record_codec.h:527–541` accepts multiple ordered links, and the golden capture fixtures include a shared root at two cutoffs.

**Correction and closure.** Describe the records-4 payload grammar and identify any retained records-3 description by version. Read the revised paragraph against the `mixed-root-two-cutoffs` vector and the `Child.links` validation. Both must be explainable from the guide without implying that normal runtime activation has shipped.

## Invariant analysis

- **Canonical graph and exact open.** Both value implementations check backward indices, link modes, distinct direct parents, unique subviews, reachability and DFS postorder. The Reference open additionally checks real units and local publications, ordered topology, exact COW birth pins and per-occurrence overlay floors. Equal local changes with different captured ancestry retain separate nodes. These checks support the distinction between structural decoding and validation against database history.
- **Winner, tombstone and merge evidence.** Reference `state.py` takes the receiver-local write first, retains the latest actual writing event per inherited source, discards causally dominated candidates, then resolves surviving ties by traversal precedence. Tombstones enter the same comparison. `_observes` traverses recorded bases, prior local publications and a committed merge’s source. `merge.py` records the captured source on the destination candidate. The semantic fixture covers both parent orders, an equal-value rewrite, three inherited candidates and a selected merge supplying evidence for an unselected slot.
- **Repeated diamonds.** The 30-pair Reference fixture checks 62 resulting subviews and 120 direct links. `_capture` memoizes live units and retains frozen subviews. These assertions establish compact output. They do not measure all intermediate work. The accepted implementation plan assigns native bounded-traversal counters to Slice 3.
- **Pending, abort and fixed views.** A transaction pins `_Transaction.base`. `snapshot(committed=False)` retains the immutable transaction value, and `snapshot(committed=True)` retains its committed base. `_finish` updates the envelope only when given a publication. Rollback can therefore release the writer without publishing pending edits. The effective-history escape in P2-2 uses a different path.
- **Alpha wire compatibility.** No release or ordinary open of the new record shape is authorized at this checkpoint. Recognized-old refusal, separate conversion, preservation of legacy merge evidence, conversion of embedded migration views and recovery qualification remain gates for the atomic landing. Their absence here supplies no additional finding.

## Next action

Remediate P2-1 through P2-5 on the integration branch, correct P3-1 alongside the contract amendments, and return the settled tuple for re-verdict. Keep the first-attachment race on its separately authorized deferral.