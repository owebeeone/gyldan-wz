import json, statistics as st, sys, collections
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
g = collections.defaultdict(list)
for r in rows: g[(r["label"], r["segment"])].append(r)
for (label, seg), rs in sorted(g.items(), key=lambda k: (k[0][1], k[0][0])):
    c = [r["commit"] for r in rs]; w = [r["wall"] for r in rs]; o = [r["ops"] for r in rs]
    print(f"{label:9} seg={seg//1024:>5}KiB n={len(rs)} commit median={st.median(c):7.3f} min={min(c):7.3f} max={max(c):7.3f}  ops={st.median(o):6.3f}  wall={st.median(w):7.3f}")
