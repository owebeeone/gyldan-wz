"""Show the present entries of radix nodes allocated in one generation (to identify which map they are)."""
import sys

import layout

dbdir, gen = sys.argv[1], int(sys.argv[2])
(u,) = layout.units(dbdir)
top = u.chain()[0]
for seg in sorted(u.segments):
    end = top["mark_offset"] if seg == top["mark_segment"] else None
    d = u.data(seg)
    for a in u.allocations(seg, end=end):
        if a.get("anomaly") or a["generation"] != gen or not a["radix"]:
            continue
        node = a["payload"] + (40 if a["type"].startswith("tabobj") else 0)
        kind, level, esz, n = a["radix"]
        created = layout.be(d, node + 24)
        if kind == "leaf":
            bitmap = layout.be(d, node + 32)
            slots = [i for i in range(64) if bitmap >> i & 1]
            ents = [layout.be(d, node + 40 + 8 * i) for i in slots]
        else:
            slots = [i for i in range(64) if layout.be(d, node + 32 + 8 * i)]
            ents = [layout.be(d, node + 32 + 8 * i) for i in slots]
        desc = []
        for s, e in list(zip(slots, ents))[:6]:
            sg, off = e >> 48, e & layout.OFFSET_MASK
            tgt = ""
            if sg in u.segments and off < len(u.data(sg)):
                tgt = layout.type_name(layout.be(u.data(sg), off - 64 + 24)) if off >= 64 else ""
                if tgt == "tabobj":
                    tgt += ":" + layout.type_name(layout.be(u.data(sg), off))
            desc.append(f"[{s}]={e:#x}{('->' + tgt) if tgt else ''}")
        print(f"{a['type']:13s} {kind:6s} L{level} created={created} occ={n:2d} slots {slots[:3]}..{slots[-3:]} :: "
              + " ".join(desc))
