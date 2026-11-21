"""Commit cost vs number of updated instances M in ONE transaction (logging off).

Usage: exp_multi.py SRC_DB_DIR LABEL
Per-transaction context costs (fresh SegmentFiles context: admissions of touched sealed
segments, cold AllocationIndex walks) saturate once every segment has been touched, while
model work grows ~linearly in M. The slope d(commit_cpu)/dM therefore approximates the
warm-context model cost per extra update; the intercept holds the fixed costs.
Copies SRC_DB_DIR to dbs/LABEL first (the source is never opened).
"""
import json
import os
import random
import shutil
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exp_phases as ep  # noqa: E402
from gyldan_shared import Catalog  # noqa: E402


def main():
    src, label = sys.argv[1], sys.argv[2]
    dst = os.path.join(HERE, "dbs", label)
    if os.path.exists(dst):
        shutil.rmtree(dst, onexc=ep._force)
    shutil.copytree(src, dst)
    for root, _, files in os.walk(dst):
        for f in files:
            os.chmod(os.path.join(root, f), 0o666)
    ep.CPMS = ep.cycles_per_ms()
    db = Catalog(dst).open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    ids = [i.get_instance_id() for i in h.instances_of(h.concept_id("Item"))]
    rng = random.Random(7)
    for i in range(3):
        h.start_transaction()
        h.set(ids[0], "p0", 9_000_000 + i)
        h.commit()
    rows = []
    for m in (1, 2, 4, 8, 16, 32, 64):
        if m > len(ids):
            break
        per = []
        for rep in range(8):
            pick = rng.sample(ids, m)
            s0 = ep.snap()
            h.start_transaction()
            s1 = ep.snap()
            for j, iid in enumerate(pick):
                h.set(iid, "p0", 10_000_000 + rep * 100 + j)
            s2 = ep.snap()
            h.commit()
            s3 = ep.snap()
            per.append({"begin": ep.delta(s0, s1), "set": ep.delta(s1, s2), "commit": ep.delta(s2, s3)})
            time.sleep(0.02)
        row = {"m": m}
        for ph in ("begin", "set", "commit"):
            for k in ("wall_ms", "thread_cpu_ms", "faults"):
                row[f"{ph}_{k}"] = statistics.median(p[ph][k] for p in per)
        rows.append(row)
        print(f"M={m:3d} begin cpu={row['begin_thread_cpu_ms']:6.2f} f={row['begin_faults']:6.0f} | "
              f"set cpu={row['set_thread_cpu_ms']:6.2f} | commit wall={row['commit_wall_ms']:6.2f} "
              f"cpu={row['commit_thread_cpu_ms']:6.2f} faults={row['commit_faults']:6.0f}", flush=True)
    db.close()
    with open(os.path.join(HERE, "results", f"multi_{label}.json"), "w") as f:
        json.dump(rows, f, indent=1)
    shutil.rmtree(dst, onexc=ep._force)


if __name__ == "__main__":
    main()
