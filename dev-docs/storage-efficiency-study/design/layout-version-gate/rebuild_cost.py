"""Measure the cost of the EXISTING full logical rebuild (the proposed migration engine)
on a copy of an existing multi-commit history, and check at(version) equality afterwards.
Usage: rebuild_cost.py SOURCE_LABEL [SAMPLES]
"""
import json, os, random, shutil, sys, threading, time
EMP = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EMP)
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402
import ctypes
from ctypes import wintypes
class PMC(ctypes.Structure):
    _fields_=[("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD),("PeakWorkingSetSize",ctypes.c_size_t),("WorkingSetSize",ctypes.c_size_t),("QuotaPeakPagedPoolUsage",ctypes.c_size_t),("QuotaPagedPoolUsage",ctypes.c_size_t),("QuotaPeakNonPagedPoolUsage",ctypes.c_size_t),("QuotaNonPagedPoolUsage",ctypes.c_size_t),("PagefileUsage",ctypes.c_size_t),("PeakPagefileUsage",ctypes.c_size_t),("PrivateUsage",ctypes.c_size_t)]
def mem():
    c=PMC(); c.cb=ctypes.sizeof(PMC)
    k=ctypes.WinDLL("kernel32"); k.GetCurrentProcess.restype=wintypes.HANDLE
    ps=ctypes.WinDLL("psapi"); ps.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    ok=ps.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(c), c.cb)
    if not ok:
        return {"error": ctypes.get_last_error()}
    return {"private_MB": c.PrivateUsage/2**20, "peak_commit_MB": c.PeakPagefileUsage/2**20, "peak_ws_MB": c.PeakWorkingSetSize/2**20}
LIMIT_MB = 30000
import _thread
def guard():
    while True:
        if mem().get("private_MB",0) > LIMIT_MB:
            print("KILLED: private memory limit", mem(), flush=True)
            os._exit(3)
        time.sleep(0.5)


label = sys.argv[1]
samples = int(sys.argv[2]) if len(sys.argv) > 2 else 300
src = os.path.join(EMP, "dbs", label)
work = os.path.join(HERE, "d")

def copy(tag):
    dst = os.path.join(work, tag)
    for root, _, fs in os.walk(dst):
        for f in fs:
            os.chmod(os.path.join(root, f), 0o666)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst)
    for root, _, files in os.walk(dst):
        for f in files:
            os.chmod(os.path.join(root, f), 0o666)
    return dst

def files(path):
    g = os.path.join(path, ".gyldan")
    return {f: os.path.getsize(os.path.join(g, f)) for f in sorted(os.listdir(g))}

def total(path):
    return sum(files(path).values())

def history(path, read_only=True, sample_changes=None):
    db = Catalog(path).open(name="db", read_only=read_only, log_level="off")
    h = db.get_handle("main")
    cid = h.concept_id("Item")
    ids = list(h.instances_of(cid))
    versions = list(h.versions())
    out = {}
    t = time.perf_counter()
    for c in (sample_changes if sample_changes is not None else versions):
        try:
            v = h.at(c)
            out[c] = [repr(v._core("try_get", i, "p0", None)) for i in ids]
        except Exception as e:  # unknown change etc.
            out[c] = "ERR " + type(e).__name__ + " " + str(e)
    dt = time.perf_counter() - t
    db.close()
    return versions, out, dt

res = {"label": label}
ref = copy("r")
versions, _, _ = history(ref, True, [])
rng = random.Random(5)
chosen = sorted(set(rng.sample(versions, min(samples, len(versions))) + [versions[0], versions[-1]]))
_, ref_vals, ref_dt = history(ref, True, chosen)
res["versions"] = len(versions)
res["sampled"] = len(chosen)
res["ref_read_s"] = ref_dt
res["before_files"] = files(ref)
res["before_total"] = total(ref)

reb = copy("b")
g = os.path.join(reb, ".gyldan")
roots = [f for f in os.listdir(g) if f.endswith(".root.gyldan")]
for f in roots:
    os.remove(os.path.join(g, f))
res["removed"] = roots
peak = [0]
stop = [False]
def poll():
    while not stop[0]:
        try:
            peak[0] = max(peak[0], total(reb))
        except Exception:
            pass
        time.sleep(0.02)
th = threading.Thread(target=poll, daemon=True)
th.start()
threading.Thread(target=guard, daemon=True).start()
res["mem_before_rebuild"] = mem()
t = time.perf_counter()
db = Catalog(reb).open(name="db", read_only=False, log_level="off")
h = db.get_handle("main")
_ = h.version
res["rebuild_open_s"] = time.perf_counter() - t
res["mem_after_rebuild"] = mem()
db.close()
stop[0] = True
th.join()
res["peak_total_during_rebuild"] = peak[0]
res["after_files"] = files(reb)
res["after_total"] = total(reb)
versions2, reb_vals, reb_dt = history(reb, True, chosen)
res["versions_after"] = len(versions2)
res["versions_equal"] = versions2 == versions
res["mismatches"] = [c for c in chosen if ref_vals[c] != reb_vals[c]][:20]
res["errors_after"] = [c for c in chosen if isinstance(reb_vals[c], str)][:5]
res["sample_values"] = {str(c): ref_vals[c] for c in chosen[:3] + chosen[-3:]}
# Second, normal reopen timing for comparison
t = time.perf_counter()
db = Catalog(reb).open(name="db", read_only=False, log_level="off")
_ = db.get_handle("main").version
res["normal_open_s"] = time.perf_counter() - t
db.close()
out = os.path.join(HERE, f"rebuild_{label}.json")
json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("before_files", "after_files")}, indent=1))
