"""Open latency vs number of generations at a fixed segment-file count, to isolate the
per-generation hydrate cost (database.h:209-322) from per-file/per-byte open costs.

Creates a fresh scratch DB (./dbs/open_slope) with one 64 MiB segment, 1 instance, then runs
single-property commits; at checkpoints closes and times 5 read-only opens.
Usage: m_open_slope.py [CHECKPOINTS...]   (default 0 250 500 1000 1500 2000)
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


def opens(path, k=5):
    ts = []
    for _ in range(k):
        t = time.perf_counter()
        db = Catalog(path).open(name="db", read_only=True, log_level="off")
        h = db.get_handle("main")
        ts.append((time.perf_counter() - t) * 1e3)
        ch = h.change
        db.close()
    return min(ts), statistics.median(ts), ch


def main():
    cps = [int(x) for x in sys.argv[1:]] or [0, 250, 500, 1000, 1500, 2000]
    path = os.path.join(HERE, "dbs", "os2")
    path = path + "_" + str(int(time.time()) % 100000)  # fresh dir; long paths defeat rmtree
    os.makedirs(path)
    db = Catalog(path).create("db", log_level="off", segment_size=64 * 2**20)
    h = db.get_handle("main")
    with h.transaction():
        h.define_concept("Item", {"p0": "number"})
    with h.transaction():
        iid = h.create_record("Item", {"p0": 0})
    done = 0
    out = []
    for cp in cps:
        while done < cp:
            with h.transaction():
                h.set(iid, "p0", 1000 + done)
            done += 1
        db.close()
        mn, md, ch = opens(path)
        segs = len([f for f in os.listdir(os.path.join(path, ".gyldan")) if ".s0" in f])
        out.append({"commits": done, "change": ch, "open_ms_min": mn, "open_ms_median": md,
                    "segment_files": segs})
        print(out[-1], flush=True)
        db = Catalog(path).open(name="db", log_level="off")
        h = db.get_handle("main")
    db.close()
    xs = [r["change"] for r in out]
    ys = [r["open_ms_min"] for r in out]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    res = {"points": out, "slope_us_per_generation": slope * 1e3}
    print("slope us/generation:", round(slope * 1e3, 1))
    with open(os.path.join(HERE, "results", "open_slope.json"), "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
