"""Supplementary split of point-lookup costs by tree (run on the scratch DB copies).

keys(i,'p0')  = concept_of + find_uuid + find_name + for_prefix descent + decode_slot
                (uuid(owner) + name(property): two InternReverse lookups) for the one row.
So keys - try_get_p0 ~= 2 x InternReverse (for_prefix descent ~ point get).
Also times the fixed (per-query) schema work: concept_is_a, schema, and the concept count.
"""
import json
import os
import random
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
HERE = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog  # noqa: E402
from gyldan_core.values import ROOT_CONCEPT_ID  # noqa: E402

now = time.perf_counter


def per_op_us(fn, args, repeat=3):
    best = None
    for _ in range(repeat):
        t = now()
        for a in args:
            fn(a)
        el = now() - t
        best = el if best is None or el < best else best
    return best / len(args) * 1e6


def main():
    out = []
    for k in [int(x) for x in sys.argv[1:]] or [100, 1000, 10000]:
        cat = Catalog(os.path.join(HERE, "dbs", f"f_k{k}"))
        db = cat.open(name="db", read_only=False, log_level="off")
        h = db.get_handle("main")
        cid = str(h.concept_id("Rec"))
        ids = [r.get_instance_id() for r in h.instances_of(h.concept_id("Rec"))]
        rng = random.Random(9)
        sample = [rng.choice(ids) for _ in range(2000)]
        r = {"k": k}
        r["get_version_us"] = per_op_us(lambda i: h._core("get_version"), sample)
        r["concept_of_us"] = per_op_us(lambda i: h._core("concept_of", i), sample)
        r["try_get_p0_us"] = per_op_us(lambda i: h._core("try_get", i, "p0", None), sample)
        r["try_get_undefined_us"] = per_op_us(lambda i: h._core("try_get", i, "zzundefined", None), sample)
        r["keys_p0_us"] = per_op_us(lambda i: h._core("keys", i, "p0"), sample)
        r["keys_undefined_us"] = per_op_us(lambda i: h._core("keys", i, "zzundefined"), sample)
        few = sample[:200]
        r["concept_is_a_us"] = per_op_us(lambda i: h._core("concept_is_a", cid, ROOT_CONCEPT_ID), few)
        r["schema_us"] = per_op_us(lambda i: h._core("schema", cid), few)
        cap = h._core("instances_of", ROOT_CONCEPT_ID)
        n = 0
        while h._core("cursor_next", cap) is not None:
            n += 1
        r["visible_concepts"] = n
        print(json.dumps(r))
        sys.stdout.flush()
        out.append(r)
        db.close()
    p = os.path.join(HERE, "results", "m_split.json")
    with open(p, "w") as f:
        json.dump(out, f, indent=1)
    print("saved", p)


if __name__ == "__main__":
    main()
