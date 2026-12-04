**GO — focused aggregate Code source check.**  
P0 0 · P1 0 · P2 0 · P3 0. Target: `main`, GyldanDB alpha.

Verified clean status and the exact tuple at both endpoints:

- Root: `bfff4283ab6932c65292eb36dd46e28c4b51dec9`
- Engine: `0e87e6d64ccb6986a1cf4ccbaa238e05c5606e5a`
- Core, Memory, Shared, Shared Py and Docs match the preceding Code GO tuple.

The sole production change replaces the physical first-layer schema-key scan with `base_.keys(instance, property)`. That production reader filters each candidate through the causal slot resolver, preserving dominant tombstones and reintroduced bindings.

No new public API or source compatibility change. The schema-key cache remains transaction-local over the fixed base; pending keys are still applied separately and sorted. The change introduces no ownership writes or publication effects. The added regression covers removal, reintroduction, ordinary schema edits, initial-value validation and a repeated net-no-op rename.

The first-attachment race remains explicitly deferred. No new concrete blocker found.

Read-only inspection only; no builds, tests, writes or landing performed. The reported red reproduction and green Release `engine.transaction` result remain separate qualification evidence.