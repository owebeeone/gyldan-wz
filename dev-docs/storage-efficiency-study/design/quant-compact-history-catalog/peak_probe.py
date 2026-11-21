"""Unprimed open: private bytes before/after and peak private commit (PeakPagefileUsage) during
open+get_handle; also a primed second open time. Usage: peak_probe.py DBPATH"""
import ctypes, os, sys, time, json
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heap_probe import PMC
from ctypes import wintypes
from gyldan_shared import Catalog
psapi = ctypes.WinDLL("psapi")
psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
def pm():
    p = PMC(); p.cb = ctypes.sizeof(PMC)
    psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(p), p.cb)
    return p.PrivateUsage, p.PeakPagefileUsage
cat = Catalog(sys.argv[1])
p0, k0 = pm()
t0 = time.perf_counter()
db = cat.open(name="db", read_only=True, log_level="off"); db.get_handle("main")
t1 = time.perf_counter()
p1, k1 = pm()
db.close()
times = []
for _ in range(3):
    t = time.perf_counter()
    db = cat.open(name="db", read_only=True, log_level="off"); db.get_handle("main")
    times.append(time.perf_counter() - t)
    db.close()
print(json.dumps({"db": os.path.basename(sys.argv[1]), "unprimed_open_ms": round(1e3 * (t1 - t0), 1),
                  "private_delta": p1 - p0, "peak_delta": k1 - k0, "peak_minus_after": k1 - p1,
                  "primed_open_ms": [round(1e3 * x, 1) for x in times]}))
