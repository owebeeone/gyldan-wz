"""Split writer-begin time into scan-visible, scan-tail and attach/enumeration gaps.

Usage: gap_breakdown.py LABEL
For every begin phase in results/trace_LABEL.json, walks the logged events and classifies
the time between consecutive logged events:
  in_scan      J-open_requested .. last-file open_completed of a detected scan (logged opens)
  after_scan   last-file open_completed .. next logged event (last file's reads+close,
               InventoryBuilder::finish, problem sort, identity prune, refresh_bindings loop)
  before_scan  previous logged event .. a scan's J open_requested (Catalog/kind_readers
               construction, leftovers()+entries() directory listings, sort)
  other        everything else (attach opens/maps, root inspection, journal opens, engine work)
"""
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scan_timing_from_log import load_events  # noqa: E402


def main():
    label = sys.argv[1]
    tr = json.load(open(os.path.join(HERE, "results", f"trace_{label}.json")))
    events = load_events(label)
    out = []
    for (i, a, b, c, d) in tr["phase_bounds"]:
        ev = [e for e in events if a <= e[0] < b]
        if not ev:
            continue
        opens = [k for k, e in enumerate(ev) if e[1] == "file.open_requested"]
        # mark scans as before
        scan_ranges = []  # (first_event_index, last_completed_index)
        k = 0
        while k < len(opens):
            e = ev[opens[k]]
            if e[2] == "J" and e[3] == "0" and k + 1 < len(opens) and ev[opens[k + 1]][2] == "R" and ev[opens[k + 1]][3] == "0":
                want, q = 1, k + 2
                while q < len(opens) and ev[opens[q]][2] == f"s{want}" and ev[opens[q]][3] == "0":
                    want += 1
                    q += 1
                last_req = opens[q - 1]
                last_done = last_req + 1 if last_req + 1 < len(ev) and ev[last_req + 1][1] == "file.open_completed" else last_req
                scan_ranges.append((opens[k], last_done, q - k))
                k = q
                continue
            k += 1
        acc = {"in_scan": 0, "after_scan": 0, "before_scan": 0, "other": 0}
        starts = {s for s, _, _ in scan_ranges}
        ends = {e for _, e, _ in scan_ranges}
        inside = set()
        for s, e, _ in scan_ranges:
            inside.update(range(s, e))
        acc["other"] += ev[0][0] - a
        for j in range(len(ev) - 1):
            dt = ev[j + 1][0] - ev[j][0]
            if j in inside:
                acc["in_scan"] += dt
            elif j in ends and (j + 1) in starts:
                # back-to-back scans: split unknown; attribute to before_scan (enumeration etc.)
                acc["before_scan"] += dt
            elif j in ends:
                acc["after_scan"] += dt
            elif (j + 1) in starts:
                acc["before_scan"] += dt
            else:
                acc["other"] += dt
        acc["other"] += b - ev[-1][0]
        files = [n for _, _, n in scan_ranges]
        out.append({"i": i, "begin_us": b - a, "scans": len(scan_ranges),
                    "files_per_scan": statistics.median(files) if files else 0, **acc})
    for r in out:
        print(r)
    json.dump(out, open(os.path.join(HERE, "results", f"gaps_{label}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
