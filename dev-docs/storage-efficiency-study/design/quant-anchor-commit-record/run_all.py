"""Run quant.py's census model over the empirical databases; write results/*.json + table."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import quant  # noqa: E402

DBS = (r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical\dbs")
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)

# label -> list of (name, first_gen, last_gen or None=top, kind)
PLAN = {
    "c_k1_p1_same_number_one": [("update", 6, None)],
    "c_k100_p1_random_number_one": [("load_one_txn", 5, 5), ("update", 6, None)],
    "c_k1000_p1_random_number_batch": [("load_batch250", 5, 8), ("update", 9, None)],
    "c_k1000_p1_random_string_batch": [("update", 9, None)],
    "c_k1000_p10_randprop_number_batch": [("load_batch250", 5, 8), ("update", 9, None)],
    "c_k1000_p50_randprop_number_batch": [("load_batch250", 5, 8), ("update", 9, None)],
    "c_k10000_p1_random_number_batch": [("load_batch250", 5, 44), ("update", 45, None)],
    "g_hist_k1_c4000_sdefault": [("update", 6, None)],
    "b_one_txn_1_p1": [("bulk", 3, None)],
    "b_one_txn_10_p1": [("bulk", 3, None)],
    "b_one_txn_100_p1": [("bulk", 3, None)],
    "b_one_txn_1000_p1": [("bulk", 3, None)],
    "b_per_txn_10_p1": [("per_txn", 3, None)],
    "b_per_txn_100_p1": [("per_txn", 3, None)],
    "b_per_txn_1000_p1": [("per_txn", 3, None)],
    "b2_one_txn_2000_250": [("bulk", 3, None)],
    "b2_batch_txn_5000_250": [("load_batch250", 3, None)],
}


def main():
    labels = sys.argv[1:] or list(PLAN)
    table = {}
    for label in labels:
        t = time.perf_counter()
        c = quant.Census(os.path.join(DBS, label))
        top = c.db.top["number"]
        for name, first, last in PLAN[label]:
            last = last or top
            rows = []
            for g in range(first, last + 1):
                if g not in c.db.engstate or g - 1 not in c.db.engstate:
                    continue
                r = c.generation(g)
                if r is not None:
                    rows.append(r)
            if not rows:
                print(label, name, "no rows")
                continue
            s = quant.summarize(rows)
            s["creations_total"] = sum(r["counts"]["creations"] for r in rows)
            s["touched_total"] = sum(r["counts"]["touched"] for r in rows)
            s["index_entries_last"] = rows[-1]["index_entries"]
            s["dir_next_last"] = rows[-1]["dir_next"]
            s["dir_height_last"] = rows[-1]["dir_height"]
            key = f"{label}:{name}"
            table[key] = s
            with open(os.path.join(OUT, key.replace(":", "__") + ".json"), "w") as f:
                json.dump({"summary": s, "rows": rows if len(rows) <= 60 else rows[:5] + rows[-5:]},
                          f, indent=0)
            print(f"{key:48s} gens={s['generations']:5d} S0={s['S0']:10.0f} S1x={s['S1x']:10.0f} "
                  f"S2={s['S2']:10.0f} S2x={s['S2x']:10.0f} S2b={s['S2b']:10.0f} S3={s['S3']:10.0f} "
                  f"inc={s['S1x'] - s['S2x']:8.0f} cr={s['creations_total']} to={s['touched_total']} "
                  f"({time.perf_counter() - t:.0f}s)", flush=True)
    with open(os.path.join(OUT, "table_" + ("all" if len(sys.argv) == 1 else "_".join(labels)[:60])
                           + ".json"), "w") as f:
        json.dump(table, f, indent=1)


if __name__ == "__main__":
    main()
