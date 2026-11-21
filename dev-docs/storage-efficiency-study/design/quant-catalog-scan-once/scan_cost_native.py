"""Logging-free, in-process cost of one native Catalog::scan as a function of F.

Usage: scan_cost_native.py DBDIR [DBDIR...]
gyldan_shared.Catalog(path).databases() runs shared::list -> Discovery(folder).list() ->
Catalog::scan() (gyldan-shared/include/gyldan/shared/database.h:287,
discovery.h:280-286, gyldan-catalog/include/gyldan/catalog/catalog.h:127-204) with the GIL
released. Timing it in a loop gives the per-scan cost (plus a folder open and a small
Python conversion, measured on an empty folder and subtracted).
Each folder is measured twice: idle, and while the same process holds the database open
read-write (handles and mappings live, as during a writer begin).
"""
import json
import os
import statistics
import sys
import tempfile
import time

os.environ["GYLDAN_ENABLE_LOGS"] = "off"
HERE = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog  # noqa: E402


def timeit(cat, reps=200):
    cat.databases()
    xs = []
    for _ in range(reps):
        t0 = time.perf_counter()
        cat.databases()
        xs.append((time.perf_counter() - t0) * 1e6)
    xs.sort()
    return {"median_us": statistics.median(xs), "p10_us": xs[len(xs) // 10], "p90_us": xs[len(xs) * 9 // 10]}


def main():
    empty = tempfile.mkdtemp(dir=HERE)
    os.makedirs(os.path.join(empty, ".gyldan"))
    base = timeit(Catalog(empty))
    os.rmdir(os.path.join(empty, ".gyldan"))
    os.rmdir(empty)
    out = {"empty_folder": base, "folders": []}
    print("empty folder:", base)
    for d in sys.argv[1:]:
        gy = os.path.join(d, ".gyldan")
        names = os.listdir(gy)
        F = sum(1 for n in names if not n.startswith(".gyldan-"))
        cat = Catalog(d)
        idle = timeit(cat)
        db = cat.open(name="db", read_only=False, log_level="off")
        h = db.get_handle("main")
        with h.transaction():
            pass
        held = timeit(cat)
        db.close()
        row = {"db": os.path.basename(d), "F": F, "entries": len(names), "idle": idle, "db_open": held,
               "scan_us_idle": idle["median_us"] - base["median_us"],
               "scan_us_db_open": held["median_us"] - base["median_us"]}
        row["per_file_us_db_open"] = row["scan_us_db_open"] / F
        out["folders"].append(row)
        print(f"{row['db']:8s} F={F:3d} scan idle={row['scan_us_idle']:7.0f}us  db-open={row['scan_us_db_open']:7.0f}us "
              f"per-file={row['per_file_us_db_open']:5.1f}us  (p10..p90 {held['p10_us']:.0f}..{held['p90_us']:.0f})", flush=True)
    with open(os.path.join(HERE, "results", "scan_cost_native.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
