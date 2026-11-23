"""Writer-session heap retained by bulk inserts: K records per transaction, T transactions;
census after warm-up vs after the run. Usage: bulk_probe.py DBDIR K T"""
import os, sys, shutil, json
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heap_probe import census, diff
from gyldan_shared import Catalog
path, k, t = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
shutil.rmtree(path, ignore_errors=True); os.makedirs(path)
db = Catalog(path).create("db", log_level="off")
h = db.get_handle("main")
with h.transaction():
    h.define_concept("Item", {"p0": "number"})
for w in range(3):
    with h.transaction():
        for i in range(k):
            h.create_record("Item", {"p0": i})
c0 = census()
for w in range(t):
    with h.transaction():
        for i in range(k):
            h.create_record("Item", {"p0": i})
c1 = census()
d = diff(c0, c1)
top = sorted(d["hist"].items(), key=lambda kv: -abs(int(kv[0]) * kv[1]))[:8]
print(json.dumps({"k": k, "t": t, "blocks_per_txn": d["blocks"] / t, "bytes_per_txn": d["bytes"] / t,
                  "bytes_per_instance": d["bytes"] / (k * t),
                  "top_sizes": [(s, c, round(c / t, 2)) for s, c in top]}))
db.close()
