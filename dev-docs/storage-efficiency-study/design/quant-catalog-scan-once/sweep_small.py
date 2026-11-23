"""Begin/commit/open latency vs number of segment files, with logging OFF.

Usage: sweep_small.py LABEL SEGMENT_SIZE COMMITS [REOPEN_EVERY]
Creates a fresh database (segment_size bytes per segment), one concept with one number
property, one instance, then COMMITS single-property update transactions. For every
transaction records (N segment files before it, F header files, begin ms, set ms, commit ms).
Every REOPEN_EVERY commits closes and reopens the database and records the open time.

With 64 KiB segments the mapped capacity (and the per-byte AllocationIndex/mapping work)
is negligible, so the growth of begin with N isolates per-file work, including the
O((N+3) x F) catalog scans.
"""
import json
import os
import shutil
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GYLDAN_ENABLE_LOGS"] = "off"
from gyldan_shared import Catalog  # noqa: E402


def _force(func, path, exc):
    os.chmod(path, 0o666)
    func(path)


def count(gy):
    names = os.listdir(gy)
    segs = sum(1 for n in names if n.endswith(".gyldan") and ".s0" in n)
    headers = sum(1 for n in names if not n.startswith(".gyldan-"))
    return segs, headers


def main():
    label, seg, commits = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    reopen_every = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    path = os.path.join(HERE, "dbs", label)
    if os.path.exists(path):
        shutil.rmtree(path, onexc=_force)
    os.makedirs(path)
    cat = Catalog(path)
    kw = {"log_level": "off"}
    if seg:
        kw["segment_size"] = seg
    db = cat.create("db", **kw)
    h = db.get_handle("main")
    with h.transaction():
        h.define_concept("Item", {"p0": "number"})
    with h.transaction():
        iid = h.create_record("Item", {"p0": 0})
    gy = os.path.join(path, ".gyldan")
    rows, opens = [], []
    for c in range(commits):
        n, f = count(gy)
        t0 = time.perf_counter()
        h.start_transaction()
        t1 = time.perf_counter()
        h.set(iid, "p0", 1000 + c)
        t2 = time.perf_counter()
        h.commit()
        t3 = time.perf_counter()
        rows.append({"c": c, "N": n, "F": f, "begin_ms": (t1 - t0) * 1e3,
                     "set_ms": (t2 - t1) * 1e3, "commit_ms": (t3 - t2) * 1e3})
        if reopen_every and (c + 1) % reopen_every == 0:
            db.close()
            n, f = count(gy)
            t0 = time.perf_counter()
            db = cat.open(name="db", read_only=False, log_level="off")
            h = db.get_handle("main")
            t1 = time.perf_counter()
            opens.append({"c": c, "N": n, "F": f, "open_ms": (t1 - t0) * 1e3})
            print(f"reopen N={n} F={f} open={(t1 - t0) * 1e3:.1f}ms", flush=True)
        if c % 50 == 0:
            print(f"c={c} N={n} begin={rows[-1]['begin_ms']:.2f} commit={rows[-1]['commit_ms']:.2f}", flush=True)
    db.close()
    by_n = {}
    for r in rows:
        by_n.setdefault(r["N"], []).append(r)
    summary = []
    for n in sorted(by_n):
        rs = by_n[n][1:] if len(by_n[n]) > 2 else by_n[n]  # drop the commit that created the segment
        summary.append({"N": n, "F": rs[0]["F"], "samples": len(rs),
                        "begin_ms_median": statistics.median(r["begin_ms"] for r in rs),
                        "commit_ms_median": statistics.median(r["commit_ms"] for r in rs),
                        "set_ms_median": statistics.median(r["set_ms"] for r in rs)})
    out = {"label": label, "segment_size": seg, "rows": rows, "by_N": summary, "opens": opens}
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", f"sweep_{label}.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for s in summary:
        print(f"N={s['N']:3d} F={s['F']:3d} n={s['samples']:2d} begin={s['begin_ms_median']:7.2f} "
              f"commit={s['commit_ms_median']:6.2f} set={s['set_ms_median']:5.2f}")


if __name__ == "__main__":
    main()
