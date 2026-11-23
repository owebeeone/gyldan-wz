"""Per-instance before/after for bulk/batch load generations (rows with creations>0)."""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
out = {}
for f in sorted(glob.glob(os.path.join(HERE, "results", "*.json"))):
    name = os.path.basename(f)[:-5]
    if name.startswith("table") or name in ("index_rows", "bulk_per_instance", "open_fit", "update_distribution") or name.endswith("__update"):
        continue
    d = json.load(open(f))
    rows = [r for r in d["rows"] if r["counts"]["creations"] >= 10]
    if not rows:
        continue
    n = sum(r["counts"]["creations"] for r in rows)
    t = sum(r["counts"]["touched"] for r in rows)
    agg = {k: sum(r[k] for r in rows) for k in ("S0", "S1", "S2", "S2b", "S3")}
    p3 = sum(r["phase"].get("P3", 0) for r in rows)
    rec = sum(r["record_payload"] + 64 for r in rows)
    res = {"gens": len(rows), "instances": n, "touched_slots": t,
           "per_instance": {k: v / n for k, v in agg.items()},
           "P3_per_instance": p3 / n, "record_per_instance": rec / n,
           "saving_S0_S2_per_instance": (agg["S0"] - agg["S2"]) / n,
           "saving_S1_S2_per_instance": (agg["S1"] - agg["S2"]) / n,
           "saving_S0_S3_per_instance": (agg["S0"] - agg["S3"]) / n,
           "pct_S0_S2": (agg["S0"] - agg["S2"]) / agg["S0"],
           "P3_per_metadata_row": p3 / (n + t)}
    out[name] = res
    print(f"{name:45s} gens={len(rows):3d} n={n:6d} t={t:6d} S0/inst={res['per_instance']['S0']:8.0f} "
          f"S1={res['per_instance']['S1']:8.0f} S2={res['per_instance']['S2']:8.0f} S3={res['per_instance']['S3']:8.0f} "
          f"save02={res['saving_S0_S2_per_instance']:7.0f} ({res['pct_S0_S2']:.1%}) save12={res['saving_S1_S2_per_instance']:7.0f} "
          f"P3/row={res['P3_per_metadata_row']:5.0f} rec/inst={res['record_per_instance']:5.1f}")
json.dump(out, open(os.path.join(HERE, "results", "bulk_per_instance.json"), "w"), indent=1)
