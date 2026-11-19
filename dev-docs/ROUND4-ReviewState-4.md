# Round Four GCI probe recovery — State-axis re-verdict

**19 November 2026 · Alpha on `main` · GO for R4-004 / State P2-4**

The GCI diff SHA-256 matched at entry and exit: `126b8f47b0e3a70c9b042a3bec750871bb9ec361930805b78b08adc4d41a8487`. This was a read-only source review. I ran no builds or tests.

**P2-4 is source-resolved.** The worker atomically records the exact probe path before creating it. Interruption before record publication leaves no live probe. Interruption after publication leaves a record whether the probe is absent, partially created, or partially removed. On retry, the worker holds the cache lock and removes the recorded path before staging. It clears the record only after the directory is gone. The interrupted probe therefore cannot prevent the later directory-to-file transition from the original finding. [Probe ownership and cleanup](../gyldan-gci/src/gyldan_gci/worker.py#L144), [startup recovery](../gyldan-gci/src/gyldan_gci/worker.py#L250), [cache lock](../gyldan-gci/src/gyldan_gci/worker.py#L598)

The regression leaves a probe at the interruption point and verifies that retry removes it while preserving the prior manifest and a repository-owned lookalike. A separate regression covers file-to-directory and directory-to-file transitions. The correction uses the existing cache ownership and locking boundary. [Regressions](../gyldan-gci/tests/test_gci.py#L462)
