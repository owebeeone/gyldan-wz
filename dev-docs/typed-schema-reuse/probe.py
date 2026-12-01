"""Scratch proposal probe. Run with the benchmarked Windows Release modules on PYTHONPATH."""
import argparse
import hashlib
import inspect
import json
import random
import sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from types import MappingProxyType
from tempfile import TemporaryDirectory

import gyldan.objects as objects
from gyldan import ObjectHandle, instance_id, query
from gyldan_core import ConceptDescriptor, PropertyDescriptor, PropertyType, Version, LayerChange
from gyldan_shared import Catalog, _native


class BenchRecord:
    number: int
    text: str


# A single, per-handle, value-based entry. Both arms use the same installed packages.
SCALARS = frozenset((PropertyType.BIGINT, PropertyType.STRING, PropertyType.BOOLEAN, PropertyType.NUMBER))


def witness(identity, graph):
    if type(identity) is not str or type(graph) is not MappingProxyType or len(graph) != 1:
        return None
    d = graph.get(identity)
    if type(d) is not ConceptDescriptor or type(d.identity) is not str or d.identity != identity:
        return None
    if type(d.name) is not str or (d.python_name is not None and type(d.python_name) is not str):
        return None
    if type(d.parents) is not tuple or d.parents or type(d.properties) is not tuple or len(d.properties) > 8:
        return None
    if type(d.schema_view) is not Version or type(d.schema_view.layers) is not tuple or len(d.schema_view.layers) > 8:
        return None
    layers = []
    for layer in d.schema_view.layers:
        if type(layer) is not LayerChange or type(layer.handle_uuid) is not str or type(layer.change_number) is not int:
            return None
        layers.append((layer.handle_uuid, layer.change_number))
    fields = []
    for p in d.properties:
        if type(p) is not PropertyDescriptor or type(p.identity) is not str or type(p.name) is not str:
            return None
        if type(p.property_type) is not PropertyType or p.property_type not in SCALARS or type(p.required) is not bool:
            return None
        if p.default is not None or type(p.metadata) is not tuple or p.metadata:
            return None
        fields.append((p.identity, p.name, p.property_type, p.required))
    return (identity, d.name, d.python_name, tuple(layers), tuple(fields))


original_class = objects._ClassSpace._class_from_graph
original_prospective = objects._State._prospective_class


def lookup(owner, identity, graph):
    entry = getattr(owner, "_proposal_last_schema", None)
    key = witness(identity, graph)
    return key, entry[1] if entry is not None and key == entry[0] else None


def cached_class(self, identity, graph):
    key, found = lookup(self, identity, graph)
    if found is not None:
        return found
    result = original_class(self, identity, graph)
    if key is not None:
        self._proposal_last_schema = key, result
    return result


def cached_signature(owner, identity, graph):
    _, found = lookup(owner, identity, graph)
    if found is not None:
        return objects.class_facts(found).signature
    return objects._hierarchy_key(identity, graph)


# Substitute precisely the signature computation, preserving all other branches.
source = inspect.getsource(original_prospective)
import textwrap
needle = "_hierarchy_key(metadata.concept_id, graph)"
assert source.count(needle) == 1
namespace = dict(vars(objects), cached_signature=cached_signature)
exec(textwrap.dedent(source).replace(needle, "cached_signature(self.owner, metadata.concept_id, graph)"), namespace)
candidate_prospective = namespace["_prospective_class"]


def install(candidate):
    objects._ClassSpace._class_from_graph = cached_class if candidate else original_class
    objects._State._prospective_class = candidate_prospective if candidate else original_prospective


def run(seed, verify_entry=None):
    rows = [(i + 1000, f"record-{i:08d}") for i in range(1000)]
    indices = random.Random(49).sample(range(len(rows)), len(rows))
    result = []
    with TemporaryDirectory(prefix="schema-probe-") as temp:
        catalog = Catalog(Path(temp) / "catalog")
        with catalog.create("test") as db:
            owner = ObjectHandle(db.get_handle("main"))
            with owner.transaction():
                concept = owner.define(BenchRecord)
            with owner.transaction():
                ids = [instance_id(owner.create(concept, number=n, text=s)) for n, s in rows]
        # Reversed start orders across workers; clean object state for each arm.
        for candidate in ([False, True] if seed % 2 == 0 else [True, False]):
            install(candidate)
            with catalog.open(name="test", read_only=True) as db:
                owner = ObjectHandle(db.get_handle("main"))
                selection = query(owner.get_class("BenchRecord"))
                shuffled = [ids[i] for i in indices]
                operations = {
                    "scan": (lambda: [(r.number, r.text) for r in selection], rows),
                    "point": (lambda: [(r.number, r.text) for r in map(owner.get, shuffled)], [rows[i] for i in indices]),
                }
                for fn, expected in operations.values():
                    assert fn() == expected
                before = db.read_index_statistics()
                assert before["built"] and before["enabled"]
                samples = {op: [] for op in operations}
                for repeat in range(7):
                    for op in (("point", "scan") if (repeat+seed)%2 else ("scan", "point")):
                        fn, expected = operations[op]
                        start = perf_counter_ns()
                        actual = fn()
                        samples[op].append((perf_counter_ns()-start)/1e6)
                        assert actual == expected
                after = db.read_index_statistics()
                assert before["fetches"] == after["fetches"]
                if candidate:
                    if verify_entry is None:
                        assert owner._proposal_last_schema[0][1] == "BenchRecord"
                    else:
                        verify_entry(owner)
                result.append({"candidate":candidate,"ms":samples,"fetch_delta":after["fetches"]-before["fetches"]})
            install(False)
    return {"pair":seed,"python":sys.version.split()[0],"native_sha256":hashlib.sha256(Path(_native.__file__).read_bytes()).hexdigest(),"arms":result}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pair", type=int, required=True)
    print(json.dumps(run(p.parse_args().pair)))
