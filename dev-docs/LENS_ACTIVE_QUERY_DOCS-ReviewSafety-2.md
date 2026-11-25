# LENS_ACTIVE_QUERY_DOCS — SAFETY-AXIS REVIEW, ROUND 2

**Review object** `2928cf011a7f5a49ad37c4a698b6a597473895eb`  
**Prior review object** `19dede975ec4cd904f88fdf3c2fb7cf69fbcfdeb`  
**Baseline** `gyldan` `b41397dcd4ba5ee6741c9f136de34443ac9111cb`, `gyldan-docs` `d671a4252a701e4cb55a7b6015b6d36fd21c34df`, and the referenced revisions in the round 2 `TUPLE.json`  
**Date** 25 November 2026, Sydney  
**Axis** Safety  
**Target** `main`, GyldanDB alpha  
**Verdict** GO. 0 P0, 0 P1, 0 P2, 1 P3. All four prior Safety findings are closed.

## Prior-finding closure

| Prior finding | Disposition | Evidence |
| --- | --- | --- |
| P2-1 — Delayed startup or resume could regress a saved checkpoint | Closed | The revised helper ignores equal or older destinations with matching ordered ancestry, rebases only to a strictly forward target, and requires a fresh snapshot for incompatible ancestry or unavailable history. I ran the pinned probe. It reproduced a Native Shared backward patch after both startup and resume, confirmed the saved bytes stayed intact, then applied the next selected forward change across an unrelated commit. The probe also forced incompatible ancestry and unavailable history and confirmed fresh snapshot recovery. |
| P2-2 — Direct read cancellation had an unconditional no-consume guarantee | Closed | The guide and reference distinguish cancellation before settlement from cancellation after cursor advancement. The pinned probe reproduced both orderings and recovered the settled version using the documented `include_initial=True` route without another commit. |
| P2-3 — Checkpoints and stale display lacked an authorization invalidation rule | Closed | The guide and overview bind checkpoints to verified authority and visibility. They require hiding rows and provenance, retiring the subscription, invalidating its checkpoint for reuse, and discarding buffered frames on scope loss, even at the same data version. I traced the browser behavior against the pinned source. The author reports a passing gateway isolation test. |
| P3-1 — The Windows run did not qualify the watch example’s fresh-creation prerequisite | Closed | The guide distinguishes creation-capable setup from opening a prepared catalog and gives CLI selectors for it. The validation entry confines the Windows result to a seeded catalog. The pinned probe passed the documented CLI against that route. |

## Changed-range analysis

I compared the two `candidate/` directories with `git diff --no-index`. The remediation changes four files: the component graph guide and Python reference, and the separate site’s active-query overview and validation record. The changes cover setup and projection semantics, monotonic checkpoint application, recovery after cancellation or unavailable history, reader ownership, and authorization invalidation. The checkout changes between rounds are recorded in the new tuple. The candidate-to-candidate comparison isolates the remediation from that checkpoint.

## 0. Evidence base

Both isolated snapshots were at their designated commits and clean before and after the review. All ten repositories listed in the new `TUPLE.json` matched their expected HEADs at both checks. I inspected the revised Markdown, `REMEDIATION.md`, workspace instructions, the pinned C++ graph implementation, the Core Python monitor and watch implementation, and the Gyld browser and server references. No candidate files were edited.

I independently ran the pinned probe in Git Bash from the workspace root, using the environment exports recorded in `candidate/gyldan-docs/VALIDATION.md:94–103`, with these additional commands.

```bash
export GYLDAN_LENS_REVIEW_SNAPSHOT='C:/Users/gianni/AppData/Local/Temp/gyldan-lens-doc-review-xic3qyfd'
"$python_check" "$GYLDAN_LENS_REVIEW_SNAPSHOT/checks/lens-active-query-check.py"
```

The probe exited 0. It verified the Reference guide, the Native Shared CLI on a prepared catalog, keyed reads and metadata changes on both providers, fixed-view evaluation under an interleaved write, startup and resume ordering, duplicate and skipped bases, unavailable history, cancellation and recovery, and independent reader cleanup. I did not rerun the reported full provider qualification, site build, or gateway test. I did not run the browser application or qualify Windows fresh native creation.

### Problem, requirement provenance, and scope

The user requested usable examples for graph queries and watches, coverage of corner cases, and an explanation grounded in Gyld’s active UI queries. The baseline omitted an end-to-end applied checkpoint and left gaps around stream movement and scope changes. The candidate demonstrates the supported consumer-side recovery using existing APIs and records the constraints in the guide and discovery page.

The changed documentation stays within `gyldan` and `gyldan-docs`. The setup instructions describe development wheels and existing source builds. No new provider, application, or infrastructure dependency is necessary for the requested outcome. The provider ordering and cancellation limitations remain relevant to consumers and are handled through the revised guidance.

## 1. Findings

### P3-1 — The prepared catalog also needs to accept the example’s writes

**Location** `candidate/gyldan/docs/graph-queries-and-watches.md:127–135, 228–237, 278–288`.

**Invariant and reproduction** A catalog meeting the stated setup should support both demonstrated book writes. An existing catalog can be writable and define `Book.title` as a string while a field validator rejects `Emma (revised)`. The alternate setup meets the stated type requirement, yet the second transaction fails before the resume demonstration.

**Impact** A reader selecting an existing catalog based on the stated prerequisites can run the snapshot and live example and then stop at the disconnected write. The documented sample schema and the seeded, qualified route both accept the writes.

**Correction and closure check** Specify that a prepared catalog needs the sample schema or a compatible schema that permits creating a `Book` with only `title` and updating that title to the demonstration value. Check this wording against the existing successful CLI probe and a prepared schema whose title validator rejects the revised value. This finding is nonblocking.

## 2. Invariant analysis

- **Startup, resume, and checkpoint order.** A live reader can still get ahead of the observation cursor. The revised consumer compares destinations before applying or rebasing and only writes checkpoint bytes on an accepted transition. The ordered comparison checks every layer UUID and counter. The same resolved reader and change handle are checked explicitly in the example. Empty initial snapshots replace prior state, and silent intermediate changes do not require the consumer to invent a delivery.
- **Cancellation and cleanup.** A cancellation before future settlement leaves the notification available. A cancellation after settlement can advance the position unseen. Reopening with an initial observation recovers a current exact view independently of a new commit. The query example closes its async generator, reader session and change handle through their owning contexts.
- **Authorization without a data commit.** If authority changes or the server refuses the old scope while a delta and provenance frame are buffered, the documented consumer retires the old subscription and hides both cached datasets. Matching version values do not reinstate those frames. The pinned Gyld browser validates `selectionRevision` in `concept-watch.ts:17–41`, checks the active authority and abort guard in `live-connection.tsx:167–178, 449–474`, and drops items on terminal refusal in `concept-watch.ts:95–104`. Its transient branch retains items only for the same watch. The documentation also covers unverified authority and requires a fresh authorized snapshot for the replacement scope.
- **Mixed-capability builds.** The guide identifies its required development APIs and package split. The Gyld application’s mount-controlled fallback remains an application behavior. The candidate adds no compatibility machinery.

## 3. Risks and next action

The Safety documentation gate passes for `main`, alpha. The remaining P3 concerns the wording for custom prepared catalogs. Browser authorization behavior was source-traced, and the independently executed Native Shared route used a prepared catalog. The raw provider can still deliver an older startup observation or advance a direct cursor during a cancellation race. The documented consumer checks and recovery paths cover those behaviors.
