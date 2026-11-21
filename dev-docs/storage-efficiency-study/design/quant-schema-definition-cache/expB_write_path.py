"""Experiment B: how much of Handle::set is cold schema validation, measured without code changes.

Within one transaction the engine already caches committed schema reads (transaction.h:53-58,
76-156: concepts_, schema_values_, schema_keys_). So in a fresh transaction:
  set #1 = mutate overhead + validate_slot with COLD schema reads (layer lookups)
  set #2/#3 (other instances, same property) = same work with WARM per-transaction schema cache
The difference (set1 - set2) is the per-transaction cold-schema cost that a cross-transaction
schema-definition cache would remove from every one-property commit.
set_store (no schema validation) is the mutate-overhead baseline.
Also times begin + set + commit for the commit-loop context.

Usage: expB_write_path.py LABEL CONCEPT [N]
Works on a COPY of an empirical DB under ./dbs/LABEL (writes: rollbacks and a few commits).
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


def med(xs):
    return statistics.median(xs)


def main():
    label, concept = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    path = os.path.join(HERE, "dbs", label)
    db = Catalog(path).open(name="db", log_level="off")
    h = db.get_handle("main")
    cid = h.concept_id(concept)
    ids = h._call("instances", cid)
    rng = random.Random(9)
    rows = []
    for it in range(n):
        a, b, c, d = (rng.choice(ids) for _ in range(4))
        t0 = time.perf_counter()
        h.start_transaction()
        t1 = time.perf_counter()
        h.set(a, "p0", 30_000_000 + it)
        t2 = time.perf_counter()
        h.set(b, "p0", 31_000_000 + it)
        t3 = time.perf_counter()
        h.set(c, "p0", 32_000_000 + it)
        t4 = time.perf_counter()
        h._core("set_store", "bench", None, ("number", it))
        t5 = time.perf_counter()
        h._core("try_get", d, "p0", None)
        h._core("concept_of", d)
        t6 = time.perf_counter()
        h.rollback()
        t7 = time.perf_counter()
        rows.append({"begin": t1 - t0, "set1": t2 - t1, "set2": t3 - t2, "set3": t4 - t3,
                     "set_store": t5 - t4, "tryget_conceptof": t6 - t5, "rollback": t7 - t6})
    # set_store in a fresh transaction (its own first-call costs)
    ss_fresh = []
    for it in range(n):
        h.start_transaction()
        t = time.perf_counter()
        h._core("set_store", "bench", None, ("number", it))
        ss_fresh.append(time.perf_counter() - t)
        h.rollback()
    commits = []
    for it in range(max(5, n // 2)):
        x = rng.choice(ids)
        t0 = time.perf_counter()
        h.start_transaction()
        t1 = time.perf_counter()
        h.set(x, "p0", 40_000_000 + it)
        t2 = time.perf_counter()
        h.commit()
        t3 = time.perf_counter()
        commits.append({"begin": t1 - t0, "set": t2 - t1, "commit": t3 - t2})
    db.close()
    res = {"label": label, "n": n}
    for k in rows[0]:
        res[k + "_ms"] = med([r[k] for r in rows]) * 1e3
    res["set_store_fresh_txn_ms"] = med(ss_fresh) * 1e3
    for k in commits[0]:
        res["loop_" + k + "_ms"] = med([r[k] for r in commits]) * 1e3
    res["cold_minus_warm_set_ms"] = res["set1_ms"] - med([res["set2_ms"], res["set3_ms"]])
    out = os.path.join(HERE, "results", f"expB_{label}.json")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    for k, v in res.items():
        print(f"  {k:32s} {v:10.3f}" if isinstance(v, float) else f"  {k:32s} {v}")
    print("saved", out)


if __name__ == "__main__":
    main()
