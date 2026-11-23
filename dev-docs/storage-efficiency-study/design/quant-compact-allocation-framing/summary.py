"""Collect quant.py results into summary.json: before/after per scenario plus an arithmetic cross-check.

Arithmetic model of the saving (all observed alignments are 8 and every size delta is a multiple of 8,
so inter-allocation padding is unchanged; only segment-crossing tail waste can differ):
    delta = 48*A + 32*E + 16*R + (168 - 48)*D + 8*B
A allocations, E object-table envelopes, R radix nodes, D descriptors (1 non-null root each), B engine blobs.
Variant 'p24' keeps a full 64-bit type word in the prefix (no 16-bit type registry): +8 B per allocation.
"""
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")


def load(label):
    with open(os.path.join(R, label + ".json")) as f:
        return json.load(f)


def rows_in(res, lo, hi):
    return [r for r in res["rows"] if lo <= r["generation"] <= hi]


def stats(rows, key):
    v = sorted(r[key] for r in rows)
    n = len(v)
    return {"mean": round(sum(v) / n, 1), "median": statistics.median(v), "p10": v[n // 10],
            "p90": v[(9 * n) // 10], "total": sum(v)}


def comp(rows):
    tot = {}
    for r in rows:
        for k, v in r["components"].items():
            tot[k] = tot.get(k, 0) + v
    n = len(rows)
    A = tot.get("allocs", 0) / n
    E = tot.get("envelopes", 0) / n
    Rn = tot.get("radix_nodes", 0) / n
    D = tot.get("descriptors", 0) / n
    B = tot.get("engine_blobs", 0) / n
    return {"allocs": A, "envelopes": E, "radix_nodes": Rn, "descriptors": D, "engine_blobs": B,
            "saving_prefix_64_to_16": 48 * A, "saving_envelope_40_to_8": 32 * E,
            "saving_radix_header_32_to_16": 16 * Rn, "saving_descriptor_168_to_48": 120 * D,
            "saving_blob_length_word": 8 * B,
            "saving_arithmetic_total": 48 * A + 32 * E + 16 * Rn + 120 * D + 8 * B,
            "p24_variant_extra": 8 * A}


SCEN = [
    ("update_k1", "c_k1", 6, 205, 1),
    ("update_k1_first25", "c_k1", 6, 30, 1),
    ("update_k1_last50", "c_k1", 156, 205, 1),
    ("update_k100", "c_k100", 6, 205, 1),
    ("update_k1000", "c_k1000", 9, 208, 1),
    ("update_k10000", "c_k10000", 45, 244, 1),
    ("update_k1000_p10", "c_k1000_p10", 9, 208, 1),
    ("update_k1000_p50", "c_k1000_p50", 9, 208, 1),
    ("update_k1000_string", "c_k1000_str", 9, 208, 1),
    ("bulk_one_txn_1", "b_one_txn_1", 5, 5, 1),
    ("bulk_one_txn_10", "b_one_txn_10", 5, 5, 10),
    ("bulk_one_txn_100", "b_one_txn_100", 5, 5, 100),
    ("bulk_one_txn_1000", "b_one_txn_1000", 5, 5, 1000),
    ("bulk_one_txn_2000", "b2_one_txn_2000", 5, 5, 2000),
    ("bulk_batches_250_x20_to_5000", "b2_batch_5000", 5, 24, 250),
    ("bulk_batch_first", "b2_batch_5000", 5, 5, 250),
    ("bulk_batch_20th", "b2_batch_5000", 24, 24, 250),
    ("bulk_k1000_p1_batches_250", "c_k1000", 5, 8, 250),
    ("bulk_k1000_p10_batches_250", "c_k1000_p10", 5, 8, 250),
    ("bulk_k1000_p50_batches_250", "c_k1000_p50", 5, 8, 250),
    ("insert_one_per_txn_1000", "b_per_txn_1000", 5, 1004, 1),
    ("history_4000_commits", "g_hist_4000", 6, 4005, 1),
    ("history_commits_1_250", "g_hist_4000", 6, 255, 1),
    ("history_commits_3751_4000", "g_hist_4000", 3756, 4005, 1),
    ("history_3000_commits_64MiB_segments", "g_hist_3000_64m", 6, 3005, 1),
    ("empty_db_bootstrap", "a_empty", 2, 3, 1),
]


def main():
    out = {}
    cache = {}
    for name, label, lo, hi, per in SCEN:
        if label not in cache:
            cache[label] = load(label)
        res = cache[label]
        rows = rows_in(res, lo, hi)
        before = stats(rows, "before")
        after = stats(rows, "candidate")
        real = stats(rows, "real")
        c = comp(rows)
        entry = {"db": label, "generations": [lo, hi], "commits": len(rows), "divide_by": per,
                 "before_per_unit": round(before["mean"] / per, 1),
                 "after_per_unit": round(after["mean"] / per, 1),
                 "p24_after_per_unit": round((after["mean"] + c["p24_variant_extra"]) / per, 1),
                 "reduction_pct": round(100 * (1 - after["mean"] / before["mean"]), 1),
                 "before": before, "after": after, "real_check": real["mean"] == before["mean"],
                 "p16_only_mean": stats(rows, "p16")["mean"],
                 "p16_env8_mean": stats(rows, "p16_env8")["mean"],
                 "components_per_commit": {k: round(v, 2) for k, v in c.items()},
                 "simulated_saving_mean": round(before["mean"] - after["mean"], 1)}
        out[name] = entry
    # per-property fit from the 1000-instance loads (per instance = a + b * properties)
    p1 = out["bulk_k1000_p1_batches_250"]
    p10 = out["bulk_k1000_p10_batches_250"]
    p50 = out["bulk_k1000_p50_batches_250"]
    fit = {}
    for k in ("before_per_unit", "after_per_unit"):
        b = (p50[k] - p10[k]) / 40
        fit[k] = {"per_property_value": round(b, 1), "intercept": round(p10[k] - 10 * b, 1),
                  "p1_measured": p1[k]}
    out["per_property_fit"] = fit
    # long run: segment files
    for label in ("g_hist_4000", "g_hist_3000_64m", "c_k10000", "c_k1000_p50", "b2_batch_5000",
                  "b_per_txn_1000"):
        res = cache[label]
        out["final_" + label] = {m: res["final"][m] for m in ("before", "candidate")}
    with open(os.path.join(HERE, "summary.json"), "w") as f:
        json.dump(out, f, indent=1)
    for name, e in out.items():
        if name.startswith("final_") or name == "per_property_fit":
            print(name, json.dumps(e))
            continue
        c = e["components_per_commit"]
        print(f"{name:38s} before {e['before_per_unit']:>10.1f} after {e['after_per_unit']:>10.1f} "
              f"(-{e['reduction_pct']}%) p24 {e['p24_after_per_unit']:>9.1f} | med {e['before']['median']}->"
              f"{e['after']['median']} | sim {e['simulated_saving_mean']:.0f} arith "
              f"{c['saving_arithmetic_total']:.0f} | A {c['allocs']:.1f} E {c['envelopes']:.1f} "
              f"R {c['radix_nodes']:.1f} B {c['engine_blobs']:.1f} real_ok {e['real_check']}")


if __name__ == "__main__":
    main()
