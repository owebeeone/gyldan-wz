"""Count file opens / maps per transaction phase from GyldanDB's native debug log.

Usage: trace_txn.py SRC_DB_DIR LABEL [NTXN]
Copies SRC_DB_DIR (a folder containing .gyldan/) to dbs/LABEL, opens it read-write with
debug logging into logs/LABEL, runs warm-up + NTXN single-property update transactions
(start_transaction / set / commit) and buckets every native log event by phase using the
event timestamps (wall-clock microseconds) against Python's time.time_ns().

Writes results/trace_LABEL.json and prints a compact per-phase open sequence.
Read-only with respect to SRC_DB_DIR (it is copied first).
"""
import collections
import glob
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog  # noqa: E402

LINE = re.compile(r'^(\w+) "(\w+)" "([^"]+)" timestamp_us=(\d+) thread=(\d+)')
KV = re.compile(r'"(\w+)"="([^"]*)"')


def _force(func, path, exc):
    os.chmod(path, 0o666)
    func(path)


def rmtree(path):
    if os.path.exists(path):
        shutil.rmtree(path, onexc=_force)


def now_us():
    return time.time_ns() // 1000


def short(name):
    if name.endswith(".jrnl"):
        return "J"
    if name.endswith(".root.gyldan"):
        return "R"
    m = re.search(r"\.s([0-9a-f]{16})\.gyldan$", name)
    if m:
        return "s%d" % int(m.group(1), 16)
    if name.endswith(".lock"):
        return "L"
    return name[-20:]


def main():
    src = sys.argv[1]
    label = sys.argv[2]
    ntxn = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    dst = os.path.join(HERE, "dbs", label)
    logdir = os.path.join(HERE, "logs", label)
    rmtree(dst)
    shutil.copytree(src, dst)
    rmtree(logdir)
    os.makedirs(logdir)
    marks = []
    marks.append(("open", now_us()))
    db = Catalog(dst).open(name="db", read_only=False, log_level="debug", log_directory=logdir)
    h = db.get_handle("main")
    marks.append(("opened", now_us()))
    cid = h.concept_id("Item")
    inst = list(h.instances_of(cid))[0]
    target = inst.get_instance_id()
    phases = []
    for i in range(3 + ntxn):
        a = now_us()
        h.start_transaction()
        b = now_us()
        h.set(target, "p0", 5_000_000 + i)
        c = now_us()
        h.commit()
        d = now_us()
        phases.append((i, a, b, c, d))
    marks.append(("close", now_us()))
    db.close()
    marks.append(("closed", now_us()))
    time.sleep(0.5)
    events = []
    for path in glob.glob(os.path.join(logdir, "*.log")):
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = LINE.match(line)
                if not m:
                    continue
                kv = dict(KV.findall(line))
                events.append({"level": m.group(1), "cat": m.group(2), "event": m.group(3),
                               "t": int(m.group(4)), "thread": int(m.group(5)),
                               "file": short(kv["file"]) if "file" in kv else None,
                               "access": kv.get("access")})
    events.sort(key=lambda e: e["t"])

    def bucket(lo, hi):
        return [e for e in events if lo <= e["t"] < hi]

    out = {"label": label, "files_in_folder": sorted(short(n) for n in os.listdir(os.path.join(dst, ".gyldan"))),
           "open": None, "txns": []}

    def summarize(evs, lo, hi):
        opens = [e for e in evs if e["event"] == "file.open_requested"]
        maps = [e for e in evs if e["event"] == "file.map_requested"]
        seq = " ".join((e["file"] or "?") + ("w" if e["access"] not in (None, "0") else "") for e in opens)
        kinds = collections.Counter(e["event"] for e in evs)
        per_file = collections.Counter(e["file"] for e in opens)
        return {"wall_us": hi - lo, "n_events": len(evs), "opens": len(opens), "maps": len(maps),
                "opens_per_file": dict(per_file), "events": dict(kinds), "open_seq": seq,
                "threads": sorted(set(e["thread"] for e in evs))}

    out["open"] = summarize(bucket(marks[0][1], marks[1][1]), marks[0][1], marks[1][1])
    for (i, a, b, c, d) in phases:
        out["txns"].append({"i": i,
                            "begin": summarize(bucket(a, b), a, b),
                            "set": summarize(bucket(b, c), b, c),
                            "commit": summarize(bucket(c, d), c, d)})
    tail_lo = phases[-1][4]
    out["after_last_commit_to_close"] = summarize(bucket(tail_lo, marks[2][1]), tail_lo, marks[2][1])
    out["close"] = summarize(bucket(marks[2][1], marks[3][1] + 10**6), marks[2][1], marks[3][1])
    out["phase_bounds"] = phases
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", f"trace_{label}.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("folder:", " ".join(out["files_in_folder"]))
    print("OPEN wall=%.1fms opens=%d maps=%d" % (out["open"]["wall_us"] / 1e3, out["open"]["opens"], out["open"]["maps"]))
    print("  per_file", out["open"]["opens_per_file"])
    for t in out["txns"][-3:]:
        for ph in ("begin", "set", "commit"):
            s = t[ph]
            print("txn%d %-6s wall=%.2fms opens=%d maps=%d events=%d threads=%s" % (
                t["i"], ph, s["wall_us"] / 1e3, s["opens"], s["maps"], s["n_events"], s["threads"]))
            print("   per_file", s["opens_per_file"])
            print("   seq:", s["open_seq"])
            print("   ev:", s["events"])


if __name__ == "__main__":
    main()
