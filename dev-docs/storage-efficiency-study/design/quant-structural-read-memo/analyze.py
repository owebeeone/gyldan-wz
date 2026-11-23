"""Parse results/timing_*.txt (bench output) into per-variant metric lists and ratios.

usage: analyze.py timing_7000.txt [timing_30000.txt ...]  -> results/summary_<name>.json
Ratios are computed per repetition (before_repN / variant_repN) and reported as the
median over repetitions, because other agents share the CPU and absolute times drift.
"""
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

PATTERNS = {
    "populate_put": r"populate: .* put ([\d.]+) us/row",
    "populate_intern": r"populate: .* intern ([\d.]+) us/each",
    "w_get_view": r"reads\[writer-ctx\]: get/view ([\d.]+)",
    "w_get_hot": r"reads\[writer-ctx\]: .*get-hot ([\d.]+)",
    "w_latest_get": r"reads\[writer-ctx\]: .*latest\(\)\+get ([\d.]+)",
    "w_find_intern": r"reads\[writer-ctx\]: .*find_intern ([\d.]+)",
    "w_interned": r"reads\[writer-ctx\]: .*\| interned ([\d.]+)",
    "w_scan_row": r"reads\[writer-ctx\]: .*scan ([\d.]+) us/row",
    "r_get_view": r"reads\[reader-ctx\]: get/view ([\d.]+)",
    "r_get_hot": r"reads\[reader-ctx\]: .*get-hot ([\d.]+)",
    "r_latest_get": r"reads\[reader-ctx\]: .*latest\(\)\+get ([\d.]+)",
    "r_find_intern": r"reads\[reader-ctx\]: .*find_intern ([\d.]+)",
    "r_interned": r"reads\[reader-ctx\]: .*\| interned ([\d.]+)",
    "r_scan_row": r"reads\[reader-ctx\]: .*scan ([\d.]+) us/row",
    "txn_get": r"txn-reads: writer->get ([\d.]+)",
    "assign_begin": r"small-assign: begin median ([\d.]+)",
    "assign_put": r"small-assign: .*put median ([\d.]+)",
    "assign_commit": r"small-assign: .*commit median ([\d.]+)",
    "insert_begin": r"small-insert: begin median ([\d.]+)",
    "insert_put": r"small-insert: .*put median ([\d.]+)",
    "insert_commit": r"small-insert: .*commit median ([\d.]+)",
    "w_walk_view": r"walk\[writer-ctx\]: \d+ views, ([\d.]+) us/view",
    "r_walk_view": r"walk\[reader-ctx\]: \d+ views, ([\d.]+) us/view",
    "memo_bytes": r"memo bytes per View: (\d+)",
}


def parse(path):
    runs = {}
    cur = None
    for line in open(path, encoding="utf-8-sig"):
        m = re.match(r"===== (\S+) rep(\d+)", line)
        if m:
            cur = (m.group(1), int(m.group(2)))
            runs[cur] = {}
            continue
        if cur is None:
            continue
        for k, p in PATTERNS.items():
            mm = re.search(p, line)
            if mm:
                runs[cur][k] = float(mm.group(1))
        mm = re.search(r"mark: segment (\d+) next_free (\d+)", line)
        if mm:
            runs[cur]["mark"] = [int(mm.group(1)), int(mm.group(2))]
        mm = re.search(r"sink=(\d+)", line)
        if mm and "reads[" in line:
            runs[cur].setdefault("sinks", []).append(int(mm.group(1)))
    return runs


def main():
    for name in sys.argv[1:]:
        path = os.path.join(HERE, "results", name)
        runs = parse(path)
        variants = sorted({v for v, _ in runs}, key=lambda v: list(dict(runs).keys()).index(
            next(k for k in runs if k[0] == v)))
        reps = sorted({r for _, r in runs})
        base = "hbefore" if any(v == "hbefore" for v in variants) else "before"
        out = {"file": name, "base": base, "variants": {}}
        for v in variants:
            entry = {"values": {}, "ratio_vs_base_median": {}, "ratio_vs_base_all": {}}
            for k in PATTERNS:
                vals = [runs[(v, r)].get(k) for r in reps if (v, r) in runs and k in runs[(v, r)]]
                if vals:
                    entry["values"][k] = vals
                ratios = []
                for r in reps:
                    b = runs.get((base, r), {}).get(k)
                    x = runs.get((v, r), {}).get(k)
                    if b and x:
                        ratios.append(round(b / x, 3))
                if ratios:
                    entry["ratio_vs_base_all"][k] = ratios
                    entry["ratio_vs_base_median"][k] = round(statistics.median(ratios), 3)
            sinks = {tuple(runs[(v, r)].get("sinks", [])) for r in reps if (v, r) in runs}
            entry["sinks"] = [list(s) for s in sinks]
            entry["marks"] = sorted({tuple(runs[(v, r)].get("mark", [])) for r in reps if (v, r) in runs})
            out["variants"][v] = entry
        base_sinks = out["variants"][base]["sinks"]
        out["identical_results_all_variants"] = all(
            e["sinks"] == base_sinks for e in out["variants"].values())
        out["identical_allocation_mark_all_variants"] = len(
            {m for e in out["variants"].values() for m in e["marks"]}) == 1
        print("identical allocation marks:", out["identical_allocation_mark_all_variants"],
              {m for e in out["variants"].values() for m in e["marks"]})
        dest = os.path.join(HERE, "results", "summary_" + name.replace(".txt", ".json"))
        json.dump(out, open(dest, "w"), indent=1)
        print("==", name, "base", base, "identical sinks:", out["identical_results_all_variants"])
        keys = ["r_get_view", "r_get_hot", "r_latest_get", "r_find_intern", "r_interned",
                "r_scan_row", "w_get_view", "txn_get", "populate_put", "populate_intern",
                "assign_put", "insert_put", "assign_commit", "r_walk_view", "w_walk_view"]
        print(f"{'variant':10s} " + " ".join(f"{k[:13]:>13s}" for k in keys))
        for v, e in out["variants"].items():
            row = []
            for k in keys:
                vals = e["values"].get(k)
                row.append(f"{statistics.median(vals):8.2f}/{e['ratio_vs_base_median'].get(k, 0):4.2f}"
                           if vals else f"{'-':>13s}")
            print(f"{v:10s} " + " ".join(f"{c:>13s}" for c in row))


if __name__ == "__main__":
    main()
