"""Micro-measurement for candidate query-candidate-path.

Runs against COPIES of the empirical f_k{100,1000,10000} databases (copied into ./dbs).
Splits find()/instances_of() into: cursor creation (candidate enumeration, done eagerly in
make_query_cursor) and cursor drain (condition evaluation, lazy in Provider::next), and
times the single point-read primitives so the per-lookup cost can be attributed.

Usage: python m_query.py K [K ...]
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


def per_op_us(fn, args, repeat=3):
    best = None
    for _ in range(repeat):
        t = now()
        for a in args:
            fn(a)
        el = now() - t
        best = el if best is None or el < best else best
    return best / len(args) * 1e6


def med_ms(fn, repeat):
    vals = []
    for _ in range(repeat):
        t = now()
        fn()
        vals.append((now() - t) * 1e3)
    return statistics.median(vals), min(vals)


def drain(h, cap):
    n = 0
    while h._core("cursor_next", cap) is not None:
        n += 1
    return n


def measure(k, repeat):
    path = os.path.join(HERE, "dbs", f"f_k{k}")
    cat = Catalog(path)
    db = cat.open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    cid = h.concept_id("Rec")
    cid_w = str(cid)
    # Enumerate the instance ids once (Python path).
    rows = list(h.instances_of(cid))
    ids = [r.get_instance_id() for r in rows]
    n = len(ids)
    rng = random.Random(5)
    sample = [rng.choice(ids) for _ in range(2000)]
    res = {"k": k, "n_candidates": n}
    # --- point primitives
    res["noop_us"] = per_op_us(lambda i: h._core("in_transaction"), sample)
    res["get_version_us"] = per_op_us(lambda i: h._core("get_version"), sample)
    res["concept_of_us"] = per_op_us(lambda i: h._core("concept_of", i), sample)
    res["try_get_p0_us"] = per_op_us(lambda i: h._core("try_get", i, "p0", None), sample)
    res["try_get_p1_us"] = per_op_us(lambda i: h._core("try_get", i, "p1", None), sample)
    try:
        res["try_get_undefined_us"] = per_op_us(lambda i: h._core("try_get", i, "zzundefined", None), sample)
    except Exception as e:  # noqa: BLE001
        res["try_get_undefined_us"] = f"error {type(e).__name__}: {e}"
    # --- instances_of: creation (eager enumeration) vs drain (binding rows) vs full python
    res["io_create_ms"] = med_ms(lambda: h._core("instances_of", cid_w), repeat)

    def io_create_drain():
        cap = h._core("instances_of", cid_w)
        assert drain(h, cap) == n
    res["io_create_drain_ms"] = med_ms(io_create_drain, repeat)
    res["io_python_ms"] = med_ms(lambda: list(h.instances_of(cid)), repeat)
    # --- find with one leaf, on p0 (number) == x
    targets = [rng.randrange(k) for _ in range(repeat)]
    conds1 = [_condition(Condition.leaf("p0", Test.equals(PropertyValue(x, PropertyType.NUMBER))))
              for x in targets]
    c_create, c_total, hits = [], [], []
    for c in conds1:
        t = now()
        cap = h._core("find", cid_w, c)
        t1 = now()
        hits.append(drain(h, cap))
        t2 = now()
        c_create.append((t1 - t) * 1e3)
        c_total.append((t2 - t) * 1e3)
    res["find1_create_ms"] = (statistics.median(c_create), min(c_create))
    res["find1_total_ms"] = (statistics.median(c_total), min(c_total))
    res["find1_hits"] = hits
    # --- find with two leaves combined by any_of (second leaf is evaluated for every non-match)
    conds2 = [_condition(Condition.any_of(
        Condition.leaf("p0", Test.equals(PropertyValue(x, PropertyType.NUMBER))),
        Condition.leaf("p1", Test.equals(PropertyValue("no-such-name", PropertyType.STRING)))))
        for x in targets]
    c_create, c_total, hits = [], [], []
    for c in conds2:
        t = now()
        cap = h._core("find", cid_w, c)
        t1 = now()
        hits.append(drain(h, cap))
        t2 = now()
        c_create.append((t1 - t) * 1e3)
        c_total.append((t2 - t) * 1e3)
    res["find2_create_ms"] = (statistics.median(c_create), min(c_create))
    res["find2_total_ms"] = (statistics.median(c_total), min(c_total))
    res["find2_hits"] = hits
    # --- python-level find (what f_reads measured)
    res["find1_python_ms"] = med_ms(lambda: list(h.find(cid, Condition.leaf(
        "p0", Test.equals(PropertyValue(targets[0], PropertyType.NUMBER))))), repeat)
    db.close()
    return res


def measure_empty(k, repeat):
    """Fixed (n-independent) cost: same queries on a concept with zero instances.
    Defines one extra concept in the scratch COPY of the database."""
    path = os.path.join(HERE, "dbs", f"f_k{k}")
    cat = Catalog(path)
    db = cat.open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    try:
        eid = h.concept_id("Empty")
    except Exception:  # noqa: BLE001
        with h.transaction():
            eid = h.define_concept("Empty", {"p0": "number", "p1": "string"})
    ew = str(eid)
    c1 = _condition(Condition.leaf("p0", Test.equals(PropertyValue(1, PropertyType.NUMBER))))
    res = {"k": k}
    res["empty_io_create_ms"] = med_ms(lambda: h._core("instances_of", ew), repeat)
    res["empty_find1_create_ms"] = med_ms(lambda: h._core("find", ew, c1), repeat)

    def total():
        cap = h._core("find", ew, c1)
        drain(h, cap)
    res["empty_find1_total_ms"] = med_ms(total, repeat)
    db.close()
    return res


def main():
    ks = [int(x) for x in sys.argv[1:]] or [100, 1000, 10000]
    out = []
    for k in ks:
        rep = 21 if k <= 1000 else 7
        r = measure(k, rep)
        r.update(measure_empty(k, rep))
        out.append(r)
        print(json.dumps(r, indent=1))
        sys.stdout.flush()
    p = os.path.join(HERE, "results", "m_query_" + "_".join(map(str, ks)) + ".json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(out, f, indent=1)
    print("saved", p)


if __name__ == "__main__":
    main()
