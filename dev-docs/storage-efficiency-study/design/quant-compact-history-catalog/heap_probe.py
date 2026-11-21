"""Heap-block census of what an open GyldanDB keeps per revision (Windows HeapWalk).

Usage:
  heap_probe.py open DBPATH OUT.json        -> busy heap blocks/bytes by size, before vs after a
                                               read-only open + get_handle("main") (primed first)
  heap_probe.py grow DBPATH N OUT.json      -> writer process: N one-property commits on the single
                                               instance; heap census at commit 250 and at N
The size histogram (cbData of busy blocks) is compared across DBs with different history lengths
to attribute the per-revision retained heap to specific C++ object sizes.
"""
import ctypes
import json
import os
import sys
import time
from ctypes import wintypes

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog  # noqa: E402

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.GetProcessHeaps.argtypes = [wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
k32.GetProcessHeaps.restype = wintypes.DWORD
k32.GetProcessHeap.restype = wintypes.HANDLE
k32.HeapLock.argtypes = [wintypes.HANDLE]
k32.HeapUnlock.argtypes = [wintypes.HANDLE]


class PHE(ctypes.Structure):
    _fields_ = [("lpData", ctypes.c_void_p), ("cbData", wintypes.DWORD), ("cbOverhead", ctypes.c_ubyte),
                ("iRegionIndex", ctypes.c_ubyte), ("wFlags", wintypes.WORD), ("u", ctypes.c_ubyte * 24)]


k32.HeapWalk.argtypes = [wintypes.HANDLE, ctypes.POINTER(PHE)]
k32.HeapWalk.restype = wintypes.BOOL
BUSY = 0x0004
MAXS = 1 << 16
_hist = [0] * (MAXS + 1)  # preallocated so the walk itself does not touch the CRT heap
_big = [0] * 200000


class PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t)]


def private_bytes():
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    psapi = ctypes.WinDLL("psapi")
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
    psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(pmc), pmc.cb)
    return pmc.PrivateUsage


def census():
    """Return {size: count} of busy blocks over all process heaps, plus totals."""
    for i in range(len(_hist)):
        _hist[i] = 0
    nbig = 0
    heaps = (wintypes.HANDLE * 256)()
    n = k32.GetProcessHeaps(256, heaps)
    total_blocks = 0
    total_bytes = 0
    e = PHE()
    for hi in range(min(n, 256)):
        h = heaps[hi]
        if not k32.HeapLock(h):
            continue
        try:
            e.lpData = None
            while k32.HeapWalk(h, ctypes.byref(e)):
                if e.wFlags & BUSY:
                    s = e.cbData
                    total_blocks += 1
                    total_bytes += s
                    if s <= MAXS:
                        _hist[s] += 1
                    elif nbig < len(_big):
                        _big[nbig] = s
                        nbig += 1
        finally:
            k32.HeapUnlock(h)
    hist = {s: c for s, c in enumerate(_hist) if c}
    for s in _big[:nbig]:
        hist[s] = hist.get(s, 0) + 1
    return {"blocks": total_blocks, "bytes": total_bytes, "heaps": int(n), "hist": hist}


def diff(a, b):
    keys = set(a["hist"]) | set(b["hist"])
    d = {s: b["hist"].get(s, 0) - a["hist"].get(s, 0) for s in keys}
    return {"blocks": b["blocks"] - a["blocks"], "bytes": b["bytes"] - a["bytes"],
            "hist": {str(s): c for s, c in sorted(d.items()) if c}}


def main():
    mode, path = sys.argv[1], sys.argv[2]
    cat = Catalog(path)
    out = {"mode": mode, "path": path}
    db = cat.open(name="db", read_only=True, log_level="off")
    db.get_handle("main")
    db.close()
    c0 = census()
    p0 = private_bytes()
    t0 = time.perf_counter()
    db = cat.open(name="db", read_only=(mode == "open"), log_level="off")
    h = db.get_handle("main")
    t1 = time.perf_counter()
    p1 = private_bytes()
    c1 = census()
    out["open_ms"] = 1e3 * (t1 - t0)
    out["open_private_delta"] = p1 - p0
    out["open_heap"] = diff(c0, c1)
    print(f"{mode}: open {out['open_ms']:.1f} ms, private +{(p1 - p0) / 2**20:.2f} MiB, heap "
          f"+{out['open_heap']['blocks']} blocks / +{out['open_heap']['bytes']} B", flush=True)
    if mode == "grow":
        n = int(sys.argv[3])
        out_path = sys.argv[4]
        cid = h.concept_id("Item")
        ident = h._call("instances", cid)[0]
        marks = {}
        ts = []
        for c in range(n):
            t = time.perf_counter()
            h.start_transaction()
            h.set(ident, "p0", 3_000_000 + c)
            h.commit()
            ts.append(time.perf_counter() - t)
            if c + 1 in (250, n):
                marks[c + 1] = (census(), private_bytes())
                print(f"  after {c + 1} commits: heap {marks[c + 1][0]['blocks']} blocks "
                      f"{marks[c + 1][0]['bytes']} B, private {marks[c + 1][1] / 2**20:.2f} MiB", flush=True)
        a, b = marks[250], marks[n]
        out["grow"] = {"from": 250, "to": n, "heap": diff(a[0], b[0]), "private_delta": b[1] - a[1],
                       "commit_ms_median_last250": sorted(ts[-250:])[125] * 1e3}
        g = out["grow"]
        per = n - 250
        print(f"  writer per commit: {g['heap']['blocks'] / per:.2f} blocks, {g['heap']['bytes'] / per:.1f} B heap, "
              f"{g['private_delta'] / per:.1f} B private", flush=True)
    else:
        out_path = sys.argv[3]
    db.close()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
