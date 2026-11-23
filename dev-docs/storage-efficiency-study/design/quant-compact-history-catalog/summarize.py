"""Combine heap census, peak and microbenchmark runs into quant_summary.json."""
import json, statistics as st
a = json.load(open("open_h3000.json", encoding="utf-8"))["open_heap"]
b = json.load(open("open_h4500.json", encoding="utf-8"))["open_heap"]
g = json.load(open("grow_h3000_to_4500.json", encoding="utf-8"))["grow"]
per_rev_blocks = (b["blocks"] - a["blocks"]) / 1500
per_rev_bytes = (b["bytes"] - a["bytes"]) / 1500
foot = {48: 64, 88: 96, 89: 112, 568: 576}  # measured address step per size (overhead_probe.py)
hyd_foot = sum(foot.values())
runs = [json.loads(l) for l in open("peak_runs.jsonl", encoding="utf-8")]
r3 = [r for r in runs if r["db"] == "h3000"]; r45 = [r for r in runs if r["db"] == "h4500"]
priv = [(y["private_delta"] - x["private_delta"]) / 1500 for x, y in zip(r3, r45)]
peak = [(y["peak_delta"] - x["peak_delta"]) / 1500 for x, y in zip(r3, r45)]
trans = [(y["peak_minus_after"] - x["peak_minus_after"]) / 1500 for x, y in zip(r3, r45)]
t3 = [t for r in r3 for t in r["primed_open_ms"]]; t45 = [t for r in r45 for t in r["primed_open_ms"]]
bench = [json.loads(l) for l in open("bench_runs.jsonl", encoding="utf-8")]
bt = {}
for r in bench:
    bt.setdefault((r["mode"], r["n"]), []).append(r)
bsum = {f"{m}_{n}": {k: round(st.mean(x[k] for x in v), 1)
                    for k in ("build_ns_per_rev", "private_bytes_per_rev", "at_ns", "outcome_lookup_ns")}
        for (m, n), v in bt.items()}
out = {
    "hydrated_per_revision_heap_blocks": per_rev_blocks,
    "hydrated_per_revision_requested_bytes": round(per_rev_bytes, 1),
    "hydrated_block_sizes_requested": {"Publication make_shared": 568, "prior Bytes": 89,
                                       "outcomes map node": 88, "drawn set node": 48},
    "hydrated_block_footprint_bytes": foot, "hydrated_footprint_sum": hyd_foot,
    "history_vector_slot_bytes": "16 (+ up to 50% growth slack)",
    "writer_per_commit_blocks": g["heap"]["blocks"] / (g["to"] - g["from"]),
    "writer_per_commit_requested_bytes": round(g["heap"]["bytes"] / (g["to"] - g["from"]), 1),
    "writer_extra_block": "88 B touched vector (1 PropertyRef: concept UUID + SSO std::string 'p0')",
    "unprimed_open_private_slope_B_per_rev": [round(x) for x in priv],
    "unprimed_open_peak_slope_B_per_rev": [round(x) for x in peak],
    "unprimed_open_transient_above_retained_B_per_rev": [round(x) for x in trans],
    "primed_open_ms_mean": {"h3000": round(st.mean(t3), 1), "h4500": round(st.mean(t45), 1)},
    "open_time_slope_us_per_rev": round((st.mean(t45) - st.mean(t3)) / 1500 * 1e3, 1),
    "model_bench": bsum,
}
json.dump(out, open("quant_summary.json", "w", encoding="utf-8"), indent=1)
print(json.dumps(out, indent=1))
