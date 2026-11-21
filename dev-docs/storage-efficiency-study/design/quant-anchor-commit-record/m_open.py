"""Micro-measurement: open latency vs generations/bytes, and per-generation metadata decode cost
via changed_properties (UnitMetadata::history_metadata per call). Runs on COPIES of the empirical DBs.
Usage: m_open.py OUT.json"""
import json, os, sys, time, statistics, glob
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
sys.path.insert(0, r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical")
import layout
from gyldan_shared import Catalog
from gyldan_core.interfaces import LayerChange  # noqa
HERE = os.path.dirname(os.path.abspath(__file__))
DBS = os.path.join(HERE, "d")
now = time.perf_counter
out = {"open": {}, "changed_properties": {}}
for label in sorted(os.listdir(DBS)):
    path = os.path.join(DBS, label)
    (u,) = layout.units(path)
    ch = u.chain(); ub = layout.used_bytes(u, ch)
    info = {"gens": len(ch), "segs": len(u.segments), "used_mib": ub["used_linear"] / 2**20,
            "file_mib": sum(os.path.getsize(p) for p in glob.glob(os.path.join(path, ".gyldan", "*.gyldan"))) / 2**20,
            "ro_ms": [], "rw_ms": []}
    cat = Catalog(path)
    for rep in range(6):
        ro = rep % 2 == 0
        t = now(); db = cat.open(name="db", read_only=ro, log_level="off"); t1 = now()
        db.close()
        info["ro_ms" if ro else "rw_ms"].append((t1 - t) * 1e3)
    out["open"][label] = info
    print(label, info, flush=True)
# per-generation lazy metadata decode, g4000 copy, read-only
label = "g4"
cat = Catalog(os.path.join(DBS, label))
db = cat.open(name="db", read_only=True, log_level="off")
h = db.get_handle("main")
v = h.get_version()
top = v.layers[0]
print("version", v, flush=True)
LC = type(top)
changes = list(range(max(1, top.change_number - 3000), top.change_number + 1))
res = {}
for rnd in range(2):
    t = now(); n = 0
    for c in changes:
        h.changed_properties(LC(top.handle_uuid, c)); n += 1
    dt = now() - t
    t = now()
    for c in changes:
        h.is_read_only() if hasattr(h, "is_read_only") else h.get_version()
    base = now() - t
    t = now()
    for c in changes:
        h.get_version()
    gv = now() - t
    res[f"round{rnd}"] = {"calls": n, "changed_properties_us": dt / n * 1e6,
                         "baseline_call_us": base / n * 1e6, "get_version_us": gv / n * 1e6}
    print(res[f"round{rnd}"], flush=True)
out["changed_properties"][label] = res
db.close()
json.dump(out, open(sys.argv[1], "w"), indent=1)
