"""Before/after table for in-txn dead-object reuse, from out/*.json (dead_census.py output).

'after' = before - bytes of allocations that are unreachable from their own generation's
descriptor (all of which are, in these workloads, superseded count Boxes, superseded
next_creation value Boxes and superseded next_creation 8-byte blobs).
Segment counts: ceil(linear_used / 4 MiB) with linear_used including per-segment 4 KiB headers
(approximation: boundary gaps are recomputed only implicitly)."""
import json
import math
from collections import Counter

CAP = 4194304
CLS = {"box:int(size=8)": "A_count_box", "box:value->bytes:raw": "B_value_box", "blob(len=8)": "C_counter_blob"}


def load(f):
    return json.load(open("out/" + f + ".json", encoding="utf-8"))


def span(rows, lo, hi):
    sel = [r for r in rows if lo <= r["generation"] <= hi]
    before = sum(r["mark_bytes"] or 0 for r in sel)
    alloc = sum(r["alloc_bytes"] for r in sel)
    dead = sum(r["dead_bytes"] for r in sel)
    parts = Counter()
    cnt = Counter()
    for r in sel:
        for k, v in r["dead_bytes_by_class"].items():
            parts[CLS.get(k, k)] += v
        for k, v in r["dead_by_class"].items():
            cnt[CLS.get(k, k)] += v
    return {"gens": len(sel), "before_mark_bytes": before, "alloc_bytes": alloc, "dead_bytes": dead,
            "after_bytes": before - dead, "saving_pct": 100.0 * dead / max(before, 1),
            "dead_bytes_by_mechanism": dict(parts), "dead_count_by_mechanism": dict(cnt),
            "allocs": sum(r["allocs"] for r in sel), "dead_allocs": sum(r["dead"] for r in sel)}


cases = [
    # label, db, first gen, last gen, divisor (instances or commits), unit
    ("bulk 1 inst, 1 txn", "b_one_txn_1_p1", 5, 5, 1, "instance"),
    ("bulk 10 inst, 1 txn", "b_one_txn_10_p1", 5, 5, 10, "instance"),
    ("bulk 100 inst, 1 txn", "b_one_txn_100_p1", 5, 5, 100, "instance"),
    ("bulk 1000 inst, 1 txn (b_one_txn_1000_p1)", "b_one_txn_1000_p1", 5, 5, 1000, "instance"),
    ("bulk 2000 inst, 1 txn", "b2_one_txn_2000_250", 5, 5, 2000, "instance"),
    ("bulk 5000 inst, 20 txns x 250", "b2_batch_txn_5000_250", 5, 24, 5000, "instance"),
    ("bulk 10000 inst, 40 txns x 250 (c_k10000 load)", "c_k10000_p1_random_number_batch", 5, 44, 10000, "instance"),
    ("bulk 1000 inst x 10 props, 4 txns x 250", "c_k1000_p10_randprop_number_batch", 5, 8, 1000, "instance"),
    ("bulk 1000 inst x 50 props, 4 txns x 250", "c_k1000_p50_randprop_number_batch", 5, 8, 1000, "instance"),
    ("1 create per txn x 1000 (b_per_txn_1000_p1)", "b_per_txn_1000_p1", 5, 10**9, 1000, "commit"),
    ("1-prop update commit, 1 inst (c_k1, 200 commits)", "c_k1_p1_same_number_one", 6, 10**9, 200, "commit"),
    ("1-prop update commit, 100 inst", "c_k100_p1_random_number_one", 6, 10**9, 200, "commit"),
    ("1-prop update commit, 1k inst", "c_k1000_p1_random_number_batch", 9, 10**9, 200, "commit"),
    ("1-prop update commit, 1k inst x 10 props", "c_k1000_p10_randprop_number_batch", 9, 10**9, 200, "commit"),
    ("1-prop update commit, 1k inst x 50 props", "c_k1000_p50_randprop_number_batch", 9, 10**9, 200, "commit"),
    ("1-prop update commit, 10k inst (c_k10000, 200 commits)", "c_k10000_p1_random_number_batch", 45, 10**9, 200, "commit"),
    ("4,000 1-prop commits, 1 inst (g_hist_k1_c4000)", "g_hist_k1_c4000_sdefault", 6, 10**9, 4000, "commit"),
    ("schema definition gens 2-4 (one-time)", "b_one_txn_1_p1", 2, 4, 1, "database"),
]
out = []
for label, db, lo, hi, div, unit in cases:
    s = span(load(db)["rows"], lo, hi)
    s.update({"label": label, "db": db, "per": unit, "divisor": div,
              "before_per": s["before_mark_bytes"] / div, "after_per": s["after_bytes"] / div,
              "dead_per": s["dead_bytes"] / div})
    out.append(s)
    print(f"{label:58s} before/{unit}={s['before_per']:10.1f} after={s['after_per']:10.1f} "
          f"saved={s['dead_per']:8.1f} ({s['saving_pct']:5.1f}%) allocs/{unit}={s['allocs'] / div:7.2f} "
          f"dead_allocs/{unit}={s['dead_allocs'] / div:6.2f} " +
          " ".join(f"{k}={v / div:.1f}B" for k, v in sorted(s["dead_bytes_by_mechanism"].items())))

# whole-database / segment-file effect
print()
seg = []
for db in ["b_one_txn_1000_p1", "b2_one_txn_2000_250", "b2_batch_txn_5000_250", "c_k10000_p1_random_number_batch",
           "c_k1000_p50_randprop_number_batch", "g_hist_k1_c4000_sdefault", "c_k1_p1_same_number_one"]:
    rows = load(db)["rows"]
    used = 4096 + 104 * 1024  # approx. gen-1 (empty DB) usage is not in rows; it does not change
    before = sum(r["mark_bytes"] or 0 for r in rows)
    dead = sum(r["dead_bytes"] for r in rows)
    b_lin = 4096 + 0 + before
    a_lin = b_lin - dead
    sb, sa = math.ceil(b_lin / CAP), math.ceil(a_lin / CAP)
    seg.append({"db": db, "allocator_bytes_before": before, "dead_bytes": dead,
                "allocator_bytes_after": before - dead, "saving_pct": 100 * dead / before,
                "segment_files_before_est": sb, "segment_files_after_est": sa})
    print(f"{db:36s} allocator bytes {before:10d} -> {before - dead:10d} (-{100 * dead / before:4.1f}%) "
          f"segment files ~{sb} -> ~{sa}")
json.dump({"cases": out, "segments": seg}, open("out/summary.json", "w", encoding="utf-8"), indent=1)
