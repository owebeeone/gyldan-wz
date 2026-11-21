"""Radix-node occupancy and allocation-size breakdown for generations >= SINCE (closed DB).

Usage: h_radix.py DBDIR SINCE_GEN [UNTIL_GEN]
Prints per-commit counts by (type) and, for radix nodes copied in those generations, the
distribution of occupied slots (of 64) by node kind/level/entry size, and the 'useful' bytes
(occupied slots * entry size) vs bytes written.
"""
import sys
from collections import Counter, defaultdict

import layout


def main():
    dbdir, since = sys.argv[1], int(sys.argv[2])
    until = int(sys.argv[3]) if len(sys.argv) > 3 else None
    (u,) = layout.units(dbdir)
    chain = u.chain()
    top = chain[0]
    gens = set()
    by_type = defaultdict(lambda: [0, 0])
    occ = defaultdict(list)
    written = useful = 0
    for seg in sorted(u.segments):
        end = top["mark_offset"] if seg == top["mark_segment"] else None
        for a in u.allocations(seg, end=end):
            if a.get("anomaly") or a["generation"] < since or (until and a["generation"] > until):
                continue
            gens.add(a["generation"])
            t = by_type[a["type"]]
            t[0] += 1
            t[1] += a["size"] + 64 + a["padding"]
            if a["radix"]:
                kind, level, esz, n = a["radix"]
                occ[(a["type"], kind, level, esz)].append(n)
                written += a["size"] + 64 + a["padding"]
                useful += n * esz
    g = max(len(gens), 1)
    total = sum(v[1] for v in by_type.values())
    print(f"generations analysed: {len(gens)}; bytes/commit {total / g:.0f}")
    print(f"{'type':22s} {'allocs/commit':>14s} {'bytes/commit':>13s} {'share':>7s}")
    for t, (n, b) in sorted(by_type.items(), key=lambda kv: -kv[1][1]):
        print(f"{t:22s} {n / g:14.2f} {b / g:13.0f} {b / total:7.1%}")
    print("radix nodes copied (type, kind, level, entry_size): count/commit, mean occupied slots of 64, histogram")
    for key, vals in sorted(occ.items(), key=lambda kv: -len(kv[1])):
        h = Counter(vals)
        print(f"  {str(key):45s} {len(vals) / g:6.2f}/commit  mean occ {sum(vals) / len(vals):5.1f}  "
              f"{sorted(h.items())[:12]}")
    print(f"radix bytes written {written} vs occupied-slot bytes {useful} "
          f"(useful fraction {useful / max(written, 1):.1%})")
    # header overhead
    allocs = sum(v[0] for v in by_type.values())
    print(f"allocation headers: {allocs / g:.1f}/commit x 64 B = {allocs * 64 / g:.0f} B/commit "
          f"({allocs * 64 / total:.1%} of written); object-table envelopes (40 B) on "
          f"{sum(v[0] for k, v in by_type.items() if k.startswith(('tabobj', 'bytes'))) / g:.1f}/commit")


if __name__ == "__main__":
    main()
