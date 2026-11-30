# Map rebind position prototype — State-AXIS REVIEW

**Review object:** DRAFT `dev-docs/MAP_REBIND_POSITION_PROTOTYPE.md` at workspace `8898cf1b8911e9a75d8a07dc432e68cdcded5543` and Engine `04c74edeb4226e12c9db5e9e61c8e2db3658f9ca`, targeting possible future integration on `main` for the next GyldanDB alpha.  
**Date:** 2026-11-30  
**Axis:** Durable publication, captured-version semantics, and restart. Independent, adversarial, read-only. The other axis runs in parallel. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P2 blocks acceptance of the bounded prototype. The qualified live, warm, and forced-replay case demonstrates that the parent commit can represent and recover the exact prior placement. An explicitly selected older overlay revision can lose an otherwise applicable placement after the same class of rebind. Future production integration also needs carry-specific validation authority. The historical continuity NO-GO remains in force.

---

## 0. Evidence base

I verified all eight HEADs and their name-only deltas at entry and exit in `C:/Users/gianni/.codex/review-checkpoints/gyldan-rebind-review-zmk3ed4d`. Member worktrees were clean. The root reported only the seven nested member directories as untracked. `git diff --check` passed for every listed range. I read committed sources using `git show HEAD:`, `git diff`, and targeted `rg` searches. I ran no tests or builds and opened no catalogs. The original live, warm, and forced-rebuild result is lane-owner qualification. P2-1 is an independent source-traced counterexample.

| Repository | Reviewed HEAD | Changed paths |
| --- | --- | --- |
| Workspace | `8898cf1b8911e9a75d8a07dc432e68cdcded5543` | `dev-docs/MAP_REBIND_POSITION_PROTOTYPE.md` |
| gyldan-core | `f41e1c70980d1a4b0a31168e1a4c3a3f6f859415` | |
| gyldan-engine | `04c74edeb4226e12c9db5e9e61c8e2db3658f9ca` | `include/gyldan/engine/database.h` |
| gyldan-shared | `6fe2b2ebefae63f290c21104efece3f91e112069` | |
| gyldan-core-py | `eb31f8bcf828019bdd9cb688d563b6f220011955` | |
| gyldan-python | `6a3c40deb1377fa1a680e5dd7ead1a90c43e3fb5` | |
| gyldan-test-py | `d0b092b7f9cc0d237c3650fb73f627cf867897a2` | |
| gyldan-shared-py | `246510a96b543997bfc1ea737e1678c9f45a4b7f` | `tests/native_fixture.cpp`, `tests/test_map_rebind_position_prototype.py` |

I read the controlling draft, the base design’s schema activation and replay clauses, the revised design’s captured placement and qualification clauses, and historical State P2-8 at `E:/projects/limbo/gyldan-wz/dev-docs/MAP_SCHEMA_LINK_CONTINUITY-ReviewState-3.md:46–56`. The main source trace covers Engine `database.h:275–295, 1273–1511, 2292–2535, 2818–2840, 4399–4422, 4770–4871`, `model_view.h:441–453, 552–646, 660–666, 821–969, 972–1036`, `model_layout.h:233–274`, `transaction.h:788–871`, and `tests/database_test.cpp:2459–2552`. I checked ENG-20 through ENG-23 and ENG-40, CORE-31, CORE-61, CORE-132 through CORE-135, Core `record_codec.h:383–449`, and the new native fixture and replay test.

## Problem, requirement provenance, and scope

The operator requested an isolated native prototype that carries an unchanged overlay’s existing position in the parent’s rebind commit and proves it survives forced journal replay. In the historical reproduction, a key inserted under a list in the same commit as map activation gets its effective position from the root’s recorded activation. The overlay’s own header and takeover capture both predate that key. The parent’s later rebind leaves the raw incarnation visible and makes the lower position inapplicable.

The parent commit already supports scoped activation rows with a before-vector, binding proof, raw incarnation, and effective token and recipe. The pinned frontier supplies the pre-rebind overlay view for computing those rows. This supports the experiment within Engine and native tests, with Core encoding and Shared recovery as reference-only dependencies. The carry needs the complete population of that capture because header selection can supersede the preceding scope header. A single-key patch would change that selection without supplying the other keys. Recovering an older recorded position by extending historical lookup is a plausible production alternative, but it would not demonstrate the requested parent-commit representation. The raw fallback cannot recover the historical P2-8 position because the first committed publication for the incarnation already sees a map.

The existing production design says a same-occurrence, same-interpretation overlay keeps its sequence across parent changes. The draft experiments with a fresh carrier header that copies the existing sequence exactly. The original fixture shows that this works at its recorded cut. P2-1 concerns the new header’s effect on a different legal version within the same direct-root, direct-overlay topology. Provider parity and propagation beyond this topology are outside the experiment.

## 1. Findings

### [P2-1] A carry from a newer overlay revision can hide the activation in an older selected overlay revision

Engine `database.h:1292–1309` writes the population and before-vector from the current overlay capture. `model_view.h:836–862` chooses a matching activation using `covers`, which compares the two headers’ coordinates. It does not check that the selected overlay version covers the candidate carry’s before-vector. It chooses the carry before looking for the requested key, so a missing row skips the older header as well.

1. In root R, commit a populated list P. Insert a late key under the list and change P to map in that same transaction. Its first committed publication is a map, its raw slot has no authored position, and R’s genuine activation supplies the position.
2. In direct overlay O, rebind P to another compatible map, then back to P in a separate commit. Returning to a different attachment value gives O a fresh local binding and a genuine activation containing the late key. Save this O revision as `O_before`. The fresh attachment has no takeover predecessor for P.
3. Delete the late key in O and commit. Keep another key visible. Rebind R from P to a different compatible map. Live O retains its exact binding and its full current population across R’s rebind, so the planner writes a carry for O that omits the locally deleted key.
4. Request `O.at(Version{O_before, R_after_rebind})`. The explicit-version path selects those existing checkpoints. The later root is also after the base recorded by `O_before`. The late key is visible in that selected view. The newer root carry matches its binding and causally covers O’s own header, so it wins even though its population was sampled after `O_before`. The carry has no row for the key, the lower root now exposes a different definition, and raw history refuses a fallback for an incarnation first committed under a map. The ordered read reports `missing map placement`. The baseline’s O-owned activation remains applicable in the same selected view.

For `main`, next GyldanDB alpha, make a carry eligible only when the selected capture covers its recorded prerequisite cut, and preserve access to the older eligible header when a later carry is inapplicable. Add the sequence above and compare exact positions in the mixed selected version before and after forced rebuild. Also retain the original fixture’s live carry, pinned pre-rebind view, and same-value reinsertion controls.

## 2. Invariant analysis

- **Exact copy for the qualified capture.** Planning checks the unchanged binding and interpretation, canonical key equality, and each winning raw incarnation. It reads the full effective `MapPlacement` from the pinned before-view, then sorts by the existing token order. The fixture compares all carried rows with the prior overlay and root rows, including the late key, exact before-vector, incarnation, placement token, and recipe field. The exercised recipe was absent. Q gets its own genuine activation. The current overlay and earlier pinned capture read identically, and the same-value reinsertion allocates a different incarnation.
- **Frontier and writer ownership.** The genuine root rebind triggers the existing schema guard. It captures the registered live frontier, reserves other participating writers, and rechecks topology, closure state, versions, and storage generations. The authority object lives through installation. A competing overlay writer must be excluded or cause the existing busy or stale path before commit. No overlay data write or second publication is introduced.
- **Atomicity and recovery.** The parent computes both headers before applying the transaction and includes them in one commit body. Slot effects, both headers, high-water, and publication metadata enter the same private root. The existing durability callback precedes installation. A preparation failure rolls back before private application. An ambiguous or confirmed journal result that fails to publish follows the existing recovery path for that one parent attempt. Cold replay installs the recorded parent rows through the same apply path and allocates no positions.
- **Parent-only validation.** Dependency enumeration does not acquire a child journal because a descendant header names it. Core checks the header grammar, row uniqueness and order, binding proof shape, and coordinate bounds. Engine checks the exact publisher suffix and checks every genuine owner header against the publisher’s resulting binding, complete key population, and raw incarnations. A descendant carry cannot satisfy the genuine owner-header requirement. Same-token cross-key and recipe conflicts remain detectable where the parent has both claims. A structurally valid unused token can still replace a genuine descendant placement, and omitting the descendant carry can still pass parent-only replay. The parent journal does not contain the full prior effective descendant state needed to distinguish those cases. This is a production acceptance gap independent of P2-1.

## 3. Risks and next action

Keep the prototype unaccepted and use the mixed-version regression to qualify the carry applicability correction. The original replay result establishes representational feasibility for its exact capture. Production integration still requires a carry authority and a policy for detecting missing or incorrect descendant evidence while preserving parent-only recovery. The experiment measures neither recipe-bearing carry behavior nor the cost of recording a complete map per qualifying overlay.