"""Per-250-commit buckets of before/after bytes from attribute.py --json output."""
import json, sys
d = json.load(open(sys.argv[1]))
rows = d["rows"]
B = int(sys.argv[2]) if len(sys.argv) > 2 else 250
print(f"{'commits':>8s} {'before':>8s} {'after':>8s} {'save':>6s} {'dirL':>5s} {'dirB':>5s} {'L_aft':>5s} {'B_aft':>5s} {'h':>2s} {'pool_h':>6s}")
out = []
cum_b = cum_a = 0
for i in range(0, len(rows), B):
    chunk = rows[i:i + B]
    n = len(chunk)
    before = sum(r["total"] for r in chunk) / n
    removed = []
    for r in chunk:
        dir_b = r["leaves_diff"] * 656 + r["branches_diff"] * 648
        dir_a = r["leaves_after"] * 656 + r["branches_after"] * 648
        nodes = sum(v for k, v in r["node_bytes"].items() if k != "index")
        rem = dir_b - dir_a + r["intern_alloc_bytes"] + nodes
        pb = r["pub_blob"]
        delta = pb["after_uuid"] - pb["before"] if pb else 8
        removed.append(r["total"] - rem + delta)
    after = sum(removed) / n
    cum_b += sum(r["total"] for r in chunk)
    cum_a += sum(removed)
    row = {"commits_done": i + n, "before": before, "after": after,
           "leaves": sum(r["leaves_diff"] for r in chunk) / n, "branches": sum(r["branches_diff"] for r in chunk) / n,
           "leaves_after": sum(r["leaves_after"] for r in chunk) / n,
           "branches_after": sum(r["branches_after"] for r in chunk) / n,
           "dir_height": chunk[-1]["height"], "pool_height": chunk[-1]["tree_heights"]["pool"],
           "cum_before": cum_b, "cum_after": cum_a}
    out.append(row)
    print(f"{i + n:8d} {before:8.0f} {after:8.0f} {1 - after / before:6.1%} {row['leaves']:5.2f} {row['branches']:5.2f} "
          f"{row['leaves_after']:5.2f} {row['branches_after']:5.2f} {row['dir_height']:2d} {row['pool_height']:6d}")
print("cumulative before", cum_b, "after", cum_a, "saved", cum_b - cum_a, f"({1 - cum_a / cum_b:.1%})")
json.dump(out, open(sys.argv[1].replace(".json", "_buckets.json"), "w"), indent=0)
