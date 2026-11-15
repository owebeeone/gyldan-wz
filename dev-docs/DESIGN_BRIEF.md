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
