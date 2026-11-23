"""Collect the headline numbers into summary.json (all bytes = segment address space incl. 64 B
headers and alignment; S0 today, S1 attempt-uuid-inline only, S2 = S1 + this candidate,
S3 = this candidate alone with the attempt UUID still interned, S2b = record inlined in AnchorV2)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
t = json.load(open(os.path.join(R, "table_all.json")))
dist = json.load(open(os.path.join(R, "update_distribution.json")))
bulk = json.load(open(os.path.join(R, "bulk_per_instance.json")))
fit = json.load(open(os.path.join(R, "open_fit.json")))
idx = json.load(open(os.path.join(R, "index_rows.json")))
m_open = json.load(open(os.path.join(HERE, "m_open.json")))
S1_HIST_G4000 = 4368.0  # quant-attempt-uuid-inline/summary.json ghist4000.after (history-consistent height 2)
out = {"per_commit_update": {}, "bulk_per_instance": bulk, "index_rows_current": idx,
       "open_fit": fit, "changed_properties_us": m_open["changed_properties"]}
for k in ("c_k1_p1_same_number_one", "c_k100_p1_random_number_one", "c_k1000_p1_random_number_batch",
          "c_k10000_p1_random_number_batch", "c_k1000_p50_randprop_number_batch", "g_hist_k1_c4000_sdefault"):
    s = t[k + ":update"]
    out["per_commit_update"][k] = {
        "S0_today": s["S0"], "S1_attempt_inline_only": s["S1x"], "S2_stacked": s["S2x"],
        "S3_this_alone": s["S3"], "S2b_record_in_anchor": s["S2x"] - (s["S2"] - s["S2b"]),
        "incremental_S1_to_S2": s["S1x"] - s["S2x"], "standalone_S0_to_S3": s["S0"] - s["S3"],
        "phase_mean": s["phase"], "dir_leaves_mean[S0,S1,S2]": s["dir_leaves_mean[all,S1,S2]"],
        "dir_branches_mean[S0,S1,S2]": s["dir_branches_mean[all,S1,S2]"],
        "record_alloc_bytes": s["record_payload"] + 64, "p10_p50_p90_S0": [dist[k]["S0"][q] for q in ("p10", "p50", "p90")]}
g = out["per_commit_update"]["g_hist_k1_c4000_sdefault"]
k1 = out["per_commit_update"]["c_k1_p1_same_number_one"]
n = 4000
out["long_run_4000_commits_k1"] = {
    "S0_MB": g["S0_today"] * n / 1e6, "S3_this_alone_MB": g["S3_this_alone"] * n / 1e6,
    "S1_attempt_inline_hist_MB": S1_HIST_G4000 * n / 1e6,
    "S2_stacked_hist_MB": k1["S2_stacked"] * n / 1e6,  # no slot reservations in S2 updates -> height 2 as k1
    "S2_stacked_measured_geometry_MB": g["S2_stacked"] * n / 1e6,
    "segments_4MiB": {"S0": 12, "S3": -(-int(g["S3_this_alone"] * n + 104e3) // 4190208),
                      "S1": -(-int(S1_HIST_G4000 * n + 104e3) // 4190208),
                      "S2": -(-int(k1["S2_stacked"] * n + 104e3) // 4190208)}}
json.dump(out, open(os.path.join(HERE, "summary.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k in ("per_commit_update", "long_run_4000_commits_k1")}, indent=1)[:6000])
