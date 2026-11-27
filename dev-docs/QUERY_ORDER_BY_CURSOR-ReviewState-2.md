# Ordinary Order By implementation review, State axis, round two

Target `main` for GyldanDB alpha. **GO.** P0 0, P1 0, P2 0, P3 1.

I reviewed sealed `39d165969c70068e96aa7b1a0750fedb8eb9a1e4` against parent `5326d2f176e8c15519007a954795dd22939df943`. The checkout was clean at entry and exit. All 22 product file hashes matched `FILES.json`. The pinned member tuple, approved design and runtime sources were byte-identical to round one. `git diff --check HEAD^ HEAD -- candidate` passed.

Only `gyldan-core/tests/support/stub_handle.h` changed among product files. The `find` stub qualifies `gyldan::core::QueryOrder`, and the `create_handle` stub now takes `gyldan::base::TreeLayout`. These match `HandleProvider` in `include/gyldan/core/handle.h:67` and `:113`. Both methods retain their existing throwing test bodies. At the pinned Core baseline the only include of the stub is `tests/model_api_test.cpp`. The updated stub hunk passed a strict reverse apply check. The rest of the Core patch passed the reverse check with `--ignore-space-change` for two unchanged CRLF files. The correction is within scope because the standalone Core suite needs a test provider that matches its current abstract interface. It introduces no new runtime path or dependency.

The round-one evidence still applies to the unchanged runtime. I reran `python -B state_probe.py`, `python -B object_state_probe.py`, and `python -B -m pytest -q -p no:cacheprovider native-tests/test_state_axis.py native-tests/test_state_compare.py` in the same isolated scratch environment. Both scripts passed and pytest reported 3 passed. The probes include late preparation failure, caller rollback, stale attachment, fixed and retained views, buffered edits, read-only refusal, and scalar comparison. These native probes used the same local Release extension copy as round one. The standalone Core rebuild and installed-wheel qualification are separate lane evidence.

| Prior finding | Status | Verification |
| --- | --- | --- |
| P3-1. The checked-in failure case faults before the first complete key | Open, non-blocking | `gyldan-engine/tests/query_test.cpp:628` is unchanged and still faults on the first key. The independent Reference and Native Shared probes passed a later failure after one accepted conversion. Closure requires a checked-in regression that faults after an earlier candidate has a complete key and asserts zero returned rows. |
