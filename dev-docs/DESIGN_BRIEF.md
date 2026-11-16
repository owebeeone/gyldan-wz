# Design authoring brief

Status: 16 November 2026. Authorized documentation task; no production implementation.

## Outcome and scope

Produce `dev-docs/DESIGN.md` in each of the 21 member repositories. Together
they must describe a working Gyldan database used primarily through the
Python/YIDL object API. Individually they must let an agent implement one
bounded repository, with explicit dependency contracts and acceptance checks.

Allowed changes are member `dev-docs` documents and workspace `dev-docs`
coordination, evidence and review documents. Existing requirements are inputs,
not files to silently rewrite to fit a design. No source, build, workspace
structure, dependency, infrastructure or external-repository changes belong to
this task. External dependencies (including released YIDL, pybind11 and
GoogleTest) are reference-only. No commits are requested.

The shared-decision review also records user-approved requirement changes in
the affected member documents. Its current retention decision spans core,
engine, shared, core-py and Python requirements/designs plus workspace
coordination documents: C++ and Python objects remain readable but permanently
stale after commit I/O failure. This authorizes documentation changes only;
other components and all implementation/dependency code remain reference-only
for this decision.

The opening decision requires scanning all files in the database directory
to build the UUID and handle-membership catalogue, including when a database
name or root-journal filename is supplied. Its documentation scope is catalog,
shared, the core-py/Python opening boundary and workspace coordination.
Journal recovery, file-body verification and unrelated components remain
reference-only; this decision does not change their algorithms or bounds.

The ancestry and rebuild decisions authorize documentation alignment in core,
catalog, engine, shared, mapped, journal, core-py and Python, plus these
coordination documents. Common headers identify the logical database and
owning handle and carry a direct-parent handle list; first-build handle
inheritance remains single-parent and acyclic. Current state under rebuild is
unavailable until complete publication. Other members are reference-only for
these decisions; any remaining design reconciliation is against their own
current requirements. No implementation, dependency or workspace changes are
authorized by this scope.

Query execution and result materialization are required for the first alpha.
Core, engine, core-py and Python documents must define a provider query that
supplies instance/concept identities, view identities and the metadata needed
to construct concept instances without extra identification/schema reads.
Python preserves its existing canonical object and class-view rules.
Query indexes, including an optional per-concept instance index, are not an
alpha requirement. They are a near-term post-alpha priority, expected to be
needed before production release; exact release criteria remain to be set.
Required ordered storage structures are unaffected, and adding indexes must
preserve the query/result contract. What a condition means, and the search of
an index for it, are gyldan-query's; engine keeps the indexes up to date. This is documentation and planning scope,
not authorization to implement indexing or change external dependencies.

The segment-sealing decision authorizes documentation changes in files,
generations, mapped and shared, plus workspace coordination documents. The
segment body becomes immutable at publication; the background worker makes
the body durable, writes the seal through the file handle, makes the seal
durable, then applies filesystem read-only protection. Files needs a minimal
permission operation for that last step. Permissions are an additional guard,
not checksum-validation or durability evidence. Journal closure and all other
members remain reference-only for this decision; no source or dependency
changes are authorized.

The handle-mapping and error decisions authorize documentation alignment in
store, generations, mapped, shared, core-py and Python, plus these coordination
documents. Loading a handle maps all its existing segments in the selected
working set. Later growth can require attachment in another already-open
session. Required attachment and existing first-use validation may do resource
work and propagate provider exceptions in either pointer-checking mode. Once
mapping and required validation are complete, read costs remain unchanged.
Storage and Python retain the cause and existing error classification.
Files, engine and external binding libraries are reference-only for this
decision; no implementation or dependency change is authorized.

The first-build storage scope uses one configured fixed segment capacity per
handle. Requests above the advertised usable allocation limit are refused
before the mark or files change. Automatic larger segments for oversized
objects and all sealed-tail truncation are deferred beyond the first build.
Sealed files keep their full original physical length. Required integrity,
durability, recovery, queries and retained-reader behavior remain in scope.

This deferral authorizes documentation alignment in generations, mapped,
shared, files, memory and engine plus these coordination documents. Other components,
all source/build/configuration and external dependencies remain reference-only.
[Deferred storage features](DEFERRED_STORAGE_FEATURES.md) preserves complete
future constraints once; those protocols and tests are not implementation
prerequisites. Retained differently sized files and all-process trim exclusion
therefore cease to be first-build integration gates.

Creating, mapping, opening or retaining a segment must not sweep unused body
pages. Initialize required headers and actual allocation ranges, retain files
after ordinary abort, and preserve explicit integrity work. Disk reservation
and OS-managed page residency remain distinct. The advertised object limit
must account for metadata/alignment without selecting a new numeric constant.

The creation-error decision additionally authorizes files/mapped requirements
and design alignment: if cleanup after failed creation also fails, report both
errors and known namespace/identity facts. Do not promise absence, overwrite an
existing entry on retry, or confuse creation uncertainty with a committed
transaction outcome. Other dependencies are reference-only for this decision.

The ordinary rollback clarification authorizes Python requirements/design and
these coordination documents to guarantee no published/committed effects,
while allowing previously flushed uncommitted records to remain. Recovery
never applies those records as committed changes. Existing ordinary object
discard/reuse and commit-I/O stale-object rules retain their distinct behavior.
Core and journal are reference-only providers for this wording alignment.

Prefer a supported first-build baseline over optional capability work. Record
later extensions separately and keep their implementation proofs out of the
current completion gates. Component-local representation and algorithm choices
can be resolved within their requirements; bring back choices that affect
observable behavior or conflict with required safety/correctness. Deferral does
not itself authorize dropping required queries, durability or recovery.

The eventual database implementation is the project outcome, not a deliverable
of this documentation task. Optional improvements discovered during design
are recorded separately with evidence, impact, suggested action and whether
they demonstrably block the required outcome.

## Authority and evidence

1. The user's scope and standing rules govern this work. Read `AGENTS_GWZ.md`.
2. Each member's `REQUIREMENTS.md` is authoritative for its requirements.
   [Repository map](repo-map.md), [existing decisions](open-decisions.md) and
   [C++ standards](CPP_CODING_STANDARDS.md) supply shared context. Distinguish
   the standards' stated rules from proposals.
3. A design may choose a local implementation, but must mark proposed API
   spelling and new cross-repository decisions as design proposals. An
   example signature in a requirements file is not automatically settled.
4. A contradiction is recorded and given an explicit design interpretation;
   do not silently discard a requirement or broaden repository ownership.
5. Every document must stand on its own. State each design constraint and its
   reason directly, without describing the history or source of the idea.
   Headings and filenames follow the same rule. Links may name authoritative
   requirements, current design contracts and present dependencies. Do not
   include inherited measurements or claims of implementation validation.
6. Before claiming an external dependency must change, inspect or exercise its
   supported route. If that cannot be done within this documentation task,
   record the integration verification still needed, without inventing a
   blocker or making external changes.

## Small implementation context

Start an implementation agent with its repository name and the applicable
workspace instructions. Its normal reading set is:

1. Its own `REQUIREMENTS.md` and `DESIGN.md`.
2. The stated coding rules applicable to its language.
3. Only the contract rows and open decisions affecting that repository in
   [DEPENDENCY_CONTRACTS.md](DEPENDENCY_CONTRACTS.md).
4. A direct provider's relevant public-contract section when implementing
   that boundary. Read consumer details only to resolve a concrete question.

Do not require every member design or the complete workspace documentation as
startup context. [DESIGN_RATIONALE.md](DESIGN_RATIONALE.md) holds common reasons
once and is consulted by relevant section. Component-specific implementation
decisions, acceptance checks and exclusions remain in the member design.
All required knowledge must be in versioned project documents or the declared
dependency's supported interface. No uncommitted reference material is needed
to understand or implement a component.

## Author ownership and coordination

One author owns each member design and may edit only that member's `dev-docs`.
Authors read the relevant portions of direct providers' and consumers'
contracts; do not wait for a complete provider implementation to draft.
The coordinator alone edits workspace coordination documents.

Report proposed public contracts, conflicts, required decisions and their
technical rationale to the coordinator promptly. The provider owns a contract's
definition; consumers state their needs and link to the provider. Do not
duplicate divergent byte layouts or signatures in several repositories.

[Dependency contracts](DEPENDENCY_CONTRACTS.md) records ownership, shared
semantics, interpretations and API questions. A spelling can remain provisional
when its semantics and owner are precise. No API uncertainty may conceal a
missing capability, ownership gap, dependency cycle or broken Python path.

## Required content of each design

Use headings suited to the component; include all of the following substance:

- **Purpose and boundary:** owned behavior, exclusions, direct production and
  test dependencies, and what this agent may change during implementation.
- **Requirement coverage:** requirement identifiers mapped to design sections
  and meaningful acceptance checks; explicitly identify deferred requirements.
- **Public contracts:** provided and consumed operations, semantic types,
  lifetimes, ownership, errors and failure atomicity. Distinguish requirements,
  local design choices and provisional cross-repository APIs.
- **Internal structure:** cohesive modules, representations and algorithms;
  enough detail to implement rather than a paraphrase of requirements.
- **State and invariants:** transaction, publication, rollback, persistence,
  concurrency and platform behavior wherever relevant. Trace durability and
  recovery order explicitly in components that own it.
- **Determinism and costs:** ordering, allocation behavior and required
  complexity; no unsupported performance promises.
- **Tests:** smallest useful isolated test bindings, conformance suites,
  failures and integration seams. Name who owns tests and who runs them.
- **Implementation sequence and completion:** independently executable steps,
  provider handshakes and precise acceptance criteria.
- **Rationale and remaining decisions:** complete explanations of design
  constraints, scope findings, local choices and unresolved signatures, with owners.

For C++, apply the stated semantic-type, traits, header-template and
substitutability rules. Separate selected platform sources/headers instead of
preprocessor conditionals. Every control-flow body in new examples is braced.
Plan fast syntax-aware source checks that inspect inactive platform sources;
do not claim compilation of every target or migration of existing code.

## Shared architectural constraints

- Keep the directed dependency graph from member requirements. Test dependencies
  are separate; test support must not create a production cycle.
- Building blocks have no model or filesystem knowledge. Filesystem components
  have no model knowledge. The engine has no dependency path to files.
- Store references are transaction-aware; stored forms and runtime values are
  different. Published objects are immutable. Named store roots remain deferred;
  the first engine uses generations for its roots.
- The object table resolves stable copied-object identity; the radix map beneath
  it must operate on fixed allocations so it does not depend on itself.
- Native memory and shared-file databases use one engine. The Python reference
  remains independently usable without C++ and provides semantic comparison.
- Persistent fields are big-endian. Journal framing and model payload encoding
  have different owners. OS durability belongs to the files component.
- Shared-file writing is coordinated per independently written handle/unit;
  independent units can commit concurrently. Cross-layer interpretations must
  reconcile older database-wide writer wording explicitly.
- Existing first-build deferrals stay deferred unless a current requirement
  makes a capability necessary. Python interface additions must be designed
  before the Python repositories can be completed.
- macOS, Linux and Windows are first-build targets. Python tests use pytest;
  C++ tests use GoogleTest. Each target needs its own implementation validation.

## Work allocation and review

Batch 1 establishes foundations and model contracts: base, bigint,
key-encoding, store, generations, bplus-tree, grow-list, radix-map,
object-table, files, core and core-py.

Batch 2 covers their consumers and integration: catalog, journal, mapped,
engine, memory, shared, test-py, python and testing.

Each repository has its own author in a bounded parallel batch. The coordinator
integrates contracts during drafting, then reviews every design for requirement
coverage, responsibility, dependency direction, consistent failure/lifetime
semantics, self-contained rationale and end-to-end Python/YIDL behavior. Corrections
go back to owners or are made explicitly during integration.

Final verification inventories all 21 documents, checks local links and
self-contained content, reviews the requirement mappings, and records
remaining limitations without claiming runtime tests were run. The final
review is [DESIGN_REVIEW.md](DESIGN_REVIEW.md).
