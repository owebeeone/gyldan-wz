# DRAFT — Carry existing overlay positions in a parent rebind

This is a native proof of concept for State P2-8. A root inserts a late key
while a property is a list, then activates that property as a map in the same
commit. A live overlay with its own active map binding uses that recorded
position. A later root rebind to a different definition takes away the lower
scope that supplied the position. The frozen baseline reproduced the resulting
missing placement on live reads, warm reopen, and forced replay.
[Continuity verdict](MAP_SCHEMA_LINK_CONTINUITY-ReviewVerdict.md)

## Publication

The prototype handles a direct root transaction rebinding a populated map
from definition P to a different map Q. The planner uses the existing
reserved frontier. For a direct live overlay that still sees the same map
interpretation of P, it checks the complete binding proof, the full set of
visible keys, and the winning raw incarnation of each key before and after the
proposed root publication. The qualifying overlay must retain the entire
population. The planner copies each key's effective position token and optional
recipe from that overlay's exact prior capture, then sorts the rows by token.

The parent commits the complete overlay-scoped header alongside Q's genuine
activation for the same collection. A newer header may hide the older header
for that scope, so the carry includes every surviving key. The rows reuse
existing ranks. Before applying the private root or committing the journal,
the planner checks the final body with the default Core decoder used by native
recovery. If the combined body exceeds its limits, the whole rebind fails
with `value_too_large` and both root and overlay versions stay at their prior
captures.

Replay installs the recorded rows. The selected view must cover every
coordinate of the header's recorded prerequisite capture. If a layer's
latest header needs a newer coordinate, the reader can inspect the retained
root immediately before that header's publication for earlier eligible
evidence. An eligible newer header still governs the complete scope. The
binding proof and matching raw incarnation still govern each placement.

## Evidence

The native fixture reads the original overlay and parent journal rows and
compares them with every row in the parent's new overlay header. It checks
the recorded before-vector, scope, definition, key order, incarnation,
position token and recipe field. The exercised recipe was absent. It also
checks Q's genuine activation, the pinned earlier view, an equivalent
assignment that does not advance the root, and a same-value reinsertion
that advances the overlay and moves the key past the carried entries.
Fresh scratch catalogs preserved the carried order in live reads, warm
reopen, and forced root and overlay replay. The frozen baseline reproduced
the missing placement on all three paths.

An explicitly older overlay joined to the newer root keeps its historical
key and order after the live overlay deletes that key. The mixed capture
qualifies both an older activation owned by the overlay and an earlier carry
in the parent journal. A populated overlay over an empty root map retains
its order without a carry when the root plans no activation for that
collection. At 700 keys and five direct overlays, native publication refuses
the combined body before adding a rebind commit. The prior root and all five
overlay working roots then rebuild from their journals.

## Fit and limits

The existing activation record can represent that complete carry without a
new journal field or rank allocation. Parent-only replay still validates
descendant headers structurally. It cannot establish that each carried pair
equals the prior effective pair, or detect an omitted carry for an unchanged
binding, from the parent journal alone. Genuine owner activation requirements
remain in force. A product implementation needs a defined carry authority
and a validation policy that accounts for the captured descendant evidence.

The prototype uses direct native root and live-overlay scopes with unchanged
populations. Reference-provider parity, deeper propagation, overlays that
own an independently joined binding, migration publication, and rebinds with
membership changes remain outside the experiment. A carry rereads and
records the complete map for each qualifying overlay. The prototype
establishes a native replay admission boundary. The cost of recording and
auditing complete maps at realistic sizes still needs qualification.
The recommended future target is `main` for the next GyldanDB alpha, after
those semantics are reviewed. The historical continuity verdict remains in
force.
