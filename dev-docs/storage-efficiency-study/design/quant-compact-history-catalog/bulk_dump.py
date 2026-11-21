"""Hex-dump the large per-transaction block retained by a 100-record bulk transaction."""
import os, sys, shutil, ctypes
from ctypes import wintypes
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heap_probe import PHE, k32, BUSY
from gyldan_shared import Catalog
def find(sizes):
    heaps = (wintypes.HANDLE * 256)(); n = k32.GetProcessHeaps(256, heaps); out = []
    e = PHE()
    for hi in range(min(n, 256)):
        h = heaps[hi]
        if not k32.HeapLock(h): continue
        try:
            e.lpData = None
            while k32.HeapWalk(h, ctypes.byref(e)):
                if e.wFlags & BUSY and e.cbData in sizes: out.append((e.lpData, e.cbData))
        finally: k32.HeapUnlock(h)
    return set(out)
path = sys.argv[1]
shutil.rmtree(path, ignore_errors=True); os.makedirs(path)
db = Catalog(path).create("db", log_level="off"); h = db.get_handle("main")
with h.transaction(): h.define_concept("Item", {"p0": "number"})
with h.transaction():
    for i in range(100): h.create_record("Item", {"p0": i})
b0 = find({12447, 2256})
with h.transaction():
    for i in range(100): h.create_record("Item", {"p0": 1000 + i})
b1 = find({12447, 2256})
for addr, size in sorted(b1 - b0, key=lambda x: x[1]):
    raw = ctypes.string_at(addr, size)
    print(size, raw[:256].hex(" ", 8)); print("  ...ascii:", "".join(chr(c) if 32 <= c < 127 else "." for c in raw[:400]))
db.close()
