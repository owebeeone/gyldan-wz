# Detached definition can change type during its first live attachment

**Status** Open. The operator deferred the fix on 5 December 2026.

**Target** `main`, GyldanDB alpha. Release slot unassigned.

In a single-parent live overlay, an ordinary parent publication can attach an existing detached scalar definition while the child publishes a change to the same definition. The two checks can each pass before the other publication becomes visible. A fresh read of the child can then use its local representation of the definition with an inherited attachment and value from the parent.

1. Parent `A` owns concept `X` and a detached numeric definition `D` named `sample`. Child `C` overlays `A`. Neither view has a migration head.
2. In separate transactions, `A` attaches the existing `D` as `X.sample` while `C` changes `D.property_type` to string.
3. Let both publication probes finish before either publication becomes visible. The parent sees the same numeric binding on both views. The child sees a detached definition with no effective property to compare.
4. If both publications commit, a fresh read can see a numeric value from `A` through a slot that `C` declares as string.

Both review axes independently traced this interleaving on candidate workspace revision `784f67a9450b10af3969e3cbc29ddd6b4fd3b36f` as Slice 0 finding P2-1. The check at risk is the structural publication invariant in the [accepted design](MIXED_PARENT_HANDLES_DESIGN.md#structural-live-binding-compatibility). The [implementation plan](MIXED_PARENT_HANDLES_IMPLEMENTATION.md#landing-sequence) assigns the guard to Slice 0 on the existing single-parent topology.

Closure requires a deterministic two-writer regression in the native and reference providers. Verify that the incompatible pair cannot become durable, that a retry checks the newly visible binding, and that independent fresh-definition and copy-on-write cases still succeed.
