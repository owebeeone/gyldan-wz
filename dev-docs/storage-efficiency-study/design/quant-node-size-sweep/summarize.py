"""Summarise results/<tag>.jsonl files.

Runs are never pooled across tag, segment size, duration, fixed transaction
count or preload: each such mode gets its own section. Within a mode a layout's
figure is the median across repetitions, shown with its min..max.

Speed is also given relative to a reference layout run in the same repetition
(--reference, default 8:64), which removes drift between repetitions.

  python summarize.py coarse256 [hone ...] [--json results/summary.json]
"""

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ("txn_per_s", "work_txn_per_s", "bytes_per_txn", "segment_bytes_per_txn",
          "journal_bytes_per_txn", "transactions", "modified", "added", "elapsed_s",
          "segment_files", "segment_bytes", "begin_ms_mean", "ops_ms_mean", "commit_ms_mean")


def derive(record):
    # Exact allocation-mark growth when the bench could decode it, else file growth.
    used = record.get("used_bytes_per_txn") or 0
    record["bytes_per_txn"] = used if used else record["segment_bytes_per_txn"]
    record["exact_bytes"] = bool(used)
    if "begin_ms_mean" not in record:  # rows written before begin was timed apart
        record["begin_ms_mean"] = float("nan")
        record["work_txn_per_s"] = float("nan")
    else:
        # Rate with the layout-independent start_transaction cost left out.
        record["work_txn_per_s"] = 1000.0 / (record["ops_ms_mean"] + record["commit_ms_mean"])
    return record


def load(tags):
    groups = defaultdict(list)
    failures = []
    for tag in tags:
        for line in (HERE / "results" / f"{tag}.jsonl").read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record.get("failed") or record.get("exit") or not record.get("check"):
                failures.append(record)
                continue
            mode = (record["tag"], record["segment_kib"], record["fixed_txns"],
                    record["seconds"], record["preload"])
            groups[mode].append(derive(record))
    return groups, failures


def grid(rows, field, fmt):
    bpluses = sorted({r["bplus"] for r in rows})
    radixes = sorted({r["radix"] for r in rows})
    if len(bpluses) * len(radixes) > 3 * len(rows):
        return  # an explicit layout list, not a grid
    cell = {(r["bplus"], r["radix"]): r[field] for r in rows}
    print(f"  {field} (rows: bplus, columns: radix)")
    print("  " + "b\\r".rjust(6) + "".join(str(x).rjust(9) for x in radixes))
    for b in bpluses:
        print("  " + str(b).rjust(6) + "".join(
            (format(cell[(b, x)], fmt) if (b, x) in cell else "-").rjust(9) for x in radixes))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tags", nargs="+")
    parser.add_argument("--json")
    parser.add_argument("--top", type=int, default=12)
    parser.add_argument("--reference", default="8:64")
    args = parser.parse_args()
    reference = tuple(int(n) for n in args.reference.split(":"))
    groups, failures = load(args.tags)
    out = []
    for mode, records in sorted(groups.items()):
        tag, segment_kib, fixed_txns, seconds, preload = mode
        by_layout = defaultdict(list)
        for record in records:
            by_layout[(record["bplus"], record["radix"])].append(record)
        # Per-repetition reference figures for paired ratios.
        base = {r["rep"]: r for r in by_layout.get(reference, [])}
        rows = []
        for (bplus, radix), runs in sorted(by_layout.items()):
            row = {"tag": tag, "segment_kib": segment_kib, "fixed_txns": fixed_txns,
                   "seconds": seconds, "preload": preload, "bplus": bplus, "radix": radix,
                   "reps": len(runs), "exact_bytes": all(r["exact_bytes"] for r in runs)}
            for field in FIELDS:
                values = [r[field] for r in runs]
                row[field] = statistics.median(values)
                row[field + "_min"] = min(values)
                row[field + "_max"] = max(values)
            paired = [(r["txn_per_s"] / base[r["rep"]]["txn_per_s"],
                       r["bytes_per_txn"] / base[r["rep"]]["bytes_per_txn"])
                      for r in runs if r["rep"] in base]
            row["speed_vs_ref"] = statistics.median(p[0] for p in paired) if paired else None
            row["speed_vs_ref_min"] = min(p[0] for p in paired) if paired else None
            row["speed_vs_ref_max"] = max(p[0] for p in paired) if paired else None
            row["bytes_vs_ref"] = statistics.median(p[1] for p in paired) if paired else None
            rows.append(row)
        out.extend(rows)
        what = f"{fixed_txns} txns" if fixed_txns else f"{seconds:g} s"
        print(f"\n=== {tag}: segment {segment_kib} KiB, {what}, preload {preload}, "
              f"{len(rows)} layouts, reps {min(r['reps'] for r in rows)}-"
              f"{max(r['reps'] for r in rows)}, "
              f"bytes {'exact (allocation mark)' if all(r['exact_bytes'] for r in rows) else 'from file sizes'} ===")
        grid(rows, "txn_per_s", ".1f")
        grid(rows, "bytes_per_txn", ".0f")

        def line(r):
            ratio = (f" vs {args.reference}: speed x{r['speed_vs_ref']:.3f} "
                     f"[{r['speed_vs_ref_min']:.3f}..{r['speed_vs_ref_max']:.3f}] "
                     f"bytes x{r['bytes_vs_ref']:.3f}") if r["speed_vs_ref"] else ""
            return (f"    b={r['bplus']:<4} r={r['radix']:<4} txn/s={r['txn_per_s']:6.2f} "
                    f"[{r['txn_per_s_min']:.2f}..{r['txn_per_s_max']:.2f}] "
                    f"B/txn={r['bytes_per_txn']:8.0f} "
                    f"[{r['bytes_per_txn_min']:.0f}..{r['bytes_per_txn_max']:.0f}] "
                    f"begin/ops/commit ms={r['begin_ms_mean']:.1f}/{r['ops_ms_mean']:.1f}/"
                    f"{r['commit_ms_mean']:.1f} n={r['reps']}{ratio}")

        print(f"  fastest {args.top} (end-to-end txn/s):")
        for r in sorted(rows, key=lambda r: -r["txn_per_s"])[:args.top]:
            print(line(r))
        print(f"  smallest {args.top} (bytes per transaction):")
        for r in sorted(rows, key=lambda r: r["bytes_per_txn"])[:args.top]:
            print(line(r))
    if failures:
        print(f"\n{len(failures)} failed runs:")
        for r in failures:
            print(f"  {r.get('tag')} b={r.get('bplus')} r={r.get('radix')} "
                  f"seg={r.get('segment_kib')} exit={r.get('exit')} {r.get('stderr')}")
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
