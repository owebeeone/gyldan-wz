"""Interleaved, min-of-N re-measurement (machine is shared with other workloads).

Every round times all primitives and all query phases back to back, so ratios between them
are taken under the same conditions; min over rounds approximates the uncontended cost.

Primitives (single layer root unit, committed view, no pending), with the B+ point lookups
they perform (model_view.h:197-230, model_layout.h:186-195, 238-257, 415-426, 434-451):
  get_version      Handle::current() + version             (0 lookups; call overhead)
  concept_of       IF(inst) + IX(inst row) + IR(concept)    (3)
  try_get p0       concept_of + IF(inst) + IF(name) + IX(slot)   (6)
  try_get undef    concept_of + IF(inst) + IF(name miss)         (5, no slot get)
  keys p0          concept_of + IF + IF + prefix descent + IR(owner) + IR(name)
Query phases:
  io_create        make_query_cursor(instances_of): fixed + n*(scan + IX + 2 IR + concept_of)
  find1 create     same enumeration + validate_condition
  find1 drain      n * try_get-equivalent (Provider::next, 1 leaf)
  find2 drain      n * 2 try_get-equivalents (any_of, 2nd leaf evaluated for non-matches)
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
from gyldan_shared.core_provider import _condition  # noqa: E402
from gyldan_core import Condition, PropertyType, PropertyValue, Test  # noqa: E402

now = time.perf_counter


def drain(h, cap):
    n = 0
    while h._core("cursor_next", cap) is not None:
        n += 1
    return n


def run(k, rounds):
    cat = Catalog(os.path.join(HERE, "dbs", f"f_k{k}"))
    db = cat.open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    cid = str(h.concept_id("Rec"))
    eid = str(h.concept_id("Empty"))
    ids = [r.get_instance_id() for r in h.instances_of(h.concept_id("Rec"))]
    n = len(ids)
    rng = random.Random(13)
    sample = [rng.choice(ids) for _ in range(400)]
    prim = {
        "get_version": lambda i: h._core("get_version"),
        "concept_of": lambda i: h._core("concept_of", i),
        "try_get_p0": lambda i: h._core("try_get", i, "p0", None),
        "try_get_undef": lambda i: h._core("try_get", i, "zzundefined", None),
        "keys_p0": lambda i: h._core("keys", i, "p0"),
    }
    c1 = lambda x: _condition(Condition.leaf("p0", Test.equals(PropertyValue(x, PropertyType.NUMBER))))
    c2 = lambda x: _condition(Condition.any_of(
        Condition.leaf("p0", Test.equals(PropertyValue(x, PropertyType.NUMBER))),
        Condition.leaf("p1", Test.equals(PropertyValue("no-such-name", PropertyType.STRING)))))
    samples = {name: [] for name in list(prim) + [
        "io_create_ms", "find1_create_ms", "find1_drain_ms", "find2_create_ms", "find2_drain_ms",
        "empty_io_create_ms", "empty_find1_create_ms"]}
    hits = []
    for rnd in range(rounds):
        order = list(prim)
        rng.shuffle(order)
        for name in order:
            fn = prim[name]
            t = now()
            for i in sample:
                fn(i)
            samples[name].append((now() - t) / len(sample) * 1e6)
        t = now()
        h._core("instances_of", cid)
        samples["io_create_ms"].append((now() - t) * 1e3)
        x = rng.randrange(k)
        for tag, cond in (("find1", c1(x)), ("find2", c2(x))):
            t = now()
            cap = h._core("find", cid, cond)
            t1 = now()
            got = drain(h, cap)
            t2 = now()
            samples[tag + "_create_ms"].append((t1 - t) * 1e3)
            samples[tag + "_drain_ms"].append((t2 - t1) * 1e3)
            hits.append(got)
        t = now()
        h._core("instances_of", eid)
        samples["empty_io_create_ms"].append((now() - t) * 1e3)
        t = now()
        h._core("find", eid, c1(1))
        samples["empty_find1_create_ms"].append((now() - t) * 1e3)
    db.close()
    out = {"k": k, "n": n, "rounds": rounds, "hits": hits}
    for name, vals in samples.items():
        out[name] = {"min": min(vals), "median": statistics.median(vals)}
    return out


def main():
    ks = [int(x) for x in sys.argv[1:]] or [100, 1000, 10000]
    res = []
    for k in ks:
        r = run(k, 15 if k <= 1000 else 7)
        print(json.dumps(r))
        sys.stdout.flush()
        res.append(r)
    p = os.path.join(HERE, "results", "m_robust_" + "_".join(map(str, ks)) + ".json")
    with open(p, "w") as f:
        json.dump(res, f, indent=1)
    print("saved", p)


if __name__ == "__main__":
    main()
