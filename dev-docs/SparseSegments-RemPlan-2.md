# Sparse segments amendment: triage and remediation plan, round 2

Lane owner, 2026-11-23. Inputs:
[SparseSegments-ReviewConsistency-2.md](SparseSegments-ReviewConsistency-2.md)
(C) and [SparseSegments-ReviewSafety-2.md](SparseSegments-ReviewSafety-2.md)
(S), both NO-GO on revision 4 (sha256 `fd7e3c02…36804e6`). Neither reviewer
found a new architectural root cause, so the two-round cap is not triggered.
This is the second and last remediation round allowed.

All changes are in one patch: revision 5 of
`dev-docs/SPARSE_SEGMENTS_AMENDMENT.md`, sha256
`62517df7548730f64534850b5ae2e756c0fde279d952e47ba562779ca7bc3c7b`, 1106
lines. No copy of revision 4 survived in the scratchpad, so there is no
r4→r5 diff file; the changed passages are named below.

## Blind convergence

- **Refault guard never reset:** C-P2-3 and S-P2-5, independently, with the
  same retry sequence.
- **D9's enforcement point unnamed:** C-P3-14 and S-P3-6.
- **A closed scope keeps its mappings / abandonment doesn't close the scope:**
  C-P3-12 and S-P2-6, from the publish side and the teardown side.

## Triage and dispositions

Every finding is a text fix inside a clause revision 4 added; none changes an
operator decision. S-P3-7 widens D9's drafting (explicit abandon on any thread)
to match the triage row, which named only write calls.

| ID | Disposition | Change in revision 5 | Closure test |
|---|---|---|---|
| C-P2-3 / S-P2-5 | fix | DESIGN rule 6: the refault guard covers one failure; cleared when a scope opens and when the mapping is restored. New FILES-74 POSIX test: three fail–abandon–restore–retry cycles on one page, and natively on full tmpfs. | Each retry is contained. |
| S-P2-6 / C-P3-12 | fix | FILES-74 "Opening, checking and closing": closing from another thread marks closed and releases the mappings at once; a closed scope holds no mapping for the handler or the refusal; the owning thread's discard touches only its own entry and mask, also at thread exit. MAP-96 "Abandonment closes the scope" before any unmap or read-only. D2: GEN-66 notes abandonment closes the scope. New tests: closed scope releases its mappings (owner idle and exited); Shared teardown after a failure, and with a preparation retry. | Teardown and later publish succeed without refusal. |
| C-P3-14 / S-P3-6 | fix | D9 "Where it is enforced": gyldan-generations refuses `Commit` write operations and publish from another thread with a named reason in GEN-66; "What it cannot catch": unchecked stores from another thread are uncontained (FILES-74); dependent texts listed. MAP-96 "One thread" and D2 follow. Test names a store into an object allocated earlier. | The refusal traces to a GEN clause. |
| S-P3-7 | fix | MAP-96 and D9: abandoning, explicit or by destruction, may run on any thread. New test: T1 exits, abandon on T2. | Lock released, another process commits. |
| C-P3-13 | fix | API table: `frozen_replay.h:563/580` is restart replay (`install_suffix`); the note and D4 limit the full-capacity copy to `install_suffix`; repair writes headers and used body only. | Labels match each site's `Purpose`. |
| C-P3-15 | fix | FILES-74: `check()` reports every mapping that was in the scope; the nested test uses a mapping in both scopes. | Test and rule describe the same set. |

Revision notes gain a "Revision 5" entry; the status line says revision 5.
