"""Live check: private memory of the reader context vs. an open writer transaction.

Copies an empirical database into this folder (the originals are not touched), opens it
read-write through the native Python binding, and samples PrivateUsage / WorkingSet:
after open, inside start_transaction() (writer context exists), after rollback(),
and around one real one-property commit. Usage: live_memory.py DBLABEL CONCEPT SHORTNAME
"""
import ctypes, os, shutil, sys, time, random, json
from ctypes import wintypes
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog

SRC = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical\dbs"
HERE = os.path.dirname(os.path.abspath(__file__))

class PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t)]
k32 = ctypes.WinDLL("kernel32"); k32.GetCurrentProcess.restype = wintypes.HANDLE
psapi = ctypes.WinDLL("psapi")
psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
def mem():
    p = PMC(); p.cb = ctypes.sizeof(PMC)
    psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(p), p.cb)
    return round(p.PrivateUsage / 2**20, 2), round(p.WorkingSetSize / 2**20, 2), p.PageFaultCount

def main():
    label, concept, short = sys.argv[1], sys.argv[2], sys.argv[3]
    dst = os.path.join(HERE, "d", short)
    lp = lambda p: r"\\?" + "\\" + os.path.abspath(p)
    shutil.rmtree(lp(dst), ignore_errors=True)
    os.makedirs(lp(os.path.join(dst, ".gyldan")))
    srcgy = os.path.join(SRC, label, ".gyldan")
    for f in os.listdir(lp(srcgy)):
        if not f.endswith(".lock"):
            shutil.copy2(lp(os.path.join(srcgy, f)), lp(os.path.join(dst, ".gyldan", f)))
    gy = lp(os.path.join(dst, ".gyldan"))
    nseg = sum(1 for f in os.listdir(gy) if ".s" in f and f.endswith(".gyldan") and not f.endswith(".root.gyldan"))
    seg_bytes = sum(os.path.getsize(os.path.join(gy, f)) for f in os.listdir(gy)
                    if ".s" in f and f.endswith(".gyldan") and not f.endswith(".root.gyldan"))
    out = {"label": label, "segments": nseg, "segment_bytes": seg_bytes}
    out["base"] = mem()
    cat = Catalog(dst)
    db = cat.open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    out["opened"] = mem()
    cid = h.concept_id(concept)
    ids = h._call("instances", cid)
    for i in ids[:50]:
        h._core("try_get", i, "p0", None)
    out["after_reads"] = mem()
    samples = []
    for rep in range(3):
        before = mem()
        t0 = time.perf_counter(); h.start_transaction(); t1 = time.perf_counter()
        inside = mem()
        h.rollback(); t2 = time.perf_counter()
        after = mem()
        samples.append({"before": before, "in_txn": inside, "after_rollback": after,
                        "begin_ms": round((t1 - t0) * 1e3, 2), "rollback_ms": round((t2 - t1) * 1e3, 2),
                        "txn_private_delta_mib": round(inside[0] - before[0], 2),
                        "begin_faults": inside[2] - before[2]})
    out["begin_rollback"] = samples
    rng = random.Random(7)
    t0 = time.perf_counter(); h.start_transaction(); t1 = time.perf_counter()
    h.set(rng.choice(ids), "p0", 123456789); t2 = time.perf_counter()
    inside = mem()
    h.commit(); t3 = time.perf_counter()
    out["commit_cycle"] = {"in_txn": inside, "after": mem(), "begin_ms": round((t1 - t0) * 1e3, 2),
                           "set_ms": round((t2 - t1) * 1e3, 2), "commit_ms": round((t3 - t2) * 1e3, 2)}
    db.close()
    out["closed"] = mem()
    print(json.dumps(out))

if __name__ == "__main__":
    main()
