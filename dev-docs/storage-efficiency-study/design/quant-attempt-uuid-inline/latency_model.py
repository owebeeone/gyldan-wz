"""Fit measured commit/begin medians (g_hist runs) to: base + drift*commits + per_sealed*sealed.

The 64 MiB-segment run has no sealed segment, so it gives base+drift; the 4 MiB run adds
sealed segments, every one of which the before-world commit touches (sim_touch.py)."""
import json
R = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical\results"
big = json.load(open(R + r"\g_hist_k1_c3000_s67108864.json"))
dflt = json.load(open(R + r"\g_hist_k1_c4000_sdefault.json"))
after = json.load(open("ghist_buckets.json"))


def fit(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b


out = {}
for key in ("commit_ms_median", "begin_ms_median"):
    a0, drift = fit([r["commits_done"] for r in big], [r[key] for r in big])
    # residual of the 4 MiB run after removing base+drift (base from the 4 MiB run's first bucket)
    base = dflt[0][key] - drift * dflt[0]["commits_done"]
    xs = [r["segments"] - 1 for r in dflt]
    ys = [r[key] - base - drift * r["commits_done"] for r in dflt]
    c0, per_seg = fit(xs, ys)
    out[key] = {"base": base, "drift_per_commit": drift, "per_sealed_segment": per_seg, "intercept": c0}
    print(f"{key}: base {base:.2f} ms, drift {drift * 1000:.2f} ms/1000 commits, "
          f"per sealed segment {per_seg:.2f} ms (intercept {c0:.2f})")
# predictions at 4000 commits
cm, bm = out["commit_ms_median"], out["begin_ms_median"]
# after-world: 1 sealed segment touched by a commit (sim_touch), segment files = used/4 MiB body
body = 4 * 2**20 - 4096
used_after = 4000 * after[-1]["after"] + 122_000  # + load bytes before the updates (approx)
segs_after = int(used_after // body) + 1
pred = {
    "commit_before_measured": dflt[-1]["commit_ms_median"],
    "commit_after_pred_keep_drift": cm["base"] + cm["drift_per_commit"] * 4000 + cm["per_sealed_segment"] * 1,
    "commit_after_pred_no_drift": cm["base"] + cm["per_sealed_segment"] * 1,
    "begin_before_measured": dflt[-1]["begin_ms_median"],
    "segments_after": segs_after,
    "begin_after_pred": bm["base"] + bm["drift_per_commit"] * 4000 + bm["per_sealed_segment"] * (segs_after - 1),
}
print(json.dumps(pred, indent=1))
json.dump({"fit": out, "prediction_4000": pred}, open("latency_model.json", "w"), indent=1)
