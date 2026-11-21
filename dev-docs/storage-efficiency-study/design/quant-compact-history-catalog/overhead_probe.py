"""Per-size heap overhead (cbOverhead) of the blocks a hydrated history retains.
Usage: overhead_probe.py DBPATH  -> for busy blocks of sizes 48/88/89/568: count, mean cbOverhead,
and the region step between consecutive same-size blocks (actual footprint in LFH subsegments)."""
import ctypes, os, sys
from ctypes import wintypes
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heap_probe import PHE, k32, BUSY
from gyldan_shared import Catalog
SIZES = (48, 88, 89, 568)
cat = Catalog(sys.argv[1])
db = cat.open(name="db", read_only=True, log_level="off"); db.get_handle("main")
heaps = (wintypes.HANDLE * 256)(); n = k32.GetProcessHeaps(256, heaps)
stats = {s: [0, 0] for s in SIZES}; addrs = {s: [] for s in SIZES}
e = PHE()
for hi in range(min(n, 256)):
    h = heaps[hi]
    if not k32.HeapLock(h): continue
    try:
        e.lpData = None
        while k32.HeapWalk(h, ctypes.byref(e)):
            if e.wFlags & BUSY and e.cbData in SIZES:
                stats[e.cbData][0] += 1; stats[e.cbData][1] += e.cbOverhead
                if len(addrs[e.cbData]) < 100000: addrs[e.cbData].append(e.lpData)
    finally:
        k32.HeapUnlock(h)
for s in SIZES:
    a = sorted(addrs[s]); steps = {}
    for x, y in zip(a, a[1:]):
        d = y - x
        if d < 4096: steps[d] = steps.get(d, 0) + 1
    common = sorted(steps.items(), key=lambda kv: -kv[1])[:3]
    print(f"size {s}: {stats[s][0]} blocks, mean cbOverhead {stats[s][1] / max(1, stats[s][0]):.1f}, "
          f"most common address step {common}")
db.close()
