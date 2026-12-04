# Mixed parent handles aggregate remediation

State review of `471ed74e2f20c3251eb7afe7f98d06f7f23653ed` found one P2.
Target `main`, GyldanDB alpha. The integration branch remains unlanded.

Transaction validation must enumerate committed schema keys using the
causal winner for each key. In a mixed view, an earlier physical binding
can lose to a tombstone from a later occurrence. Listing the old binding
and then reading the winning tombstone makes a valid schema edit fail
with a damage error. The inverse can make validation miss a binding
restored by a later causally dominant occurrence.

Closure covers both cases, ordinary schema edits, and a value write
using the effective binding after replay. The first-attachment race
stays [open and deferred](DETACHED_DEFINITION_ATTACHMENT_RACE.md).
