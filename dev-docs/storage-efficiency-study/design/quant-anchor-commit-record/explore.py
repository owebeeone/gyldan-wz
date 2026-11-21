import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import attribute_base as ab
import layout
be = layout.be
dbdir = sys.argv[1]; g = int(sys.argv[2])
db = ab.Db(dbdir)
r0, r1 = db.root(g-1), db.root(g)
print("root", {k: (hex(v) if isinstance(v,int) else v) for k,v in r1.items()})
ch = db.diff(r0["dir_node"], r0["dir_height"], r1["dir_node"], r1["dir_height"])
import bisect
for s in sorted(ch):
    i = bisect.bisect_right(db.firsts, s) - 1
    first, owner, level, gen, ref = db.nodes[i]
    off = s - first
    v = ab.slot_value(db, r1, s)
    a = db.allocs.get(v)
    desc = a["type"] if a else None
    extra = ""
    if owner == 1 and off >= 66:
        ks = first + 2 + (off - 66)
        kv = ab.slot_value(db, r1, ks)
        ka = db.allocs.get(kv)
        # dump key target bytes
        d = db.u.data(kv >> 48); p = kv & ab.MASK
        extra = f" key->{ka['type'] if ka else None} sz={ka['size'] if ka else None} bytes={d[p:p+ (ka['size'] if ka else 32)].hex()}"
        # value box -> blob
        if a and a["type"] == "tabobj:bptfield":
            dv = db.u.data(v >> 48); pv = v & ab.MASK
            held = be(dv, pv + 48)
            b = db.allocs.get(held)
            extra += f" | box.size={be(dv,pv+40)} held->{b['type'] if b else None} sz={b['size'] if b else None}"
    print(f"slot {s} owner={owner} lvl={level} off={off} gen_of_val={a['generation'] if a else None} val={desc}{extra}")
