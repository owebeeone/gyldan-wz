import os, sys, time, glob
D = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog
db_path = os.path.join(D, "dbs", sys.argv[1] if len(sys.argv) > 1 else "h12")
logdir = os.path.join(D, "logs", os.path.basename(db_path))
os.makedirs(logdir, exist_ok=True)
for f in glob.glob(os.path.join(logdir, "*")):
    os.remove(f)
cat = Catalog(db_path)
t0 = time.perf_counter()
db = cat.open(name="db", read_only=False, log_level="trace", log_directory=logdir)
t1 = time.perf_counter()
h = db.get_handle("main")
t2 = time.perf_counter()
print("open_ms", (t1 - t0) * 1e3, "get_handle_ms", (t2 - t1) * 1e3)
print(type(h), [m for m in dir(h) if not m.startswith("_")][:80])
