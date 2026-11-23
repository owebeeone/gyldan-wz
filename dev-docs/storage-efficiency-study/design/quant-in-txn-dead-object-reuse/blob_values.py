"""Decode the content of dead 8-byte blobs and dead value boxes in one generation."""
import sys
import dead_census as dc
dbdir, g = sys.argv[1], int(sys.argv[2])
u, chain, allocs = dc.load(dbdir)
by_addr = {a["addr"]: i for i, a in enumerate(allocs)}
res = dc.analyse(dbdir, g, g, keep_dead=True)
dead = set(res["rows"][0]["dead_addrs"])
blobs, boxes = [], []
for addr in sorted(dead):
    a = allocs[by_addr[addr]]
    d = u.data(a["segment"]); p = a["payload"]
    if a["type"].startswith("bytes:") and a["size"] == 56:
        blobs.append(int.from_bytes(d[p + 48:p + 56], "big"))
    if a["type"] == "tabobj:bptfield":
        v = dc.be(d, p + 48)
        if v in by_addr:
            boxes.append(v)
print("dead 8-byte blobs:", len(blobs), "first", blobs[:6], "last", blobs[-3:])
print("monotone +1:", all(b - a == 1 for a, b in zip(blobs, blobs[1:])))
print("dead value boxes:", len(boxes), "-> all point at dead blobs:", all(v in dead for v in boxes))
