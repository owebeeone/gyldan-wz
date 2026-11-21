"""Distribution (p10/p50/p90/mean) of per-commit bytes before/after for update commits."""
import json, os, sys, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import quant
DBS = (r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical\dbs")
PLAN = {"c_k1_p1_same_number_one": 6, "c_k100_p1_random_number_one": 6,
        "c_k1000_p1_random_number_batch": 9, "c_k10000_p1_random_number_batch": 45,
        "c_k1000_p50_randprop_number_batch": 9, "g_hist_k1_c4000_sdefault": 6}
out = {}
for label, first in PLAN.items():
    c = quant.Census(os.path.join(DBS, label))
    rows = [c.generation(g) for g in range(first, c.db.top["number"] + 1)]
    rows = [r for r in rows if r]
    res = {}
    for k in ("S0", "S1x", "S2x", "S3", "P0", "P3nd", "P3dir", "rec"):
        if k == "P0":
            v = [r["phase"]["P0"] + r["phase"]["P4:enganchr"] for r in rows]
        elif k == "P3nd":
            v = [r["phase"].get("P3", 0) - r["phase_types"].get("P3", {}).get("tabobj:radix", 0) for r in rows]
        elif k == "P3dir":
            v = [r["phase_types"].get("P3", {}).get("tabobj:radix", 0) for r in rows]
        elif k == "rec":
            v = [r["record_payload"] + 64 for r in rows]
        else:
            v = [r[k] for r in rows]
        q = statistics.quantiles(v, n=10)
        res[k] = {"mean": statistics.mean(v), "p10": q[0], "p50": statistics.median(v), "p90": q[-1],
                  "min": min(v), "max": max(v)}
    inc = [r["S1x"] - r["S2x"] for r in rows]
    res["inc_S1x_S2x"] = {"mean": statistics.mean(inc), "min": min(inc), "max": max(inc),
                          "p50": statistics.median(inc)}
    res["n"] = len(rows)
    out[label] = res
    print(label, json.dumps({k: (round(v["mean"]), round(v["p10"]) if "p10" in v else None, round(v["p50"]), round(v.get("p90", 0))) if isinstance(v, dict) else v for k, v in res.items()}), flush=True)
json.dump(out, open(os.path.join(HERE, "results", "update_distribution.json"), "w"), indent=1)
