"""Paired per-instance timing of the point primitives (robust to background-load drift).

For each sampled instance the five calls run back to back in a shuffled order and are timed
individually; the per-tree lookup costs are medians of per-instance DIFFERENCES:
  A   = concept_of - get_version          IF(inst) + IX(inst row) + IR(concept)
  2IF ~ try_get_undef - concept_of        IF(inst) + IF(name miss)
  IXs ~ try_get_p0 - try_get_undef        IX(slot) + cell decode (+ IF hit vs miss delta)
  2IR ~ keys_p0 - try_get_p0              IR(owner) + IR(name) (+ prefix descent vs get delta)
"""
import json
import os
import random
import statistics
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
HERE = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog  # noqa: E402

ns = time.perf_counter_ns


def run(k, nsamp):
    cat = Catalog(os.path.join(HERE, "dbs", f"f_k{k}"))
    db = cat.open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    ids = [r.get_instance_id() for r in h.instances_of(h.concept_id("Rec"))]
    rng = random.Random(17)
    ops = {
        "gv": lambda i: h._core("get_version"),
        "co": lambda i: h._core("concept_of", i),
        "tg": lambda i: h._core("try_get", i, "p0", None),
        "tu": lambda i: h._core("try_get", i, "zzundefined", None),
        "kp": lambda i: h._core("keys", i, "p0"),
    }
    names = list(ops)
    rows = []
    for _ in range(nsamp):
        i = rng.choice(ids)
        rng.shuffle(names)
        row = {}
        for nm in names:
            fn = ops[nm]
            t = ns()
            fn(i)
            row[nm] = (ns() - t) / 1e3
        rows.append(row)
    db.close()
    med = lambda f: statistics.median(f(r) for r in rows)
    res = {"k": k, "samples": nsamp}
    for nm in ops:
        res[nm + "_median_us"] = med(lambda r, nm=nm: r[nm])
    res["A_concept_of_us"] = med(lambda r: r["co"] - r["gv"])
    res["IF_us"] = med(lambda r: r["tu"] - r["co"]) / 2
    res["IX_slot_us"] = med(lambda r: r["tg"] - r["tu"])
    res["IR_us"] = med(lambda r: r["kp"] - r["tg"]) / 2
    res["IX_inst_row_us"] = res["A_concept_of_us"] - res["IF_us"] - res["IR_us"]
    res["T_try_get_native_us"] = med(lambda r: r["tg"] - r["gv"])
    return res


def main():
    ks = [int(x) for x in sys.argv[1:]] or [100, 1000, 10000]
    out = []
    for k in ks:
        r = run(k, 6000)
        print(json.dumps(r))
        sys.stdout.flush()
        out.append(r)
    p = os.path.join(HERE, "results", "m_paired.json")
    with open(p, "w") as f:
        json.dump(out, f, indent=1)
    print("saved", p)


if __name__ == "__main__":
    main()
