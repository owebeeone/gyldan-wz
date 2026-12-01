"""Confirm typed scalar reads leave a long cyclic reference chain untouched."""
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from gyldan import ObjectHandle, instance_id
from gyldan_shared import Catalog
from fixed_probe import batch, patched


class Node:
    number: int


def check(folder, enabled):
    with Catalog(folder).create("references") as db:
        writer = ObjectHandle(db.get_handle("main"))
        with writer.transaction():
            node = writer.define(Node)
        with writer.transaction():
            node.properties["link"] = writer.create(
                "property", name="link", property_type="concept_instance",
                required=False, target_concept=node,
            )
        with writer.transaction():
            chain = [writer.create(node, number=number) for number in range(128)]
            for row, successor in zip(chain, [*chain[1:], chain[0]]):
                row.link = successor
        ids = list(map(instance_id, chain))
        reader = ObjectHandle(writer._backend.snapshot(committed=True))
        first = reader.get(ids[0])
        assert first.number == 0
        calls = Counter()
        core = reader._backend._core

        def track(operation, *args):
            if operation == "reading":
                calls[args[:2]] += 1
            return core(operation, *args)

        reader._backend._core = track
        try:
            with patched(enabled), batch(reader, enabled) as proof:
                assert (proof is not None) == enabled
                for _ in range(1000):
                    assert reader.get(ids[0]) is first and first.number == 0
                assert set(reader._live_instances) == {ids[0]}
                assert set(calls) <= {(ids[0], "number")}
                scalar_calls = sum(calls.values())
                calls.clear()

                second = first.link
                assert instance_id(second) == ids[1] and second.number == 1
                assert set(reader._live_instances) == set(ids[:2])
                third = second.link
                assert instance_id(third) == ids[2] and third.number == 2
                assert set(reader._live_instances) == set(ids[:3])
                assert sum(count for (_, name), count in calls.items() if name == "link") == 2
                assert {identity for identity, name in calls if name == "link"} == set(ids[:2])
                return {
                    "scalar passes": 1000,
                    "scalar native reading calls": scalar_calls,
                    "objects wrapped before following references": 1,
                    "edges followed": 2,
                    "objects wrapped after following references": 3,
                    "chain size": len(ids),
                }
        finally:
            del reader._backend._core


with TemporaryDirectory(prefix="gyldan-reference-laziness-") as temp:
    root = Path(temp)
    print(json.dumps({arm: check(root / arm, enabled)
                      for arm, enabled in (("baseline", False), ("probe", True))}, indent=2))
