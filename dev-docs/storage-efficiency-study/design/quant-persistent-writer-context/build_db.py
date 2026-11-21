"""Build a K-instance, 1-property DB (batches of 250, like empirical/c_updates.py load=batch).

Usage: build_db.py OUT_DIR K [segment_size_bytes]
"""
import os, shutil, sys, time
os.environ["GYLDAN_ENABLE_LOGS"] = "off"
from gyldan_shared import Catalog

out, k = sys.argv[1], int(sys.argv[2])
seg = int(sys.argv[3]) if len(sys.argv) > 3 else None
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out)
kw = {"log_level": "off"}
if seg:
    kw["segment_size"] = seg
db = Catalog(out).create("db", **kw)
h = db.get_handle("main")
with h.transaction():
    h.define_concept("Item", {"p0": "number"})
t = time.perf_counter()
for start in range(0, k, 250):
    with h.transaction():
        for i in range(start, min(k, start + 250)):
            h.create_record("Item", {"p0": i})
print("built", k, "in", round(time.perf_counter() - t, 1), "s")
db.close()
