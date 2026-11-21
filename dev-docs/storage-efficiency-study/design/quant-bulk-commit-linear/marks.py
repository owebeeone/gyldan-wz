"""Per-generation allocator marks for the bulk-insert databases (read-only).

Shows which generations crossed a segment boundary and, for the crossing
generation, the fraction of its bytes/allocations placed before the boundary.
"""
import json
import os
import sys
from collections import Counter

EMP = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical"
sys.path.insert(0, EMP)
import layout  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))


def analyse(name):
    (u,) = layout.units(os.path.join(EMP, "dbs", name))
    chain = u.chain()
    cap = u.capacity()
    rows = []
    for newer, older in zip(chain, chain[1:]):
        rows.append({"generation": newer["number"],
                     "from": [older["mark_segment"], older["mark_offset"]],
                     "to": [newer["mark_segment"], newer["mark_offset"]],
                     "bytes_linear": layout.linear(cap, newer["mark_segment"], newer["mark_offset"]) -
                     layout.linear(cap, older["mark_segment"], older["mark_offset"])})
    rows.reverse()
    crossing = [r for r in rows if r["to"][0] != r["from"][0]]
    # allocation counts / bytes per segment for crossing generations
    top = chain[0]
    per = {}
    for seg in sorted(u.segments):
        if seg > top["mark_segment"]:
            break
        end = top["mark_offset"] if seg == top["mark_segment"] else None
        for a in u.allocations(seg, end=end):
            if a.get("anomaly"):
                continue
            g = a["generation"]
            d = per.setdefault(g, {}).setdefault(seg, [0, 0, Counter()])
            d[0] += 1
            d[1] += a["size"] + 64 + a["padding"]
            d[2][a["type"]] += 1
    detail = []
    for r in crossing:
        g = r["generation"]
        segs = per.get(g, {})
        tot_n = sum(v[0] for v in segs.values())
        tot_b = sum(v[1] for v in segs.values())
        detail.append({"generation": g, "from": r["from"], "to": r["to"],
                       "per_segment": {s: {"allocs": v[0], "bytes": v[1],
                                           "frac_allocs": v[0] / tot_n, "frac_bytes": v[1] / tot_b,
                                           "top_types": v[2].most_common(6)}
                                       for s, v in sorted(segs.items())},
                       "total_allocs": tot_n, "total_bytes": tot_b})
    return {"db": name, "capacity": cap, "segments": sorted(u.segments),
            "generations": len(rows), "rows": rows, "crossing": detail}


def main():
    res = {}
    for name in ["b2_one_txn_2000_250", "b2_batch_txn_5000_250", "b_one_txn_1000_p1",
                 "b_one_txn_100_p1", "b_per_txn_1000_p1"]:
        res[name] = analyse(name)
        a = res[name]
        print("==", name, "segments", a["segments"], "gens", a["generations"])
        for r in a["rows"][-25:]:
            print("  gen", r["generation"], r["from"], "->", r["to"], r["bytes_linear"])
        for c in a["crossing"]:
            print("  CROSS gen", c["generation"], c["from"], "->", c["to"], "allocs", c["total_allocs"],
                  "bytes", c["total_bytes"])
            for s, v in c["per_segment"].items():
                print("     seg", s, v["allocs"], v["bytes"], round(v["frac_allocs"], 4),
                      round(v["frac_bytes"], 4), v["top_types"][:4])
    with open(os.path.join(OUT, "marks.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)


if __name__ == "__main__":
    main()
