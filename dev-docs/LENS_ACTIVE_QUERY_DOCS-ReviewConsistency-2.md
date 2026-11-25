# LENS_ACTIVE_QUERY_DOCS — CONSISTENCY-AXIS REVIEW, ROUND 2

- Review object `2928cf011a7f5a49ad37c4a698b6a597473895eb`
- Baseline round-one candidate `19dede975ec4cd904f88fdf3c2fb7cf69fbcfdeb`
- Date 25 November 2026, Sydney
- Axis Consistency
- Verdict **GO** for `main`, alpha
- Open findings P0 0, P1 0, P2 0, P3 1

## Prior-finding closure

| Finding | Status | Closure evidence |
| --- | --- | --- |
| P2-1 Backward watch deltas | Closed | The example compares ordered layer identities and coordinates, ignores equal or older targets, and bridges strictly forward gaps only. Incompatible ancestry and unavailable history lead to a fresh snapshot. The pinned probe passed both delayed-startup and delayed-resume cases, including verification that the older delivery leaves the persisted checkpoint byte-for-byte intact. |
| P2-2 Incompatible install path | Closed | The guide gives matching alpha source and wheel routes, names the extra Reference package, supplies import checks, and distinguishes supported native creation from use of an existing prepared catalog. The Reference probe passed in the fresh source environment. The Native CLI passed against a prepared catalog. |
| P2-3 Cancellation consumes delivery | Closed | The guide and reference distinguish cancellation before settlement from cancellation racing delivery. The probe reproduced both outcomes, then recovered the settled version through a new direct cursor with `include_initial=True` and no intervening commit. |
| P2-4 Collections omitted from graph projections | Closed | Both projection levels are explicitly keyless. The reference supplies a keyed read at the delivered version. Both providers passed the exact keyed snippet and a metadata-only update after editing a collection entry. |
| P2-5 Reference capture requirement | Closed | `evaluate_set` is identified as provider-neutral even on Native Shared. The docs teach a fixed Core view for a coherent committed result. Both provider probes kept values, metadata and version consistent across a writer commit during Reference evaluation. |
| P3-1 Reader ownership | Closed | `open_reader()` is documented as retaining its own session independently. The explicit Catalog context is the deterministic cleanup route. The probe verified independent closure through the public contexts. |
| P3-2 Fixture setup and evidence | Closed | The validation entry records `GYLDAN_SHARED_PY_FIXTURE`, matching runtime paths and the targeted suite command. It distinguishes supplemental owner probes and browser source inspection from the pytest result. |

## Changed-range analysis

`git diff --no-index` between the two candidates identified four changed files. The component graph guide adds setup, guarded checkpoint application, re-snapshot recovery and cancellation guidance. The component Python reference adds capture, keyed projection and lifetime guidance. The separate site overview carries the same forward-version and authorization rules, and its validation record adds fixture setup and evidence qualifications. Navigation and discovery stayed intact. The remediation changes are within the requested documentation scope.

## 0. Evidence base

Both isolated checkouts were clean at the declared SHAs. All ten live repository HEADs matched the revised `TUPLE.json` at entry and exit, including `gyldan-core` at `0e13d2fcdb8fc156f8be36fa290d1e470c9c933c`. I read `DRAFT.md`, `REMEDIATION.md`, the revised candidate, and the pinned relevant runtime and application sources.

From the workspace root, I ran `checks/lens-active-query-check.py` from the exact revised snapshot using the Git Bash stage and environment in `candidate/gyldan-docs/VALIDATION.md`, with `GYLDAN_LENS_REVIEW_SNAPSHOT` set to the review directory. It passed the Reference guide, Native CLI, keyless projection and keyed reads, fixed-view interleavings, startup and resume skew, duplicate and quiet gaps, incompatible and unavailable history, both cancellation cases, and independent cleanup. I also ran the probe with `--reference-only` in the fresh source-installed review venv and it passed. The lane owner separately reported a complete pass of the same probe on the fresh source-installed Native Shared build against an existing prepared catalog. The 42-case run, 13-case focused rerun, site builds and browser checks remain author-reported evidence. Fresh native database creation was outside the executed validation route.

### Problem, requirement provenance, and scope

The user requested fuller examples, active UI corner cases grounded in Gyld, and independent review. The revision supplies usable examples around the existing API, narrows guarantees to observed runtime behavior, and adds consumer recovery. Both the watch and cancellation races are handled through existing public calls. These remedies require no changes to provider, client, storage, release or deployment code.

## 1. Findings

### P3-3 — The prepared-catalog prerequisite omits the example’s title writes

**Location:** `candidate/gyldan/docs/graph-queries-and-watches.md:127–134, 228–237, 278–289`.

**Invariant and reproduction.** A prepared catalog meeting the stated prerequisite should support the example’s operations. The guide asks for a writable catalog with a `Book` concept and a string `title`. The script also creates a `Book` using only `title="Emma"` and then writes `"Emma (revised)"`. A `Book` concept with a string `title` whose validator rejects `"Emma"` meets the stated prerequisite but refuses the creation. The linked *Concepts and objects* schema and the qualified prepared fixture support both writes.

**Correction and closure.** Specify that the prepared catalog must use the example schema or accept both demonstrated title writes, including title-only creation. Verify the prerequisite against a catalog whose title validator rejects the sample value and against the qualified fixture. This is a bounded setup clarification for `main`, alpha.

## 2. Invariant analysis

The watch consumer now examines complete coordinates before touching the cache, checks the applied base, and fetches a full forward delta only when it can bridge a legitimate gap. The tracked iterator can still produce a stale notification, as the deterministic probe demonstrated. The example protects the applied rows and checkpoint at the consumer boundary.

The revised reference consistently separates Native Shared capture, provider-neutral evaluation on a fixed view, scalar projection and keyed reads. Closure and cancellation guidance agrees with the tested provider behavior. The application guidance treats authorization, selection identity and data version as independent conditions. The Gyld descriptions still distinguish the Concepts custom projection from the saved-lens runner’s tracked scans.

## Surface walkthrough

The guide now gives a reader concrete development install commands and import checks before the examples. It proceeds from a fixed Reference query to native watching with options for a supported creation environment or a prepared catalog. The checkpoint example covers empty snapshots, delayed observations, resume and recovery. The separate site describes the same application contract and links the component’s operator and lifecycle reference.

## 3. Risks and next action

The blocking findings are closed. The documentation is approved for `main`, alpha. P3-3 can be corrected as a setup clarification. The underlying provider ordering and settlement races remain reproducible runtime observations suitable for separately scoped work.
