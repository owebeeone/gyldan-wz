"""Cost model for 'persistent-writer-context' from measured inputs (no DB access).

Inputs (all produced in this folder or by the empirical round, read-only):
  results/ctx_bench_run1.jsonl, results/ctx_bench_run2.jsonl  native micro-benchmarks (MSVC /O2)
  results/phases_*.json        per-phase wall/thread-CPU/page-fault/IO counters (exp_phases.py)
  results/multi_*.json         commit cost vs updates per transaction (exp_multi.py)
  ../quant-catalog-scan-once/results/scan_cost_native.json  native Catalog::scan cost per F
  ../../empirical/results/g_hist_k1_c4000_sdefault.json     4,000-commit history run
  ../../empirical/results/b2_batch_txn_5000_250.json         batched bulk insert
  ../../empirical/results/b_inserts_1_10_100_1000.json       bulk insert one txn / per txn
  ../quant-bulk-commit-linear/marks.json                     per-segment split of crossing generations
Writes results/estimate.json and prints a summary.
"""
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.normpath(os.path.join(HERE, "..", ".."))
R = os.path.join(HERE, "results")


def jl(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-16"):
        try:
            text = raw.decode(enc)
            if "{" in text:
                break
        except UnicodeDecodeError:
            continue
    return {o["name"]: o for o in (json.loads(l) for l in text.splitlines() if l.strip().startswith("{"))}


b1 = jl(os.path.join(R, "ctx_bench_run1.jsonl"))
b2 = jl(os.path.join(R, "ctx_bench_run2.jsonl"))


def bench(name):
    v = [b1[name]["median_ms"], b2[name]["median_ms"]]
    return {"lo": min(v), "hi": max(v), "mid": sum(v) / 2}


C = {
    "index_zero_4MiB": bench("alloc_index_4MiB_make_unique_zero_free"),
    "ctx_arrays_1MiB": bench("context_arrays_1MiB_make_shared"),
    "admission_sw_fresh_map": bench("map_crc_sw_unmap (admission today)"),
    "admission_hw_fresh_map": bench("map_crc_hw3_unmap (admission with hw crc)"),
    "crc_sw_4MiB_resident": bench("crc_sw_4MiB_heap"),
    "crc_hw3_4MiB_resident": bench("crc_hw3_4MiB_heap"),
    "soft_faults_4MiB": bench("map_touch_pages_unmap"),
    "protect_toggle": {"lo": b2["protect_toggle_dirty_rw_view_4MiB (RO then RW)"]["median_ms"]} ,
}
walk = [b1["cold_index_walk_prefaulted_view"]["median_ms"] - b1["index_alloc_only_for_walk_baseline"]["median_ms"],
        b2["cold_index_walk_prefaulted_view"]["median_ms"] - b2["index_alloc_only_for_walk_baseline"]["median_ms"]]
C["cold_walk_4MiB_resident"] = {"lo": min(walk), "hi": max(walk)}
fault_us = C["soft_faults_4MiB"]["mid"] / 1025 * 1e3  # us per soft fault

scan = json.load(open(os.path.join(SCR, "design", "quant-catalog-scan-once", "results", "scan_cost_native.json")))
scan_rows = {r["db"]: r for r in scan["folders"]}  # n1: F=3, k10k: F=16 (sibling, logging off)
S3 = max(scan_rows["n1"]["scan_us_idle"], scan_rows["n1"]["scan_us_db_open"]) / 1e3
S16_lo = min(scan_rows["k10k"]["scan_us_idle"], scan_rows["k10k"]["scan_us_db_open"]) / 1e3
S16_hi = max(scan_rows["k10k"]["scan_us_idle"], scan_rows["k10k"]["scan_us_db_open"]) / 1e3
S16 = (S16_lo + S16_hi) / 2

P = {k: json.load(open(os.path.join(R, f"phases_{k}.json"))) for k in ("k1", "k100", "k1000", "k10k", "h12", "h64m", "k64")}


def ph(k, blk, p, f):
    return P[k][blk][p][f]


out = {"components_ms": C, "soft_fault_us": fault_us, "scan_ms": {"F3": S3, "F16": [S16_lo, S16_hi]}}

# ---------------- one-property commit, 1 instance (N=1, F=3: 4 scans per begin)
k = "k1"
beg_cpu, beg_wall = ph(k, "update", "begin", "thread_cpu_ms"), ph(k, "update", "begin", "wall_ms")
stall1 = beg_wall - beg_cpu  # off-CPU wait after a commit; absent after a rollback
frontier_faults = ph(k, "begin_rollback", "begin", "faults") - 1027 - 258
ctx1_lo = C["index_zero_4MiB"]["lo"] + C["ctx_arrays_1MiB"]["lo"] + 3 * S3 + frontier_faults * fault_us / 1e3 + 0.10
ctx1_hi = C["index_zero_4MiB"]["hi"] + C["ctx_arrays_1MiB"]["hi"] + 3 * S3 + frontier_faults * fault_us / 1e3 + 0.20
k1 = {
    "before": {"begin_wall": beg_wall, "begin_cpu": beg_cpu, "set_wall": ph(k, "update", "set", "wall_ms"),
               "commit_wall": ph(k, "update", "commit", "wall_ms"), "commit_cpu": ph(k, "update", "commit", "thread_cpu_ms"),
               "offcpu_stall_in_begin_after_commit": stall1,
               "empirical_round_ms": {"begin": 7.614, "set": 0.362, "commit": 2.70}},
    "context_cost_removed_from_begin_cpu": [ctx1_lo, ctx1_hi],
}
k1["after"] = {"begin_cpu": [beg_cpu - ctx1_hi, beg_cpu - ctx1_lo],
               "begin_wall": [beg_wall - ctx1_hi, beg_wall - ctx1_lo],
               "commit_wall": [k1["before"]["commit_wall"] - 0.5, k1["before"]["commit_wall"]],
               "note": "commit at N=1 has no sealed-segment admissions (6 faults); only a small cold walk of the frontier goes"}
out["k1_one_property_commit"] = k1

# ---------------- one-property commit, 10k instances (N=14, F=16: 17 scans per begin)
k = "k10k"
nseg = P[k]["segments"]
beg_cpu, beg_wall = ph(k, "update", "begin", "thread_cpu_ms"), ph(k, "update", "begin", "wall_ms")
com_cpu, com_wall = ph(k, "update", "commit", "thread_cpu_ms"), ph(k, "update", "commit", "wall_ms")
com_faults = ph(k, "update", "commit", "faults")
adm_commit = round(com_faults / 1024)
beg_faults = ph(k, "update", "begin", "faults")
extra_beg_faults = beg_faults - nseg * 1027 - 258
idx = [nseg * C["index_zero_4MiB"]["lo"], nseg * C["index_zero_4MiB"]["hi"]]
scans_open = [(nseg + 2) * S16_lo, (nseg + 2) * S16_hi]
named_begin = [idx[0] + C["ctx_arrays_1MiB"]["lo"] + scans_open[0] + extra_beg_faults * fault_us / 1e3 + nseg * 0.12,
               idx[1] + C["ctx_arrays_1MiB"]["hi"] + scans_open[1] + extra_beg_faults * fault_us / 1e3 + nseg * 0.15
               + (extra_beg_faults / 1024) * C["crc_sw_4MiB_resident"]["hi"]]
k64_commit_cpu = ph("k64", "update", "commit", "thread_cpu_ms")
adm_cost = [adm_commit * C["admission_sw_fresh_map"]["lo"], adm_commit * C["admission_sw_fresh_map"]["hi"]]
m4 = json.load(open(os.path.join(R, "multi_m4.json")))
m64 = json.load(open(os.path.join(R, "multi_m64.json")))


def slope(rows):
    a = [r for r in rows if r["m"] == 8][0]
    b = [r for r in rows if r["m"] == 64][0]
    return (b["commit_thread_cpu_ms"] - a["commit_thread_cpu_ms"]) / 56


after_beg_cpu = [k1["after"]["begin_cpu"][0] + (S16_lo - S3), k1["after"]["begin_cpu"][1] + (S16_hi - S3) + 1.0]
stall = beg_wall - beg_cpu
after_com_cpu = [3.5, 8.5]
k10 = {
    "before": {"segments": nseg, "begin_wall": beg_wall, "begin_cpu": beg_cpu,
               "set_wall": ph(k, "update", "set", "wall_ms"), "commit_wall": com_wall, "commit_cpu": com_cpu,
               "commit_faults": com_faults, "sealed_segments_admitted_per_commit": adm_commit,
               "begin_faults": beg_faults, "empirical_round_ms": {"begin": 49.424, "set": 0.906, "commit": 55.34}},
    "decomposition": {
        "begin_named_context_costs_cpu": named_begin,
        "of_which_space_open_catalog_scans": scans_open,
        "of_which_allocation_index_zero": idx,
        "commit_admissions_crc_plus_faults": adm_cost,
        "commit_same_data_one_64MiB_unsealed_segment_cpu": k64_commit_cpu,
        "commit_cpu_excess_over_64MiB_layout": com_cpu - k64_commit_cpu,
        "commit_excess_not_crc_faults (cold-index re-walks, per-segment)": [com_cpu - k64_commit_cpu - adm_cost[1],
                                                                         com_cpu - k64_commit_cpu - adm_cost[0]],
        "marginal_model_cost_per_extra_update_cpu": {"4MiB_segments": slope(m4), "64MiB_segment": slope(m64)},
    },
}
k10["after"] = {"begin_cpu": after_beg_cpu, "begin_wall": [after_beg_cpu[0] + stall, after_beg_cpu[1] + stall],
                "commit_cpu": after_com_cpu, "commit_wall": [after_com_cpu[0] + 1.0, after_com_cpu[1] + 1.5],
                "basis": "begin: k1 residual + before_write scan at F=16 (+<=1 ms deeper engine begin); commit: "
                         "between the k1 floor and the 64MiB-layout commit (16-18 ms, which still carries "
                         "large-frontier walks); per-update model slope <=0.84 ms"}
# If catalog-scan-once lands first it takes all N+3 scans; this candidate then saves the rest.
k10["after_if_catalog_scan_once_first"] = {
    "begin_cpu_saved_by_this_candidate": [beg_cpu - S16_hi * (nseg + 3) - (after_beg_cpu[1] - S16_hi),
                                          beg_cpu - S16_lo * (nseg + 3) - (after_beg_cpu[0] - S16_lo)],
    "commit_cpu_saved_by_this_candidate": [com_cpu - after_com_cpu[1], com_cpu - after_com_cpu[0]]}
out["k10k_one_property_commit"] = k10

# ---------------- long run: 4,000 one-property commits on one instance (empirical g_hist)
g = json.load(open(os.path.join(SCR, "empirical", "results", "g_hist_k1_c4000_sdefault.json")))
tot_before = 0.0
tot_after = [0.0, 0.0]
prev = 0
rows = []
beg_base = g[0]["begin_ms_median"]
com_base = g[0]["commit_ms_median"]
ctx_mid = [ctx1_lo, ctx1_hi]
for r in g:
    n = r["commits_done"] - prev
    prev = r["commits_done"]
    b = r["begin_ms_median"] + r["set_ms_median"] + r["commit_ms_median"]
    tot_before += n * b
    F = r["segments"] + 2
    a_lo = (beg_base - ctx_mid[1]) + (F - 3) * (S16 / 16) + r["set_ms_median"] + com_base
    a_hi = (beg_base - ctx_mid[0]) + (F - 3) * (S16 / 16) + r["set_ms_median"] + com_base + 1.0
    tot_after[0] += n * a_lo
    tot_after[1] += n * a_hi
    rows.append({"commits_done": r["commits_done"], "segments": r["segments"], "before_ms": b, "after_ms": [a_lo, a_hi]})
out["long_run_4000_commits"] = {"before_total_s": tot_before / 1e3, "after_total_s": [x / 1e3 for x in tot_after],
                                "last_bucket": rows[-1], "rows": rows,
                                "assumes": "after-begin = N=1 begin minus measured context costs, plus before_write scan "
                                           "growth; after-commit = 1-segment commit (+<=1 ms reader frontier walk)"}

# ---------------- bulk insert
bb = json.load(open(os.path.join(SCR, "empirical", "results", "b2_batch_txn_5000_250.json")))
marks = json.load(open(os.path.join(SCR, "design", "quant-bulk-commit-linear", "marks.json")))
fr = [c["per_segment"][str(c["from"][0])]["frac_bytes"] for c in marks["b2_batch_txn_5000_250"]["crossing"]]
rws = [r for r in bb if "done" in r]
cross_idx = [3, 7, 10, 13, 16]  # batches whose generation crossed a segment (gens 8,12,15,18,21)
base = statistics.median(r["commit_s"] for i, r in enumerate(rws) if i not in cross_idx)
pred = [f * base for f in fr]
obs = [rws[i]["commit_s"] - statistics.median([rws[j]["commit_s"] for j in (i - 1, i + 1)]) for i in cross_idx]
per_inst_before = (sum(r["commit_s"] for r in rws) + sum(r["us_per_create"] * 250e-6 for r in rws)) / 5000 * 1e3
replay_ms_per_inst = sum(obs) / 5000 * 1e3
bins = {r["label"]: r for r in json.load(open(os.path.join(SCR, "empirical", "results", "b_inserts_1_10_100_1000.json")))}
one1000 = bins["b_one_txn_1000_p1"]["us_per_instance"] / 1e3
f1000 = marks["b_one_txn_1000_p1"]["crossing"][0]["per_segment"]["1"]["frac_bytes"]
s2000 = marks["b2_one_txn_2000_250"]["crossing"][0]["per_segment"]
f2000 = [s2000["1"]["frac_bytes"], s2000["1"]["frac_bytes"] + s2000["2"]["frac_bytes"]]
b2one = json.load(open(os.path.join(SCR, "empirical", "results", "b2_one_txn_2000_250.json")))
commit2000 = b2one[-1]["final_commit_s"]
creates2000 = sum(r["us_per_create"] * 250e-6 for r in b2one if "done" in r)


def passes(fracs, alpha):
    return 1 + sum(f ** alpha for f in fracs)


out["bulk_insert"] = {
    "batch_250_per_txn": {"before_ms_per_instance": per_inst_before,
                          "rollover_replay_ms_per_instance_measured": replay_ms_per_inst,
                          "replay_excess_observed_s": obs, "replay_excess_predicted_s(frac_before_rollover x pass)": pred,
                          "after_ms_per_instance": [per_inst_before - replay_ms_per_inst - 0.25,
                                                    per_inst_before - replay_ms_per_inst - 0.10]},
    "one_txn_1000": {"before_ms_per_instance": one1000, "rollovers": 1, "frac_before": f1000,
                     "after_ms_per_instance": [one1000 / passes([f1000], 1.0), one1000 / passes([f1000], 1.7)]},
    "one_txn_2000": {"before_ms_per_instance": (commit2000 + creates2000) / 2000 * 1e3, "rollovers": 2,
                     "frac_before": f2000,
                     "after_ms_per_instance": [(commit2000 / passes(f2000, 1.0) + creates2000) / 2000 * 1e3,
                                               (commit2000 / passes(f2000, 1.7) + creates2000) / 2000 * 1e3]},
    "per_txn_1000": {"before_ms_per_instance": bins["b_per_txn_1000_p1"]["us_per_instance"] / 1e3,
                     "per_txn_100_N1_ms": bins["b_per_txn_100_p1"]["us_per_instance"] / 1e3},
}
with open(os.path.join(R, "estimate.json"), "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "long_run_4000_commits"}, indent=1)[:9000])
lr = out["long_run_4000_commits"]
print("long run: before %.1f s  after %.1f-%.1f s  last bucket %s" % (lr["before_total_s"], *lr["after_total_s"], lr["last_bucket"]))
