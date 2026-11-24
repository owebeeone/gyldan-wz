"""The lens conformance fixture: its data, a provider builder and a plain oracle.

`load_lens_data()` reads and checks fixtures/lens_ontology.json.
`build_lens_fixture(handle)` creates its concepts, properties and records
through the public provider interface, commits them, and returns the
identities the provider chose. `LensGraph` answers questions about the fixture
data by fixture name, without any provider, so cases can compute expected
results independently of the evaluator they check.
"""

import copy
import json
from dataclasses import dataclass
from importlib import resources
from types import MappingProxyType

from gyldan_core import PropertyType as T
from gyldan_core import PropertyValue as V

_TYPES = MappingProxyType(
    {
        "string": T.STRING,
        "number": T.NUMBER,
        "bigint": T.BIGINT,
        "boolean": T.BOOLEAN,
        "reference": T.CONCEPT_INSTANCE,
    }
)


def load_lens_data():
    """Return the checked fixture data as plain JSON values."""
    path = resources.files("gyldan_core.conformance").joinpath(
        "fixtures", "lens_ontology.json"
    )
    data = json.loads(path.read_text(encoding="utf-8"))
    _check(data)
    return data


def _check(data):
    if data.get("format") != 1:
        raise ValueError("lens fixture format must be 1")
    declared = {}
    for concept in data["concepts"]:
        name = concept["name"]
        if name in declared:
            raise ValueError(f"duplicate concept {name}")
        properties = {}
        for prop in concept["properties"]:
            if prop["name"] in properties:
                raise ValueError(f"duplicate property {name}.{prop['name']}")
            if prop["type"] not in _TYPES:
                raise ValueError(f"unknown type for {name}.{prop['name']}")
            if (prop["type"] == "reference") != ("target" in prop):
                raise ValueError(f"{name}.{prop['name']}: a target belongs to references only")
            properties[prop["name"]] = prop
        declared[name] = properties
    for properties in declared.values():
        for prop in properties.values():
            if prop["type"] == "reference" and prop["target"] not in declared:
                raise ValueError(f"unknown target concept {prop['target']}")
    concept_of = {}
    for record in data["records"]:
        if record["id"] in concept_of:
            raise ValueError(f"duplicate record {record['id']}")
        if record["concept"] not in declared:
            raise ValueError(f"record {record['id']} has an unknown concept")
        concept_of[record["id"]] = record["concept"]
    for record in data["records"]:
        properties = declared[record["concept"]]
        for name, value in record["values"].items():
            prop = properties.get(name)
            if prop is None:
                raise ValueError(f"{record['id']}.{name} is not declared")
            kind = prop["type"]
            if kind == "reference":
                if not isinstance(value, dict) or set(value) != {"ref"}:
                    raise ValueError(f"{record['id']}.{name} must be a {{'ref': id}}")
                if concept_of.get(value["ref"]) != prop["target"]:
                    raise ValueError(f"{record['id']}.{name} must name a {prop['target']}")
            elif kind == "string" and type(value) is not str:
                raise ValueError(f"{record['id']}.{name} must be a string")
            elif kind == "bigint" and type(value) is not int:
                raise ValueError(f"{record['id']}.{name} must be an integer")
            elif kind == "boolean" and type(value) is not bool:
                raise ValueError(f"{record['id']}.{name} must be a boolean")
            elif kind == "number" and type(value) not in (int, float):
                raise ValueError(f"{record['id']}.{name} must be a number")


def property_value(kind, value, records):
    """Convert one fixture value to a PropertyValue, resolving references."""
    if kind == "reference":
        return V(records[value["ref"]], T.CONCEPT_INSTANCE)
    if kind == "number":
        return V(float(value), T.NUMBER)
    return V(value, _TYPES[kind])


@dataclass(frozen=True)
class LensFixture:
    """Identities chosen by one provider for the fixture's concepts and records."""

    data: dict
    concepts: MappingProxyType
    records: MappingProxyType

    def id(self, name):
        return self.records[name]

    def name_of(self, identity):
        for name, candidate in self.records.items():
            if candidate == identity:
                return name
        raise KeyError(identity)


def _committed(handle, work):
    handle.start_transaction()
    try:
        result = work()
        handle.commit()
    except BaseException:
        if handle.in_transaction():
            handle.rollback()
        raise
    return result


def build_lens_fixture(handle, data=None, batch=20):
    """Create the fixture in `handle` and commit it.

    The schema is one transaction, record identities a second, and record
    values follow in transactions of `batch` records. Smaller transactions keep
    the native provider's commit time reasonable (see the lens query design's
    measured behaviour); the resulting state is the same.
    """
    data = load_lens_data() if data is None else data
    types = {
        (concept["name"], prop["name"]): prop["type"]
        for concept in data["concepts"]
        for prop in concept["properties"]
    }

    def schema():
        root = handle.get_concept("concept")
        concepts = {
            concept["name"]: root.get_concept_builder(concept["name"]).build()
            for concept in data["concepts"]
        }
        for concept in data["concepts"]:
            owner = handle.get_instance(concepts[concept["name"]])
            for prop in concept["properties"]:
                definition = owner.define_property(prop["name"], _TYPES[prop["type"]], False)
                if prop["type"] == "reference":
                    handle.get_instance(definition).set_property(
                        "target_concept", V(concepts[prop["target"]], T.CONCEPT_INSTANCE)
                    )
        return concepts

    concepts = _committed(handle, schema)
    records = _committed(handle, lambda: {
        record["id"]: handle.get_instance(concepts[record["concept"]]).create_instance()
        for record in data["records"]
    })

    def values(group):
        for record in group:
            instance = handle.get_instance(records[record["id"]])
            for name, value in record["values"].items():
                kind = types[(record["concept"], name)]
                instance.set_property(name, property_value(kind, value, records))

    pending = list(data["records"])
    for start in range(0, len(pending), batch):
        group = pending[start:start + batch]
        _committed(handle, lambda group=group: values(group))
    return LensFixture(data, MappingProxyType(concepts), MappingProxyType(records))


class LensGraph:
    """Read-only questions about fixture data by fixture name.

    This is the oracle. It knows nothing about providers, conditions or the
    query evaluator, so expected results computed with it are independent of
    the code under test.
    """

    def __init__(self, data=None):
        self.data = copy.deepcopy(load_lens_data() if data is None else data)
        self._records = {record["id"]: record for record in self.data["records"]}

    def names(self, concept=None):
        return {
            name
            for name, record in self._records.items()
            if concept is None or record["concept"] == concept
        }

    def concept_of(self, name):
        return self._records[name]["concept"]

    def value(self, name, prop):
        value = self._records[name]["values"].get(prop)
        if isinstance(value, dict):
            return value["ref"]
        return value

    def out(self, names, prop):
        """Targets of reference `prop` from each record in `names`."""
        found = set()
        for name in names:
            target = self.value(name, prop)
            if target is not None and isinstance(self._records[name]["values"].get(prop), dict):
                found.add(target)
        return found

    def into(self, targets, concept, prop):
        """Records of `concept` whose reference `prop` names one of `targets`."""
        targets = set(targets)
        return {
            name
            for name in self.names(concept)
            if self.value(name, prop) in targets
        }

    def where(self, names, prop, value):
        return {name for name in names if self.value(name, prop) == value}

    def with_values(self, name, **values):
        """A copy of this graph with `name`'s values changed; None removes one."""
        changed = copy.deepcopy(self.data)
        for record in changed["records"]:
            if record["id"] == name:
                for prop, value in values.items():
                    if value is None:
                        record["values"].pop(prop, None)
                    else:
                        record["values"][prop] = value
        return LensGraph(changed)

    def with_record(self, name, concept, **values):
        """A copy of this graph with one more record."""
        changed = copy.deepcopy(self.data)
        changed["records"].append({"id": name, "concept": concept, "values": values})
        _check(changed)
        return LensGraph(changed)
