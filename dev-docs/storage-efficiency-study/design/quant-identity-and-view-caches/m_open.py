"""Read-only open latency (which hydrates every generation, database.h:209-322) for DB copies.

Usage: m_open.py LABEL [LABEL ...]
Reports min/median of 7 read-only opens, the latest change number and segment-file count, so
open = a + b*segments + c*generations can be fitted in fit.py.
"""
import glob
import json
import os
import statistics
import sys
import time

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out = {}
    for label in sys.argv[1:]:
        path = os.path.join(HERE, "dbs", label)
        segs = len(glob.glob(os.path.join(path, ".gyldan", "*.s*.gyldan")))
        times = []
        change = None
        for _ in range(7):
            t = time.perf_counter()
            db = Catalog(path).open(name="db", read_only=True, log_level="off")
            h = db.get_handle("main")
            times.append((time.perf_counter() - t) * 1e3)
            change = h.change
            db.close()
        out[label] = {"segments": segs, "change": change, "open_ms_min": min(times),
                      "open_ms_median": statistics.median(times), "all_ms": times}
        print(f"{label:38s} segs {segs:3d} change {change!s:>6} open min {min(times):7.1f} "
              f"median {statistics.median(times):7.1f} ms")
    with open(os.path.join(HERE, "results", "open.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
