"""Time the lens fixture build against one gyldan_shared variant. Prints one JSON line."""
import json, os, shutil, sys, tempfile, time
variant, label, segment, batch = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [variant, "E:/projects/limbo/gyldan-wz/gyldan-core-py/src", os.path.join(here, "lensfix")]
import gyldan_shared as shared
import lens_fixture as lf
data = json.load(open(os.path.join(here, "lensfix", "lens_ontology.json"), encoding="utf-8"))
lf._check(data)
phases = []
def timed(handle, work):
    handle.start_transaction()
    t0 = time.perf_counter(); result = work(); t1 = time.perf_counter()
    handle.commit(); t2 = time.perf_counter()
    phases.append((round(t1 - t0, 4), round(t2 - t1, 4)))
    return result
lf._committed = timed
root = tempfile.mkdtemp(prefix="bpw-", dir=os.path.join(here, "dbs"))
try:
    session = shared.Catalog(root).create("alpha", segment_size=segment)
    handle = session.get_handle("root")
    t0 = time.perf_counter(); lf.build_lens_fixture(handle, data=data, batch=batch); wall = time.perf_counter() - t0
    session.close()
finally:
    shutil.rmtree(root, ignore_errors=True)
print(json.dumps({"label": label, "segment": segment, "batch": batch, "wall": round(wall, 3),
                  "ops": round(sum(p[0] for p in phases), 3), "commit": round(sum(p[1] for p in phases), 3),
                  "phases": phases}))
