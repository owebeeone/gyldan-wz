"""Database-open cost per header file in the folder (logging off), via injected files.

Usage: inject_open.py SRC_DB LABEL REPS EXTRA[,EXTRA...]
Like inject_f.py but only times read-write database open+close REPS times per EXTRA (after
one discarded open). Scans per open = 2N+6 (trace_txn.py), so
d(open)/d(file) / (2N+6) is the in-situ per-file-per-scan cost on the open path.
"""
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from inject_f import lp, prepare  # noqa: E402
from gyldan_shared import Catalog  # noqa: E402


def main():
    src, label, reps = sys.argv[1], sys.argv[2], int(sys.argv[3])
    extras = [int(x) for x in sys.argv[4].split(",")]
    rows = []
    for e in extras:
        dst = os.path.join(HERE, "dbs", f"injo_{label}_{e}")
        prepare(src, dst, e)
        gy = os.path.join(dst, ".gyldan")
        F = sum(1 for n in os.listdir(lp(gy)) if not n.startswith(".gyldan-"))
        N = sum(1 for n in os.listdir(lp(gy)) if n.startswith("db.") and ".s0" in n)
        cat = Catalog(dst)
        cat.open(name="db", read_only=False, log_level="off").close()
        xs = []
        for _ in range(reps):
            t0 = time.perf_counter()
            db = cat.open(name="db", read_only=False, log_level="off")
            t1 = time.perf_counter()
            db.close()
            xs.append((t1 - t0) * 1e3)
        rows.append({"extra": e, "F": F, "N": N, "open_ms_median": statistics.median(xs),
                     "open_ms_p10": sorted(xs)[len(xs) // 10]})
        print(rows[-1], flush=True)
    base = rows[0]
    for r in rows[1:]:
        df = r["F"] - base["F"]
        r["d_open_per_file_ms"] = (r["open_ms_median"] - base["open_ms_median"]) / df
        r["per_file_per_scan_us"] = r["d_open_per_file_ms"] * 1e3 / (2 * base["N"] + 6)
        print(r)
    with open(os.path.join(HERE, "results", f"inject_open_{label}.json"), "w") as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main()
