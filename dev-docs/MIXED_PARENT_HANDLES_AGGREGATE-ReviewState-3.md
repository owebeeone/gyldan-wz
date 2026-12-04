# Changed-range State verdict

**GO for the source correction. No new P0–P2 blocker found.**

Target: `main`, GyldanDB alpha; no backport assigned.

# Closure assessment

The clean-tail branch at `native_open.h:1120` preserves the required admission proofs:

- Exclusive unit authority remains held throughout preflight and preparation.
- Dependency and receiver preflight run before the branch. The saved publication must be found and verified; any subsequent committed publication disables it.
- Only `JournalEnd::clean` qualifies. Torn and committed tails retain the existing seal-job exclusion path.
- `input.prepare()` uses ordinary Journal preparation. The subsequent `journal_state()` verifies mapped generation/anchor and the saved publication’s exact relationship to the latest journal commit.
- Journal reopening preserves the observed physical identity; the existing checkpoint-repair path retains its fingerprint checks.
- Requiring `saved` prevents initial-child adoption from taking this shortcut. Receiver/adoption checks remain in place.

The deterministic regression holds external seal-job authority, exercises rollback-only admission with and without a physically sealed prefix, and checks that torn and committed catch-up still refuse under that authority.

**Source closure is verified. Qualification closure remains pending** the reported green rerun and fresh four-process Pi qualification required by RemPlan-2. I ran no tests and do not claim those results.

The first-attachment race remains deferred.

# Boundary audit

Both boundaries matched:

| Repository | HEAD |
|---|---|
| Root | `00a55db89f020713c28bc7feed46817fe7e68a1a` |
| Core | `be1e443aeb0976e9dc81189f69e7a68d4a15d7eb` |
| Engine | `0e87e6d64ccb6986a1cf4ccbaa238e05c5606e5a` |
| Memory | `315c93a2c167ecdf143db279f8448a3131e6d21b` |
| Shared | `a2806eb16aad8d8c2ad4f71f7b3544d9c18e20d8` |
| Shared Py | `971b47c022e56bbd8777a0de5674968f1858d2c0` |
| Docs | `d6e81e6e05dc5771ea73f861533065dc973b03a9` |

GWZ porcelain was empty at both boundaries. No writes, builds, tests or landing operations were performed; no peer report was read.