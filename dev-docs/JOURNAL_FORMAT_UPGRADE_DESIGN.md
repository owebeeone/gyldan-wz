# DRAFT — Upgrade older Gyldan journals

Targets `main` for the next GyldanDB alpha. The operator requires every journal format Gyldan has shipped to retain a supported path to the current format, including alpha formats. A release that changes the journal format must ship the missing conversion step. Multiple steps may be composed. This policy scopes compatibility to an explicit journal upgrade. Normal database opening and the runtime write path can use the current format.

## Policy and scope

On normal catalog open, recognize a supported older journal format and return a specific upgrade-required error before changing any catalog files. The diagnostic identifies the source format and points to the separate upgrade tool. Known older formats, unrecognized formats and damaged journals have distinct outcomes. Every format Gyldan actually shipped needs a documented upgrade path, with an old-format fixture to prove it. The upgrade tool dispatches to the reader for the source version.

Preserve the history and data that the source encoded. Define deterministic rules for information an older version never recorded and tell the operator which rules applied. An observed incompatibility with a shipped format is an upgrade defect. Damage to a source journal stays subject to the source format's ordinary recovery rules.

The journal policy in [AGENTS.md](../AGENTS.md) applies across alpha and major versions. A separate journal-upgrade tool owns legacy interpretation and conversion. The current runtime owns recovery from the converted journals.

## Conversion matrix

Key the matrix by the source journal framing and logical record encoding.
For every shipped source combination, record the release that produced it,
the conversion steps to the current format, the rules for information the
source omitted, and the fixture and recovery result. A tested chain of
adjacent conversions satisfies the requirement. Test each shipped source
format through that chain to the current reader.

| Source | Target or outcome | Evidence |
| --- | --- | --- |
| Framing 1, records 1 | Convert to records 4. Seed missing key positions deterministically, translate each captured chain, and mark converted merges. | Alpha 0.0.0–0.0.2 shared one schema. The records-1 fixtures include branch history, lifecycle and cold recovery. |
| Framing 1, records 2 | Convert to records 4 with recorded map placements and the same chain and merge rules. | The records-2 fixture includes a subsequent map reinsertion and earlier fixed views. |
| Framing 1, records 3 | Convert to records 4. Preserve byte strings, link modes, both merge captures, map activation bases, and stored migration attestations. | The records-3 fixture includes a selected merge, a masked root write, a migration receipt and a pre-existing structural conflict. |
| Framing 1, records 4 | Copy the selected committed journal set into the destination in its current format. | Current and mixed-database upgrade tests. |
| Unknown encoding or damaged input | Clear diagnostic. Leave the source and any existing destination intact. | Separate refusal tests. |

## Tool acceptance criteria

- A successful conversion preserves declared source history, values and
  branch relationships, including the identities and version coordinates
  used for historical reads. It reports deterministic reconstruction for
  information the source could never express.
- For the same consistent source and target format, two conversions expose
  the same history and seeded map order. Legacy map values are preserved by
  key. The operator leaves the order of those keys to the converter. Current
  writes use insertion order.
- The original catalog stays usable on failure or interruption. By default,
  the destination contains the complete journals for every source database,
  ready for ordinary writable recovery. Preserve journals already in the
  target format and offer `--database` for explicit single-database selection.
  With `--rebuild-segments`, the tool opens each destination database writable
  and visits every handle before reporting success. Read-only clients can then
  access all handles. If recovery fails, the tool reports the failure and
  leaves the journals available for retry. Another recovery from the same
  journals exposes the same history.
- The documented open error identifies when to run the converter. The
  converter reports the source format, destination format, and reconstruction
  policy. Every format-changing release includes the tool and the tested
  matrix for that release.

## Upgrade flow

1. The operator selects a source catalog directory and a separate destination. Inventory every database in that directory, or select the database named explicitly. Use the existing database-open locks to capture the journal sets across the selected databases and handles. Read the source journals without writing to them.
2. Read the committed source history in dependency order. Convert each supported encoding to the current logical records. Preserve record, handle, transaction and change identities, committed effects, and branch relationships wherever the source exposes them. Recompute format-specific frame offsets and links as required by the destination encoding. Work across the full journal set so a branch or merge never lands with unresolved source coordinates.
3. Stage the converted journals and any selected current-format journals. Publish the destination when all selected journal sets are complete. The tool produces a journal-only catalog. An interruption leaves the original usable and the destination either unpublished or clearly incomplete.
4. The operator opens the new catalog writable, or requests `--rebuild-segments` to visit every handle in each included database. Both use ordinary current recovery to build segment files. The original catalog remains available.

The first implementation can take a separate destination and leave the selection of that catalog to the operator. It needs neither an in-place journal rewrite nor a multi-file cutover in the active catalog.

## First transition · map order

The earlier record encoding already supports keyed properties and therefore lists and maps. It lacks the raw incarnation and map position data introduced by ordered maps. Even older databases with only scalar application fields may contain keyed built-in schema properties.

Preserve list positions and map values. Seed positions for legacy map keys
deterministically using information available in the source. The operator
requires neither the old engine's traversal order nor reconstruction of
unrecorded insertion history. Record the converter's ordering rule in the
upgrade result. From the converted state onward, current-format commits
apply the new insertion-order rules.

Preserve the logical effect and version if the current decoder's per-body
budget requires a different physical representation from the old
publication. Use real source fixtures to establish whether that extra
representation is needed.

Use the source version's rules to interpret historical migration receipts and other evidence whose digests depend on encoded inputs. Establish which identifiers and receipts remain valid and which need a version-tagged translation. The old journal bytes remain available as the source evidence for the upgrade.

## Mixed parent handles

The converter indexes committed child definitions across the database. Each
legacy version becomes a linear capture graph with the original publication
coordinates and edge modes. Each converted merge retains its recorded source
and destination captures. Its marker withholds the source observation from
causal ordering. Replay still requires the source revisions. This preserves
the original nearest-layer winner and effective history, including in later
views that incorporate those captures. Merges written after conversion use
both observations.

The upgrader rewrites schema anchors, binding and receipt source versions,
and versions inside receipt evidence to canonical graph tokens. Schema,
binding and receipt format identifiers move to v2. The stored topology, scan
and assessment digests remain the original attestations. Ordinary recovery
rebuilds all derived state from the destination journals.

## Qualification

- Convert fixtures produced by every supported older journal format. For the first transition, include a scalar-only application, keyed built-in schema, positional lists, populated maps, an omitted same-value move, multiple handles, fixed historical views, and a merge across source versions.
- Upgrade a directory with multiple databases, including one with current-format journals. Verify that all database identities and journal histories reach the destination, and that explicit selection still works.
- Open a catalog with recognized older journals and verify the upgrade-required diagnostic and preservation of its files. Run the separate tool both ways. Verify that the default destination has no derived segments and opens writable. Verify that the destination from `--rebuild-segments` opens every handle read-only immediately. Check history, values, deterministic seeded map order and ordinary insertion order for new writes. Displace the working sets and check that the destination can rebuild again from the same journals.
- Cover an old publication whose expanded current representation reaches the replay budget. Verify that the chosen representation keeps the logical history addressable and remains replayable.
- Interrupt conversion before destination adoption and verify that the source journals remain usable. Confirm that a retry or a discarded staged destination has no effect on the source.

[Release compatibility policy](../AGENTS.md) · [Earlier map-format design](MAP_INSERTION_ORDER_DESIGN.md#publication-recovery-and-alpha-boundary) · [Shared publication and recovery requirements](../gyldan-shared/dev-docs/REQUIREMENTS.md) · [Journal requirements](../gyldan-journal/dev-docs/REQUIREMENTS.md)
