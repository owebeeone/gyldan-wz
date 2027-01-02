# Threshold review decision

Accepted at `2fe863ca320b8d8cfd610f6c33c4399dce6b86e9` after
[Code](BEYOND_MEMORY_TRANSACTIONS_THRESHOLD-ReviewCode.md) and
[State](BEYOND_MEMORY_TRANSACTIONS_THRESHOLD-ReviewState.md) reported GO.
One round, no findings. Scope limited to [the threshold checkpoint](BEYOND_MEMORY_TRANSACTIONS_THRESHOLD.md).
Target main, next alpha, proposed RC3. No backport.

Windows Release passed engine.stream_recovery, shared.public_api,
shared.stream_workspace, shared.stream_pipeline, both source rules and
eight test_transaction_memory.py cases. The committed metric fixture
confirmed 3,576,000 encoded and 3,744,992 journal bytes.

Supplementary single-run measurement of a temporary native fixture with
scratch enabled and file opens counted, using the same shape and fresh UUIDs.
Elapsed time includes process startup, staging, commit, capture, replay and
cleanup. 64 MiB used zero scratch files in 3.61 seconds. 8 MiB used three
in 13.74 seconds. Both recovered 40,000 effects. These illustrative timings
exclude mapped model work and do not establish application latency.
Keep the 8 MiB general default provisional and qualify session routing,
mapped publication and whole-process limits before release.
