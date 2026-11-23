"""Decompose a raw property read into intern-tree lookups, index-tree lookups and per-call
overhead (capture), by timing operations that differ by exactly one kind of B+ lookup.

Usage: m_decompose.py LABEL CONCEPT [ROUNDS] [N]
Opens a COPY of an empirical database (./dbs/LABEL) read-only. Interleaves all operations in
shuffled order per round (other agents share the CPU), and reports per-op median/min over rounds.

Lookup composition per call on a root unit (code: gyldan-engine model_view.h:197-230,
model_layout.h:186-195, 212-252, 345-355, 414-426):
  get_version          X                               (capture + Version, database.h:1347)
  concept_of(i)        X + Lf + Li + Lr                (find_uuid, instance row, uuid(concept))
  try_get(i,p0)        X + 3Lf + 2Li + Lr              (concept_of + find_uuid + find_name + slot row)
  try_get(i,absent)    X + 2Lf + Lfm + Li + Lr         (name not interned -> no slot get)
  try_get(i,p0,'k')    X + 3Lf + Li + Lim + Lr         (keyed slot row absent)
  try_get_store(p0)    X + Lf + Lim                    (find_name + store row absent)
  try_get_store(abs)   X + Lfm                         (find_name miss)
Snapshot-handle variants skip Handle::current()'s capture (fixed_ view copy instead).
"""
import json
import os
import random
import statistics
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402
from gyldan_core import Condition, PropertyType, PropertyValue, Test  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def mean_us(fn, items):
    t = time.perf_counter()
    for i in items:
        fn(i)
    return (time.perf_counter() - t) / len(items) * 1e6


def main():
    label, concept = sys.argv[1], sys.argv[2]
    rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 7
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 500
    path = os.path.join(HERE, "dbs", label)
    db = Catalog(path).open(name="db", read_only=True, log_level="off")
    h = db.get_handle("main")
    core = h._core
    cid = h.concept_id(concept)
    ids = h._call("instances", cid)
    snap = h.snapshot(committed=True)
    score = snap._core
    rng = random.Random(5)
    sample = [rng.choice(ids) for _ in range(n)]
    small = sample[: max(20, n // 10)]
    hot = [ids[0]] * n
    ops = {
        "noop": (lambda i: core("in_transaction"), sample),
        "get_version_live": (lambda i: core("get_version"), sample),
        "get_version_snap": (lambda i: score("get_version"), sample),
        "concept_of_live": (lambda i: core("concept_of", i), sample),
        "concept_of_snap": (lambda i: score("concept_of", i), sample),
        "concept_of_hot": (lambda i: core("concept_of", i), hot),
        "try_get_live": (lambda i: core("try_get", i, "p0", None), sample),
        "try_get_snap": (lambda i: score("try_get", i, "p0", None), sample),
        "try_get_hot": (lambda i: core("try_get", i, "p0", None), hot),
        "try_get_absent_name": (lambda i: core("try_get", i, "zz_absent", None), sample),
        "try_get_keyed_miss": (lambda i: core("try_get", i, "p0", "k"), sample),
        "store_present_name": (lambda i: core("try_get_store", "p0", None), sample),
        "store_absent_name": (lambda i: core("try_get_store", "zz_absent", None), sample),
        "instance_reading": (lambda i: core("instance_reading", i, "p0"), small),
    }
    names = list(ops)
    per = {k: [] for k in names}
    for r in range(rounds):
        order = names[:]
        random.Random(100 + r).shuffle(order)
        for k in order:
            fn, items = ops[k]
            per[k].append(mean_us(fn, items))
    res = {"label": label, "concept": concept, "instances": len(ids), "rounds": rounds, "n": n,
           "median_us": {k: statistics.median(v) for k, v in per.items()},
           "min_us": {k: min(v) for k, v in per.items()},
           "all_us": per}
    # A few full equality queries (linear scan), timed per candidate.
    qn = 3 if len(ids) <= 2000 else 2
    qt = []
    for q in range(qn):
        cond = Condition.leaf("p0", Test.equals(PropertyValue(rng.randrange(len(ids)), PropertyType.NUMBER)))
        t = time.perf_counter()
        hits = len(list(h.find(cid, cond)))
        qt.append((time.perf_counter() - t) * 1e6)
    res["find_equals_us"] = qt
    res["find_equals_per_candidate_us"] = statistics.median(qt) / len(ids)
    db.close()
    out = os.path.join(HERE, "results", f"decompose_{label}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print(label, len(ids), "instances")
    for k in names:
        print(f"  {k:22s} median {res['median_us'][k]:10.2f}  min {res['min_us'][k]:10.2f} us")
    print(f"  find_equals per candidate {res['find_equals_per_candidate_us']:.2f} us  ({qt})")
    print("saved", out)


if __name__ == "__main__":
    main()
