"""Time composite read calls whose B+ lookup composition is counted in fit.py, so the per-lookup
costs fitted from m_decompose.py can be checked against calls they were not fitted on.

Usage: m_composite.py LABEL CONCEPT [ROUNDS]
Opens a COPY of an empirical database (./dbs/LABEL) read-only; interleaved shuffled rounds.
"""
import json
import os
import random
import statistics
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def mean_us(fn, items):
    t = time.perf_counter()
    for i in items:
        fn(i)
    return (time.perf_counter() - t) / len(items) * 1e6


def main():
    label, concept = sys.argv[1], sys.argv[2]
    rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    path = os.path.join(HERE, "dbs", label)
    db = Catalog(path).open(name="db", read_only=True, log_level="off")
    h = db.get_handle("main")
    core = h._core
    cid = h.concept_id(concept)
    ids = h._call("instances", cid)
    defs = core("definitions", cid, False)
    pdid = [d for d in defs if d["name"] == "p0"][0]["identity"]
    nprops = len(defs)
    rng = random.Random(9)
    sample = [rng.choice(ids) for _ in range(300)]
    heavy = sample[:30] if nprops > 10 else sample[:100]
    ops = {
        "keys_inst_p0": (lambda i: core("keys", i, "p0"), sample),
        "keys_concept_properties": (lambda i: core("keys", cid, "properties"), heavy),
        "keys_concept_extends": (lambda i: core("keys", cid, "extends"), sample),
        "concept_of_concept": (lambda i: core("concept_of", cid), sample),
        "concept_of_propdef": (lambda i: core("concept_of", pdid), sample),
        "try_get_concept_properties_ref": (lambda i: core("try_get", cid, "properties", "p0"), sample),
        "try_get_propdef_type": (lambda i: core("try_get", pdid, "property_type", None), sample),
        "try_get_propdef_python_name": (lambda i: core("try_get", pdid, "python_name", None), sample),
        "concept_name": (lambda i: core("concept_name", cid), sample),
        "property_definition": (lambda i: core("property_definition", cid, "p0"), heavy),
        "definitions_all": (lambda i: core("definitions", cid, False), heavy[:20]),
        "instance_reading": (lambda i: core("instance_reading", i, "p0"), heavy),
        "read_record": (lambda i: core("read_record", i), heavy[:20]),
    }
    names = list(ops)
    per = {k: [] for k in names}
    for r in range(rounds):
        order = names[:]
        random.Random(200 + r).shuffle(order)
        for k in order:
            fn, items = ops[k]
            per[k].append(mean_us(fn, items))
    res = {"label": label, "concept": concept, "instances": len(ids), "nprops": nprops,
           "rounds": rounds, "median_us": {k: statistics.median(v) for k, v in per.items()},
           "min_us": {k: min(v) for k, v in per.items()}}
    db.close()
    out = os.path.join(HERE, "results", f"composite_{label}.json")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print(label, len(ids), "instances", nprops, "props")
    for k in names:
        print(f"  {k:32s} median {res['median_us'][k]:10.2f}  min {res['min_us'][k]:10.2f} us")
    print("saved", out)


if __name__ == "__main__":
    main()
