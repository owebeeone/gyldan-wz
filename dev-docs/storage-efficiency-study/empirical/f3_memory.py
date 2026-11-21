"""Process memory (private bytes / working set) before and after opening a DB and reading from it.

Tests whether per-segment process-private indexes scale with mapped segment bytes.
Usage: f3_memory.py DBLABEL CONCEPT
"""
import ctypes
import os
import random
import sys
from ctypes import wintypes

from explib import *  # noqa: F401,F403


class PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t)]


def mem():
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    k32 = ctypes.WinDLL("kernel32")
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi = ctypes.WinDLL("psapi")
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
    psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb)
    return pmc.PrivateUsage / 2**20, pmc.WorkingSetSize / 2**20


def main():
    label, concept = sys.argv[1], sys.argv[2]
    path = os.path.join(DBS, label)
    seg_bytes = sizes_by_kind(path).get("segment", 0)
    nseg = sum(1 for f in file_sizes(path) if kind_of(f) == "segment")
    cat = Catalog(path)
    p0, w0 = mem()
    for ro in (True, False):
        db = cat.open(name="db", read_only=ro, log_level="off")
        h = db.get_handle("main")
        p1, w1 = mem()
        cid = h.concept_id(concept)
        ids = h._call("instances", cid)
        rng = random.Random(1)
        for i in [rng.choice(ids) for _ in range(2000)]:
            h._core("try_get", i, "p0", None)
        p2, w2 = mem()
        db.close()
        p3, w3 = mem()
        print(f"{label} ({nseg} segments, {seg_bytes / 2**20:.0f} MiB) {'ro' if ro else 'rw'}: "
              f"private MiB base {p0:.0f} -> open {p1:.0f} -> after reads {p2:.0f} -> closed {p3:.0f}; "
              f"working set {w0:.0f} -> {w1:.0f} -> {w2:.0f} -> {w3:.0f}")


if __name__ == "__main__":
    main()
