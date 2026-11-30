# Journal upgrade evidence for populated schema changes

The operator chose a default of 500,000 decoded items and an explicit
reader override for the next alpha. The converter, ordinary open, and
recovery use that default. The converter reports which limit stopped it
and advises how to retry conversion and recovery with the same item limit.
The compact wire representation below records an earlier design option.

## Reproduction

The old Gyldan writer with native SHA-256
`978c3c818d829cd4556962fb0e9f81f6ba1b15c0d71669dd11d31f6457a49059`
committed 7,000 integer keys to one list in batches of 500. It then
changed the property definition from list to map in one transaction
and read all 7,000 values at change 18. The final transaction had one
schema write and carried no per-key position data.

The original converter derived the map placements from the historical keyed
writes. The v2 commit decoder at the time rejected the encoded activation
against its 100,000-item budget. The command returned 1 and created no
destination. The old source stayed available to its original writer.

```python
from gyldan import ObjectHandle, instance_id
from gyldan_core import PropertyType, PropertyValue
from gyldan_shared import Catalog

with Catalog("source").create("legacy") as database:
    root = database.get_handle("main")
    objects = ObjectHandle(root)
    with objects.transaction():
        concept = objects.create("concept", name="UpgradeBudget")
        concept.properties["numbers"] = objects.create(
            "property", name="numbers", property_type="bigint",
            required=False, shape="list",
        )
    with objects.transaction():
        identity = instance_id(objects.create("UpgradeBudget"))
    for offset in range(0, 7000, 500):
        with root.transaction():
            item = root.get_instance(identity)
            for key in range(offset, offset + 500):
                item.set_keyed_property("numbers", key, PropertyValue(key, PropertyType.BIGINT))
    with objects.transaction():
        objects.get_concept("UpgradeBudget").properties["numbers"].shape = "map"
    assert len(objects.get(identity).numbers) == 7000
```

Run `gyldan-journal-upgrade source destination --max-decode-items 100000`
to exercise the previous item budget. The converter reports the configured
limit and the affected transaction.

## Existing representations

| Approach | Effect |
| --- | --- |
| Raise the decode budget | Could admit the observed 7,000-key case. The number of keys visible at an old schema change can grow across arbitrarily many prior commits. The v2 journal still requires the whole commit body to fit its 64 MiB frame payload. |
| Use existing journal continuations | Logical record chunks already span multiple frames. The journal format stores the commit body in a single commit chunk, and it has no chunk type for a continuation of that body. |
| Split the evidence between activations | Each v2 activation owns the complete key set for one map binding and scope. Core validates uniqueness of that activation address and replay compares it with the visible keys. More activation rows in the same commit body would still use one frame. |
| Split the schema change into multiple commits | Changes the published transaction and change identities or exposes a different historical state between commits. |

## Earlier design option

Add a commit-level variant that derives legacy map activations from
the placements already encoded in the converted keyed writes. A
commit-level marker covers a schema change touching many collections
and a schema change touching one large collection. The variant uses
bounded journal space independent of either count.

For an older database the converter writes a deterministic authored
position into every legacy keyed value. That includes values a later
schema change reinterprets as map entries. It retains the old record
order, exact attempt and change identities, and the original commit
decisions. The marker selects a replay operation on these ordinary
v2 records. The journal format knows how to replay the result without
loading a v1 decoder.

On replay of a marked commit, use the same before and after binding
test as ordinary replay. For each required owner activation, derive
its rows from the authored positions of the commit's visible keyed
values. Apply the derived rows with the same schema commit. The
converted histories use the same seeded position for a given legacy
key everywhere it appears, including in live overlays. This preserves
the selected seed across inherited shape changes. Existing map
activation and later edits consume the same derived state forms.

The native writer continues emitting explicit activation rows for
its ordinary commits. Decide the marker field encoding with the
map implementation owner before freezing the v2 schema. If the field
changes canonical commit encodings, qualify using the final v2
writer and reader together.

## Tests for the new default and override

- Upgrade and rebuild the actual 7,000-key old catalog. Rebuild a
  second time from the converted journals and verify change 18,
  all key/value pairs, and the historical list at change 17.
- Edit an upgraded map through the normal v2 writer. Confirm existing
  keys keep their positions on update, and a deleted key moves to the
  end when reinserted. Confirm both results after forced replay.
