# Focused State re-verdict

**GO for the reviewed source correction.** No new P0–P2 finding in the changed range.

Target: `main`, GyldanDB alpha; no backport assigned.

# P2-1 closure

**Source correction verified.** `Transaction::committed_keys()` now delegates to `base_.keys()`, which resolves membership through the causal winner. The original mismatch between key enumeration and slot lookup is removed. Schema-key caching and pending-delta application remain intact.

The new regression retraces the original winning-tombstone counterexample and its reintroduction inverse. It checks concept renaming, effective binding inventory, record creation using the restored binding, and wholly net-no-op renames.

The lane owner reports the original case reproduced red and the targeted Release `engine.transaction` test passed after correction. I inspected the regression and source path; I ran no tests. Shared reopen/rebuild qualification remains part of the aggregate validation and is not claimed by this source verdict.

The first-attachment race remains explicitly deferred.

# Boundary audit

Both boundaries matched:

| Repository | HEAD |
|---|---|
| Root | `bfff4283ab6932c65292eb36dd46e28c4b51dec9` |
| Core | `be1e443aeb0976e9dc81189f69e7a68d4a15d7eb` |
| Engine | `0e87e6d64ccb6986a1cf4ccbaa238e05c5606e5a` |
| Memory | `315c93a2c167ecdf143db279f8448a3131e6d21b` |
| Shared | `0c3e6da179520f40da69cb5ab7f116ef4810cefc` |
| Shared Py | `971b47c022e56bbd8777a0de5674968f1858d2c0` |
| Docs | `d6e81e6e05dc5771ea73f861533065dc973b03a9` |

GWZ porcelain was empty at both boundaries. No writes, builds, tests or landing operations were performed; no peer report was read.