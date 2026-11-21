"""Open / history-read latency model. Inputs measured in this folder (m_open.json, open_fit.json)
and the empirical agent's run_e2.log; per-lookup cost derived from changed_properties.
Per-generation work in hydrate_unlocked (database.h:219-292):
  today      : UnitMetadata::require = 1 Index find + 3 InternReverse resolves (database, unit,
               label; unit_metadata.h:522-527) + Layout::publication = 1 Index find + 1 resolve
               (model_layout.h:367-383)  -> 6 B+ lookups
  S1 (inline): 5 lookups (attempt resolve gone)
  S3 (alone) : 1 lookup (attempt InternId in the record still resolved)
  S2 (both)  : 0 lookups (record + static-descriptor ref compare)
changed_properties = history_metadata = descriptor (4 lookups) + 1 touched Index find + 2 resolves = 7.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
m = json.load(open(os.path.join(HERE, "m_open.json")))
fit = json.load(open(os.path.join(HERE, "results", "open_fit.json")))
cp = m["changed_properties"]["g4"]
net = sum(r["changed_properties_us"] - r["baseline_call_us"] for r in cp.values()) / len(cp)
lookup_us = net / 7
floor_us = (2.0, 8.0)   # ESTIMATE: anchor+record reads, set/map inserts, make_shared per generation
gens = 4005
mb = {"S0": 48.689, "S3": 40.512, "S1": 17.472, "S2": 9.184}
out = {"changed_properties_net_us": net, "lookup_us_derived": lookup_us, "projections_ms": {}}
for name in ("empirical_ro", "this_run_ro_ms"):
    f = fit[name]
    a, b, c = f["a_ms"], f["b_ms_per_MiB"], f["c_us_per_gen"]
    per_lookup = c / 6.0   # attribute the fitted per-generation slope to the 6 lookups
    def proj(sc, lookups):
        lo = a + b * mb[sc] * 1e6 / 2**20 + gens * (lookups * per_lookup + floor_us[0]) / 1e3
        hi = a + b * mb[sc] * 1e6 / 2**20 + gens * (lookups * per_lookup + floor_us[1]) / 1e3
        return [round(max(lo, 10.0), 1), round(max(hi, 10.0), 1)]
    out["projections_ms"][name] = {
        "fit": {"a_ms": a, "b_ms_per_MiB": b, "c_us_per_gen": c, "per_lookup_us": per_lookup},
        "S0_today": round(a + b * mb["S0"] * 1e6 / 2**20 + gens * c / 1e3, 1),
        "S1_attempt_inline": proj("S1", 5), "S3_this_alone": proj("S3", 1),
        "S2_stacked": proj("S2", 0)}
out["changed_properties_after_us_est"] = [round(4.8 + 2 * lookup_us + floor_us[0], 1),
                                          round(4.8 + 2 * lookup_us + floor_us[1], 1)]
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, "results", "perf_model.json"), "w"), indent=1)
