"""Second proposal probe. Use the native provider's private, one-entry descriptor cache."""
import inspect
import json
import sys
import textwrap
from pathlib import Path
import gyldan_shared.core_provider as bridge
import probe as common


def eligible(raw, version):
    if len(raw) != 1 or not 1 <= len(version) <= 8:
        return False
    d = raw[0]
    if d["parents"] or d["python_name"] is not None or len(d["properties"]) > 8:
        return False
    if len(d["name"]) > 256:
        return False
    for p in d["properties"]:
        if (p["type"] not in ("bigint", "string", "boolean", "number") or len(p["name"]) > 256
                or any(p.get(k) is not None for k in ("default","target_concept","python_name","shape","element_type","value_type","validator"))):
            return False
    return True


def committed(m):
    return m["class_available"] and not (m["staged_schema"] or m["transaction_uuid"] or m["migration_aware"])


def convert(handle, values, version, m):
    raw = list(values)
    if not committed(m):
        return bridge._descriptors(raw, version)
    entry = getattr(handle, "_proposal_graph", None)
    if entry is not None and version == entry[0] and raw == entry[1]:
        return entry[2]
    graph = bridge._descriptors(raw, version)
    if eligible(raw, version):
        # Output of this native call is private; converted MappingProxy owns its backing dict.
        handle._proposal_graph = (version, raw, graph)
    return graph


def metadata(handle, row):
    graph = convert(handle, row["descriptors"], row["schema_version"], row)
    return bridge._metadata(row, graph)


def edit(fn, needle, replacement):
    body = textwrap.dedent(inspect.getsource(fn))
    assert body.count(needle) == 1
    namespace = dict(fn.__globals__, convert=convert, shared_metadata=metadata)
    exec(body.replace(needle, replacement), namespace)
    return namespace[fn.__name__]


def read_description(self, instance_id):
    return metadata(self, self._core("describe_instance", bridge._uuid(instance_id)))


def resolve(self, identity, graph):
    last = getattr(self, "_proposal_last_schema", None)
    if last is not None and last[0] is graph and last[1] == identity:
        return last[2]
    cls = common.original_class(self, identity, graph)
    backend = getattr(self, "_backend", None)
    if type(backend) is bridge.CoreHandle:
        entry = getattr(backend, "_proposal_graph", None)
        if entry is not None and entry[2] is graph:
            self._proposal_last_schema = graph, identity, cls
    return cls


def signature_for(owner, identity, graph):
    entry = getattr(owner, "_proposal_last_schema", None)
    if entry is not None and entry[0] is graph and entry[1] == identity:
        return common.objects.class_facts(entry[2]).signature
    return common.objects._hierarchy_key(identity, graph)


reading = bridge.CoreHandle.reading
describe = bridge.CoreHandle.describe_instance
cursor = bridge.NativeQueryCursor._iterate_rows
new_reading = edit(reading, '_descriptors(graph_items.values(), owner["schema_version"])',
                   'convert(self, graph_items.values(), owner["schema_version"], owner)')
new_cursor = edit(cursor, '_metadata(row)', 'shared_metadata(self._handle, row)')
source = textwrap.dedent(inspect.getsource(common.original_prospective))
needle = "_hierarchy_key(metadata.concept_id, graph)"
assert source.count(needle) == 1
scope = dict(vars(common.objects), signature_for=signature_for)
exec(source.replace(needle, "signature_for(self.owner, metadata.concept_id, graph)"),scope)


def install(candidate):
    common.objects._ClassSpace._class_from_graph = resolve if candidate else common.original_class
    common.objects._State._prospective_class = scope["_prospective_class"] if candidate else common.original_prospective
    bridge.CoreHandle.reading = new_reading if candidate else reading
    bridge.CoreHandle.describe_instance = read_description if candidate else describe
    bridge.NativeQueryCursor._iterate_rows = new_cursor if candidate else cursor


if __name__ == "__main__":
    common.install = install
    def verify(owner):
        graph, concept, cls = owner._proposal_last_schema
        assert owner._backend._proposal_graph[2] is graph
        assert graph[concept].name == "BenchRecord"
    print(json.dumps(common.run(int(sys.argv[1]), verify)))
