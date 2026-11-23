"""Dump every allocation of one generation (closed DB): type, size, first bytes of payload."""
import sys

import layout

dbdir, gen = sys.argv[1], int(sys.argv[2])
(u,) = layout.units(dbdir)
chain = u.chain()
top = chain[0]
total = 0
for seg in sorted(u.segments):
    end = top["mark_offset"] if seg == top["mark_segment"] else None
    data = u.data(seg)
    for a in u.allocations(seg, end=end):
        if a.get("anomaly") or a["generation"] != gen:
            continue
        p = data[a["payload"]:a["payload"] + min(a["size"], 64)]
        txt = "".join(chr(b) if 32 <= b < 127 else "." for b in p)
        total += a["size"] + 64 + a["padding"]
        print(f"seg{seg} @{a['payload']:#09x} {a['type']:18s} size={a['size']:5d} pad={a['padding']:3d} "
              f"{p[:48].hex(' ', 8)} |{txt}|")
print("total bytes incl. headers/padding:", total)
