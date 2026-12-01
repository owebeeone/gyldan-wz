# Reusing schema analysis on warm typed Python reads

**Decision requested.** Qualify design B for implementation on `main`, targeting GyldanDB alpha. It shares one converted schema graph in Shared Py and reuses its class analysis in the typed facade. On the local Windows x64 Release build it reduced elapsed time **40.5% for point reads and 43.9% for scans**. No numbered release or backport is assigned.

| Warm workload, 1,000 two-field records | Baseline | Design B | Median paired reduction | Descriptive 95% bootstrap interval |
| --- | ---: | ---: | ---: | ---: |
| Shuffled point reads | 85.04 ms | 50.28 ms | 40.50% | 39.79–41.27% |
| Full typed scan | 77.13 ms | 42.83 ms | 43.91% | 43.33–45.23% |

Each variant used its own 12 independent process pairs, with identical protocol within each pair. Timing and arithmetic are described below. Point gains in the B pairs ranged from 36.1% to 43.6%. Scan gains ranged from 24.0% to 46.7%. Every value check passed and every timed interval had zero additional index fetches. These results support the roughly 40% target on this fixture. They are prototype evidence from one Windows host. The accepted production effect remains to be measured. [B results](typed-schema-reuse/provider-results.jsonl) · [B probe](typed-schema-reuse/provider_probe.py) · [Analysis](typed-schema-reuse/summarize.py)

The facade-only alternative saved 20.0% and 22.6% on its paired baselines. Its full structural comparison and repeated conversion leave substantial work per row. The earlier unbounded memo is background evidence only. For design B, from the evidence directory run `python provider_probe.py N` in a fresh Python process for each N from 0 through 11. For both arms use the same Release extension and source packages on the Python path.

## Recommended design B. Reuse the converted graph and class analysis

The operator requested a proposal, a probe and an independent review of the roughly 40% warm-read hypothesis. This is a design decision for main/alpha. The two proposed implementation components are the Python shared-storage provider and typed facade. The engine, reference provider and native index supply existing behavior. The package makes no product changes.

The provider decodes a fresh descriptor payload for each point description and cursor row. An index hit still produces equivalent Python descriptors, and the typed layer still derives a signature. Design B uses **one optional slot per native provider handle and one per Python class space**.

1. At the Shared Py decoder, restrict reuse to private payloads produced by the native extension for this handle. Compare the entire ordered descriptor payload and its full ordered schema-version vector against one retained entry. Reuse only its converted descriptor graph. Always construct the current row’s metadata, including instance ID, matching view, revision, availability and migration flags. Point descriptions, initial property readings and cursor rows use the slot belonging to their own handle.
2. Admit a single parentless concept with at most eight scalar bigint, string, boolean or number fields and eight version layers. Limit concept and property names to 256 characters. Native identities have fixed width. Exclude alternate Python names, defaults, reference targets, validators and collection annotations. Staged, pending, migration-aware, unavailable and unsupported captures follow ordinary conversion. For reference-bearing property readings retain the existing union-of-graphs behavior and bypass interning whenever any contributing capture is ineligible. For future native descriptor fields, use an explicit allowlist or a versioned contract to fail closed on unqualified fields. Apply eligibility before a hit wherever typed equality alone would admit a disallowed representation.
3. Publish the comparison inputs and graph together only after ordinary conversion succeeds. Retained raw containers must be exclusively owned by the decoder. Its converted graph has a private backing dictionary, and eligible descriptor and version contents are immutable through the supported API. A generic mapping proxy does not establish that invariant. The eligibility limits bound incremental retention per handle.
4. In the facade, memoize the class only after ordinary resolution succeeds for the exact eligible graph. Store one strong graph reference, concept ID and class as a unit. Test graph identity and concept ID within the class space. In the signature-only path, use the class’s already-computed signature and preserve the existing availability, identity, canonicality and migration checks. An evicted but still-referenced graph describes its original capture. Load each slot once into a local before comparison and use. Current bindings, value decoding, transaction synchronization and field-read token checks continue to run.
5. Wire the feature as a private optional provider capability bound to its handle. The typed package should continue to work without importing Shared Py. Only a provider guarantee of immutability for this particular graph permits identity reuse. Ordinary providers can continue with existing resolution. Test candidate and ordinary error paths through the public typed APIs.

The [second probe](typed-schema-reuse/provider_probe.py) patches the existing Python call sites in process, with a direct concrete provider type check and no native changes. The fixture, warmups, output checks and alternating order are shared with the first probe. Only the scalar, committed, read-only case was measured. The general capability binding, future payload guard, migration and concurrency behaviors require integrated qualification.

## Decision rule

A literal 40% reduction requires a measured reduction of at least 40% on each named workload. For a **roughly 40%** claim we propose a 35% floor on each path, including the lower endpoint of the paired 95% interval. This is a proposed reporting tolerance. Publish the actual numbers and limit any claim to the tested workload. Review GO accepts a design and evidence for implementation. The integrated release candidate must meet the gate before claiming the delivered speedup.

## Alternative A measurements

| Warm workload, 1,000 records × 2 fields | Baseline median | Bounded probe median | Median paired reduction | 95% bootstrap interval |
| --- | ---: | ---: | ---: | ---: |
| Point reads by shuffled ID | 85.82 ms | 69.10 ms | 20.01% | 18.99–20.54% |
| Typed query scan | 78.66 ms | 61.24 ms | 22.59% | 19.94–24.04% |

Each of 12 fresh Python 3.13.5 processes created a Shared Py catalog, then ran both arms on the same fixture with freshly opened read-only handles. Six ran baseline first and six candidate first, alternating by worker number. After one warmup per operation, each arm timed seven passes per operation. The rows contained one bigint and one string, and every timed pass checked the complete ordered list of both values after stopping the clock. The read index was built and enabled, with zero additional index fetches during timing. The table summarizes the per-worker medians. The reduction and descriptive percentile bootstrap intervals use paired worker medians, so each worker counts once. [Probe](typed-schema-reuse/probe.py) · [Raw pairs and native module digest](typed-schema-reuse/paired-results.jsonl)

The probe patches two Python methods for timing. It runs against Shared Py's privately constructed descriptor dictionaries. It assumes that capture provenance and stability when inspecting the mapping proxy and resolving a miss. Its timings omit the cost of enforcing those assumptions for arbitrary providers. A final build must qualify the actual guards and the fallback path.

The main workspace checkpoint was `6e3f577918221867bc737cc1203179a56c04ccf0`, with `gyldan-python` at `ee3ee732545d0e18b65db9419059d9eeb37a679f`, `gyldan-shared-py` at `7ef0218dd08879e76c8d1fbffe00a23aed7e1211`, `gyldan-engine` at `906b7fb98cf3cc60131403405aedb7129d3b7d64` and `gyldan-core-py` at `cffa41030d0f0f8b4ba768d108f9213d091744c7`. From the workspace root in PowerShell with the matching packages and Release extension on the Python path, run:

```powershell
0..11 | ForEach-Object { python dev-docs/typed-schema-reuse/probe.py --pair $_ }
```

## What the profile explains

A warm typed point read retrieves an existing wrapper and reads its two scalar fields. A warm typed scan does the same field reads on each wrapper yielded by a typed query. On each path, a separate untimed profile counted 1,000 calls to the provider's descriptor converter, 5,000 hierarchy evaluations and 6,000 calls to `property_facts` for 1,000 baseline records. Design B recorded zero calls to all three functions after warmup on each path. The table accounts for the baseline class-analysis calls on this parentless concept. [Reproduce the diagnostic](typed-schema-reuse/check_paths.py)

| Work per record | Hierarchy evaluations | Property-facts evaluations |
| --- | ---: | ---: |
| `_wrap` resolves a class through `_class_from_graph`. It computes property facts once directly and once inside `_hierarchy_key`. | 1 | 2 |
| Each of two field reads calls `_prospective_class`, then `accept_schema`, which calls `_prospective_class` again. | 4 | 4 |

The existing class table reuses the generated Python class **after** its lookup key has been derived. That derivation still sorts property descriptors, validates identifiers, resolves shapes and builds tuples on every warm read. Freshly constructed descriptor graphs can describe the same class. Shared Py can also return a previously captured reading after validating its token. [Object facade](../gyldan-python/src/gyldan/objects.py) · [Class generation](../gyldan-python/src/gyldan/generation.py) · [Shared Py provider](../gyldan-shared-py/src/gyldan_shared/core_provider.py)

An exploratory memo reduced elapsed time from 84.1 to 53.6 ms for point reads (36.3%) and from 75.6 to 46.1 ms for scans (39.0%). It retained 2,001 distinct graph identities. Those timings establish the cost worth investigating. They omit the production cost of bounding retention and establishing equivalence on fresh captures. Here, “40%” means 40% lower elapsed time for the same checked workload, equivalent to about 1.67 times the throughput.

## Alternative A. Facade-only comparison

Give each `_ClassSpace` one optional entry holding an immutable description of the last eligible graph, its canonical class and the hierarchy signature used to resolve it. Object handles, fixed views, child handles and the two migration record class spaces already have separate class tables. Keep the entry with that table. Neither an instance nor a property reading needs an extra cache.

Start with the measured case. The graph must contain exactly the requested concept, with no parents, at most eight properties, no property defaults or metadata, and only bigint, string, boolean or number property types. Accept the exact Core Py descriptor, version and layer types, exact tuples and the expected built-in field types. Limit the number of version layers examined to eight. Build an immutable tuple on every access.

- The graph key, requested concept identity and descriptor identity (all three must agree), concept name, optional Python name, and the ordered schema-version layers with each handle UUID and change number.
- In descriptor order, each property's identity, name, exact property type and required flag. The eligibility checks already establish that parent and metadata tuples are empty and defaults are absent.

Compare tuple values directly. An unchanged capture and an equal fresh capture both qualify. A reused Python object can expose changed contents through a backing dictionary or nested value. A read-only mapping proxy and a frozen outer dataclass alone establish neither ownership nor deep immutability. Read each candidate from a stable capture and use only proven built-in values in comparison. For example, on CPython a narrow implementation can recognize an exact mapping proxy with an exact dict backing before inspecting its one entry, take a private one-entry snapshot and validate its fields. A proxy over a custom mapping, a descriptor subclass or an unexpected field representation goes directly to ordinary analysis. For eligible misses, derive the key and class from the **same captured data**. Never publish a key derived before rereading a potentially aliased input for class construction. [Core Py descriptors](../gyldan-core-py/src/gyldan_core/interfaces.py) · [Core Py model values](../gyldan-core-py/src/gyldan_core/values.py)

1. In `_class_from_graph`, a match returns the canonical class from that class space. On a miss, run today's class resolution, including its checks, factory and class-table lookup. Publish the completed entry only after success. Retain existing exception types, reasons and precedence for unsupported or malformed graphs.
2. In `_State._prospective_class`, keep the availability and concept-identity checks first. On a match use the entry's hierarchy signature for the existing signature comparison. On a miss derive the key as today. Continue through the existing canonical-object, migration and class-change checks.
3. Keep provider reads, transaction synchronization, cursor capture, field selection and rereads, `accept_schema`, current bindings and value decoding on their existing paths. A saved class answers only the generated-class question. A validator, property ID or default can change while the generated class signature stays equal. The read still uses that capture's bindings, default, migration flag and schema view.

Store key, result and signature as one immutable entry. Load the slot once per lookup and hold that local entry through comparison and use. Concurrent replacement may evict a helpful result. A reader cannot combine one observation's key with another's class. Alternative A retains one description and one existing class reference per class space. Its retained byte size depends on the input. For example, a long concept name with a short Python alias, or a single property with a long identifier, keeps the full name string alive. The original class and wrapper tables have their own lifetimes.

## Correctness qualification

Compare patched and baseline behavior through public point reads, queries and field assignments on Shared Py and the Python reference provider. For an eligible Shared Py case, repeat the initial read to exercise the candidate's populated slot before the transition. For reference-provider cases and cases that start with an ineligible Shared Py capture, warm the ordinary path with the same reads. Compare the same observable values, class identity or errors in both arms. In the scratch rollback check, the eligible Shared Py candidate primed its slot and the reference candidate used fallback. All four provider/arm combinations returned 7 before the transaction, 8 after assignment and 7 after rollback. Run `python -B dev-docs/typed-schema-reuse/check_paths.py` with the matching release packages and `gyldan-test-py/src` on the Python path. [Rollback and call-count check](typed-schema-reuse/check_paths.py)

| Case | Observable result to compare |
| --- | --- |
| Fresh equal captures, reused capture, alternate concepts and independent handles | Equal values and expected wrapper and class identity within each handle. No cross-handle class reuse. |
| Same shape and version with changed property identity, required flag, default or validator | Current bindings, assignment checks, default values and dirty-work conflict handling. An equal generated signature can still legitimately select the original class. |
| Staged schema edit followed by rollback or commit, `current(obj)`, fixed view, captured cursor followed by a writer change | Each operation sees its provider-specified view. Old/new migration class spaces and failed conversions preserve existing errors and transaction state. |
| Inheritance, cycles, missing parents, newly invisible reference target, invalid or duplicate Python names | Existing class ancestry and exception precedence. A target can disappear even when the referring descriptor is byte-for-byte equal. |
| One proxy with a replaced backing entry, custom mapping with observable methods, nested mutable values in a frozen descriptor | Recompute or bypass on the current observation. Fallback adds no calls into arbitrary mapping or equality hooks. |
| Repeated successful, failing and alternating schemas, overlapping lookups on supported handles | Equal results or errors, no partially published entry and at most one added retained entry per space. Test retention independently of the existing wrapper table. |

## Performance qualification

Use the same Windows Release native build, Python interpreter and source revisions for both variants. In each fresh process, install either the baseline or the proposed path, build or open equivalent fixtures, warm both public access paths and time a complete 1,000-record two-field point pass and scan separately. Verify the row count and both field values against expected results. Exclude setup, warmup and profiler overhead. Randomize baseline/candidate order within each pair using a recorded seed. Retain raw pairs, the run command, machine and build identity. Use `1 − candidate / baseline` and report the median paired elapsed-time reduction and its spread for each path.

Repeat with fresh handles and unpopulated reading caches, alternating concepts, invalidated or staged schemas, wider descriptors, inheritance, references and collections. Record hit, miss and bypass counts in separate diagnostic runs. Check the provider-facing controls independently so a native-build difference cannot masquerade as facade savings. Compare repeated reads against fresh equivalent graphs and track retained entries as record count grows. A result for the two-field Windows fixture supports a claim about those specific warm reads. Cold reads, other providers and other graph shapes need their own measurements.
