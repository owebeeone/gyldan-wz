"""Experiment D: cost of the object-layer 'reading' op (core_provider.h:938-1000), which on every
uncached read runs core_describe -> core_schema (concept_name + all_property_definitions + extends
keys + python_name per reachable concept; core_provider.h:331-355, 395-428) plus
property_definition + try_get. Compared with 'schema' alone and with try_get + concept_of.

Usage: expD_object_reading.py LABEL CONCEPT
"""
import json
import os
import random
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def per_op(fn, items, repeat=2):
    best = None
    for _ in range(repeat):
        t = time.perf_counter()
        for i in items:
            fn(i)
        el = (time.perf_counter() - t) / len(items) * 1e6
        best = el if best is None or el < best else best
    return best


def main():
    label, concept = sys.argv[1], sys.argv[2]
    db = Catalog(os.path.join(HERE, "dbs", label)).open(name="db", read_only=True, log_level="off")
    h = db.get_handle("main")
    cid = h.concept_id(concept)
    ids = h._call("instances", cid)
    rng = random.Random(3)
    sample = [rng.choice(ids) for _ in range(40)]
    res = {"label": label}
    res["object_reading_uncached_us"] = per_op(lambda i: h._core("reading", i, "p0", None, None, False, False), sample)
    res["schema_op_us"] = per_op(lambda i: h._core("schema", cid), sample)
    res["describe_instance_us"] = per_op(lambda i: h._core("describe_instance", i), sample)

    def after(i):
        h._core("concept_of", i)
        h._core("try_get", i, "p0", None)
    res["after_try_get_plus_concept_of_us"] = per_op(after, sample * 5)
    db.close()
    out = os.path.join(HERE, "results", f"expD_{label}.json")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    for k, v in res.items():
        print(f"  {k:36s} {v:12.2f}" if isinstance(v, float) else f"  {k:36s} {v}")


if __name__ == "__main__":
    main()
