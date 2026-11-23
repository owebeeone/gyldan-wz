"""Print full payloads of the untyped (bytes) allocations of one generation."""
import sys
sys.path.insert(0, r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical")
import layout
dbdir, gen = sys.argv[1], int(sys.argv[2])
(u,) = layout.units(dbdir)
top = u.chain()[0]
for seg in sorted(u.segments):
    end = top["mark_offset"] if seg == top["mark_segment"] else None
    d = u.data(seg)
    for a in u.allocations(seg, end=end):
        if a.get("anomaly") or a["generation"] != gen:
            continue
        if a["type"].startswith("bytes") or a["type"] in ("enganchr", "tabobj:engstate", "tabobj:bptnode", "gen_descriptor"):
            p = d[a["payload"]:a["payload"] + a["size"]]
            print(f"{a['type']} @{seg}:{a['payload']:#x} size={a['size']}")
            for i in range(0, len(p), 32):
                chunk = p[i:i+32]
                txt = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
                print(f"   {i:4d} {chunk.hex(' ', 8)} |{txt}|")
