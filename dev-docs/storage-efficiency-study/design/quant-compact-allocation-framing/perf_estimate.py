"""Estimate begin/commit latency effect of fewer segment files (derived, not measured).

Measured (empirical/results/g_hist_*.json): with 4 MiB segments, begin/commit latency grows with the number
of segment files; with one 64 MiB segment the same history has a flatter curve. Model:
    t_4MiB(N) = t_64MiB(N) + slope * (segments_4MiB(N) - 1)          (fit slope by least squares)
Then the candidate's latency at N commits = t_64MiB(N) + slope * (segments_candidate(N) - 1), where
segments_candidate(N) comes from the re-laid-out marks (results/g_hist_4000.json).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EMP = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical\results"

g4 = json.load(open(os.path.join(EMP, "g_hist_k1_c4000_sdefault.json")))
g64 = {r["commits_done"]: r for r in json.load(open(os.path.join(EMP, "g_hist_k1_c3000_s67108864.json")))}
q = json.load(open(os.path.join(HERE, "results", "g_hist_4000.json")))
cap = q["capacity"]
# cumulative candidate marks -> segment number at each commit count
rows = q["rows"]  # generation 2.. ; updates are generations 6..4005
base_gen = 5
cum_b = cum_c = None
start_b = start_c = None
lin_b = {}
lin_c = {}
# rebuild absolute linear marks: first row's 'before' delta is from gen1 mark; reconstruct from final
tot_b = 4096
tot_c = 4096
for r in rows:
    tot_b += r["before"]
    tot_c += r["candidate"]
    lin_b[r["generation"]] = tot_b
    lin_c[r["generation"]] = tot_c
# note: first generation mark (gen 1) itself sits above 4096; the offset is tiny (bootstrap) and identical
# in form for both, so it does not change segment counts materially.


def segs(lin):
    return (lin - 1) // cap + 1


out = {"rows": []}
for metric in ("commit_ms_median", "begin_ms_median"):
    xs, ys = [], []
    for r in g4:
        n = r["commits_done"]
        if n in g64:
            xs.append(r["segments"] - 1)
            ys.append(r[metric] - g64[n][metric])
    slope = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
    out[metric + "_slope_per_segment"] = slope
for r in g4:
    n = r["commits_done"]
    g = base_gen + n
    sb, sc = segs(lin_b[g]), segs(lin_c[g])
    row = {"commits": n, "segments_before_measured": r["segments"], "segments_before_replayed": sb,
           "segments_candidate": sc}
    for metric in ("commit_ms_median", "begin_ms_median"):
        slope = out[metric + "_slope_per_segment"]
        row[metric + "_measured"] = round(r[metric], 2)
        row[metric + "_candidate_est"] = round(r[metric] - slope * (sb - sc), 2)
    out["rows"].append(row)
json.dump(out, open(os.path.join(HERE, "perf_estimate.json"), "w"), indent=1)
print({k: round(v, 3) for k, v in out.items() if k != "rows"})
for row in out["rows"]:
    print(row)
