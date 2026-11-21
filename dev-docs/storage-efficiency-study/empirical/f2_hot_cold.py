"""Hot (same instance) vs random-instance read latency, and effect of properties-per-instance.

Usage: f2_hot_cold.py DBLABEL CONCEPT PROP [PROP2]
Opens an existing DB under dbs/DBLABEL read-only, collects instance ids of CONCEPT and times reads.
"""
import os
import random
import sys

from explib import *  # noqa: F401,F403


def per_op(fn, items):
    t = now()
    for i in items:
        fn(i)
    return (now() - t) / len(items) * 1e6


def main():
    label, concept, props = sys.argv[1], sys.argv[2], sys.argv[3:]
    path = os.path.join(DBS, label)
    cat = Catalog(path)
    db = cat.open(name="db", read_only=True, log_level="off")
    h = db.get_handle("main")
    cid = h.concept_id(concept)
    t = now()
    ids = h._call("instances", cid)
    print(f"{label}: {len(ids)} instances listed in {(now() - t):.2f}s")
    rng = random.Random(5)
    rand = [rng.choice(ids) for _ in range(2000)]
    hot = [ids[0]] * 2000
    for p in props:
        for name, sample in (("hot", hot), ("random", rand)):
            a = per_op(lambda i: h._core("try_get", i, p, None), sample)
            b = per_op(lambda i: h._core("instance_reading", i, p), sample[:500])
            c = per_op(lambda i: h._core("concept_of", i), sample)
            print(f"  prop {p:4s} {name:6s} try_get {a:8.1f} us  instance_reading {b:8.1f} us  concept_of {c:7.1f} us")
    r = per_op(lambda i: h._core("read_record", i), rand[:300])
    print(f"  read_record random {r:.1f} us")
    db.close()


if __name__ == "__main__":
    main()
