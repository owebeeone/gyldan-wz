"""(f) Read/query/transaction-start latency vs instance count, plus a cProfile of the read path.

Usage: f_reads.py K [K ...]
For each K: build a DB with K Item instances (p0 number unique, p1 string), batches of 250,
plus 100 single-property update commits (so history exists), close, reopen, then time:
  raw core ops: try_get, instance_reading, read_record, concept_of
  provider path: get_instance(id).get_property('p0')
  historical view reads (at(old change))
  query: find(Item, p0 == x) -> iterate; instances_of full iteration
  begin+rollback, begin+set+commit, at(change) creation, snapshot()
"""
import cProfile
import io
import pstats
import random
import sys

from explib import *  # noqa: F401,F403
from gyldan_core import Condition, PropertyType, PropertyValue, Test


def timeit(fn, args_list, repeat=1):
    best = None
    for _ in range(repeat):
        t = now()
        for a in args_list:
            fn(a)
        el = now() - t
        best = el if best is None or el < best else best
    return best / len(args_list) * 1e6  # us/op


def build(k):
    label = f"f_k{k}"
    path, cat, db = fresh(label)
    h = db.get_handle("main")
    with h.transaction():
        h.define_concept("Rec", {"p0": "number", "p1": "string"})
    ids = []
    t = now()
    for start in range(0, k, 250):
        with h.transaction():
            for i in range(start, min(k, start + 250)):
                ids.append(h.create_record("Rec", {"p0": i, "p1": f"name{i:07d}"}))
    build_s = now() - t
    early = h.change
    rng = random.Random(7)
    for c in range(100):
        with h.transaction():
            h.set(rng.choice(ids), "p0", 10_000_000 + c)
    db.close()
    return path, cat, ids, early, build_s


def measure(k, nreads=3000):
    path, cat, ids, early, build_s = build(k)
    seg_total = sizes_by_kind(path)
    db = reopen(cat)
    h = db.get_handle("main")
    cid = h.concept_id("Rec")
    rng = random.Random(11)
    sample = [rng.choice(ids) for _ in range(nreads)]
    res = {"k": k, "build_s": build_s, "files": seg_total}
    # cold first read after open
    t = now()
    h._core("try_get", sample[0], "p0", None)
    res["first_read_after_open_us"] = (now() - t) * 1e6
    res["try_get_us"] = timeit(lambda i: h._core("try_get", i, "p0", None), sample, 3)
    res["instance_reading_us"] = timeit(lambda i: h._core("instance_reading", i, "p0"), sample, 3)
    res["read_record_us"] = timeit(lambda i: h._core("read_record", i), sample, 3)
    res["concept_of_us"] = timeit(lambda i: h._core("concept_of", i), sample, 3)
    res["provider_get_property_us"] = timeit(lambda i: h.get_instance(i).get_property("p0"), sample, 3)
    res["noop_core_call_us"] = timeit(lambda i: h._core("in_transaction"), sample, 3)
    view = h.at(early)
    res["historical_try_get_us"] = timeit(lambda i: view._core("try_get", i, "p0", None), sample, 3)
    # query by equality on a unique number: does cost scale with K (scan) ?
    qs = [Condition.leaf("p0", Test.equals(PropertyValue(rng.randrange(k), PropertyType.NUMBER)))
          for _ in range(20)]

    def q(cond):
        return list(h.find(cid, cond))

    t = now()
    hits = sum(len(q(c)) for c in qs)
    res["find_equals_ms"] = (now() - t) / len(qs) * 1e3
    res["find_hits"] = hits
    t = now()
    n = len(list(h.instances_of(cid)))
    res["instances_of_ms"] = (now() - t) * 1e3
    res["instances_of_count"] = n
    # transaction start costs
    def begin_rollback(_):
        h.start_transaction()
        h.rollback()
    res["begin_rollback_ms"] = timeit(begin_rollback, range(30)) / 1e3
    counter = [0]

    def begin_set_commit(_):
        counter[0] += 1
        h.start_transaction()
        h.set(ids[counter[0] % k], "p0", 20_000_000 + counter[0])
        h.commit()
    res["begin_set_commit_ms"] = timeit(begin_set_commit, range(30)) / 1e3
    res["at_view_ms"] = timeit(lambda _: h.at(early), range(30)) / 1e3
    res["snapshot_ms"] = timeit(lambda _: h.snapshot(committed=True), range(30)) / 1e3
    # profile provider reads
    pr = cProfile.Profile()
    pr.enable()
    for i in sample[:2000]:
        h.get_instance(i).get_property("p0")
    pr.disable()
    s = io.StringIO()
    pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(8)
    res["profile_provider_get_property"] = s.getvalue()
    db.close()
    return res


def main():
    ks = [int(x) for x in sys.argv[1:]] or [100, 1000, 10000]
    out = []
    for k in ks:
        r = measure(k)
        out.append(r)
        print(f"K={k}: build {r['build_s']:.1f}s files={r['files']}")
        for key in ("first_read_after_open_us", "noop_core_call_us", "try_get_us", "instance_reading_us",
                    "read_record_us", "concept_of_us", "provider_get_property_us", "historical_try_get_us"):
            print(f"   {key:28s} {r[key]:10.2f} us")
        for key in ("find_equals_ms", "instances_of_ms", "begin_rollback_ms", "begin_set_commit_ms",
                    "at_view_ms", "snapshot_ms"):
            print(f"   {key:28s} {r[key]:10.3f} ms")
        print(f"   find hits {r['find_hits']}/20, instances_of count {r['instances_of_count']}")
        print(r["profile_provider_get_property"])
    print("saved", save("f_reads_" + "_".join(map(str, ks)), out))


if __name__ == "__main__":
    main()
