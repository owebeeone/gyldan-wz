# Binding continuity for order-only schema-link moves

Target `main` for the next GyldanDB alpha. This package addresses State P2-6
from the [final implementation re-verdict](MAP_INSERTION_ORDER_IMPLEMENTATION-ReviewState-3.md).
The accepted design already requires an order-only move of an attached schema
link to continue its binding. An inherited move advances the built-in map's
position and gives the slot a local value supplier. The dependent map retains
its binding occurrence and position ownership.

Live publication, projected reads, and replay derive the continued occurrence
from the receiving writer's exact preceding capture. A keyed built-in
`properties` or `extends` link carrying the same reference inherits that
capture's binding coordinate. A committed absence or different value ends
the occurrence. An independently attached child link starts its own occurrence,
even if an ancestor later attaches the same definition. The current raw slot
still supplies value, incarnation, and built-in map placement. Its separate
binding coordinate supplies the schema proof.

The unreleased v2 derived slot cell gains an optional ancestor UUID and
change coordinate. Its existing local run identifies the first publication
that adopted the link. `Begin` and `Merge` already name the exact preceding
receiving capture, so replay derives the same cell without changing the
journal schema, creating an activation, or allocating positions. The reference
provider retains the same proof and the exact predecessor as immutable
publication data.

The current matching activation remains authoritative. If an adopted link
keeps the full binding while the lower projection no longer supplies it,
use the takeover publication's recorded ancestor coordinates to inspect the
exact predecessor among retained roots. The predecessor must agree on the
whole binding and interpretation, and its newest applicable activation must
match the surviving raw incarnation. This applies through repeated adoption
by nested overlays. A predecessor beyond an explicitly selected ancestor
coordinate supplies no evidence to that view. The selected scopes and their
raw entries determine its result. Missing roots within the selected bounds
still fail validation.

A late inherited key can first have a raw position in a list and no
activation row in the continuing overlay. If the raw supplier later binds
the storage property to a different map, use the supplier's retained
publication history to prove the uninterrupted raw incarnation and the
non-map interpretation when it was established. For a value-only copy in a
middle overlay, verify the same address and un-authored incarnation in the
writer's recorded predecessor before following the previous supplier. A
replacement incarnation needs its own proof, and an authored position retains
precedence over a historical raw fallback.

A later conversion in a lower scope can also activate the same definition
while the upper binding remains active. Before taking that lower position,
resolve the exact lower before-capture. For a single-parent path, the upper
scope's birth and binding-run captures can prove that the upper map already
existed and placed the same visible incarnation through its raw token while
the lower scope still saw a list. Keep that established token. A current
matching upper activation still supplies its positions first. Independent
joined scopes use their existing placement precedence. A genuine owner-scope
map activation retains the mandatory header check on replay.

The closure tests cover a populated inherited map, sparse list activation in
the overlay and its ancestor, repeated local moves, nested overlays,
subsequent ancestor rebinding, and a committed detach followed by a new
attachment. They also cover explicit older ancestry and a late list entry
that keeps its position across value updates, a middle-overlay handoff, and
lower conversion with an initially empty upper map. A committed deletion
ends its incarnation. Shared qualification includes warm reopen and forced
overlay journal replay with fresh catalogs. Engine replay fixtures retain the
rejection of genuinely missing owner activations with raw and dormant
authored predecessor positions.
