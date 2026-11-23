"""Experiment A: decompose instance_reading / read_record / property_definition into the
individual model reads that schema::property_definition performs, and check that the sum of the
separately measured reads predicts the measured composite call.

Usage: expA_read_decomposition.py LABEL CONCEPT NPROPS
Opens a COPY of an empirical database (under ./dbs/LABEL) read-only.
"""
import json
import os
import random
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def per_op(fn, items, repeat=3):
    best = None
    for _ in range(repeat):
        t = time.perf_counter()
        for i in items:
            fn(i)
        el = (time.perf_counter() - t) / len(items) * 1e6
        best = el if best is None or el < best else best
    return best


def main():
    label, concept, nprops = sys.argv[1], sys.argv[2], int(sys.argv[3])
    path = os.path.join(HERE, "dbs", label)
    db = Catalog(path).open(name="db", read_only=True, log_level="off")
    h = db.get_handle("main")
    core = h._core
    cid = h.concept_id(concept)
    ids = h._call("instances", cid)
    rng = random.Random(5)
    sample = [rng.choice(ids) for _ in range(400)]
    small = sample[:120]
    defs = core("definitions", cid, False)
    pdid = [d for d in defs if d["name"] == "p0"][0]["identity"]
    res = {"label": label, "concept": concept, "nprops": nprops, "instances": len(ids)}
    R = res
    R["noop_us"] = per_op(lambda i: core("in_transaction"), sample)
    R["get_version_us"] = per_op(lambda i: core("get_version"), sample)
    R["try_get_inst_us"] = per_op(lambda i: core("try_get", i, "p0", None), sample)
    R["concept_of_inst_us"] = per_op(lambda i: core("concept_of", i), sample)
    R["keys_inst_us"] = per_op(lambda i: core("keys", i, "p0"), sample)
    R["concept_of_concept_us"] = per_op(lambda i: core("concept_of", cid), sample)
    R["keys_concept_extends_us"] = per_op(lambda i: core("keys", cid, "extends"), sample)
    R["keys_concept_properties_us"] = per_op(lambda i: core("keys", cid, "properties"), small)
    R["try_get_concept_properties_us"] = per_op(lambda i: core("try_get", cid, "properties", "p0"), sample)
    R["concept_of_propdef_us"] = per_op(lambda i: core("concept_of", pdid), sample)
    R["try_get_propdef_present_us"] = per_op(lambda i: core("try_get", pdid, "property_type", None), sample)
    R["try_get_propdef_absent_us"] = per_op(lambda i: core("try_get", pdid, "python_name", None), sample)
    R["concept_name_us"] = per_op(lambda i: core("concept_name", cid), sample)
    R["find_concept_us"] = per_op(lambda i: h.concept_id(concept), small)
    R["property_definition_us"] = per_op(lambda i: core("property_definition", cid, "p0"), small, 2)
    R["all_definitions_us"] = per_op(lambda i: core("definitions", cid, False), small[:40], 2)
    R["instance_reading_us"] = per_op(lambda i: core("instance_reading", i, "p0"), small, 2)
    R["read_record_us"] = per_op(lambda i: core("read_record", i), small[:40], 2)
    R["get_property_us"] = per_op(lambda i: h.get_instance(i).get_property("p0"), small, 2)

    def after_reading(i):  # what a cache hit leaves: concept_of(instance) + try_get(value)
        core("concept_of", i)
        core("try_get", i, "p0", None)
    R["after_reading_us"] = per_op(after_reading, sample)

    # ---- model: count the reads schema::property_definition performs (schema.h:39-213,335-352,420-429)
    P = nprops
    # 9 definition try_gets: property_type, required (present) + default, target_concept,
    # python_name, shape, element_type, value_type, validator (absent for these schemas)
    pd_reads = 2 * R["try_get_propdef_present_us"] + 7 * R["try_get_propdef_absent_us"]
    refs = (R["concept_of_concept_us"] + R["keys_concept_extends_us"] + R["keys_concept_properties_us"]
            + P * (R["try_get_concept_properties_us"] + R["concept_of_propdef_us"]))
    R["model_property_definition_us"] = refs + pd_reads
    R["model_instance_reading_us"] = R["concept_of_inst_us"] + refs + pd_reads + R["try_get_inst_us"]
    # read_record (model_bridge.h:160-178): concept_of + concept_name + all_property_definitions
    #   + per property (try_get + keys)
    R["model_all_definitions_us"] = refs + P * pd_reads
    R["model_read_record_us"] = (R["concept_of_inst_us"] + R["concept_name_us"] + refs + P * pd_reads
                                 + P * (R["try_get_inst_us"] + R["keys_inst_us"]))
    R["after_read_record_us"] = (R["concept_of_inst_us"] + P * (R["try_get_inst_us"] + R["keys_inst_us"]))
    R["after_read_record_with_uncached_concept_name_us"] = R["after_read_record_us"] + R["concept_name_us"]
    db.close()
    out = os.path.join(HERE, "results", f"expA_{label}.json")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    for k, v in res.items():
        print(f"  {k:48s} {v:12.2f}" if isinstance(v, float) else f"  {k:48s} {v}")
    print("saved", out)


if __name__ == "__main__":
    main()
