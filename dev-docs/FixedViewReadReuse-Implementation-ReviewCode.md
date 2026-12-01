# Fixed-view typed read reuse implementation — Code-AXIS REVIEW

**Review object:** DRAFT implementation at `225e7d962be4a8428ae024d1a1a4360e38dcb47c`, lock blob `7a311ab7f650e08bdff946ee4baa8551283f8145`. Target `main`, GyldanDB alpha.  
**Baseline:** Root `c91d0c1e4b154ab6400c42fbd350fcb4606780f9`. Python `5ee434b30c9946c109809b13dd773449c21fb2a7`. Shared Py `43b83528c210bd3f3b5d2256d94ac034d1219e03`.  
**Date:** 2026-12-01  
**Axis:** Code, covering interfaces, call graphs, and compatibility. Independent, adversarial, read-only. Filed verbatim by the lane owner.

**Verdict: GO** — Three nonblocking P3 findings.

---

## 0. Evidence base

Entry and exit checks matched the clean workspace, Python `d2b28b83283bddfc536f97dbc48a5e3f0300f228`, Shared Py `f2e3ef37d97d176c1f4afc6ce88191bf00ab8020`, and the unchanged Core Py and Engine pins. I inspected both first-parent diffs, the controlling proposal and verdict, the implementation note, the integrated tests, the native reference trace, and the benchmark. The main code paths were `objects.py:238–358,637–672,835–860`, `query.py:412–446`, and Shared Py’s `core_provider.h:425–452,729–776,1253–1268,1373–1490` and `core_provider.py:212–245,524–574`. I ran no builds, tests, or timings.

## Problem, requirement provenance, and scope

The operator authorized eliminating repeated native capture and transaction polling on warm fixed typed reads, preserving live visibility and lazy references, and measuring the integrated Windows Release path. The accepted probe demonstrated the costs on the existing backend. Provider receipts and typed retention address distinct ownership boundaries because two typed owners can share one backend and token. The Python and Shared Py changes stay within the authorized components. Core and Engine remain reference contracts. The implementation requires no new public entry point, dependency, or storage change.

## 1. Findings

### [P3-1] Closing a suspended inner scope from a copied context hides the outer scope

In `objects.py:238–276`, enter an outer scope, advance a generator that enters an inner scope and yields, then run `copy_context().run(generator.close)`. Exit retires the inner entry, but the cross-context reset cannot remove it from the source context. The next warm read there falls back despite the outer scope still being active. This violates the restoration rule in `FixedViewReadReuse-Proposal.md:11` and costs reuse for the rest of that outer scope. Allow the entering context to recover a valid outer entry beneath a retired inner entry. Add this sequence to the nesting test and assert a scoped hit in the original context and ordinary reads in the copy.

### [P3-2] Provenance qualification never reaches the provider rejection checks

`test_fixed_read_scope.py:215–260` installs each negative candidate only into `cache`. The separate retained-entry check at `objects.py:648–652` rejects every candidate before `core_provider.py:231–244` sees it. The test could pass with the provider receipt and selector checks removed. Keep the facade alias test and exercise the provider proof independently with a matching genuine reading, a matching-token counterfeit, a foreign backend or session, and a genuine wrong-selector reading.

### [P3-3] The accepted qualification wording counts lookups on warm native token hits

`FixedViewReadReuse-Proposal.md:23,39` and `FixedViewReadReuse-Verdict.md:44` call for a target lookup per access. The ordinary native reading returns on its warm token match before describing the target. The archived trace and `test_fixed_read_scope.py:609–618` show two ordinary `reading` calls, with a target lookup only on the first. Record the qualification correction explicitly and check both counts. The existing implementation preserves reference parity.

## 2. Invariant analysis

The native proof checks fixed pinning, pending revision, transaction UUID, and migration vocabulary. The provider receipt and facade retention protect separate identities. Current wrappers, collections, and reference fields follow ordinary reads. A cache hit still goes through class and schema acceptance and normal decoding. Query traversal preserves the pre-query poll and checks scope eligibility at each step. The omitted polls keep the process and connection guard, and operation failures retain the existing staging path.

## 3. Risks and next action

The benchmark alternates order, times admission and exit, checks results, and counts native calls separately. Its same-binary baseline measures the scope’s incremental effect. It does not measure the fixed-path bookkeeping cost against the predecessor. Complete the independent Release qualification before claiming measured performance.
