# Typed schema reuse design review verdict

**Accepted for implementation on `main`, targeting GyldanDB alpha.** The consistency and safety reviewers both returned GO on the corrected design and feasibility evidence at `5fb487a25f6d13a2e8b196b52627bded95aba80e`. The probe runs on the current local main Windows x64 Release baseline, workspace `6e3f577918221867bc737cc1203179a56c04ccf0`. The [proposal](TYPED_SCHEMA_REUSE_PROPOSAL.md) records the precise component revisions and production qualification requirements.

| 2026-12-01 review | Consistency | Safety | Disposition |
| --- | --- | --- | --- |
| Initial design `3022c38dbe654b14422c4363652f48b68f3d75bf` | [NO-GO](TypedSchemaReuse-ReviewConsistency.md) | [GO](TypedSchemaReuse-ReviewSafety.md) | One P2 and three P3 reports. Two P3 reports independently identified the same retention claim. |
| Corrected design `5fb487a25f6d13a2e8b196b52627bded95aba80e` | [GO](TypedSchemaReuse-ReviewConsistency-2.md) | [GO](TypedSchemaReuse-ReviewSafety-2.md) | All findings closed in one remediation round. |

The [remediation](TypedSchemaReuse-RemPlan.md) made the provider-specific warmup attainable and corrected rounding and retention wording. The [untimed diagnostic](typed-schema-reuse/check_paths.py) exercised the public rollback path in both arms on both providers. Four existing point-metadata cases also passed in both arms using fresh Shared Py catalogs. They covered inheritance and references across views, pending-only classes, recursive references and absent identities or closed handles.

On the Intel Core Ultra 9 275HX, Windows build 26200, CPython 3.13.5, the median paired reductions were 40.50% on point reads and 43.91% on scans. The recorded native extension SHA-256 matched the local Release output, `31e5451a1267365e36d69a281c968394c31ba95e0e5e78e589817b042792356a`. Each arm returned the expected two scalar values for every record. The read index was enabled and warm throughout timing. [Raw results](typed-schema-reuse/provider-results.jsonl) · [Summary calculation](typed-schema-reuse/summarize.py)

This decision accepts the bounded two-layer design and the Windows fixture measurement. Implementation and integrated correctness, retention and performance qualification are subsequent work on `main` for alpha. The proposed criterion for reporting “roughly 40%” is at least 35% elapsed-time reduction on each workload, with its paired interval’s lower endpoint also at or above 35%.
