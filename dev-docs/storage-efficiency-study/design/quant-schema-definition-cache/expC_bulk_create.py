"""Experiment C: bulk-insert cost split (create calls vs commit) for P = 1, 10, 50 properties, and
the share of create_record that is concept-name resolution (find_concept) or schema validation.

Each create validates every initial value (transaction.h:403-460 -> schema.h:433-458), and the
model helper create_record resolves the concept by name first (model.py:70-72 ->
database.h:1499-1507). Within a transaction the committed schema reads are cached per
transaction, so per-create schema work is O(P * (12 + 2P)) cached reader calls.

Usage: expC_bulk_create.py P N   (fresh DB under ./dbs/expC_pP)
"""
import json
import os
import shutil
import statistics
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    p = int(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    path = os.path.join(HERE, "dbs", f"expC_p{p}")
    shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path)
    db = Catalog(path).create("db", log_level="off")
    h = db.get_handle("main")
    with h.transaction():
        h.define_concept("Item", {f"p{i}": "number" for i in range(p)})
    cid = h.concept_id("Item")
    values = [(f"p{i}", None, i) for i in range(p)]
    res = {"P": p, "n": n}
    h.start_transaction()
    direct, named, finds = [], [], []
    for i in range(n):
        t = time.perf_counter()
        h._call("create", cid, "", values)
        direct.append(time.perf_counter() - t)
    for i in range(n):
        t = time.perf_counter()
        h.concept_id("Item")
        finds.append(time.perf_counter() - t)
    for i in range(n):
        t = time.perf_counter()
        h.create_record("Item", {f"p{j}": j for j in range(p)})
        named.append(time.perf_counter() - t)
    ids = h._call("instances", cid)
    warm = []
    for i in range(10):
        t = time.perf_counter()
        h.set(ids[i], "p0", 99 + i)
        warm.append(time.perf_counter() - t)
    t = time.perf_counter()
    h.commit()
    commit_s = time.perf_counter() - t
    db.close()
    res["first_create_ms"] = direct[0] * 1e3
    res["create_direct_median_ms"] = statistics.median(direct[1:]) * 1e3
    res["create_record_median_ms"] = statistics.median(named) * 1e3
    res["find_concept_in_txn_median_ms"] = statistics.median(finds) * 1e3
    res["warm_set_in_txn_median_ms"] = statistics.median(warm) * 1e3
    res["commit_s"] = commit_s
    res["commit_per_instance_ms"] = commit_s / (2 * n) * 1e3
    res["per_instance_total_ms"] = res["create_record_median_ms"] + res["commit_per_instance_ms"]
    out = os.path.join(HERE, "results", f"expC_p{p}.json")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    for k, v in res.items():
        print(f"  {k:32s} {v:10.3f}" if isinstance(v, float) else f"  {k:32s} {v}")
    print("saved", out)


if __name__ == "__main__":
    main()
