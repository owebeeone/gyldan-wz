"""In-situ, logging-off measurement of what each header file costs a writer begin.

Usage: inject_f.py SRC_DB LABEL ROUNDS EXTRA[,EXTRA...]
For each EXTRA in {0, 15, 60, ...} (files of an unrelated database "other" built by
make_other.py, dbs/other_<N>/), copies SRC_DB to dbs/inj_<LABEL>_<EXTRA>, drops the other
database's files into its .gyldan folder, opens the target read-write (logging off) and times
start_transaction / set / commit over 25 one-property transactions (after 3 warm-ups), plus
one database open. The target's own N and data are identical across EXTRA values, so
d(begin)/d(extra files) is the in-situ cost of one header file across all the scans one
begin performs; dividing by the scan count per begin (N+3, from trace_txn.py) gives the
per-file-per-scan cost.
"""
import json
import os
import shutil
import statistics
import sys
import time

os.environ["GYLDAN_ENABLE_LOGS"] = "off"
HERE = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog  # noqa: E402

LONG = "\\\\?\\"
OTHER = {15: "other_13", 60: "other_58"}


def lp(p):
    p = os.path.abspath(p)
    return p if p.startswith(LONG) else LONG + p


def _force(func, path, exc):
    os.chmod(path, 0o666)
    func(path)


def prepare(src, dst, extra):
    if os.path.exists(lp(dst)):
        shutil.rmtree(lp(dst), onexc=_force)
    shutil.copytree(lp(src), lp(dst))
    if extra:
        o = os.path.join(HERE, "dbs", OTHER[extra])
        for name in os.listdir(lp(o)):
            shutil.copy2(lp(os.path.join(o, name)), lp(os.path.join(dst, ".gyldan", name)))


def run(dst, ntxn=25):
    cat = Catalog(dst)
    t0 = time.perf_counter()
    db = cat.open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    t1 = time.perf_counter()
    iid = list(h.instances_of(h.concept_id("Item")))[0].get_instance_id()
    b, s, c = [], [], []
    for i in range(3 + ntxn):
        a0 = time.perf_counter()
        h.start_transaction()
        a1 = time.perf_counter()
        h.set(iid, "p0", 7_000_000 + i)
        a2 = time.perf_counter()
        h.commit()
        a3 = time.perf_counter()
        if i >= 3:
            b.append((a1 - a0) * 1e3)
            s.append((a2 - a1) * 1e3)
            c.append((a3 - a2) * 1e3)
    db.close()
    t2 = time.perf_counter()
    db = cat.open(name="db", read_only=False, log_level="off")
    t3 = time.perf_counter()
    db.close()
    return {"open_first_ms": (t1 - t0) * 1e3, "open_second_ms": (t3 - t2) * 1e3,
            "begin_ms_median": statistics.median(b), "begin_ms_p10": sorted(b)[len(b) // 10],
            "commit_ms_median": statistics.median(c), "set_ms_median": statistics.median(s)}


def main():
    src, label, rounds = sys.argv[1], sys.argv[2], int(sys.argv[3])
    extras = [int(x) for x in sys.argv[4].split(",")]
    results = {e: [] for e in extras}
    for r in range(rounds):
        for e in extras:
            dst = os.path.join(HERE, "dbs", f"inj_{label}_{e}")
            prepare(src, dst, e)
            gy = os.path.join(dst, ".gyldan")
            F = sum(1 for n in os.listdir(lp(gy)) if not n.startswith(".gyldan-"))
            N = sum(1 for n in os.listdir(lp(gy)) if n.startswith("db.") and ".s0" in n)
            res = run(dst)
            res.update({"round": r, "extra": e, "F": F, "N_target": N})
            results[e].append(res)
            print(json.dumps(res), flush=True)
    summary = []
    for e in extras:
        rs = results[e]
        summary.append({"extra": e, "F": rs[0]["F"], "N_target": rs[0]["N_target"],
                        "begin_ms": statistics.median(x["begin_ms_median"] for x in rs),
                        "begin_ms_p10": statistics.median(x["begin_ms_p10"] for x in rs),
                        "commit_ms": statistics.median(x["commit_ms_median"] for x in rs),
                        "open_ms": statistics.median(x["open_second_ms"] for x in rs)})
    base = summary[0]
    for srow in summary[1:]:
        df = srow["F"] - base["F"]
        srow["d_begin_per_extra_file_ms"] = (srow["begin_ms"] - base["begin_ms"]) / df
        srow["d_begin_per_file_per_scan_us"] = srow["d_begin_per_extra_file_ms"] * 1e3 / (base["N_target"] + 3)
        srow["d_open_per_extra_file_ms"] = (srow["open_ms"] - base["open_ms"]) / df
    for srow in summary:
        print(srow)
    with open(os.path.join(HERE, "results", f"inject_{label}.json"), "w") as f:
        json.dump({"label": label, "src": src, "runs": results, "summary": summary}, f, indent=1)


if __name__ == "__main__":
    main()
