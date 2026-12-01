# Append-only transaction restore

Target branch `main`, GyldanDB alpha. This design specifies the first implementation.

## Contract

Restore copies the exact local model of a retained earlier numbered transaction
on one handle into a fresh numbered commit on that handle. The new numbered
checkpoint records the source's canonical historical ancestor coordinates.
Restoring transaction 3 while transaction 5 is head creates transaction 6.
Transactions 4 and 5 remain readable and physically navigable. Subsequent
writes start from 6. An accepted restore creates a numbered event even when
the local rows already match.

A historical open of 6 uses the ancestors recorded at 3. A live overlay at
6 follows its current parents, including subsequent parent writes. A live
copy-on-write (COW) handle keeps its birth pins, and previously fixed views
and COW descendants keep their captured views. Live overlay descendants see
the restored layer through normal inheritance. Child adoption, child ordinals
and child visibility continue under the existing registry rules. The restore
publishes only to the receiver. [Live and historical capture](../gyldan-engine/include/gyldan/engine/database.h#L227-L273), [child enumeration](../gyldan-engine/include/gyldan/engine/database.h#L2697-L2725), [child registry](../gyldan-engine/include/gyldan/engine/unit_metadata.h#L100-L139).

## Core and Shared API

- `restore(source_change, expected_head) -> RestoreResult` takes two receiver
  change numbers. The result fields are `change` (the new `LayerChange`) and
  `attempt_uuid`. The receiver must be idle, writable and live.
- Compare `expected_head` with the current numbered head under writer authority
  after resolving any outstanding publication. A mismatch raises the proposed
  `stale_expected_head` state fault. With a matching head, the before-first
  sentinel and an equal or newer source raise the proposed
  `invalid_restore_source` value fault. A missing or pruned earlier source raises
  `unknown_change`.
- `restore_info(change) -> optional<RestoreInfo>` inspects a retained numbered
  checkpoint within the receiver's readable frontier. A restore gives
  `source_version` (the full canonical historical `Version`),
  `logical_predecessor` (an optional `LayerChange`) and `attempt_uuid`. An
  ordinary commit has no restore info. The before-first sentinel and any
  coordinate that is missing, pruned or beyond the frontier raise
  `unknown_change`.

Expose matching typed APIs through Core, Core Python and the Shared native and
Python providers. Export `RestoreResult`, `RestoreInfo` and
`TransactionNavigation` from `gyldan_core`. Python uses an integer for each
receiver change number and `None` for an optional result with no value. Shared's
existing `last_commit` continues to describe the explicit transaction commit
API. Restore uses its own result. Use the receiver UUID and attempt UUID with
`transaction_outcome` when publication is uncertain. Repair and recheck
prevent the same expected head from appending twice. If both the reply and
attempt UUID are lost, inspect `restore_info(expected_head.next())` when that
checkpoint is readable. The marker and source establish what happened at that
number and leave caller attribution unresolved. [Core handle](../gyldan-core/include/gyldan/core/handle.h#L125-L135), [Core faults and outcomes](../gyldan-core/include/gyldan/core/errors.h), [Python provider interface](../gyldan-core-py/src/gyldan_core/interfaces.py#L263-L330), [Shared Python dispatch](../gyldan-shared-py/native/core_provider.h#L1332-L1345).

### Public refusals

The following reasons are explicit API values. Reference and both Shared Python
dispatch paths translate them before forwarding through `ObjectHandle`. Use a
fault-based mapping for this surface so changes in diagnostic prose cannot
change Python `.reason`.

| Condition | Core C++ fault | Python class and `reason` |
| --- | --- | --- |
| A Python receiver number is a non-integer, a boolean, negative or outside the Core range | Argument conversion to `ChangeNumber` fails | `NotAcceptable("invalid_change_number")` |
| Unknown backward mode | `ValueFault::invalid_transaction_navigation_mode` | `NotAcceptable("invalid_transaction_navigation_mode")` |
| Session closed | Storage lifetime guard | `NotAllowed("storage_closed")` |
| Session inherited across fork | `StateFault::forked_session` | `NotAllowed("forked_session")` |
| Write from a migration callback | `StateFault::migration_transaction_control` | `NotAllowed("migration_transaction_control")` |
| Stale session or rebuilding backend | `StateFault::stale_after_io_failure` or `StateFault::rebuilding` | `NotAllowed("stale_after_io_failure")` or `NotAllowed("backend_rebuilding")` |
| Receiver is closed or fixed | `StateFault::closed_handle` or `StateFault::fixed_handle` | `NotAllowed("closed_handle")` or `NotAllowed("fixed_handle")` |
| Storage is read-only | `StateFault::read_only` | `NotAllowed("read_only")` |
| Receiving endpoint has an active transaction | `StateFault::transaction_open` | `NotAllowed("transaction_already_open")` |
| Receiver or required ancestor writer is held by another operation | `WriterBusy` | `WriterBusy("writer_busy")` |
| Expected numbered head differs after repair | `StateFault::stale_expected_head` | `NotAllowed("stale_expected_head")` |
| Source is zero or no earlier than the fenced head | `ValueFault::invalid_restore_source` | `NotAcceptable("invalid_restore_source")` |
| Earlier source is missing or pruned, or inspection or navigation coordinate is unavailable | `KeyFault::unknown_change` | `NotThere("unknown_change")` |
| A fresh number cannot be allocated | `StateFault::number_exhausted` | `NotAllowed("model_number_exhausted")` |
| Reference receiver has a branching ancestor graph | Reference-only scope fault | `NotAcceptable("restore_topology_unsupported")` |
| Reserved migration controls differ or actual migration state is visible | `ValueFault::restore_migration_state` | `NotAcceptable("restore_migration_state")` |
| Local definitions or effective schemas differ | `StateFault::schema_changed` | `SchemaChanged("schema_changed")` |
| A prospective reference target is absent or invalid | `ValueFault::wrong_reference_target` | `NotAcceptable("wrong_reference_target")` |
| Other prospective restored data fails normal model validation | `ValueFault::restore_validation_failed` | `NotAcceptable("restore_validation_failed")` |
| Item history for an instance never visible in the selected retained history, or dereference of an invisible instance | `KeyFault::unknown_instance` | `NotThere("unknown_instance")` |
| Shared commit outcome is ambiguous | `CommitOutcomeUnknown` | `CommitOutcomeUnknown("outcome_unknown", handle_uuid, transaction_uuid)` |

For restore, check typed argument shape, session guards and callback guard,
then closed receiver, fixed receiver, read-only storage and local active
transaction in that order. Within the session guards check fork, closure,
staleness and rebuilding in that order where applicable. A blocked receiver
writer yields busy before inspecting the head. After receiver authority and
repair, check the expected head, source order, source availability, number
capacity and the reference-only topology limit in that order. Reserve and
recheck validation ancestors before model checks. Give the migration scope
gate precedence over schema comparison, then validate references and other
prospective data. Two-session fencing must produce the same refusal even if
the losing source would otherwise be invalid. Inspection and navigation apply
typed argument and readable-view checks, and allow fixed, active and read-only
readers within their bounds. A missing selected layer in Python history remains
`NotThere("layer")`. `last_change_number` with no selected events remains
`NotThere("change")`. These mappings cover the new operations and the affected
history and dereference paths. [Core Py exception types](../gyldan-core-py/src/gyldan_core/errors.py), [Shared translation](../gyldan-shared-py/native/module.cpp#L377-L461), [reference writer admission](../gyldan-test-py/src/gyldan_testing/storage.py#L516-L532).

## Provider parity

The same observable contract applies to these providers and Python surfaces.

- Native C++ Memory is `gyldan::memory::Database` in `gyldan-memory`. It
  assembles `engine::BasicDatabase<HeapUnitFactory>` and inherits the Engine
  restore path over heap storage. It also supports captured in-memory journal
  replay for conformance. [Memory assembly](../gyldan-memory/include/gyldan/memory/memory.h#L33-L74), [native heap conformance](../gyldan-memory/tests/conformance_test.cpp).
- Pure-Python Memory is `gyldan_testing.MemoryStorage` in `gyldan-test-py`.
  Implement restore directly in its `_Handle`, with its existing immutable
  publications and retained `_Envelope` history. Under the reference provider's
  existing writer and owner locks, resolve the old publication and capture the
  validation ancestry. Take the source's exact local membership, order and slot
  state, preserving the distinction between a missing local row and a deletion
  marker. Create a fresh numbered publication with the source's historical
  ancestry, local restore delta and restore metadata. Append it to the current
  envelope, preserving older publications, the owner and unit control state,
  used IDs, child registry, writer reservations and attempt outcomes. Publish
  the new envelope and outcome atomically after validation. Any per-key history
  representation must retain access to overwritten or absent states through
  physical checkpoint traversal. [Reference restore and history seams](../gyldan-test-py/src/gyldan_testing/storage.py#L584-L841), [reference immutable state](../gyldan-test-py/src/gyldan_testing/state.py#L18-L141).
- Shared Python is `gyldan_shared`'s `CoreHandle` over `NativeHandle` and the
  native C++ Shared Engine. Carry the same typed arguments, results, mode
  values and fault translation through the Core provider and scripting bridge.
  The production session returns `CoreHandle`. Its inherited
  `previous_change()` and `versions()` use the overridden `_call` and
  `core_call`, and keep physical iteration as the default. A raw exported
  `NativeHandle` uses `model_call` and needs separate bridge qualification.
  Native C++ Memory is qualified through its C++ API. The current Shared wheel
  binds the file-backed provider. [Shared session](../gyldan-shared-py/src/gyldan_shared/provider.py#L157-L168), [Shared facade dispatch](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L187-L207), [Shared scripting facade](../gyldan-shared-py/src/gyldan_shared/model.py#L1-L48), [scripting bridge](../gyldan-shared-py/native/model_bridge.h#L380-L399), [Shared packaging](../gyldan-shared-py/README.md#L178-L183).

Expose the typed operations through the high-level `gyldan.ObjectHandle`
facade by forwarding to its backing provider. Fixed views returned by the
facade retain the same ancestry and bounds. Ensure all public Python surfaces
agree on the new event and attempt, exception type and fault, live and
historical ancestry, physical and logical previous, physical next, retained
history and visible restore events. This includes empty-diff publication,
stale-head refusals and the alpha scope gates. Indexed providers honor the
restore barrier. The reference provider's direct reads and Python graph
advancement give the same observable results and refresh across restore even
without an Engine read index. [Object facade](../gyldan-python/src/gyldan/objects.py#L174-L206), [fixed view forwarding](../gyldan-python/src/gyldan/objects.py#L370-L390).

### Number origin

Use native numbering on all providers. Zero is a retained before-first
historical coordinate and never a numbered restore source. The fresh root
exposes bootstrap at 1 with stored built-in membership, creation order and
slot values. Its bootstrap creation and touch event lists are empty. A fresh
built-in slot is readable at 1 and has no selected property history event.
Restoring bootstrap as a later checkpoint contributes only the actual
restore transition, with no retroactive bootstrap events. Zero has empty
local state and empty event lists. The first ordinary root publication is 2.
Align the reference provider with a distinct immutable bootstrap at 1 and
the same empty bootstrap event lists. Both `at(0)` and an explicit valid zero `Version` open the
before-first state, while either form for root change 1 sees the bootstrap.
Ordinary root change 1 has no restore info. A stable-schema store update at 2
allows `restore(1, 2)` to create 3 with an empty logical predecessor. A fresh
child starts at 0 with empty local state and its captured parent ancestry.
Its first ordinary publication is 1. Restoring 0 is invalid, and restoring
retained 1 after child change 2 is eligible under the regular gates. Native
Memory and Shared already install root bootstrap at 1. [Native bootstrap](../gyldan-engine/include/gyldan/engine/database.h#L3231-L3279), [replayed bootstrap](../gyldan-engine/include/gyldan/engine/database.h#L4413-L4431), [Engine history requirement](../gyldan-engine/dev-docs/REQUIREMENTS.md#L739-L755), [reference bootstrap](../gyldan-test-py/src/gyldan_testing/storage.py#L138-L164), [reference child creation](../gyldan-test-py/src/gyldan_testing/storage.py#L928-L937).

### Reference-only parent graphs

The shared restore topology is root or a single-parent chain, including COW
pins. In the first alpha, direct restore on a reference receiver whose reachable
ancestor graph contains a unit with multiple direct parents raises
`restore_topology_unsupported`. Existing reference handle creation, reads,
other commits and graph traversal still use the ordered parent graph and its
current compatibility rules. A restore on a single-parent receiver remains
available with multi-parent descendants. In those descendants, live lookup
still merges current parents in existing precedence order. Historical and COW
captures keep their respective versions. Graph watch detection uses all
coordinates in the captured graph. The history rule below specifies how a
single-parent restoring branch participates in a multi-parent descendant view.
[Reference parent capture and projection](../gyldan-test-py/src/gyldan_testing/state.py#L110-L163), [reference multi-parent creation](../gyldan-test-py/src/gyldan_testing/storage.py#L888-L937), [Shared binding parent limit](../gyldan-shared-py/native/core_provider.h#L1259-L1271).

## Live admission and publication

1. Enter the receiver's existing write admission path, take current writer
   authority and resolve any unresolved journal/working publication. Open the
   private writer on the repaired latest physical root. Check the expected
   numbered head, resolve and pin the source's canonical checkpoint and its
   recorded ancestors, and capture the full live pre-restore version used for
   validation. Also pin the prior numbered checkpoint with its own recorded
   ancestry for history and the schema gate.
2. For an overlay, use the existing ordered authority reservation and
   capture/recheck pattern for mutable ancestors through publication. Respect
   the existing order and authority rules for the receiver and mutable
   ancestors. Recheck the receiver and live validation capture under those
   authorities. COW pins are immutable inputs. Ancestor authority stabilizes
   validation and makes no ancestor publication. The capture must also meet
   the persisted live ancestry lower bound described with replay.
3. Prepare the row diff, prospective validation, numbered history and outcome
   bookkeeping in the existing private publication path. Publish through the
   usual durable journal hook. Expose the numbered checkpoint only after its
   storage publication succeeds. Release private resources and authority on
   every path. Reference Memory publishes its immutable envelope and committed
   in-memory outcome atomically.

The Shared journal outcome and readable model checkpoint are independent.

| Boundary for an allocated attempt | `transaction_outcome` | Readable model and `restore_info` |
| --- | --- | --- |
| Hook refuses before durability | Not committed | Old head remains readable and the new checkpoint is unavailable |
| Hook durability is ambiguous | Unknown until outcome resolution | New checkpoint is unavailable pending repair |
| Hook durability is confirmed but storage install fails | `Committed(new_change)` | Old published head remains, and the new restore info requires repair |
| Durable storage publication is admitted for reading | `Committed(new_change)` | New checkpoint, marker and restored rows are readable together |

Unresolved publication triggers ordinary repair before the next writer fences
against `expected_head`. A confirmed but uninstalled restore is installed
exactly once. A confirmed journal receipt alone does not expose a working
checkpoint to `restore_info`. Pre-durability refusal leaves the model, numbered
head, registry and history unchanged.

The new checkpoint uses the source's recorded ancestor suffix. The writer and
fresh storage anchor follow the latest *physical* receiver publication, which
can be an unnumbered child adoption at the expected numbered head. The attempt
and journal prior come from the current attempt envelope. The live capture,
numbered historical predecessor, source checkpoint and physical publication
link therefore serve distinct roles. [Writer authority and installation](../gyldan-engine/include/gyldan/engine/database.h#L1074-L1148), [durable publication and failure](../gyldan-engine/include/gyldan/engine/database.h#L1278-L1388), [ordered capture recheck](../gyldan-engine/include/gyldan/engine/database.h#L3645-L3723), [Shared ordered authority](../gyldan-shared/include/gyldan/shared/native_factory.h#L468-L484), [physical anchor](../gyldan-engine/include/gyldan/engine/storage.h#L534-L568).

## Exact local row replacement

Compare the retained source with the receiver writer's base in the local index
namespaces `instance`, `slot`, `creation`, `concept_creation` and permitted
`store_slot`. Walk each namespace in key order. Copy changed keys and cell
payloads into owned bytes before changing a tree or advancing a cursor whose
borrowed storage may expire. On an equal key with equal bytes, do nothing. On a
source-only or changed row, put the source bytes. On a current-only row, erase
the row so normal inheritance can resume. This preserves tombstones, typed
nulls, values, reference identities and original creation order verbatim.
Reappearing instances retain their original UUID and creation number.

Keep the writer's current object table and allocator lineage, creation
high-water mark, intern maps and next intern ID, child registry and next child
ordinal, unit metadata, and journal and outcome bookkeeping. Update only
the metadata required for the new publication. Verify every intern ID used by
the source keys and payloads against the writer's corresponding forward and
reverse mappings before applying the diff. Inconsistency is a failure. Old
roots remain readable under normal retention. The operation scans both local
row sets and writes only the differing model rows, plus new publication
metadata. [Local index layout and creation rows](../gyldan-engine/include/gyldan/engine/model_layout.h#L145-L290), [slot encoding](../gyldan-engine/include/gyldan/engine/model_layout.h#L299-L357), [writer row operations](../gyldan-engine/include/gyldan/engine/storage.h#L445-L525).

An ordinary creation cannot claim a receiver-local UUID that a restore has
made invisible. In Engine, check generated ordinary model IDs against the
current receiver's committed UUID intern namespace before staging a new
identity, in addition to the existing allocation and visible-instance
checks. Treat a receiver-local interned UUID as consumed. Apply the same
ordinary creation invariant in replay against the pre-unit receiver root.
Preserving intern maps on restore makes the guard available after a durable
reopen or checkpoint load, even without the old membership row. Reference
uses its existing `owner.used` reservation across sessions. A restore
reinstates its saved identity and order directly through the row diff.
[Engine UUID draw](../gyldan-engine/include/gyldan/engine/database.h#L790-L799), [ordinary creation](../gyldan-engine/include/gyldan/engine/database.h#L2985-L2994), [prospective creation guard](../gyldan-engine/include/gyldan/engine/transaction.h#L522-L532), [reference UUID reservation](../gyldan-test-py/src/gyldan_testing/state.py#L75-L93).

### Alpha validation scope

Support ordinary data under stable schema and migration state. Compare local
schema definition rows and require equality. Compare the canonical effective
schema in the source historical view, the previous numbered historical view,
the captured pre-restore live view, and the prospective restored view over
the captured live parents. Canonical comparison covers identities, definition
content, inheritance, property constraints and validators. Compare against
the complete definitions and relevant slot encodings, including definition
ownership. The restored historical view has the source's rows and ancestor
suffix by construction.

Reject any delta to migration controls or receipts, including reserved
store-slot rows. Reject actual visible migration state in any of the checked
views, even when equal. This includes persisted migration heads, transitions,
schema snapshots, bindings, receipts and other control records. Installed
built-in vocabulary definitions alone are permitted. Changes to ordinary
store slots are allowed only where existing rules permit them.

Validate the prospective restored local data with the existing schema, slot,
removal, key, value and reference rules against the captured live parents.
Check all restored local references, including unchanged local rows that can
resolve differently in the prospective state. Validate remaining effective
data on affected local instances as required by those rules. Replay uses the
same deterministic validation and executes no converters. A reference held by
a live descendant to an instance that becomes invisible gives the usual
missing-instance result when dereferenced. Previously fixed views and COW
captures keep their pins.

Schema-changing restores and restores with visible migration state are
deferred. Supporting them requires a contract for schema publication against
live parents and for migration graph, binding and receipt validity after
restoring data. [Schema rules](../gyldan-engine/include/gyldan/engine/schema.h#L524-L660), [transaction candidate validation](../gyldan-engine/include/gyldan/engine/transaction.h#L443-L475), [migration control and vocabulary](../gyldan-engine/include/gyldan/engine/migration_metadata.h).

## Journal, replay and checkpoint metadata

Add a dedicated Taut `Restore` kind as the sole body record in a numbered
journal unit. Its payload contains the receiver UUID, the full captured live
pre-restore `Version` and the full canonical historical source `Version`.
The enclosing commit carries the previous and new numbers and has empty
operation decisions and creation lists. The unit envelope carries the attempt
identity and journal prior. Reappearing members keep their original creation
IDs.

At decode and replay admission, validate canonical record and envelope
shape, receiver identity, chain arity and layer identities, matching
pre-restore receiver and previous number, and a new number exactly one
greater. The source is a numbered checkpoint on that receiver strictly before
the previous number. Validate the two ancestry vectors against the receiver's
actual parent chain and COW pins. Resolve the source through its numbered
checkpoint and require its full recorded canonical version to equal the
payload. Require the replay destination's current numbered state and
physical/journal progression to match the envelope. Resolve the validation
parents at the captured coordinates even if replay has already materialized
later states of independent ancestors.

### Live ancestry evidence in replay

For each receiver keep a verified lower bound by ancestor UUID for live
validation coordinates. Initialize it from the child's captured birth view,
or an empty suffix for a root. Advance it by component-wise maximum with
live ancestor observations from successfully admitted receiver
publications. An ordinary numbered commit uses its captured transaction
base, a merge into the receiver uses the captured destination, and an
unnumbered child adoption uses the captured live receiver view recorded in
the child's birth data. A restore uses its live pre-restore Version from
the Restore record. Carry the bound through publications with no new live
observation. The restored historical suffix has a different purpose and
does not update this bound.

The live write path checks the bound under authority. For replay, require
the claimed live vector to satisfy the same bound from admitted prior
receiver publications before applying a restore. Verify the same layer
identities, equality to immutable COW pins, and that each mutable ancestor
coordinate is at least its previously admitted lower bound. Then resolve
each coordinate and run prospective validation. The receiver journal is
the record of its capture. The bound corroborates that record against
ordered receiver-local evidence. An independently rebuilt ancestor's
incidental current replay head can be higher than the recorded capture.

Persist this control metadata with each new-format checkpoint, including
unnumbered publications that advance it. For checkpoint-plus-suffix,
recover the bound from the admitted checkpoint or a verified ordered
journal prefix. Validate the layer identities and COW pins before adopting
it. If the necessary evidence cannot be resolved, refuse before
publication. Never substitute the restored historical suffix or infer the
bound from cross-unit replay scheduling. [Ordinary capture](../gyldan-engine/include/gyldan/engine/database.h#L1294-L1322), [child adoption capture](../gyldan-engine/include/gyldan/engine/database.h#L3452-L3488), [merge destination capture](../gyldan-engine/include/gyldan/engine/database.h#L3808-L3823), [checkpoint metadata](../gyldan-engine/include/gyldan/engine/unit_metadata.h#L55-L83), [replay preparation](../gyldan-engine/include/gyldan/engine/database.h#L4203-L4228).

For example, `R3` introduces X and `O3/R3` references X locally. An ordinary
`O4` removes the reference, then `R4` restores `R2` and X disappears.
Ordinary `O5/R4` establishes receiver evidence through `R4`. A live
restore from `O3` refuses the invalid target. A replay record for change 6
claiming live validation at `O5/R3` is rejected before row validation, even
though both of its recorded versions are retained. The bound still excludes
`R3` after a later valid restore on O records historical pins at `R2` and
validates live at `R4`. A later child adoption observing `R5` raises the
bound at the same receiver number. A valid `R4` observation on another run
whose receiver has not yet observed `R5` remains admissible even if replay
happened to rebuild the root through `R5` first.

### Required model inputs and checkpoint metadata

Use the same row diff, validation and checkpoint construction for live and
replay publication. Resolve the destination, the canonical source and physical
numbered predecessor with both recorded ancestor sets, and the captured
validation ancestors from rebuilt history before applying the unit. For the
canonical overlay example, those include `R2`, `R3` and `R4` respectively.
Source roots and ancestors are material data inputs
even in parent-only rebuilds. Include them in Engine dependency discovery and
Shared replay preflight. For full replay, partial rebuild or recovery from a
checkpoint plus a suffix, materialize missing inputs from a validated journal
prefix when it can supply them. Validate canonical ancestry and intern mappings
before using reconstructed rows. If the admitted checkpoint cannot supply
a compatible history, rebuild from a sufficient prefix or fail before
publishing the restore. A journal witness alone does not supply a model root.
An invalid unit, missing dependency or failed validation publishes neither
a partial row diff nor a numbered checkpoint.

Persist the restore marker, full source version, effective logical predecessor
and attempt identity with the numbered checkpoint. Persist the local history
delta described below. Reload the metadata on reopen, refresh and replay.
Retain the numbered metadata through later unnumbered publications, including
child adoption and close, and keep the unnumbered attempt distinct from the
numbered restore attempt. A retained restore must be identifiable even if a
later unnumbered root is the latest physical publication at its number.

Update the Taut schema, generated bindings and fingerprints, Core record
builders and codec validation, `RecordedUnit`, Engine journal validation and
receiver, and Shared native assembly, rebuild and outcome inspection.
Coordinate the alpha record and checkpoint format changes across these
consumers. [Taut schema](../gyldan-core/schema/records.taut.py), [generation](../gyldan-core/tools/regenerate_records.py), [record validation](../gyldan-core/include/gyldan/core/recorded_unit.h), [Engine replay](../gyldan-engine/include/gyldan/engine/replay.h), [Engine dependency lookup](../gyldan-engine/include/gyldan/engine/database.h#L4085-L4141), [Shared replay planning](../gyldan-shared/include/gyldan/shared/native_replay_plan.h), [native replay dispatch](../gyldan-shared/include/gyldan/shared/native_replay.h#L44-L89), [outcome inspection](../gyldan-shared/include/gyldan/shared/outcome.h#L24-L76).

## Transaction navigation

Extend `previous_transaction(before, mode=physical)` with typed `physical`
and `logical` modes. In Python use `TransactionNavigation.PHYSICAL` by default
and `TransactionNavigation.LOGICAL` explicitly. Both Python navigation
methods accept a receiver number and return `LayerChange | None`. For an
ordinary publication the logical predecessor is
its actual previous numbered head. For a restore it is the effective logical
predecessor of the source, inherited through nested restores. The first
numbered transaction has no predecessor. If the predecessor's coordinate
exists in the navigation metadata but its checkpoint has been pruned, report
`unknown_change` when traversing to it. Both modes enforce the existing
receiver frontier and validate that the input checkpoint is retained.

From 6 in the example, physical backward returns 5 and logical backward
returns 2. An ordinary 7 has logical predecessor 6. Restoring 6 at head 7
creates 8 with logical predecessor 2. `next_transaction` remains physical
and ascending, so forward from 2 returns 3 and forward from 5 returns 6.
At the receiver frontier it has no result. There is no logical forward
traversal. Number navigation is independent of historical versus live view
selection. On retained zero, both backward modes return no result. Physical
next from zero returns 1 when visible within the reader frontier, including
on a fresh root, and has no result at a fresh child with frontier zero.

Open the returned coordinate with `at(change)` using the receiver's number.
This opens the selected checkpoint's canonical historical ancestry even if
it includes an ancestor newer than the later restore's historical pins.
Preserve the component-wise shape, identity and upper bounds of explicit
`at(Version)` on fixed and active handles. Python gains typed
`previous_transaction` and `next_transaction` methods independent of the
existing instance-history `previous` method. [Numbered navigation](../gyldan-engine/include/gyldan/engine/database.h#L3117-L3150), [view bounds](../gyldan-engine/include/gyldan/engine/database.h#L2621-L2658), [Python instance history](../gyldan-core-py/src/gyldan_core/interfaces.py#L263-L285).

## Item history, read indexes and watches

Item histories follow physical visibility chronology within the captured
view. Treat restore as an explicit boundary in the reverse walker, including
when the local diff is empty. At the restoring layer, take the component-wise
maximum of its restored recorded suffix and the enclosing descendant floor
to get the after-side suffix. Walk the after-side ancestor segment down to
that suffix. Form the before-side suffix by the same maximum with the
physical numbered predecessor's recorded suffix. With no enclosing floor,
both sides use their exact canonical suffixes. Compare the after segment's
actual terminal projection with the before segment's continuation, keeping
the enclosing descendant projection, COW pins and overrides. Then continue
from that before-side projection. A restore can raise ancestor coordinates
during this backward step. Consume the restoring checkpoint on crossing, so
the resumed ancestor segment cannot revisit the same boundary at that layer.
Apply the same step for cursor advancement and seeking. Keep ordinary
one-checkpoint comparison and nested floors within ordinary segments.

For example, live `D1/O6/R3` has an enclosing floor `O5/R3` from `D1`. If
`R2` reads `a`, `R3` reads `b` and neither `O` nor `D` overrides the slot, the
descendant compares `D1/O6/R3` and `D1/O5/R3` and emits no `O6` transition.
Receiver history compares `O6/R2` and `O5/R3` and emits `O6` with `a`. A restored
local change visible at the descendant's floor still emits a transition.

In a reference-only multi-parent descendant, identify a restoring layer's
true ancestors by unit identity and parent edges. For the branch segment,
keep unrelated layers and ancestors also reached through an independent
branch at their current traversal coordinates on both sides. Apply the
floor rule to the restoring branch's remaining ancestors. Reproject the
full capture in existing ordered-parent precedence with one coordinate per
unit, so a shared ancestor can change when its own event is traversed outside
that branch comparison. For `D,B,R,Q`, with `D` parented by `B` and `Q` and
both sharing `R`, a `B` restore keeps `Q` and their common `R` in the
descendant projection. The actual `B` local change is visible in `D` unless
masked. Selecting `B` for Python per-layer history re-roots to `B` and uses
its own recorded ancestor chain. Direct restore on `D` gives the documented
topology refusal. A selected `D` history retains `D`'s own events, computed
with both branches visible. [Reference projection](../gyldan-test-py/src/gyldan_testing/state.py#L114-L163).

For a boundary compare full effective presence, concept identity and slot
state for the selected instance, or the selected effective property state
for a property cursor. A full instance comparison covers the union of
effective keys, distinguishes absence and typed null, and respects
descendant masking. Attribute a net visible transition at the boundary to
the restoring change even when every changed value is inherited. The
snapshot returned for that entry is the after-side snapshot. A removal
therefore yields an absent snapshot. Accept a presently absent instance for
history when it was effectively visible anywhere in the retained physical
history of the captured view. An instance with no such occurrence raises
`unknown_instance`. Apply this rule to instance-based property history and
history convenience methods as well.

### Public history representation

A native `HistorySnapshot` always supplies `instance_uuid()`. Add `present()`
and make `concept_uuid()` return `optional<Uuid>`. For an absent instance
`try_get` returns no value, `get` raises `missing_value`, `keys` is empty, and
`reading` carries no value, definition or default. For a present instance,
existing property semantics apply, including an absent slot and a present
typed null as distinct results. An owned cursor can inspect the retained
after-side state even if the current instance lookup fails.

Shared serializes the coordinate, snapshot and fixed historical handle with
an explicit presence bit and optional concept. Check presence before any
concept lookup. The Python `history` result is an ascending tuple of unique
selected-layer coordinates, including absence transitions. Both Python
providers re-root history to the selected reachable layer at its captured
frontier, then filter to events attributed to that layer. The receiver is the
default. `last_change_number` can return a removing restore. `previous`
continues to select the penultimate touch. Return the fixed `ConceptInstance`
when present, an `AbsentInstanceSnapshot` when absent, and `None` when there
are fewer than two touches. Export the immutable `AbsentInstanceSnapshot`
from `gyldan_core` with `instance_id`, `change`, a fixed `handle` at that
event, `present=False` and `concept_id=None`. Its fixed handle exposes the
usual missing-instance result for `get_instance(instance_id)`.

Python `last_property_change` returns the latest selected-layer effective
property transition, including disappearance at restore. `iterator_for`
continues to return selected-layer fixed handles in oldest-first order once
per matching event. A handle at a removal can be opened and a value read
through it observes absence. Forward `history`, `last_change_number` and
`previous` through `ObjectHandle` with the same results and faults. Document
these return types with the restore and navigation types, and keep the
selected-layer history methods independent of transaction navigation.
[Native history facade](../gyldan-core/include/gyldan/core/history.h#L18-L92), [Shared history encoding](../gyldan-shared-py/native/core_provider.h#L1402-L1446), [Shared Python history](../gyldan-shared-py/src/gyldan_shared/core_provider.py#L525-L580), [Core Py history contract](../gyldan-core-py/dev-docs/CATALOG_AND_HISTORY_API.md#L75-L105).

An ancestor coordinate can become visible in more than one traversal segment.
Item cursors can yield each visible occurrence in traversal order with its
own effective snapshot. A coordinate-based seek uses the latest occurrence
reachable from the cursor's position. For `changes_touching`, deduplicate by
`LayerChange` at the latest visible occurrence, then reverse the unique
newest-first results. Preserve that sequence of layer positions and sort
each layer's numbers ascending into its own positions. The same-layer
ascending guarantee controls if repeated visibility produces an inversion.
This clarifies the oldest-first convenience clause of CORE-36 and ENG-122
for the new repeated-visibility case. The owned cursor still follows actual
occurrence order. For an explicit `O6/R3` where `O6` restored `O3/R2` and
`O5` recorded `R4`, independent parent slot writes can give newest-first
cursor subsequence `R3, O6, R4, R3`. The matching convenience subsequence
is `R3, O6, R4`, with one `R3`. [Core history ordering](../gyldan-core/dev-docs/REQUIREMENTS.md#L386-L404), [Engine history ordering](../gyldan-engine/dev-docs/REQUIREMENTS.md#L739-L755).

Store a deterministic, deduplicated local history delta with the restore
marker. Derive it from the row diff and record local membership additions
and removals (UUID and concept), and changed property and permitted store
slots, including ownership, erasure and tombstone changes with equal
effective values. Preserve original creation history. Restored membership
is distinct from a new creation. Use these lists for local inspection and
ordinary selection aids. The boundary's effective comparison is authoritative
for item history.

Mark restore as a barrier to incremental read-index absorption. An index
that would absorb across it serves reads through direct evaluation until a
new index is based on a sound snapshot on the target side. Warm historical
and live reads must agree with direct reads. Native and Python tracked graph
selections fully evaluate at the exact target `Version` and diff against
their prior result when the movement crosses a restore in any layer or an
ancestor coordinate regresses. Inspect intervening numbered ranges as well as
endpoint vectors. Use the same full evaluation fallback if interval coverage
cannot be proved. A coalesced watch can skip over the restoring number and
still trigger this path. With a supplied live watch version, resolve that
explicit version including its live ancestor coordinates. Ordinary version
watches observe the fresh number under normal coalescing rules.
[Reverse walker](../gyldan-engine/include/gyldan/engine/history.h#L119-L136), [history capture and comparison](../gyldan-engine/include/gyldan/engine/database_history.h#L203-L305), [history selector admission and result order](../gyldan-engine/include/gyldan/engine/database_history.h#L389-L466), [checkpoint history metadata](../gyldan-engine/include/gyldan/engine/unit_metadata.h#L75-L83), [index absorption](../gyldan-engine/include/gyldan/engine/read_index.h#L639-L670), [native tracked advance](../gyldan-core/include/gyldan/core/graph.h#L885-L914), [Python tracked watch and advance](../gyldan-core-py/src/gyldan_core/graph.py#L688-L744), [version coalescing](../gyldan-core-py/src/gyldan_core/changes.py#L1-L16).

## Implementation sequence

1. Add Core types, faults, journal format and validation. Extend numbered
   checkpoint metadata and its load path, including unnumbered publications.
2. Implement the private row diff and shared deterministic validation. Wire
   live authority, durability, outcomes and restore journal replay together.
   Extend replay dependency preflight and prefix recovery.
3. Add restore boundary handling and explicit absence to Engine item history.
   Align the reference root's bootstrap numbering. Implement direct restore,
   inspection, navigation and equivalent item history in the pure-Python
   Memory provider.
4. Wire Core Python types and refusal mappings through the reference and
   Shared provider, scripting bridge and `ObjectHandle`. Update the public API
   descriptions. Gate read-index absorption and native and Python tracked
   graph reuse on restore boundaries.
5. Qualify the complete behavior with the shared conformance cases and the
   provider-specific paths below.

## Conformance matrix

For the canonical overlay fixture, the source is `O3/R2`, the historical
predecessor is `O5/R3` and the captured live pre-restore version is `O5/R4`.
Restoring 3 at head 5 yields historical `O6/R2` and live `O6/R4`. The next
write records the parents actually read, for example `O7/R4` with no further
parent movement. Reverse history compares `O6/R2` with `O5/R3` at the boundary.
From live `O6/R4`, it first considers the visible ancestor segment down to
`R2` and then performs that same boundary comparison.

Put the common single-parent Python cases in Core Py conformance with
`MemoryStorage` and actual `gyldan_shared.Catalog` sessions. For races and
read-only admission, open the same database ID twice through
`gyldan_testing.MemoryCatalog` and through Shared's catalog. Direct
constructors and the fresh-database fixture create separate databases.
Construct `ObjectHandle` on each provider's returned Core handle and assert
forwarding on that facade. On the production Shared `CoreHandle` exercise
both the typed methods and inherited `previous_change()` and `versions()`
through `core_call`. A separate bridge fixture constructs the exported
`NativeHandle` with the actual Shared session and a capsule obtained from
that session's native `get_handle` function. Verify its restore, inspection,
mode and forward calls enter `model_call` and return the same typed results,
fault classes and reasons as the Core dispatch. In either path check that
refusals leave the numbered head unchanged. [Raw bridge entry points](../gyldan-shared-py/native/model_bridge.h#L296-L333), [Shared Python exports](../gyldan-shared-py/src/gyldan_shared/__init__.py).

Use the Core Py `ChangeMonitor(handle.get_version)` path for the reference
watch and `Catalog.open_changes` for Shared. Exercise Shared graph
advancement through its native hook and fail the fixture if it silently uses
the reference evaluator. Use `HeapWorld` for native Core and graph cases over
`gyldan::memory::Database`. The ordinary heap fixture opens with
`NoJournal`. For replay, use the separate `CaptureJournal`,
`Database.capture()` and `Database.replay()` route. Check file durability,
crash recovery, durable reopen and journal inspection on actual file-backed
Shared. [Core Py conformance](../gyldan-core-py/src/gyldan_core/conformance/cases.py#L1-L46), [reference fixture](../gyldan-test-py/tests/conftest.py), [reference catalog](../gyldan-test-py/src/gyldan_testing/catalog.py#L38-L84), [Shared fixture](../gyldan-shared-py/tests/conftest.py#L159-L179), [reference change monitor](../gyldan-test-py/tests/test_change_handles.py#L19-L43), [Shared native watch](../gyldan-shared-py/tests/test_changes.py#L168-L220), [native heap fixture](../gyldan-memory/tests/conformance_test.cpp), [heap capture and replay fixture](../gyldan-memory/tests/database_test.cpp#L141-L215).

| Coverage | Provider path | Required observations |
| --- | --- | --- |
| Root and overlay | Both Core Py providers and native Memory | Root and canonical overlay restore append one numbered event. Local model matches the source, byte for byte in Engine's restored namespaces. Older changes remain readable. Test an otherwise empty row diff. |
| Number origin | Both Core Py providers and native Memory. Repeat the history observation after heap capture and Shared reopen or replay. | Inspect the fresh root and child through integer and explicit-version opens. Verify built-in membership, stored creation order and values at 1, with empty public bootstrap creation and touch lists. A known stored built-in slot has no native property event or Python `last_property_change` or `iterator_for` event. Check both previous modes at zero and first, physical next at zero and head, and source eligibility and inspection. Save the fresh root at 1, do a store-only write at 2, and restore 1 as 3. For fresh children, verify zero is rejected and a stable ordinary change 1 can be restored after 2. |
| COW and descendants | Both Core Py providers and native Memory | Receiver COW keeps birth pins. Live overlays inherit changes normally, including overrides and the missing-instance reference result. Fixed and COW descendant captures keep their views. Only the receiver publishes. |
| Child adoption and close | Both Core Py providers and native Memory for registry behavior. Shared for physical anchors and durable reopen. | Adopt a child after 5 and restore 3. The new physical anchor follows the adoption and the current ordinal and registry survive. Adopt again after 6 and exercise close and applicable reopen or replay. Restore info and the numbered attempt survive the unnumbered publications. |
| Model rows | Both Core Py providers and native Memory | Restore scalar, keyed and store properties, references, typed nulls and tombstones. A bare local erase resumes inheritance. Remove and reintroduce instances with original creation order, then allocate a fresh identity without rewinding allocation. |
| Historical UUID admission | Actual durable Shared reopen or recovery, native Memory capture/replay, and same-owner reference sessions | Create X, restore it away, then supply X as the next ordinary model UUID via the provider's test source. Verify ordinary creation cannot claim X and a separate fresh identity can be created. Restore the earlier checkpoint containing X and verify X's original creation order and the retained removing event. For Shared use actual working-set adoption as well as journal replay. |
| Navigation | Both Core Py providers and native Memory. Repeat through Memory capture/replay and Shared durable reopen/replay. | Test 6 physical to 5, 6 logical to 2, nested restore 8 logical to 2, and ordinary 7 logical to 6. Verify forward from 2 and 5, first and head bounds, unknown numbers, pruned numbers where supported, and `at(5)` from fixed historical 6 when 5 records newer ancestors. |
| Native physical item history | Native Memory through Core history cursors and `changes_touching` | Verify inherited-only changes, descendant floors and overrides, ancestry regression, repeated ancestor visibility, seek, and deduplicated per-layer ascending output. In the `D1/O6/R3` fixture, omit the spurious `O6` boundary while a real unmasked local transition appears. Verify the receiver's canonical `O6` event, removal presence and property state. In the mixed `O6/R3` fixture with predecessor `O5/R4`, verify cursor subsequence `R3,O6,R4,R3` and convenience subsequence `R3,O6,R4`. |
| Python item history | Both Core Py providers and `ObjectHandle` forwarding | Create X at 3, restore 2 as 4 to remove X, then restore 3 as 5 to reintroduce X. At 3, `previous(X)` is `None`. At 4, `history(X)` includes 3 and 4 and `last_change_number(X)` is 4. At 5, `previous(X)` is the absent snapshot at 4. Test a typed null while X is present and an unknown UUID. Use `last_property_change` and `iterator_for` on Core handles to observe property removal through a fixed handle at 4. For the descendant-floor fixture compare both captured `D` projections, plus `history(X, layer_uuid=O)` re-rooted to `O` and default history filtered to `D`. |
| Additional parent topology | Reference `MemoryCatalog` or `MemoryStorage` only | Through `D,B,R,Q`, verify live lookup still visits `Q`, historical snapshots preserve their ordered projections and the shared `R` stays coherent across a `B` boundary. Test selected `B` and selected `D` history. Attempt direct restore on `D` with valid numbers and assert `restore_topology_unsupported` and unchanged head. |
| Read index and watches | Native Memory and Shared for warm Engine indexes. Both Core Py providers for Python graph and watches. | Compare warm reads and graph results with direct evaluation after restore and safe reseeding where applicable. Test additions, removals, updates and empty net deltas. Coalesce over restore to later writes, including ancestry regression when the receiver number advances. Verify ordinary version notification. |
| Admission and outcomes | Paired catalog sessions for Python parity, native Memory for applicable faults, Shared for durable failures | Cover applicable lifecycle and scope faults and precedence, including stale with invalid source. Assert exact Python exception class and reason. For Shared inject refusal, ambiguous durability and failure after confirmed durability before install. Check outcome and readable restore info separately, including ambiguous exception attempt fields, and verify repair, retry fencing and next-number inspection. For reference Memory prove atomic envelope and outcome visibility. |
| Replay dependencies | Native Memory for captured-journal replay. Shared for durable journals, partial rebuild and checkpoint plus suffix. | Replay a restore needing an older source. Verify prefix materialization or refusal before publication on Shared. Reject malformed units, mismatched destination progression, source ancestry and invalid captured live parents. |
| Replay validation evidence | Native Memory captured replay, Shared full and checkpoint-plus-suffix recovery, Reference live validation | Reject recorded `O5/R3` after receiver observation `O5/R4` even when its targets would validate at `R3`. Repeat when the previous numbered publication is a restore with historical `R2` and live `R4`. Exercise the unnumbered child adoption observation. Independently replay the valid `R4` evidence with the root already rebuilt to `R5`. Match the live invalid-target refusal across providers. |
| Alpha scope | Both Core Py providers and native Memory. Memory capture and Shared journals for replay validation. | Reject local definition differences, effective schema changes, migration controls and receipts, actual visible migration state and invalid live-parent reference targets. Permit ordinary data with built-in vocabulary alone. Confirm replay runs no converters. |
