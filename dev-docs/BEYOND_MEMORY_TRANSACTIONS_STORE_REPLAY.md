# Apply ordinary store writes from the production replay directory

Target main, next alpha, proposed RC3. No backport. Review draft.

The preceding directory checkpoint pages the effect order but the mapped
receiver still built a second in-memory copy of every decoded store value.
For a transaction consisting solely of ordinary effective SetStore rows,
retain the already validated immutable directory in the private candidate.
Apply a single record at a time at the physical store write point before
publication metadata and storage commit. Existing slot validation enforces
last-write decisions, including later dropped operations. A failed visit
must reach candidate abort and leave the pinned plan repeatable.

## Eligibility

Classify retained rows while Engine validates the source, before receiver
preparation. Only a directory-backed ordinary transaction, with no map
activations and no retained creation, property write or migration receipt,
can defer the visit. The reserved property constant is shared with
migration metadata. No store selectors contribute to property history.
The full prospective model, migration and activation checks are unchanged
for mixed or reserved changes. Receivers without the deferred method still
receive the existing record callbacks. Fresh rebuild and incremental
catch-up use the same Engine receiver.

## Evidence required

Windows Release Engine replay, Shared native replay and engine recovery,
and source rules. Check the actual mapped result of 320 keyed overwrites,
a zero-threshold incremental change, receipt exclusion, and abort and retry
for failed input. Record final execution evidence in the verdict.

This removes a receiver vector for one production path only. Mixed
properties and creations, the mapped retry log, encoding 5 commit documents,
live staging and global memory qualification remain open. No persistent
format change or claim of an end-to-end memory bound.
