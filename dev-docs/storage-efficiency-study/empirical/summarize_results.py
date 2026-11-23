"""Print a compact table of every c_*.json update experiment and curve statistics."""
import glob
import json
import os
import statistics

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
for p in sorted(glob.glob(os.path.join(R, "c_*.json"))):
    r = json.load(open(p))
    seg = [x["segment"] for x in r["rows"]]
    cum = 0
    curve = []
    for i, s in enumerate(seg, 1):
        cum += s
        if i in (1, 10, 50, 100, 150, 200):
            curve.append((i, cum))
    first50 = statistics.fmean(seg[:50])
    last50 = statistics.fmean(seg[-50:])
    fd = {}
    for x in r["rows"]:
        for k, v in x["file_delta_by_kind"].items():
            fd[k] = fd.get(k, 0) + v
    print(f"{r['label']:40s} load: seg {r['load']['segment_bytes']:>10d} jrnl {r['load']['journal_bytes']:>8d} "
          f"({r['load']['segment_bytes'] / max(r['k'], 1):.0f} B/inst seg, {r['load']['journal_bytes'] / max(r['k'], 1):.0f} B/inst jrnl)")
    s, j = r["segment_per_commit"], r["journal_per_commit"]
    print(f"   per-commit segment mean {s['mean']:.0f} median {s['median']:.0f} p10 {s['p10']} p90 {s['p90']} "
          f"min {s['min']} max {s['max']} | journal mean {j['mean']:.0f} | ratio {s['mean'] / j['mean']:.1f}x")
    print(f"   first-50 mean {first50:.0f} last-50 mean {last50:.0f}; cumulative segment bytes {curve}")
    print(f"   file-size deltas over 200 commits by kind: {fd}")
    print(f"   allocs/commit {r['allocs_per_commit_total']:.1f}, header bytes/commit {r['headers_per_commit_bytes']:.0f}; "
          f"median ms begin {r.get('begin_ms', {}).get('median', float('nan')):.2f} set {r['set_ms']['median']:.2f} "
          f"commit {r['commit_ms']['median']:.2f}")
