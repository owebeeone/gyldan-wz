"""Identify the per-commit heap blocks of a writer process: addresses of busy blocks of the
sizes that grow per commit, before and after K commits; hex-dump the new ones.
Usage: block_dump.py DBPATH K OUT.txt
"""
import ctypes
import os
import sys
from ctypes import wintypes

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from heap_probe import PHE, k32, BUSY  # noqa: E402

SIZES = (48, 88, 89, 568)
_addrs = [0] * 400000
_sizes = [0] * 400000


def blocks():
    heaps = (wintypes.HANDLE * 256)()
    n = k32.GetProcessHeaps(256, heaps)
    m = 0
    e = PHE()
    for hi in range(min(n, 256)):
        h = heaps[hi]
        if not k32.HeapLock(h):
            continue
        try:
            e.lpData = None
            while k32.HeapWalk(h, ctypes.byref(e)):
                if e.wFlags & BUSY and e.cbData in SIZES and m < len(_addrs):
                    _addrs[m] = e.lpData
                    _sizes[m] = e.cbData
                    m += 1
        finally:
            k32.HeapUnlock(h)
    return {(_addrs[i], _sizes[i]) for i in range(m)}


def main():
    path, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    cat = Catalog(path)
    db = cat.open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    cid = h.concept_id("Item")
    ident = h._call("instances", cid)[0]
    for c in range(20):
        h.start_transaction(); h.set(ident, "p0", 4_000_000 + c); h.commit()
    b0 = blocks()
    attempts = []
    for c in range(k):
        h.start_transaction(); h.set(ident, "p0", 4_100_000 + c); h.commit()
    b1 = blocks()
    new = sorted(b1 - b0, key=lambda x: (x[1], x[0]))
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"handle uuid-ish: {h!r}\n")
        for addr, size in new:
            raw = ctypes.string_at(addr, size)
            f.write(f"{size:4d} @{addr:#x}: {raw.hex(' ', 8)}\n")
    db.close()
    print(len(new), "new blocks;", {s: sum(1 for _, z in new if z == s) for s in SIZES})


if __name__ == "__main__":
    main()
