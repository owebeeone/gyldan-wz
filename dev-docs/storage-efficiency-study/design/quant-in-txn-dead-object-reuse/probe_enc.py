import sys
sys.path.insert(0, r"E:/projects/limbo/gyldan-wz/dev-docs/storage-efficiency-study/empirical")
import layout
(u,) = layout.units(sys.argv[1])
chain = u.chain()
top = chain[0]
n = 0
for seg in sorted(u.segments):
    end = top["mark_offset"] if seg == top["mark_segment"] else None
    d = u.data(seg)
    for a in u.allocations(seg, end=end):
        if a.get("anomaly"): continue
        p = a["payload"]
        if a["size"] >= 40:
            w = layout.be(d, p + 32)
            print(a["type"], seg, hex(p), hex(a["header"]), "self", hex(w), "gen", a["generation"], "created", layout.be(d,p+16) if a["type"].startswith(("tabobj","bytes")) else None)
            n += 1
        if n > 25: break
    break
print([hex(r) for r in top["roots"] if r], hex(top["address"]))
