# Active query documentation review verdict

25 November 2026. Target `main` for GyldanDB alpha.

**Accepted at isolated snapshot `2928cf011a7f5a49ad37c4a698b6a597473895eb`
after both reviewers reported GO.** This accepts the lens and active-query
documentation, examples, navigation and validation evidence.

| Candidate | Consistency | Safety |
| --- | --- | --- |
| `19dede975ec4cd904f88fdf3c2fb7cf69fbcfdeb` | [NO-GO](LENS_ACTIVE_QUERY_DOCS-ReviewConsistency.md) | [NO-GO](LENS_ACTIVE_QUERY_DOCS-ReviewSafety.md) |
| `2928cf011a7f5a49ad37c4a698b6a597473895eb` | [GO](LENS_ACTIVE_QUERY_DOCS-ReviewConsistency-2.md) | [GO](LENS_ACTIVE_QUERY_DOCS-ReviewSafety-2.md) |

Both reviewers independently found that startup or resume could deliver an
older patch and that a cancelled direct read could consume a settled
notification before the caller received it. Both closed those findings
after reproducing the original interleavings and exercising the documented
recovery. They also closed the setup, projection, fixed-view capture,
authorization and reader ownership findings. All blocking findings closed
in [one documentation revision](LENS_ACTIVE_QUERY_DOCS-RemPlan.md).

The two final P3 reports identify one shared setup detail. A prepared catalog
must permit title-only `Book` creation with `Emma` and the update to
`Emma (revised)`. The sample schema and qualified prepared fixture do so.
The provider can still deliver an older startup observation or advance a
cursor during a cancellation race. The corrected guide covers those cases
at the consumer boundary.

## Qualification

- A fresh Windows CPython 3.13 environment built and installed both sets of
  source packages using the guide's commands. `python -m pip check` and the
  documented imports passed. The exact guide blocks and focused probes passed
  on Reference and Native Shared. Native Shared used a matching prepared
  catalog, so this run does not qualify native fresh creation.
- Both reviewers independently ran the focused probe from the accepted
  snapshot. It covers delayed observations after startup and resume, a quiet
  commit, a duplicate target, incompatible ancestry, unavailable history,
  cancellation on both sides of settlement, collections and fixed views,
  and independent session cleanup.
- The earlier Native Shared suite passed 42 cases and the focused rerun
  passed all 13 change-notification cases. Both strict site builds passed.
  The separate site passed 15 checks and verified 45 rendered pages.
  Chrome smoke checks passed at 390 and 1440 pixels.
- The Gyld gateway Concepts scope test passed. The browser authorization
  behavior was checked against the pinned client source.

The [documentation validation record](../gyldan-docs/VALIDATION.md) has the
Native Shared fixture setup and pytest selector. The local review evidence
under `.gwz/review-snapshots/` retains both exact Git bundles. The accepted
bundle contains `DRAFT.md`, `TUPLE.json`, `REMEDIATION.md` and
`checks/lens-active-query-check.py`. The workspace checkpoint between rounds
is recorded in the revised tuple. The round-two candidate was reviewed from
its isolated commit, and its corrections and final verdict are local.
