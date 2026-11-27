# Order By review remediation

Target `main` for GyldanDB alpha. Both axes reported NO-GO on
`5fb151dfab4f86e646555d8d6f3a5ebbdd819d72`. Apply one revision to the
proposal and implementation plan. The corrections define page and
service contracts. The runtime and production client remain outside
this documentation change.

| Finding | Disposition | Closure witness for the implementation gate |
| --- | --- | --- |
| Consistency P2-1 and Safety P2-1 | Require reproducible committed pages. Refuse a capture when the authorized page domain cannot be evaluated without transient conversion. Apply the same policy to scan, seek, projection and reference oracle. Ordinary fixed queries retain migration behavior. | At an unchanged version vary external converter input between fresh fixed handles. Both providers refuse the page without invoking the callback or issuing a key. An ordinary fixed read still supports transient evaluation. Repeat after materialization using a current capture and verify exact continuation. |
| Consistency P2-2 | Apply the server's exact row authorization before anchor, comparison, truncation and lookahead. Admit whole-handle visibility or a qualified exact captured typed restriction. | With ordered A/B/C and only A/C visible, size two returns A/C with `has_more=False`. Seek to hidden B and to an unknown ID and compare the refusal. Reject an unrepresentable restriction at admission. |
| Consistency P2-3 | Define immutable page entries as IDs and order keys. Read any service projection from the same captured view and include it in change detection. | Capture then commit sort and non-sort updates. Verify the old entries and pinned readings, then publish a projection-only change in a new replacement. |
| Safety P2-2 | Make authority verification independent of commits. Bound stale display with a server and client lease, and retire outputs and keys on loss or expiry. | Revoke and restore scope on an idle version with a blocked stream and a buffered renewal. Verify hide-on-expiry, refusal of previous keys, and a fresh authorized snapshot at the same data version. |
| Safety P2-3 | Authorize observable rank and boundary behavior before executing or serving a page. Keep opaque external keys for unreleased raw values. | Change restricted sort values with unchanged public projections. Verify refusal for unapproved ranking across all page and watch entry points, then check token confidentiality for a permitted rank-only grant. |
| Safety P2-4 | Bind in-process keys to runtime database identity and external tokens to a service registration generation tied to the actual open source. Retire on reopen, replacement or service restart. | Use two copies with equal persisted IDs and version coordinates and different key values. Reject fixed and live keys across copies and after registration retirement. |
| Safety P2-5 | Charge provider-retained memory across completed jobs. Establish a live cache policy with retained-byte bounds or a qualified cache-off path. | Sequentially visit distinct large keys below entry-count eviction. Measure retained bytes after jobs settle and foreground latency, then demonstrate bounded memory or plan refusal. |
| Consistency P3-1 | Add a cold subscription, read, close and reconnect example using the saved boundary. | Move or delete the original anchor and deliver a late packet from the retired subscription. Reconnect at the saved boundary and reject the packet. |
| Consistency P3-2 | Add Core, Engine and Query contract reconciliation to G0/G1. | Verify the resulting clauses give the baseline page one owner, preserve plain listing behavior and make ordered index use conditional. |
| Safety P3-1 | Add stalled storage, queued work and blocked delivery to the drain test. | Trigger drain during commits and storage contention. Measure deadline and foreground availability. Verify refresh scheduling stops and permits stay owned until work has stopped. |
