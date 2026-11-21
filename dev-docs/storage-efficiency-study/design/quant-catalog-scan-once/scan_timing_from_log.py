"""Measure catalog-scan durations inside each writer begin from a native debug log.

Usage: scan_timing_from_log.py LABEL
Reads logs/LABEL/*.log (written by trace_txn.py) and results/trace_LABEL.json.
A scan is a run of read-only opens J, R, s1, s2, ..., sK in sorted-name order (the
Catalog::scan order). Its duration runs from the first open_requested to the first
non-open_completed event after the last file (so it includes that file's header reads and
close). For each begin phase: number of scans, files per scan, time inside scans, and the
remaining (non-scan) begin time.
"""
import glob
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from trace_txn import LINE, KV, short  # noqa: E402


def load_events(label):
    events = []
    for path in glob.glob(os.path.join(HERE, "logs", label, "*.log")):
        for line in open(path, encoding="utf-8", errors="replace"):
            m = LINE.match(line)
            if not m:
                continue
            kv = dict(KV.findall(line))
            events.append((int(m.group(4)), m.group(3), short(kv["file"]) if "file" in kv else None,
                           kv.get("access"), int(m.group(5))))
    events.sort()
    return events


def find_scans(events):
    scans = []
    idx = [i for i, e in enumerate(events) if e[1] == "file.open_requested"]
    k = 0
    while k < len(idx):
        e = events[idx[k]]
        if e[2] == "J" and e[3] == "0" and k + 1 < len(idx) and events[idx[k + 1]][2] == "R" \
                and events[idx[k + 1]][3] == "0":
            run = [idx[k], idx[k + 1]]
            want = 1
            q = k + 2
            while q < len(idx) and events[idx[q]][2] == f"s{want}" and events[idx[q]][3] == "0":
                run.append(idx[q])
                want += 1
                q += 1
            if want >= 2 or (want == 1 and False):
                last = run[-1]
                nxt = None
                for j in range(last + 1, len(events)):
                    if events[j][1] != "file.open_completed":
                        nxt = events[j][0]
                        break
                if nxt is not None:
                    scans.append({"start": events[run[0]][0], "end": nxt, "files": len(run),
                                  "dur": nxt - events[run[0]][0]})
                k = q
                continue
        k += 1
    return scans


def main():
    label = sys.argv[1]
    tr = json.load(open(os.path.join(HERE, "results", f"trace_{label}.json")))
    events = load_events(label)
    scans = find_scans(events)
    rows = []
    for t in tr["txns"]:
        b = t["begin"]
        lo = t.get("begin_lo")
        rows.append(b)
    # Use phase boundaries recorded in the trace json if present
    phases = tr.get("phase_bounds", [])
    per_begin = []
    for (i, a, b, c, d) in phases:
        inside = [s for s in scans if a <= s["start"] < b]
        per_begin.append({"i": i, "begin_us": b - a, "scans": len(inside),
                          "files_per_scan": sorted(set(s["files"] for s in inside)),
                          "scan_us": sum(s["dur"] for s in inside),
                          "non_scan_us": (b - a) - sum(s["dur"] for s in inside)})
    by_f = {}
    for s in scans:
        by_f.setdefault(s["files"], []).append(s["dur"])
    out = {"label": label, "n_scans_total": len(scans),
           "scan_us_by_files": {f: {"n": len(v), "median": statistics.median(v)} for f, v in sorted(by_f.items())},
           "per_begin": per_begin}
    for f, v in sorted(by_f.items()):
        print(f"F={f:3d} scans={len(v):4d} median={statistics.median(v):8.0f}us  per_file={statistics.median(v) / f:6.1f}us")
    for p in per_begin[-4:]:
        print(p)
    json.dump(out, open(os.path.join(HERE, "results", f"scan_timing_{label}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
