"""Sample the lens fixture build. argv: package-dir out-dir segment batch repeats interval_ms

Imports everything first so the extension is loaded before the sampler attaches, then
builds the fixture `repeats` times. Prints one JSON line with phase timings."""
import json, os, shutil, subprocess, sys, tempfile, threading, time

package, out_dir, segment, batch, repeats, interval = (
    sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
here = os.path.dirname(os.path.abspath(__file__))
bpw = os.path.join(os.path.dirname(here), "bpw")
sys.path[:0] = [package, "E:/projects/limbo/gyldan-wz/gyldan-core-py/src", os.path.join(bpw, "lensfix")]
import gyldan_shared as shared
import gyldan_shared._native  # loaded before the sampler attaches
import lens_fixture as lf

data = json.load(open(os.path.join(bpw, "lensfix", "lens_ontology.json"), encoding="utf-8"))
lf._check(data)
phases = []


def timed(handle, work):
    handle.start_transaction()
    t0 = time.perf_counter(); result = work(); t1 = time.perf_counter()
    handle.commit(); t2 = time.perf_counter()
    phases.append((t1 - t0, t2 - t1))
    return result


lf._committed = timed
os.makedirs(out_dir, exist_ok=True)
ready, done = os.path.join(out_dir, "ready"), os.path.join(out_dir, "done")
for p in (ready, done):
    if os.path.exists(p):
        os.remove(p)
sampler = subprocess.Popen([os.path.join(here, "sampler.exe"), str(os.getpid()), str(threading.get_native_id()),
                            interval, os.path.join(out_dir, "stacks.txt"), ready, done],
                           stderr=open(os.path.join(out_dir, "sampler.err"), "w"))
while not os.path.exists(ready):
    time.sleep(0.01)
dbs = os.path.join(bpw, "dbs")
t0 = time.perf_counter()
for _ in range(repeats):
    root = tempfile.mkdtemp(prefix="prof-", dir=dbs)
    try:
        session = shared.Catalog(root).create("alpha", segment_size=segment)
        lf.build_lens_fixture(session.get_handle("root"), data=data, batch=batch)
        session.close()
    finally:
        shutil.rmtree(root, ignore_errors=True)
wall = time.perf_counter() - t0
open(done, "w").close()
sampler.wait()
print(json.dumps({"repeats": repeats, "segment": segment, "wall": round(wall, 3),
                  "ops": round(sum(p[0] for p in phases), 3), "commit": round(sum(p[1] for p in phases), 3),
                  "sampler_rc": sampler.returncode}))
