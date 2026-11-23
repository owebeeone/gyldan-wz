"""Combine expA-D results into before/after estimates for the schema-definition-cache candidate."""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")


def load(pattern):
    return {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(R, pattern)))}


out = {"reads": [], "writes": [], "bulk": [], "object_reading": []}
for name, a in load("expA_*.json").items():
    row = {
        "db": a["label"], "P": a["nprops"], "instances": a["instances"],
        "instance_reading_before_us": round(a["instance_reading_us"], 1),
        "instance_reading_after_us": round(a["after_reading_us"], 1),
        "instance_reading_speedup": round(a["instance_reading_us"] / a["after_reading_us"], 1),
        "model_fit_instance_reading": round(a["model_instance_reading_us"] / a["instance_reading_us"], 2),
        "get_property_before_us": round(a["get_property_us"], 1),
        "get_property_after_us": round(a["after_reading_us"] + a["concept_of_inst_us"], 1),
        "read_record_before_us": round(a["read_record_us"], 1),
        "read_record_after_us": round(a["after_read_record_us"], 1),
        "read_record_after_if_concept_name_uncached_us": round(a["after_read_record_with_uncached_concept_name_us"], 1),
        "read_record_speedup": round(a["read_record_us"] / a["after_read_record_us"], 1),
        "model_fit_read_record": round(a["model_read_record_us"] / a["read_record_us"], 2),
        "find_concept_us": round(a["find_concept_us"], 1),
    }
    out["reads"].append(row)
for name, b in load("expB_*.json").items():
    warm = min(b["set2_ms"], b["set3_ms"])
    loop = b["loop_begin_ms"] + b["loop_set_ms"] + b["loop_commit_ms"]
    saved = b["cold_minus_warm_set_ms"]
    out["writes"].append({
        "db": b["label"], "set_cold_ms": round(b["set1_ms"], 3), "set_warm_ms": round(warm, 3),
        "set_store_ms": round(b["set_store_ms"], 3),
        "one_property_commit_loop_ms": round(loop, 2),
        "loop_split_begin_set_commit_ms": [round(b["loop_begin_ms"], 2), round(b["loop_set_ms"], 3),
                                           round(b["loop_commit_ms"], 2)],
        "saving_per_commit_ms_if_cache_survives_commit": round(saved, 3),
        "saving_pct_of_commit_loop": round(100 * saved / loop, 2),
    })
for name, c in load("expC_*.json").items():
    p = c["P"]
    # cached schema reader op cost from warm in-transaction sets (P=1 vs P=50 in this run)
    out["bulk"].append({
        "P": p, "create_direct_ms": round(c["create_direct_median_ms"], 3),
        "create_record_ms": round(c["create_record_median_ms"], 3),
        "find_concept_ms": round(c["find_concept_in_txn_median_ms"], 3),
        "commit_per_instance_ms": round(c["commit_per_instance_ms"], 3),
        "per_instance_total_ms": round(c["per_instance_total_ms"], 3),
        "first_create_in_txn_ms": round(c["first_create_ms"], 3),
        "warm_set_ms": round(c["warm_set_in_txn_median_ms"], 3),
    })
c = {r["P"]: r for r in out["bulk"]}
if 1 in c and 50 in c:
    per_op_us = (c[50]["warm_set_ms"] - c[1]["warm_set_ms"]) * 1e3 / 98.0
    out["cached_reader_op_us_estimate"] = round(per_op_us, 2)
    for r in out["bulk"]:
        p = r["P"]
        ops = p * (14 + 2 * (p - 1))  # validate_slot reader calls per create (schema.h:433-458)
        est = ops * per_op_us / 1e3
        est = min(est, r["create_direct_ms"])
        r["schema_validation_in_create_est_ms"] = round(est, 3)
        r["saving_pct_per_instance_schema_only"] = round(100 * est / r["per_instance_total_ms"], 2)
        r["saving_pct_per_instance_with_concept_name_cache"] = round(
            100 * (est + r["find_concept_ms"]) / r["per_instance_total_ms"], 2)
for name, d in load("expD_*.json").items():
    out["object_reading"].append({
        "db": d["label"], "reading_uncached_token_us": round(d["object_reading_uncached_us"], 1),
        "schema_op_us": round(d["schema_op_us"], 1),
        "after_floor_us": round(d["after_try_get_plus_concept_of_us"], 1),
    })
p = os.path.join(R, "summary.json")
with open(p, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
