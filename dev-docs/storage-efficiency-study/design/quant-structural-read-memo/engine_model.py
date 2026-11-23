"""Map measured storage-level speedups (this prototype) onto engine-level operations.

Inputs
  results/summary_timing_{300,7000_h,30000_h}.json  (analyze.py over bench runs on the real
      headers; 'hbefore' = unmodified headers, 'hovl0' = overlay compiled with every memo off,
      both are baselines; the spread between them is code-layout noise of the toolchain)
  ../quant-identity-and-view-caches/results/fit.json  (engine lookup decomposition from Python
      timings: try_get = X + 3 Lf + 2 Li + Lr; unit costs per database; one-property commit loop;
      open model lookups per generation)
Model
  each engine lookup L = o + s, only the storage part s speeds up; o in {0.5, 1, 2} us.
  warm = the layer's View already holds a memo (ModelView layers / checkpoint points are
  long-lived View copies, database.h:161-206); cold = first read of a revision (fresh memo).
Output: results/engine_model.json (and a printed digest)
"""
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
FIT = os.path.join(HERE, "..", "quant-identity-and-view-caches", "results", "fit.json")
KEYS = ["r_get_view", "r_get_hot", "r_latest_get", "r_find_intern", "r_interned", "r_scan_row",
        "w_get_view", "txn_get", "populate_put", "populate_intern", "assign_put", "insert_put",
        "assign_commit", "assign_begin", "r_walk_view", "w_walk_view"]


def summary(tag):
    return json.load(open(os.path.join(HERE, "results", f"summary_timing_{tag}.json")))


def stats(s, variant):
    out = {}
    for k in KEYS:
        after = s["variants"][variant]["values"].get(k)
        if not after:
            continue
        a = statistics.median(after)
        row = {"after": round(a, 2)}
        for b in ("hbefore", "hovl0"):
            vals = s["variants"].get(b, {}).get("values", {}).get(k)
            if vals:
                row[b] = round(statistics.median(vals), 2)
                row["x_vs_" + b] = round(statistics.median(vals) / a, 2)
        xs = [row[x] for x in row if x.startswith("x_vs_")]
        row["x_lo"], row["x_hi"] = min(xs), max(xs)
        row["before_mid"] = round(statistics.median(
            [row[b] for b in ("hbefore", "hovl0") if b in row]), 2)
        out[k] = row
    return out


def main():
    fit = json.load(open(FIT))
    dbs = fit["dbs"]
    measured = {}
    for tag in ("300", "7000_h", "30000_h"):
        try:
            s = summary(tag)
        except FileNotFoundError:
            continue
        measured[tag] = {v: stats(s, v) for v in s["variants"] if v not in ("hbefore", "hovl0")}
        measured[tag]["_identical_results"] = s["identical_results_all_variants"]
        measured[tag]["_identical_allocation_mark"] = s["identical_allocation_mark_all_variants"]

    eng = {}
    mapping = {"c_k1_p1_same_number_one": "300", "f_k100": "300", "f_k10000": "30000_h",
               "c_k1000_p50_randprop_number_batch": "7000_h"}
    for db, tag in mapping.items():
        if tag not in measured:
            continue
        u = dbs[db]["unit_costs_us"]
        before = u["X"] + 3 * u["Lf"] + 2 * u["Li"] + u["Lr"]
        res = {"bench_rows": tag, "try_get_before_model_us": round(before, 1),
               "try_get_before_measured_us": round(dbs[db]["try_get"]["before_us"], 1)}
        for v in ("hLNRW", "hLN", "hABCLNRW"):
            m = measured[tag].get(v)
            if not m:
                continue
            r = {}
            for mode in ("warm", "cold"):
                for bound in ("x_lo", "x_hi"):
                    if mode == "warm":
                        rf, ri, rr = (m["r_find_intern"][bound], m["r_get_view"][bound],
                                      m["r_interned"][bound])
                    else:
                        rf = ri = rr = m["r_latest_get"][bound]
                    afters = []
                    for o in (0.5, 1.0, 2.0):
                        afters.append(u["X"] + 3 * (o + (u["Lf"] - o) / rf)
                                      + 2 * (o + (u["Li"] - o) / ri) + (o + (u["Lr"] - o) / rr))
                    r[f"{mode}_{bound}"] = [round(min(afters), 1), round(max(afters), 1)]
            # lookup-dominated composites scale with the harmonic-mean lookup ratio (warm)
            hm = {b: 3 / (1 / m["r_find_intern"][b] + 1 / m["r_get_view"][b]
                          + 1 / m["r_interned"][b]) for b in ("x_lo", "x_hi")}
            comp = dbs[db].get("composite", {}).get("instance_reading")
            if comp:
                ir = comp["measured_before_us"]
                r["instance_reading_us"] = {"before": round(ir),
                                            "after": [round(ir / hm["x_hi"]), round(ir / hm["x_lo"])]}
            fpc = dbs[db].get("find_per_candidate")
            r["lookup_ratio_warm"] = [round(hm["x_lo"], 2), round(hm["x_hi"], 2)]
            res[v] = r
        eng[db] = res

    # ---- one-property commit loop (engine, measured: begin/set/commit ms)
    loop = {}
    for key, tag in (("1_instance", "300"), ("10k_instances", "30000_h")):
        if tag not in measured:
            continue
        c = fit["one_property_commit_loop"][key]
        m = measured[tag]["hLNRW"]
        set_lookups = c["model_set_lookups_ms"]
        hm_lo = 3 / sum(1 / m[k]["x_lo"] for k in ("r_find_intern", "r_get_view", "r_interned"))
        hm_hi = 3 / sum(1 / m[k]["x_hi"] for k in ("r_find_intern", "r_get_view", "r_interned"))
        # storage work inside the engine commit: ~4 Index assigns + 1 intern (= Pool, Fwd, Rev
        # inserts) per one-property commit (census: 10.2 bptfield boxes/commit; attribution:
        # pool/intern_fwd ~50 shifted slots, intern_rev ~5, index ~4 per commit)
        d_assign = [(m["assign_put"]["before_mid"] - m["assign_put"]["after"]) / 1000]
        d_insert = [(m["insert_put"]["before_mid"] - m["insert_put"]["after"]) / 1000]
        storage_before = (4 * m["assign_put"]["before_mid"] + 3 * m["insert_put"]["before_mid"]) / 1000
        storage_after = (4 * m["assign_put"]["after"] + 3 * m["insert_put"]["after"]) / 1000
        save_set = [set_lookups * (1 - 1 / hm_lo), set_lookups * (1 - 1 / hm_hi)]
        save_commit = storage_before - storage_after
        total = c["loop_ms"]
        loop[key] = {
            "loop_before_ms": round(total, 2),
            "set_before_ms": round(c["measured_set_ms"], 3),
            "set_saving_ms": [round(x, 3) for x in save_set],
            "commit_before_ms": round(c["measured_commit_ms"], 2),
            "commit_storage_part_before_ms(model)": round(storage_before, 2),
            "commit_storage_part_after_ms(model)": round(storage_after, 2),
            "commit_saving_ms": round(save_commit, 2),
            "begin_before_ms": round(c["measured_begin_ms"], 2),
            "loop_after_ms": [round(total - save_set[1] - save_commit, 2),
                              round(total - save_set[0] - save_commit, 2)],
            "loop_saving_pct": [round(100 * (save_set[0] + save_commit) / total, 1),
                                round(100 * (save_set[1] + save_commit) / total, 1)],
        }

    # ---- bulk insert per instance (engine commit phase ~ storage puts): 3 Index inserts + 1 intern
    bulk = {}
    for key, tag in (("~100_instances", "300"), ("~2.3k_instances", "7000_h"), ("~10k_instances", "30000_h")):
        if tag not in measured:
            continue
        m = measured[tag]["hLNRW"]
        b = (3 * m["populate_put"]["before_mid"] + m["populate_intern"]["before_mid"]) / 1000
        a = (3 * m["populate_put"]["after"] + m["populate_intern"]["after"]) / 1000
        bulk[key] = {"storage_ms_per_instance_before": round(b, 2),
                     "storage_ms_per_instance_after": round(a, 2), "x": round(b / a, 2)}

    # ---- open: hydration reads every generation's View once (database.h:209-239)
    opn = {}
    for key, tag in (("c_k1_p1_same_number_one", "300"), ("g_hist_k1_c4000_sdefault", "300"),
                     ("f_k10000", "30000_h")):
        if tag not in measured:
            continue
        o = fit["open"][key]
        m = measured[tag]["hLNRW"]["r_walk_view"]
        per_gen = o["model_lookup_us_per_generation"]
        saving_ms = [o["generations"] * per_gen * (1 - 1 / m[x]) / 1000 for x in ("x_lo", "x_hi")]
        opn[key] = {"open_before_ms": round(o["open_ms_min"], 1), "generations": o["generations"],
                    "walk_x": [m["x_lo"], m["x_hi"]],
                    "open_after_ms": [round(o["open_ms_min"] - saving_ms[1], 1),
                                      round(o["open_ms_min"] - saving_ms[0], 1)]}

    out = {"measured": measured, "engine_lookups": eng, "one_property_commit_loop": loop,
           "bulk_insert": bulk, "open": opn}
    json.dump(out, open(os.path.join(HERE, "results", "engine_model.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "measured"}, indent=1))
    for tag, vs in measured.items():
        print("==", tag, "identical results:", vs["_identical_results"], "identical mark:",
              vs["_identical_allocation_mark"])
        for v, m in vs.items():
            if v.startswith("_"):
                continue
            print(f"  {v:9s}", " ".join(f"{k}={m[k]['before_mid']}->{m[k]['after']}({m[k]['x_lo']}-{m[k]['x_hi']}x)"
                                        for k in ("r_get_view", "r_latest_get", "r_find_intern", "r_scan_row", "txn_get", "populate_put", "assign_put", "insert_put", "r_walk_view") if k in m))


if __name__ == "__main__":
    main()
