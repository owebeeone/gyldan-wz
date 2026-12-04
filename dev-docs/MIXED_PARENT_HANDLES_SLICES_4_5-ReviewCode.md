# Shared durability + records-4 — Code review

**Verdict: GO for this preliminary, read-only review scope, with one nonblocking P3.** This is not aggregate acceptance; required builds/tests and the separate Engine history/transaction remediation remain outstanding.

**Counts:** P0 0 · P1 0 · P2 0 · P3 1  
**Fix target:** `main`, GyldanDB alpha. No backport target assigned.

## Reviewed object and integrity

Workspace: `E:/projects/limbo/gyldan-mixed-parent-durability-review`.

Verified the following exact tuple at both endpoints, with `gwz status` reporting a clean workspace and matching member locks:

| Repository | HEAD |
|---|---|
| Root | `496ee32c341659b4cb45eda1dab8501e47103751` |
| Core | `f6fdb835ed6a75d043b3bec1e00714449352bf40` |
| Shared | `2d7bc9ea66c8b9e265506a0df69363c50cdfab27` |
| Shared Py | `36547dc2c1cd57892f8c788e6df3e26e9ddd13cb` |
| Docs | `84da98c7939b492d8a15a525a5ef3092198f2958` |

Compared root against `82a9104`, Core against `a4dfa4a`, Shared against `0e18a56`, Shared Py against `682b102`, and Docs against `f3f2ca1`.

No builds, tests, writes, or landing operations performed. No peer reviewer report consulted.

## Problem, necessity, and scope

The candidate implements the accepted Slices 4–5 requirements: durable ordered parent links, recovery over captured occurrences, records-4 activation, recognized-old refusal, conversion from every shipped older journal format, and an explicit structural audit.

These changes follow the controlling mixed-parent design/implementation documents and the repository’s journal conversion policy. I found no unsupported infrastructure prerequisite or unauthorized component expansion in this candidate.

The explicitly deferred first-attachment race and separately known Engine history/transaction findings are excluded. Their exclusion does not waive aggregate qualification.

## Finding

**P3-1 — CLI reference describes the obsolete `version` output shape.**

- **Location:** [cli-reference.md:78](/E:/projects/limbo/gyldan-mixed-parent-durability-review/gyldan-shared-py/docs/cli-reference.md:78).
- **Invariant:** User documentation must describe the current public graph-version interface; the alpha policy requires callers and documentation to move together.
- **Proof:** The reference says `info.version` is an array of `[handle_uuid, change_number]` pairs. Both `create` and `info` now return `version.to_text()` at [cli.py:210](/E:/projects/limbo/gyldan-mixed-parent-durability-review/gyldan-shared-py/src/gyldan_shared/cli.py:210) and [cli.py:240](/E:/projects/limbo/gyldan-mixed-parent-durability-review/gyldan-shared-py/src/gyldan_shared/cli.py:240).
- **Counterexample and impact:** A first-day CLI consumer following the reference indexes or iterates `info["version"]` as coordinates and receives characters from the graph token. The documented representation also cannot describe repeated occurrences with distinct captured ancestry.
- **Correction:** Document the canonical graph text token and demonstrate decoding with `Version.from_text`; describe `.layers` only as derived precedence coordinates.
- **Closure:** Inspect the corrected reference against CLI output. Extend the existing CLI interface assertion to decode the returned token and verify its exact version, preferably with divergent captured ancestry.

## API parity and surface check

Read user-facing handles, upgrade instructions, and CLI reference before the implementation.

The Shared adapter exposes ordered links, ordered direct-parent IDs, graph-version round trips, branch listing, path projection, ambiguity candidates, selected-layer path arguments, and explicit merge destinations. The new durable tests exercise owner-only adoption, exact frozen subtrees after segment displacement, and busy-ancestor identification. No additional blocking adapter parity defect established within the exclusions.

The audit has a read-only CLI route and reports scope, captures, conflicts, missing evidence, and completeness. Its default scope comes from the committed owner registry; explicit missing scope IDs become incomplete results.

## Upgrade and fallback check

Static tracing confirms:

- Records 1/2/3 are recognized as upgrade-required; records 4 remain current.
- Legacy `Child`, `Begin`, both `Merge` captures, and `MapActivation.before` become graph captures with recorded modes.
- Converted merges preserve source dependencies while withholding source ordering evidence.
- Migration schema, binding, receipt source versions, and receipt evidence become v2 graph text; topology, scan, and assessment digests remain unchanged.
- Existing records-1/2 fixtures remain exercised; the new genuine records-3 fixtures cover captured views, merge winners, bytes, migration attestations, retained evidence, and converted structural conflicts.
- The missing-source-revision negative control addresses converted merge dependencies. The converted-conflict test checks overlay-birth refusal and COW admission.

These are inspected implementation/test provisions, not claimed executed results. Aggregate qualification remains required.