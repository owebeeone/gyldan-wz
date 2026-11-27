# GyldanDB alpha Order By publication — Code-axis review

**Review object:** Committed ordinary Order By publication on `main` for GyldanDB alpha, workspace `4463458fdcd4d9d2b3427098b349dd8e4a2a7225..0970d7a1f32585874c55a6b5d60f3087e32404cd`. Controlling draft `dev-docs/QUERY_ORDER_BY_IMPLEMENTATION_PLAN.md` at the latter commit.
**Baseline:** Committed member sources were read with `git -C <member> show <sha>:<path>` and compared with `git diff <old> <new>`. The changed member ranges are listed below. The 23 other exact member pins are the identical entries in `gwz.conf/gwz.lock.yml` at the two root revisions.
**Date:** 28 November 2026, Australia/Sydney.
**Axis:** Code and Python Surface. Independent, adversarial, read-only. This report relies on this axis's evidence alone. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P2 blocks. Two new P3 findings and three prior Code P3 findings are nonblocking. I pre-commit to GO on a revision that resolves P2-1 as specified.

---

## 0. Evidence base

| Member | Baseline | Publication |
| --- | --- | --- |
| gyldan | `355bf9146965bd9dade35043ed7095028797fe86` | `8d0bd0eb832eca8221a1a1c2e050ac3ff47a3407` |
| gyldan-core | `71186a4d894bafd29e9e8936fee74ace70360c14` | `0fd27a60f2f5418c551a90b93afe76609a3682bd` |
| gyldan-core-py | `ac1e99c74991fd45c1e510c9e46646759b0a5347` | `1d17aa854b30cbdf69137f86bf0eb414f2b2e87a` |
| gyldan-engine | `577877b2bcbda54531335d95b31e9946b554e60a` | `95027e889dd89d01be68b3bad4c19d47066aa3eb` |
| gyldan-python | `4f74c8e0bdac077507726918d25249f829796122` | `609ff8a301642686d25c3f10b2866188b4fc8722` |
| gyldan-query | `88161fc32c60a0a944f27cbdde1fef0d5344a919` | `f11ebf1112077221d76ea7b4ce0bfa2e029b08be` |
| gyldan-shared-py | `0dd5027bae55b740ab7dc5795023d2b65af791a6` | `ae395cd022b576fe53fa1dacd60929f8dec8e932` |
| gyldan-test-py | `6f188e1d828ee81cc05e8130206d15f9e2e7b874` | `eb691d5938843965350df64994440ba9e6131726` |

- At entry and exit, `gwz status` reported `On branch main`. A Python stdin check ran `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD` and `git status --porcelain=v1` at the root and all 31 members. All 32 SHAs and branches matched the review tuple and all porcelain outputs were empty.
- Before opening plans or implementation, I read the committed `gyldan/docs/queries.md` in full, including the ordering section at lines 44–65 and the transaction and history guidance at lines 132–164. I then traced Core `handle.h` 109–119 and 369–381, `query_order.h` and `query_binding.h`, Engine `database.h` 3093–3106 and `query.h` 22–132, 267–393 and 405–460, Core Py `query.py` 31–49 and `interfaces.py` 237–243, Shared Py `core_provider.py` 362–371 and native `core_provider.h` 1041–1071, Reference `queries.py` 103–312, and object `query.py` 116–145 and 370–449. I checked the requirements and the common conformance fixture against those paths.
- I compared the exact changed member path set and all 22 product blobs with `FILES.json` and sealed `candidate/` at `39d165969c70068e96aa7b1a0750fedb8eb9a1e4`. Eighteen committed blobs match byte for byte. Four differ only by sealed CRLF versus committed LF, and all four publication paths declare `text=auto eol=lf`. The manifest digests and the normalized blob comparisons matched. The root diff carries the reviewed documents, lock pins and generated integrity marker. I compared the current proposal and plan with the files at G0 commit `898992108b89337baedebd75ec9a0383977300d9` in its isolated checkout and confirmed the stored G0 bundle advertises that commit. Local link targets and Markdown heading anchors resolved. P3-2 records stale source-line targets.
- From the workspace root with `PYTHONDONTWRITEBYTECODE=1`, I ran `gyldan-shared-py/build/native/python-checks/environment/Scripts/python.exe -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-test-py/tests/test_query_conformance.py gyldan-python/tests/test_probe_queries.py` with the cursor verdict's source `PYTHONPATH`. All 28 passed. In the cursor verdict's installed Release environment I ran `gyldan-shared-py/build/bpw/python-checks/Release/environment/Scripts/python.exe -m pytest -q --import-mode=prepend -p no:cacheprovider gyldan-shared-py/tests/test_core_provider.py gyldan-shared-py/tests/test_migration_live_binding.py -k 'ordered or order_by'`. Two passed and 86 were deselected.
- Two Python stdin probes using the same installed interpreter used Reference `MemoryStorage` and Shared temporary native fixtures. One compared both providers with an independent stable sort in 13 cases, checked four invalid order inputs and checked an ordered retained cursor across a pending edit and rollback. The other reproduced P2-1. I also executed all five Python blocks in the concepts guide and all seven in the query guide, in order against the installed native package in a fresh temporary directory. The examples produced the documented results, including Dune before the edit and absence in the live filtered query afterward.
- The existing verifier logs report 59 Core CTests, 187 installed Shared Py passes and eight skips, 292 Reference passes and one skip, and 141 object Python passes. The cursor verdict records one Engine query CTest pass. `.gwz/order-by-first-result.json` records the 300-record first-result comparison. I inspected the logs and ran the focused tests above.

## Problem, requirement provenance, and scope

The operator requested ordinary query ordering, publication to `main` for alpha and a review of the committed result. Before the change, query iteration used listing order and `first()` chose the first listed match. A provider-level request is directly feasible through existing Core `find`, and the observed valid-case probes confirm it works without additional infrastructure. Sorting object wrappers would use live or defaulted attributes and could rank values from a different view than the predicate. Keeping validation, ranking and matching in the provider preserves stored-value and capture semantics. The Core test-stub update is needed to exercise the standalone Core target. The older stub's `create_handle` override also had to match the already-pinned virtual signature for that target to compile.

The eight changed members cover the guide, public request and requirements, runtime evaluators, Python bindings and tests. The root records the scope and pin updates. The remaining members are reference-only. The range introduces no stored format, journal event or compatibility layer for earlier alpha revisions. The scan-based ordered cursor meets the ordinary outcome without taking an index, page transport, scheduler or Gyld client work as a prerequisite. The G0 clarifications distinguish the complete candidate scan from page-key retention and explain the future qualified seek and refresh costs. They retain the ordinary ordering contract, page-result precision, converter-free eligibility and live-service gate. G1 page coverage and G3–G5 remain future checkpoints, including Raspberry Pi qualification at native live activation. No external prerequisite blocks ordinary ordering. P2-1 requires a localized Core Py boundary correction.

## 1. Findings

### [P2-1] Core Py accepts malformed terms that bypass constructor validation

**Location** `gyldan-core-py/src/gyldan_core/query.py:32–49`, with callers at `gyldan-shared-py/src/gyldan_shared/core_provider.py:365–370` and `gyldan-test-py/src/gyldan_testing/queries.py:156–168,258–264`. The common `_query_order` validates the tuple and checks `isinstance(term, SortTerm)`. It assumes any accepted term went through the base dataclass's `__post_init__`. Native's bridge independently requires an actual Python boolean for descending, but its caller already maps any missing placement other than `"first"` to `"last"`.

**Reproduction and impact** Define a public `SortTerm` subclass with `def __post_init__(self): pass`. Create two rows with concrete numeric `rank` 1 and 2 and call `handle.find(concept_id, Condition.all_of(), order=(CustomTerm("rank", 1),))`. Reference returns ranks 2 then 1. Native Shared raises `NotAcceptable("invalid_query_order")`. With `CustomTerm("rank", False, "middle")` both return rows and silently use missing-last ordering. These were observed through the installed Core Py API on both providers. The request shape requires a boolean direction and one of two named placements. A malformed request can therefore return a plausible result in the oracle while failing in production, or be silently reinterpreted by both.

**Correction and closure** Validate fields at the common request boundary before selecting a provider, reusing the base field rules without dispatching to a subclass hook. Add provider-neutral cases for the two terms above, checking the same named refusal and no cursor delivery on both providers. Keep successful valid-term and empty-order cases. Rerun the two original counterexamples against the revised exact tuple.

### [P3-1] Core Py provider requirements still give the unordered-only find signature

`gyldan-core-py/dev-docs/REQUIREMENTS.md:217–228,523–525,582` describes the provider protocol while omitting the order option, term type and default. An implementation written from that contract can satisfy the documented two-argument call and fail on an ordered object query, which calls `find(..., order=...)`. Update the requirements and mapping to describe the typed keyword option and empty default. Check that the documented signature corresponds to the shipped ABC and that the common provider example can issue one ordered query from the documented declarations.

### [P3-2] Proposal source links now point away from the paths they describe

`dev-docs/QUERY_ORDER_BY_PROPOSAL.md:25–27,77–78` uses line anchors from a research checkout with relative paths that resolve in the publication checkout. At the publication tuple, `gyldan-python/src/gyldan/query.py#L340` starts unrelated Python condition syntax, `gyldan-engine/include/gyldan/engine/query.h#L265` is a closing brace, and `gyldan-test-py/src/gyldan_testing/queries.py#L40` is an import. The files open, but the links lose the evidence for the stated call chains. Point the baseline claims at the pinned research sources or refresh the anchors and explicitly label the current sources. Recheck each target against the named function in the chosen revision.

## 2. Invariant analysis

### Python Surface

The first-day route is discoverable from the guide. Install and create the example database through the linked concepts guide, obtain the generated class from the desired handle, compose `order_by` with `where` and call `first()` or iterate. The guide names missing-last as the default in both directions, shows how to reach method-name collisions using item access, states the ascending UUID tie-break and full candidate-scan cost, and identifies the fixed-view route. The operation produces a new query. The method help states that a second call replaces the order, and the guide documents the zero-term clearing call. No persistent operation or install/undo counterpart is needed for a query modifier. Existing object identity and live reads remain governed by the owning handle.

### Query path and captures

The Python object layer binds terms to generated class/view facts and resolves stored property names prior to transport. The native entry owns the typed sort terms, obtains one matching reader, and uses that reader for predicate and raw sort slots. Both implementations inspect visible derived bindings even when no rows match. Engine filters concept records that are application instances of a concept-derived type. Reference includes actual built-in-concept instances with no ordinary rows when an order is requested. Concrete keyless scalar families and the empty-result invalid-field refusal held in the reviewed paths. Compatible derived result metadata is covered by the Engine test. I did not construct an independently incompatible empty descendant at this tuple.

Native preserves candidate identity and class metadata through ranking. It keeps per-candidate matching on the unordered cursor and prepares the complete ranked result before the first ordered row. Reference retains its existing unordered behavior, including eager evaluation on the ordinary non-migration route and lazy matching in the migration cursor. The ordered migration tests passed through explicit transaction staging and rollback. The comparator probes covered signed and integer zero, infinities, NaN, absence, exact values near `2**53`, large signed bigints, and ASCII, multibyte and supplementary text. Both providers followed the independent order and kept UUID ties ascending. Missing placement was independent of direction. Captured rank order remained stable across an intervening pending write and rollback.

### Prior Code P3 disposition

| Prior finding | Current evidence and disposition |
| --- | --- |
| Auxiliary patch omitted the new Core header | The auxiliary Core patch still omits it. The product commit and 22-path manifest contain it, and the filed cursor verdict explicitly documents the reconstruction boundary. |
| Shared fixture misses comparator boundaries | The sealed fixture is unchanged. The independent valid-case probe backstops bigint, signed zero and Unicode for this review. Durable common coverage and a physical null fixture remain open. |
| Incompatible empty derived binding lacks a test | The sealed fixtures are unchanged. They cover compatible derived rows and invalid base bindings. An incompatible derived-only witness remains open. |

## 3. Risks and next action

Ordered `first()` carries the full scan and ranked-row memory cost. The measured 300-record benchmark is fixture evidence for that ordinary path. The product guide discloses the scan, and future bounded and live checkpoints retain their own admission and qualification criteria.

For `main` targeting GyldanDB alpha, correct shared Core Py order validation and rerun the two P2-1 counterexamples with the focused provider qualification before accepting the committed publication.
